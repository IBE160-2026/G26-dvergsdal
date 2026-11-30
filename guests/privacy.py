"""Public privacy information and the same information inside an invitation (Story 7.1)."""

from urllib.parse import urlencode
from uuid import UUID, uuid4

from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from guests.views import _guest_context, _unknown_link
from wedding.actors import GuestActor
from wedding.links import resolve_code
from wedding.rsvp.steps import CHECK, CHECK_SLUG, RETURN_KEY_BY_SLUG, STEPS
from wedding.rsvp.summary import FROM_QUERY
from wedding.selectors import household_members, site_settings, withdrawable_guests
from wedding.services.consent import withdraw_consent
from wedding.services.exceptions import NotAllowed, ServiceError

PRIVACY_TEMPLATE = "guests/privacy_page.html"
RECEIPT_ORIGIN = "svar"
WITHDRAWAL_ANCHOR = "#trekke-samtykket"
NO_LONGER_ACTIVE = "Samtykket er ikke lenger aktivt."
CHECK_BACK_LABEL = "Tilbake til svaret ditt"


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def privacy_page(request: HttpRequest, code: str | None = None) -> HttpResponse:
    """Show general information without resolving or fetching a household on the public path."""
    if code is None:
        if request.method == "POST":
            raise PermissionDenied
        return render(
            request,
            PRIVACY_TEMPLATE,
            {"back_url": reverse("guests:private_invitation"), "back_label": "Tilbake"},
        )

    actor = resolve_code(code)
    if actor is None:
        return _unknown_link(request)
    context = _guest_context(actor, site_settings(), current="privacy")
    if request.method == "POST":
        context |= _withdrawal_response(request, actor)
    context["withdrawable"] = withdrawable_guests(actor.household)
    context["withdrawal_submission"] = uuid4()
    back_url, back_label = _back_link(request, actor.guest.code)
    return render(
        request, PRIVACY_TEMPLATE, context | {"back_url": back_url, "back_label": back_label}
    )


def _back_link(request: HttpRequest, code: str) -> tuple[str, str]:
    """Story 7.3, UX-DR21: back to the form page named by `steg`, else the invitation.

    A step opened from the check page keeps `fra=se-over`.
    """
    key = RETURN_KEY_BY_SLUG.get(request.GET.get("steg", ""))
    if key is None:
        return reverse("guests:front_page", args=[code]), "Tilbake til invitasjonen"
    if key == CHECK:
        return reverse("guests:rsvp_step", args=[code, CHECK_SLUG]), CHECK_BACK_LABEL
    slug = STEPS[key].slug
    url = (
        reverse("guests:rsvp_step", args=[code, slug])
        if slug
        else reverse("guests:rsvp", args=[code])
    )
    if request.GET.get(FROM_QUERY) == CHECK_SLUG:
        url += f"?{urlencode({FROM_QUERY: CHECK_SLUG})}"
    return url, f"Tilbake til {STEPS[key].name.lower()}"


def _withdrawal_response(request: HttpRequest, actor: GuestActor) -> dict[str, object]:
    """FR-30, UX-DR32: ask for confirmation first; only `confirm=1` deletes anything."""
    try:
        guest_id = int(request.POST.get("guest", ""))
        submission = UUID(request.POST.get("submission", ""))
    except ValueError:
        raise PermissionDenied from None
    if request.POST.get("confirm") != "1":
        names = dict(withdrawable_guests(actor.household))
        if guest_id not in names:
            if guest_id not in dict(household_members(actor.household)):
                raise PermissionDenied
            # Withdrawn in another tab or by another member: ordinary use, so the same
            # notice as `withdraw_consent` gives on confirm (decided 2026-11-30, review loop 1).
            return {"withdrawal_error": NO_LONGER_ACTIVE}
        if request.POST.get(FROM_QUERY) == RECEIPT_ORIGIN:
            cancel_url = reverse("guests:rsvp_sent", args=[actor.guest.code])
        else:
            cancel_url = reverse("guests:privacy", args=[actor.guest.code]) + WITHDRAWAL_ANCHOR
        return {
            "withdrawal_confirm": {
                "guest": guest_id,
                "name": names[guest_id],
                "submission": submission,
                "cancel_url": cancel_url,
            }
        }
    try:
        event = withdraw_consent(
            actor, household=actor.household, guest_id=guest_id, submission=submission
        )
    except NotAllowed:
        raise PermissionDenied from None
    except ServiceError as error:
        return {"withdrawal_error": error.message}
    return {"withdrawal_success": f"Allergiopplysningene til {event.guest.name} er slettet."}
