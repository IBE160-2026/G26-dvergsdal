"""The admin views: login, logout, Oversikt, the count pages, Gjester and the allergy list.

Story 3.1, 3.3, 3.4; FR-46, FR-55, FR-57, FR-58, NFR-4, AD-10, AD-13.

The session cookie is scoped to `/admin/` and lasts 20 hours since the last
request (config/settings.py). The browser drops the cookie when it expires, so
the server cannot tell «logged out by time» from «never logged in». Login
therefore also sets the small `admin_seen` cookie, which holds no data; a login
page opened without a session but with that cookie says «Du ble logget ut fordi
du var borte en stund.» once, and the cookie is then deleted. Logout deletes it
too, so a deliberate logout shows no such text.
"""

from uuid import UUID, uuid4

from django.conf import settings
from django.contrib.auth import logout
from django.core import signing
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from dashboard.access import admin_required, safe_next
from dashboard.attention import attention_context
from dashboard.counts import (
    HOUSEHOLDS,
    PAYMENTS,
    count_for,
    count_heading,
    payment_statuses,
)
from dashboard.forms import AdminLoginForm, PaymentForm, SettingsForm
from dashboard.guest_list import build_allergy_list, build_guest_list
from dashboard.guest_search import guest_search_context
from dashboard.login_limits import ThrottledLoginView
from dashboard.navigation import frame
from dashboard.overview import build_overview
from dashboard.payments import build_payments_list, status_label
from dashboard.selectors import (
    guest_facts,
    guest_names,
    household_payment_position,
    household_totals,
    households_behind,
    payment_positions,
    people_behind,
)
from wedding.actors import AdminActor
from wedding.models import Household, HouseholdAnswer, Payment, Settings, Submission, User
from wedding.rules.households import payment_message
from wedding.rules.payments import UNDO_FUNDS_REFUND, PaymentPosition
from wedding.rules.price_changes import changed_total_count, total_changes
from wedding.rules.settings_gaps import settings_gaps
from wedding.rules.summary import answered_households
from wedding.selectors import form_prices, sent_answer
from wedding.services.exceptions import ServiceError
from wedding.services.payments import register_payment_once, void_payment
from wedding.services.settings import PRICE_FIELDS, SettingsValues, update_settings
from wedding.templatetags.money import kroner

SEEN_COOKIE = "admin_seen"
SEEN_COOKIE_AGE = 30 * 24 * 60 * 60
EXPIRED_TEXT = "Du ble logget ut fordi du var borte en stund."
SETTINGS_SIGNING_SALT = "dashboard.settings.confirmation.v1"
PAYMENT_SIGNING_SALT = "dashboard.payment.confirmation.v1"
# Story 4.5/8.4 follow-up: why a confirmation was refused and the form came back.
STALE_SETTINGS_TEXT = (
    "Innstillingene ble endret et annet sted etter at dere så over endringene: {fields}. "
    "Feltene viser nå det som er lagret. Se over endringene på nytt før dere lagrer."
)
STALE_ANSWERS_TEXT = (
    "Svarene har endret seg siden dere så over endringene, så summene kan være andre nå. "
    "Se over endringene på nytt før dere lagrer."
)
STALE_UNKNOWN_TEXT = "Forhåndsvisningen er for gammel. Se over endringene på nytt før dere lagrer."
# Story 5.2 follow-up: a confirmation posted again, or one whose numbers changed.
PAYMENT_REPLAYED_TEXT = (
    "Denne betalingen var allerede registrert, så den ble ikke registrert en gang til."
)
PAYMENT_VOIDED_REPLAY_TEXT = (
    "Denne betalingen ble registrert og så angret. Registrer den på nytt hvis den skal med."
)
STALE_PAYMENT_INVALID_TEXT = (
    "Betalingene eller svarene er endret siden dere så over. Se over beløpet på nytt."
)
STALE_PAYMENT_TEXT = (
    "Betalingene eller svarene er endret siden dere så over, så tallene under er oppdatert. "
    "Se over på nytt før dere registrerer."
)


def _shown(position: PaymentPosition, kind: str, amount: int) -> tuple[PaymentPosition, list]:
    """The position after this payment, and what the confirmation page shows of it."""
    if kind == Payment.Kind.RECEIVED:
        projected = position.after_registration(received=amount)
    else:
        projected = position.after_registration(refunded=amount)
    return projected, [projected.net, projected.total, projected.status]


