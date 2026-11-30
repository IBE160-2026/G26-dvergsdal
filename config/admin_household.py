"""Mount the stored RSVP summary in the admin household page (Story 6.3, FR-57, UX-DR43)."""

from dataclasses import replace
from urllib.parse import quote

from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.http import require_safe

from dashboard.access import admin_required
from dashboard.navigation import frame
from dashboard.payments import status_label
from dashboard.selectors import payment_positions
from wedding.models import Consent, Household, User
from wedding.rsvp.summary import receipt_parts
from wedding.rules.answer import normalise_answer, present_days
from wedding.rules.contacts import tel_number
from wedding.rules.form_steps import form_steps
from wedding.rules.households import household_names
from wedding.rules.money import household_total
from wedding.selectors import form_prices, household_answer, sent_answer


@admin_required
@require_safe
def household_detail(request: HttpRequest, household_id: int) -> HttpResponse:
    """Show the saved answer, contacts and payment position for one household."""
    household = get_object_or_404(Household, pk=household_id)
    can_copy = request.user.role == User.Role.COUPLE
    guests = list(household.guests.all() if can_copy else household.guests.defer("code"))
    members = [(guest.pk, guest.name) for guest in guests]
    sent = household_answer(household)
    answer = normalise_answer(sent_answer(household)) if sent is not None else None
    parts = []
    total = 0
    if answer is not None:
        # A stale allergy row must never bypass the current consent.
        answer = replace(
            answer,
            allergies={
                guest_id: entry
                for guest_id, entry in answer.allergies.items()
                if answer.consent.get(guest_id) is True
            },
        )
        present = present_days(answer)
        answered_members = [member for member in members if member[0] in answer.attendance]
        steps = form_steps(
            [answer.attendance[guest_id] for guest_id, _ in answered_members],
            [present.get(guest_id) for guest_id, _ in answered_members],
        )
        parts = receipt_parts(
            answer, members=answered_members, respondent=sent.sent_by_id or 0, steps=steps
        )
        total = household_total(answer, form_prices())

    answered_ids = (household_id,) if sent else ()
    position = payment_positions({household_id: total}, answered_ids)[household_id]
    latest_consent = {}
    if can_copy:
        for guest_id, event in (
            Consent.objects.filter(guest__in=guests)
            .order_by("at", "pk")
            .values_list("guest_id", "event")
        ):
            latest_consent[guest_id] = event
    saved = request.method == "GET" and request.session.get("household_saved") == household_id
    if saved:
        request.session.pop("household_saved")
    move_notice = request.session.get("move_notice")
    if request.method == "GET" and move_notice and move_notice["household_id"] == household_id:
        request.session.pop("move_notice")
    else:
        move_notice = None
    link_rotated_notice = request.session.get("link_rotated_notice")
    if (
        request.method == "GET"
        and link_rotated_notice
        and link_rotated_notice["household_id"] == household_id
    ):
        request.session.pop("link_rotated_notice")
    else:
        link_rotated_notice = None
    consent_notice = request.session.get("consent_registered_notice")
    if (
        request.method == "GET"
        and consent_notice
        and consent_notice["household_id"] == household_id
    ):
        request.session.pop("consent_registered_notice")
    else:
        consent_notice = None
    return render(
        request,
        "dashboard/household.html",
        frame(request, "guests")
        | {
            "household_id": household_id,
            "saved": saved,
            "move_notice": move_notice["text"] if move_notice else None,
            "link_rotated_notice": (
                f"Ny lenke til {link_rotated_notice['name']} er laget. "
                "Den gamle lenken virker ikke lenger."
                if link_rotated_notice
                else None
            ),
            "consent_notice": (
                f"Samtykke for {consent_notice['guest_name']} er registrert via "
                f"{consent_notice['channel']}."
                if consent_notice
                else None
            ),
            "names": household_names([name for _, name in members]),
            "sent": sent,
            "changed_at": household.changed_at,
            "parts": parts,
            "position": position,
            "payment_label": status_label(position),
            "contacts": [
                {
                    "name": guest.name,
                    "id": guest.pk,
                    "phone": guest.phone,
                    "tel": tel_number(guest.phone),
                    "email": guest.email,
                    "mailto": quote(guest.email, safe="@"),
                    "answered": answer is not None and guest.pk in answer.attendance,
                    "consent_active": latest_consent.get(guest.pk) == Consent.GIVEN,
                }
                for guest in guests
            ],
            "links": [
                {
                    "id": guest.pk,
                    "name": guest.name,
                    "url": request.build_absolute_uri(
                        reverse("guests:front_page", args=[guest.code])
                    ),
                }
                for guest in guests
            ]
            if can_copy
            else [],
        },
    )
