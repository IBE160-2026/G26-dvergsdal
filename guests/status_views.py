"""Guest invitation status, answer receipt and payment views."""

from uuid import uuid4

from django.http import (
    HttpRequest,
    HttpResponse,
    HttpResponseRedirect,
)
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from guests.views import _guest_context, _guest_mount, _unknown_link
from wedding.actors import GuestActor
from wedding.links import resolve_code
from wedding.models import HouseholdAnswer, PaymentReport, Settings
from wedding.rsvp.draft import COOKIE_NAME, delete_draft, read_draft
from wedding.rsvp.payment_forms import PaymentReportForm
from wedding.rsvp.summary import receipt_parts
from wedding.rules.answer import Answer, normalise_answer, present_days
from wedding.rules.deadline import is_past_deadline
from wedding.rules.form_steps import form_steps
from wedding.rules.households import household_names, payment_message, speaks_to_one
from wedding.rules.money import digits_only, guest_balance, household_total
from wedding.selectors import (
    form_prices,
    household_answer,
    household_guest_names,
    household_members,
    household_payment_report,
    sent_answer,
    site_settings,
    withdrawable_guests,
)
from wedding.services.exceptions import NotAllowed
from wedding.services.payment_reports import report_payment


@never_cache
@require_safe
def front_page(request: HttpRequest, code: str) -> HttpResponse:
    """FR-2, FR-3, FR-5, FR-6, FR-7, FR-8, FR-41, UX-DR51: the invitation's front page (G2).

    The code goes through the one resolver (AD-6); nobody gets G1 with 404.
    Unanswered, four SELECTs: the resolver, the household's guest names, the
    settings row and the answer check. The household line and «deg»/«dere»
    come from the rules; the wedding's date and place are template text
    (AD-17). The RSVP sheet links to the form (Story 2.1). Once the household
    has answered (Story 2.8, FR-24, FR-34, UX-DR10), the hero says when and
    the status block takes the sheet's place, with who sent it, the total and,
    when something is owed, «Slik betaler du» (`_sent_money`, AD-12). Only
    GET and HEAD, never cached (AD-15).

    Story 2.9 (FR-78, AD-8, AD-11, UX-DR26): a household with a draft cookie
    before the deadline gets the warning notice on the RSVP sheet («Du har et
    svar som ikke er sendt ennå.») or, once answered, in the status block
    («Du har endringer som ikke er sendt ennå.», Story 4.1); that costs one
    more SELECT (`household_members`), only when the cookie is there. A
    broken draft, or any draft after the deadline, is deleted instead.
    Story 4.1 (FR-37, FR-41, UX-DR10): before the deadline the status block
    also gets the change window and «Se eller endre svar» (`can_change`).
    """
    actor = resolve_code(code)
    if actor is None:
        return _unknown_link(request)
    names = household_guest_names(actor.household)
    settings = site_settings()
    answer = household_answer(actor.household)
    past_deadline = is_past_deadline(settings.rsvp_deadline, timezone.now())
    context = _guest_context(actor, settings, answered=answer is not None) | {
        "household_names": household_names(names),
        "speaks_to_one": speaks_to_one(len(names)),
        "can_change": not past_deadline,
    }
    if answer is not None:
        context |= {
            "answer": answer,
            **_sent_money(
                sent_answer(actor.household), settings, household_payment_report(actor.household)
            ),
        }
    if COOKIE_NAME not in request.COOKIES:
        return render(request, "guests/front_page.html", context)
    mount = _guest_mount(actor.guest.code)
    if past_deadline:
        response = render(request, "guests/front_page.html", context)
        delete_draft(response, mount)
        return response
    members = household_members(actor.household)
    found = read_draft(request, {guest_id for guest_id, _ in members}, actor.guest.id)
    context["draft_waiting"] = found.draft is not None
    response = render(request, "guests/front_page.html", context)
    if found.broken:
        delete_draft(response, mount)
    return response


def _sent_money(
    answer: Answer, settings: Settings, report: PaymentReport | None
) -> dict[str, object]:
    """FR-33, FR-34, FR-36, AD-12: the public amounts for the current answer and report.

    The signed difference supplies the positive amount left to pay or to refund.
    """
    total = household_total(answer, form_prices(settings))
    difference = guest_balance(total, report.amount if report else None)
    return {
        "total": total,
        "balance": max(difference, 0),
        "refund": max(-difference, 0),
        "payment_report": report,
    }