def _payment_confirm_page(
    request: HttpRequest,
    household: Household,
    values: dict,
    position: PaymentPosition,
    submission: UUID,
    stale: bool = False,
) -> HttpResponse:
    """The tier-2 confirmation, signed with the consequence it shows.

    The one-time id comes from the form (DW-112); a stale page shown again keeps it.
    """
    projected, shown = _shown(position, values["kind"], values["amount"])
    confirmation = signing.dumps(
        {
            "household_id": household.pk,
            "kind": values["kind"],
            "amount": values["amount"],
            "submission": str(submission),
            "shown": shown,
        },
        salt=PAYMENT_SIGNING_SALT,
    )
    return render(
        request,
        "dashboard/payment_confirm.html",
        {
            **frame(request, "payments"),
            "household": household,
            "names": ", ".join(household.guests.values_list("name", flat=True)),
            "values": values,
            "projected": projected,
            "projected_label": status_label(projected),
            "confirmation": confirmation,
            "stale_notice": STALE_PAYMENT_TEXT if stale else "",
        },
    )


def _form_submission(request: HttpRequest) -> UUID:
    """The one-time id the payment form was shown with (DW-112), or a new one."""
    try:
        return UUID(request.POST.get("submission", ""))
    except ValueError:
        return uuid4()


def _replayed(request: HttpRequest, household: Household, payment: Payment) -> HttpResponse:
    """Back to the payment page with the notice that nothing new was registered."""
    request.session["payment_notice"] = [
        household.pk,
        PAYMENT_VOIDED_REPLAY_TEXT if payment.voided_at else PAYMENT_REPLAYED_TEXT,
    ]
    return redirect("dashboard:household-payment", household_id=household.pk)


def _earlier_payment(
    household: Household, submission: UUID, kind: str, amount: int
) -> tuple[bool, Payment | None]:
    """Whether the id is used, and the payment it registered if that is this one.

    DW-112: one form load gives every preview made from it the same id. Only this
    household's payment with the same kind and amount is a replay; any other use
    means another preview from the same form was registered, so this one needs a
    new id.
    """
    prior = Submission.objects.filter(key=submission).first()
    if prior is None:
        return False, None
    if prior.kind != Submission.PAYMENT:
        return True, None
    payment = Payment.objects.filter(
        pk=prior.object_id, household=household, kind=kind, amount=amount
    ).first()
    return True, payment


def _undo_token(
    household: Household, payment: Payment, *, immediate: bool, confirmed: bool = False
) -> str:
    """A household-scoped, one-use undo operation; older rows need a second confirmation."""
    return signing.dumps(
        {
            "household_id": household.pk,
            "payment_id": payment.pk,
            "submission": str(uuid4()),
            "immediate": immediate,
            "confirmed": confirmed,
        },
        salt=PAYMENT_SIGNING_SALT,
    )


def _settings_values(settings_row: Settings) -> SettingsValues:
    return SettingsValues(
        **{name: getattr(settings_row, name) for name in SettingsValues.__dataclass_fields__}
    )


def _settings_form_data(values: SettingsValues) -> dict[str, object]:
    data = vars(values).copy()
    data["rsvp_deadline"] = values.rsvp_deadline.isoformat()
    return data


def _unanswered_household_count() -> int:
    answered = HouseholdAnswer.objects.values("household_id")
    return Household.objects.exclude(pk__in=answered).count()


def _answered_households_price_impact(
    current: Settings, proposed: SettingsValues, *, lock: bool = False
) -> tuple[int | None, list[list[int]] | None]:
    """FR-65, Story 8.4: the changed-total count and what it was counted from.

    The snapshot is `[household id, total now, total with the proposed prices]`
    for each answered household, so a later confirmation is stale only when
    something the preview counted has moved; a consent withdrawal or an edit to a
    household without an answer leaves it valid. With `lock`, every household row
    is locked, so no answer can be sent until the settings are saved. Both are
    None when the prices are unchanged.
    """
    if not any(getattr(current, name) != getattr(proposed, name) for name in PRICE_FIELDS):
        return None, None
    households_query = Household.objects.order_by("pk")
    if lock:
        households_query = households_query.select_for_update()
    households = list(households_query)
    answered_ids = set(HouseholdAnswer.objects.values_list("household_id", flat=True))
    answered = [household for household in households if household.pk in answered_ids]
    answers = [sent_answer(household) for household in answered]
    current_prices, proposed_prices = form_prices(current), form_prices(proposed)
    changes = total_changes(answers, current_prices, proposed_prices)
    snapshot = [
        [household.pk, old, new] for household, (old, new) in zip(answered, changes, strict=True)
    ]
    return changed_total_count(answers, current_prices, proposed_prices), snapshot