def _receipt(actor: GuestActor, sent: HouseholdAnswer, settings: Settings) -> dict[str, object]:
    """FR-23, FR-34, FR-71, AD-12, UX-DR51 (Story 2.7): what the receipt and the payment page show.

    From the stored answer (`sent_answer`): the steps that apply, the summary
    parts, the total from `household_total` (so it equals the check page's),
    the guest balance from the current report, whether anyone comes,
    du/dere and the payment message.
    """
    members = household_members(actor.household)
    answer = sent_answer(actor.household)
    present = present_days(normalise_answer(answer))
    steps = form_steps(
        [answer.attendance.get(guest_id, False) for guest_id, _ in members],
        [present.get(guest_id) for guest_id, _ in members],
    )
    names = [name for _, name in members]
    return {
        "parts": receipt_parts(
            answer, members=members, respondent=sent.sent_by_id or 0, steps=steps
        ),
        **_sent_money(answer, settings, household_payment_report(actor.household)),
        "anyone_coming": bool(present),
        "speaks_to_one": speaks_to_one(len(members)),
        "payment_message": payment_message(names, actor.household.payment_message_override),
    }


@never_cache
@require_safe
def rsvp_sent(request: HttpRequest, code: str) -> HttpResponse:
    """FR-23, FR-34, FR-74, AD-7, AD-12, UX-DR24, UX-DR51 (Stories 2.6a, 2.7): the receipt (G6).

    Where «Send svaret» lands. An unknown code gives G1 with 404; a household
    that has sent nothing is sent (302) to step 1. Otherwise «Svaret er
    sendt» with who sent it and when (Oslo time), Rikke's message, the
    summary of the stored answer and the total. Before the deadline, it is
    the receipt with Rikke's message and, when something is owed, «Betal nå»
    and «Betal senere». After the deadline it is G9: the same answer as a
    read-only view with the deadline text. `?betal=senere` adds the focused
    notice only before the deadline. It only reads and is never cached
    (AD-15).
    """
    actor = resolve_code(code)
    if actor is None:
        return _unknown_link(request)
    sent = household_answer(actor.household)
    if sent is None:
        return HttpResponseRedirect(reverse("guests:rsvp", args=[code]))
    settings = site_settings()
    receipt = _receipt(actor, sent, settings)
    locked = is_past_deadline(settings.rsvp_deadline, timezone.now())
    context = (
        _guest_context(actor, settings)
        | receipt
        | {
            "answer": sent,
            "pay_later": not locked
            and receipt["balance"] > 0
            and request.GET.get("betal") == "senere",
            "locked": locked,
            "withdrawable": withdrawable_guests(actor.household),
            "withdrawal_submission": uuid4(),
        }
    )
    return render(request, "rsvp/sent.html", context)


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def rsvp_pay(request: HttpRequest, code: str) -> HttpResponse:
    """FR-34, FR-64, FR-71, AD-12, UX-DR25 (Story 2.7): «Slik betaler du» (G7).

    The amount owed, the Vipps number, the account number and the payment
    message, as selectable text with «Kopier» buttons the script shows. A
    blank setting is left out. An unknown code gives G1 with 404; no sent
    answer gives 302 to step 1. With no balance or report, redirect to the
    receipt. Existing reports can be corrected regardless of balance or
    deadline. Never cached (AD-15).
    """
    actor = resolve_code(code)
    if actor is None:
        return _unknown_link(request)
    sent = household_answer(actor.household)
    if sent is None:
        return HttpResponseRedirect(reverse("guests:rsvp", args=[code]))
    settings = site_settings()
    receipt = _receipt(actor, sent, settings)
    report = receipt["payment_report"]
    if receipt["balance"] <= 0 and report is None:
        return HttpResponseRedirect(reverse("guests:rsvp_sent", args=[code]))
    form = PaymentReportForm(
        request.POST if request.method == "POST" else None,
        initial={
            "amount": report.amount if report else receipt["balance"],
            "method": report.method if report else "",
            "payer_name": report.payer_name if report else "",
        },
    )
    if request.method == "POST" and form.is_valid():
        try:
            report_payment(actor, **form.cleaned_data)
        except NotAllowed:
            return HttpResponseRedirect(reverse("guests:rsvp_sent", args=[code]))
        return HttpResponseRedirect(reverse("guests:front_page", args=[code]) + "#status")
    context = _guest_context(actor, settings) | {
        "balance": receipt["balance"],
        "refund": receipt["refund"],
        "vipps_number": settings.vipps_number,
        "account_number": settings.account_number,
        "account_digits": digits_only(settings.account_number),
        "payment_message": receipt["payment_message"],
        "form": form,
        "payment_report": report,
    }
    return render(request, "rsvp/pay.html", context)