def _stale_settings_fields(
    baseline: object, stored: dict[str, object], reviewed: dict[str, object]
) -> list[str] | None:
    """Story 4.5 follow-up: the fields saved elsewhere since the preview, or None if unknown.

    `baseline` is the settings row as the preview saw it; a confirmation signed
    before baselines existed has none, and then nothing is known about the fields.
    A field saved elsewhere with the very value the couple reviewed is no conflict.
    """
    if not isinstance(baseline, dict):
        return None
    return [
        name
        for name, value in stored.items()
        if baseline.get(name) != value and reviewed[name] != value
    ]


def _label_in_sentence(name: str) -> str:
    """A settings field label as it reads after a colon: «prisen for middag fredag»."""
    label = str(SettingsForm.base_fields[name].label).removesuffix(" (kr)")
    return label[:1].lower() + label[1:]


def _settings_page_response(
    request: HttpRequest,
    settings_row: Settings,
    form: SettingsForm,
    *,
    saved: bool = False,
    stale_notice: str = "",
) -> HttpResponse:
    return render(
        request,
        "dashboard/settings.html",
        {
            **frame(request, "settings"),
            "settings": settings_row,
            "form": form,
            "can_edit": request.user.role == User.Role.COUPLE,
            "saved": saved,
            "stale_notice": stale_notice,
        },
    )


class AdminLoginView(ThrottledLoginView):
    """FR-46, NFR-4, AD-13: the login page at `/admin/logg-inn/` (UX A1: error and expired)."""

    template_name = "dashboard/login.html"
    authentication_form = AdminLoginForm
    redirect_authenticated_user = True

    def get_redirect_url(self) -> str:
        """NFR-4: `next` only when it is a path under `/admin/`; anything else is dropped."""
        target = self.request.POST.get("next", self.request.GET.get("next", ""))
        return safe_next(self.request, target)

    def get(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        """AD-13: an unauthenticated visitor with the marker cookie sees the expired notice once."""
        seen = (
            request.method == "GET"
            and SEEN_COOKIE in request.COOKIES
            and not request.user.is_authenticated
        )
        self.expired = seen
        response = super().get(request, *args, **kwargs)
        if seen:
            response.delete_cookie(SEEN_COOKIE, path=settings.SESSION_COOKIE_PATH)
        return response

    def form_valid(self, form: AdminLoginForm) -> HttpResponse:
        """AD-13: log in, then set the marker cookie that tells a later visit about an expiry."""
        response = super().form_valid(form)
        response.set_cookie(
            SEEN_COOKIE,
            "1",
            max_age=SEEN_COOKIE_AGE,
            path=settings.SESSION_COOKIE_PATH,
            secure=settings.SESSION_COOKIE_SECURE,
            httponly=True,
            samesite="Lax",
        )
        return response

    def get_context_data(self, **kwargs) -> dict[str, object]:
        """UX A1: the messages to show as notices, and whether this is the expired state."""
        context = super().get_context_data(**kwargs)
        form = context["form"]
        problems = []
        if form.is_bound:
            problems = list(form.non_field_errors()) + [
                message for field in form for message in field.errors
            ]
        context["problems"] = problems
        context["expired"] = getattr(self, "expired", False) and not problems
        context["expired_text"] = EXPIRED_TEXT
        return context


login_view = never_cache(AdminLoginView.as_view())


@never_cache
@require_POST
def logout_view(request: HttpRequest) -> HttpResponse:
    """FR-46, AD-13: «Logg ut» flushes the session, so the login page shows no expired notice."""
    logout(request)
    response = redirect("dashboard:login")
    response.delete_cookie(SEEN_COOKIE, path=settings.SESSION_COOKIE_PATH)
    return response


@admin_required
@require_safe
def home(request: HttpRequest) -> HttpResponse:
    """FR-46, FR-54, UX A2, UX-DR39, UX-DR40 (Story 3.2): Oversikt, the Svar panel and the summary.

    The couple and a helper see the same data. Only the couple can handle follow-up items.
    """
    recent = request.session.pop("attention_recent", None) if request.method == "GET" else None
    with transaction.atomic():
        facts = guest_facts()
        totals = household_totals(facts, form_prices())
        positions = payment_positions(totals, answered_households(facts))
        names = guest_names()
        attention = attention_context(
            request,
            facts,
            positions,
            names,
            show_all=request.GET.get("oppfolging") == "alle",
            recent=tuple(recent) if recent else None,
        )
    overview = build_overview(facts, totals, positions, names.guests)
    row = Settings.objects.get()
    gaps = settings_gaps(
        (
            row.price_cabin_weekend,
            row.price_friday_dinner,
            row.price_saturday_breakfast,
            row.price_sunday_breakfast,
        ),
        (row.contact_1_phone, row.contact_2_phone),
        row.vipps_number,
        row.account_number,
    )
    return render(
        request,
        "dashboard/home.html",
        {**frame(request, "home"), **attention, "overview": overview, "settings_gaps": gaps},
    )


@admin_required
@require_safe
def count_page(request: HttpRequest, slug: str) -> HttpResponse:
    """FR-55, UX-DR41, UX A3 (Story 3.3): the people or households behind one count on Oversikt.

    The rows are exactly the id tuple the registry's rule call returns, so their number is the
    number in the heading and the one Oversikt shows. Names only: allergy details live only on
    the allergy list (FR-58).
    """
    try:
        count = count_for(slug)
    except KeyError:
        raise Http404 from None
    by_household = count.kind == HOUSEHOLDS
    with transaction.atomic():
        facts = guest_facts()
        statuses = {}
        if slug in {payment_slug for _, payment_slug, _ in PAYMENTS}:
            totals = household_totals(facts, form_prices())
            statuses = payment_statuses(
                facts, totals, payment_positions(totals, answered_households(facts))
            )
        ids = count.ids(facts, statuses)
        rows = households_behind(ids) if by_household else people_behind(ids)
    return render(
        request,
        "dashboard/count.html",
        {
            **frame(request, "home"),
            "heading": count_heading(count, len(ids)),
            "rows": rows,
            "by_household": by_household,
            "empty_text": "Ingen husstander." if by_household else "Ingen personer.",
        },
    )


@admin_required
@require_safe
def guests_page(request: HttpRequest) -> HttpResponse:
    """FR-48, FR-57, UX-DR42, UX A4 (Story 3.4): Gjester, one row per household, unanswered first.

    The couple and a helper can search the same guest names and open the household page.
    """
    with transaction.atomic():
        facts = guest_facts()
        names = guest_names()
        totals = household_totals(facts, form_prices())
        positions = payment_positions(totals, answered_households(facts))
    guest_list = build_guest_list(facts, names, totals, positions)
    return render(
        request,
        "dashboard/guests.html",
        {
            **frame(request, "guests"),
            **guest_search_context(request.GET.get("q", ""), facts, names),
            "guest_list": guest_list,
            "can_edit_answers": request.user.role == User.Role.COUPLE,
            "answer_saved": request.GET.get("svar") == "lagret",
            "removal_notice": request.session.pop("removal_notice", None)
            if request.method == "GET"
            else None,
        },
    )


@admin_required
@require_safe
def payments_page(request: HttpRequest) -> HttpResponse:
    """Story 5.3: the household payment list, available to both admin roles."""
    # Keep names and positions in the same snapshot if a household is removed.
    with transaction.atomic():
        facts = guest_facts()
        totals = household_totals(facts, form_prices())
        positions = payment_positions(totals, answered_households(facts))
        names = guest_names().households
    payments = build_payments_list(facts, names, positions)
    return render(
        request, "dashboard/payments.html", {**frame(request, "payments"), "payments": payments}
    )


@admin_required
@require_safe
def allergies_page(request: HttpRequest) -> HttpResponse:
    """FR-58, UX-DR48, AD-18, UX A5 (Story 3.4): the allergy list for Hardingasete.

    Name, categories and note of every coming guest whose allergy data is stored with consent;
    `allergy_list` is the one rule that decides, the same one behind Oversikt's count.
    """
    with transaction.atomic():
        facts = guest_facts()
        names = guest_names()
    allergy_list = build_allergy_list(facts, names)
    return render(
        request,
        "dashboard/allergies.html",
        {**frame(request), "allergy_list": allergy_list},
    )


@admin_required
@transaction.atomic
@require_http_methods(["GET", "POST"])
def settings_page(request: HttpRequest) -> HttpResponse:
    """FR-64, Story 4.5: couple edits after preview; helpers only read settings."""
    is_couple = request.user.role == User.Role.COUPLE
    lock_settings = (
        request.method == "POST" and is_couple and request.POST.get("action") == "confirm"
    )
    settings_query = Settings.objects.select_for_update() if lock_settings else Settings.objects
    settings_row = settings_query.get()
    if request.method == "POST":
        if not is_couple:
            raise PermissionDenied
        action = request.POST.get("action")
        if action == "confirm":
            try:
                payload = signing.loads(
                    request.POST.get("confirmation", ""),
                    salt=SETTINGS_SIGNING_SALT,
                    max_age=60 * 60,
                )
                submission = UUID(payload.pop("submission"))
            except signing.SignatureExpired:
                # A page left open for over an hour: start again from what is stored.
                return _settings_page_response(
                    request,
                    settings_row,
                    SettingsForm(initial=_settings_form_data(_settings_values(settings_row))),
                    stale_notice=STALE_UNKNOWN_TEXT,
                )
            except signing.BadSignature, KeyError, TypeError, ValueError:
                raise PermissionDenied from None
            baseline = payload.pop("baseline", None)
            price_change_count = payload.pop("price_change_count", None)
            reviewed_totals = payload.pop("answer_totals", None)
            form = SettingsForm(data=payload)
            if not form.is_valid():
                raise PermissionDenied
            values = SettingsValues(**form.cleaned_data)
            already_saved = Submission.objects.filter(
                key=submission, kind=Submission.SETTINGS, object_id=1
            ).exists()
            if not already_saved:
                stale_notice = ""
                reviewed = _settings_form_data(values)
                stored = _settings_form_data(_settings_values(settings_row))
                changed_elsewhere = _stale_settings_fields(baseline, stored, reviewed)
                if changed_elsewhere is None:
                    # Nothing says which fields are the couple's own, so none is restored.
                    reviewed = stored
                    stale_notice = STALE_UNKNOWN_TEXT
                elif changed_elsewhere:
                    # The stored change wins and is named; the couple's other edits stay.
                    reviewed |= {name: stored[name] for name in changed_elsewhere}
                    labels = [_label_in_sentence(name) for name in changed_elsewhere]
                    stale_notice = STALE_SETTINGS_TEXT.format(fields=", ".join(labels))
                elif price_change_count is not None:
                    current_count, current_totals = _answered_households_price_impact(
                        settings_row, values, lock=True
                    )
                    if reviewed_totals != current_totals or price_change_count != current_count:
                        stale_notice = STALE_ANSWERS_TEXT
                if stale_notice:
                    return _settings_page_response(
                        request,
                        settings_row,
                        SettingsForm(initial=reviewed),
                        stale_notice=stale_notice,
                    )
            update_settings(AdminActor(user=request.user), values, submission=submission)
            return redirect("dashboard:settings-saved")
        form = SettingsForm(request.POST)
        if action == "preview" and form.is_valid():
            values = SettingsValues(**form.cleaned_data)
            price_change_count, answer_totals = _answered_households_price_impact(
                settings_row, values
            )
            signed_preview = _settings_form_data(values) | {
                "submission": str(uuid4()),
                "baseline": _settings_form_data(_settings_values(settings_row)),
            }
            if price_change_count is not None:
                signed_preview |= {
                    "price_change_count": price_change_count,
                    "answer_totals": answer_totals,
                }
            confirmation = signing.dumps(
                signed_preview,
                salt=SETTINGS_SIGNING_SALT,
            )
            deadline_delta = (values.rsvp_deadline - timezone.localdate()).days
            close_soon = deadline_delta <= 14
            unanswered = _unanswered_household_count() if close_soon else None
            return render(
                request,
                "dashboard/settings_confirm.html",
                {
                    **frame(request, "settings"),
                    "values": values,
                    "confirmation": confirmation,
                    "close_soon": close_soon,
                    "deadline_passed": deadline_delta < 0,
                    "unanswered": unanswered,
                    "price_change_count": price_change_count,
                },
            )
    else:
        form = SettingsForm(initial=_settings_form_data(_settings_values(settings_row)))
    return _settings_page_response(request, settings_row, form)


@admin_required
@require_safe
def settings_saved(request: HttpRequest) -> HttpResponse:
    """The one-time settings confirmation returns to the current values with a notice.

    The form holds the saved values, so the couple can make the next change at once.
    """
    settings_row = Settings.objects.get()
    form = SettingsForm(initial=_settings_form_data(_settings_values(settings_row)))
    return _settings_page_response(request, settings_row, form, saved=True)


@admin_required
@require_http_methods(["GET", "POST"])
def household_payment(request: HttpRequest, household_id: int) -> HttpResponse:
    """Story 5.2: received/refunded facts and their deliberately small local history."""
    household = Household.objects.filter(pk=household_id).first()
    if household is None:
        raise Http404
    is_couple = request.user.role == User.Role.COUPLE
    payment_error = None
    # DW-112: the one-time id the form is shown with; its preview signs the same id.
    form_submission = uuid4()
    if request.method == "POST":
        if not is_couple:
            raise PermissionDenied
        action = request.POST.get("action")
        if action == "confirm":
            try:
                payload = signing.loads(
                    request.POST.get("confirmation", ""),
                    salt=PAYMENT_SIGNING_SALT,
                    max_age=60 * 60,
                )
                if payload["household_id"] != household.pk:
                    raise ValueError
                submission = UUID(payload["submission"])
                kind = payload["kind"]
                amount = payload["amount"]
            except signing.BadSignature, KeyError, TypeError, ValueError:
                raise PermissionDenied from None
            # The position is read before the replay check: the first post of a
            # double-click commits its payment and its one-time id together, so if
            # the position already counts that payment, the check below sees the id.
            position = household_payment_position(household)
            used, earlier = _earlier_payment(household, submission, kind, amount)
            replay = earlier is not None
            if used and not replay:
                # DW-112 review: another preview from the same form load was registered
                # under this id; this one is shown again with a new id and the warning.
                submission = uuid4()
            stale_form = None
            # Unless it redirects below, nothing is saved under this id yet.
            form_submission = submission
            if not replay and (used or _shown(position, kind, amount)[1] != payload.get("shown")):
                stale_form = PaymentForm(
                    {"kind": kind, "amount": str(amount)}, refundable=position.net
                )
                if stale_form.is_valid():
                    # The same one-time id: if the first post of a double-click wins
                    # after all, confirming this page is a replay, not a second payment.
                    return _payment_confirm_page(
                        request,
                        household,
                        stale_form.cleaned_data,
                        position,
                        submission,
                        stale=True,
                    )
            if stale_form is not None:
                # The amount is no longer valid, for example a refund above what is
                # now received: the form comes back with its field error and why.
                form = stale_form
                payment_error = STALE_PAYMENT_INVALID_TEXT
            else:
                try:
                    payment, created = register_payment_once(
                        AdminActor(user=request.user),
                        household_id=household.pk,
                        kind=kind,
                        amount=amount,
                        submission=submission,
                    )
                except ServiceError as error:
                    # Only a race with another tab reaches this: the checks above
                    # already refuse what the service refuses.
                    form = PaymentForm(initial={"kind": kind, "amount": amount})
                    payment_error = error.message
                else:
                    # Only a new row gets the immediate undo (5.2 acceptance review P1).
                    if not created:
                        return _replayed(request, household, payment)
                    request.session["registered_payment"] = payment.pk
                    return redirect("dashboard:household-payment", household_id=household.pk)
        elif action == "undo":
            try:
                payload = signing.loads(
                    request.POST.get("undo", ""), salt=PAYMENT_SIGNING_SALT, max_age=60 * 60
                )
                payment_id = payload["payment_id"]
                if payload["household_id"] != household.pk:
                    raise ValueError
                submission = UUID(payload["submission"])
                if not (payload.get("immediate") or payload.get("confirmed")):
                    raise ValueError
            except signing.BadSignature, KeyError, TypeError, ValueError:
                raise PermissionDenied from None
            try:
                void_payment(
                    AdminActor(user=request.user),
                    payment_id=payment_id,
                    submission=submission,
                )
            except ServiceError as error:
                form = PaymentForm()
                payment_error = error.message
            else:
                request.session["undone_payment_household"] = household.pk
                return redirect("dashboard:household-payment", household_id=household.pk)
        elif action == "undo-preview":
            try:
                payload = signing.loads(
                    request.POST.get("undo", ""), salt=PAYMENT_SIGNING_SALT, max_age=60 * 60
                )
                payment_id = payload["payment_id"]
                if payload["household_id"] != household.pk or payload.get("immediate"):
                    raise ValueError
                UUID(payload["submission"])
                payment = Payment.objects.get(
                    pk=payment_id, household=household, voided_at__isnull=True
                )
            except signing.BadSignature, KeyError, TypeError, ValueError, Payment.DoesNotExist:
                raise PermissionDenied from None
            confirmation = _undo_token(household, payment, immediate=False, confirmed=True)
            # What the status becomes without this row (pretest polish, part 3).
            projected = household_payment_position(household).after_undo(
                payment.kind, payment.amount
            )
            return render(
                request,
                "dashboard/payment_undo_confirm.html",
                {
                    **frame(request, "payments"),
                    "household": household,
                    "names": ", ".join(household.guests.values_list("name", flat=True)),
                    "payment": payment,
                    "projected": projected,
                    "projected_label": status_label(projected),
                    # The service refuses this undo; say so now instead of after «Angre».
                    "undo_error": UNDO_FUNDS_REFUND
                    if projected.refunded > projected.received
                    else "",
                    "confirmation": confirmation,
                },
            )
        else:
            position = household_payment_position(household)
            form = PaymentForm(request.POST, refundable=position.net)
            form_submission = _form_submission(request)
            # DW-112: Back and «send again» after a registration posts the same id. The
            # check comes before the refund limit, which a registered refund has lowered.
            posted = PaymentForm(request.POST)
            if posted.is_valid():
                used, earlier = _earlier_payment(
                    household,
                    form_submission,
                    posted.cleaned_data["kind"],
                    posted.cleaned_data["amount"],
                )
                if earlier is not None:
                    return _replayed(request, household, earlier)
                if used:
                    form_submission = uuid4()
            if form.is_valid():
                return _payment_confirm_page(
                    request, household, form.cleaned_data, position, form_submission
                )
    else:
        form = PaymentForm()

    payment = None
    undone = (
        request.method == "GET" and request.session.get("undone_payment_household") == household.pk
    )
    if undone:
        request.session.pop("undone_payment_household")
    replay_notice = ""
    notice = request.session.get("payment_notice")
    if request.method == "GET" and notice and notice[0] == household.pk:
        replay_notice = request.session.pop("payment_notice")[1]
    if request.method == "GET" and (payment_id := request.session.get("registered_payment")):
        payment = Payment.objects.filter(
            pk=payment_id, household=household, voided_at__isnull=True
        ).first()
        if payment is not None:
            request.session.pop("registered_payment")
    history = list(
        Payment.objects.filter(household=household, voided_at__isnull=True).order_by(
            "-registered_at", "-pk"
        )
    )
    history_rows = (
        [
            {
                "payment": row,
                "undo": _undo_token(
                    household, row, immediate=payment is not None and row.pk == payment.pk
                ),
                "immediate": payment is not None and row.pk == payment.pk,
            }
            for row in history
        ]
        if is_couple
        else [{"payment": row} for row in history]
    )
    position = household_payment_position(household)
    names = list(household.guests.values_list("name", flat=True))
    return render(
        request,
        "dashboard/payment.html",
        {
            **frame(request, "payments"),
            "household": household,
            "names": ", ".join(names),
            "payment_message": payment_message(names, household.payment_message_override),
            "form": form,
            "form_submission": form_submission,
            "payment_error": payment_error,
            "can_edit": is_couple,
            "payment": payment,
            "history_rows": history_rows,
            "position": position,
            "status_label": status_label(position),
            "undone": undone,
            "replayed_notice": replay_notice,
            # Only one notice opens with focus (pretest polish, part 3).
            "replayed_focus": not undone,
            "registered_text": (
                f"Registrert: {payment.get_kind_display()} {kroner(payment.amount)}."
                if payment
                else ""
            ),
            "registered_focus": not undone and not replay_notice,
        },
    )


@admin_required
def unknown(request: HttpRequest, rest: str) -> HttpResponse:
    """UX-DR36: an admin address that is not a page gives the couple's own 404 (never G1)."""
    raise Http404
