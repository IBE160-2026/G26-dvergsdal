"""Compose and handle the first panel on Oversikt (FR-56, Story 6.2)."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime

from django.core import signing
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_POST, require_safe

from dashboard.access import admin_required
from dashboard.navigation import frame
from dashboard.selectors import (
    GuestNames,
    guest_facts,
    guest_names,
    household_totals,
    payment_positions,
)
from wedding.actors import AdminActor
from wedding.models import (
    AttentionMark,
    Consent,
    Household,
    Payment,
    PaymentReport,
    Settings,
    Submission,
    User,
)
from wedding.rules.attention import (
    CHANGED,
    MISSING_ALLERGY,
    NOT_ANSWERED,
    PAYMENT_MISMATCH,
    REFUND_OWED,
    AttentionEvents,
    AttentionItem,
    attention_items,
    partition_attention,
)
from wedding.rules.payments import PaymentPosition
from wedding.rules.summary import GuestFacts, answered_households
from wedding.selectors import form_prices
from wedding.services.attention import mark_attention, unmark_attention

_SALT = "dashboard.attention.v1"
_REASONS = {
    PAYMENT_MISMATCH: "Stemmer ikke",
    REFUND_OWED: "Skal ha penger tilbake",
    NOT_ANSWERED: "Ikke svart",
    MISSING_ALLERGY: "Ingen allergiopplysninger lagret",
    CHANGED: "Endret",
}


@dataclass(frozen=True)
class AttentionRow:
    key: str
    kind: str
    label: str
    name: str
    detail_url: str
    amount: int | None
    action_label: str
    token: str
    just_handled: bool


def _events() -> dict[int, AttentionEvents]:
    reports = dict(PaymentReport.objects.values_list("household_id", "reported_at"))
    # A household gains an unanswered person when one is added on its edit page or
    # moved in (Story 8.1, the move clears that person's answer).
    expansions: dict[int, datetime] = {}
    for kind, object_id, target_id, created_at in (
        Submission.objects.filter(kind__in=(Submission.HOUSEHOLD_EXPANDED, Submission.GUEST_MOVED))
        .order_by("created_at", "pk")
        .values_list("kind", "object_id", "target_household_id", "created_at")
    ):
        expansions[target_id if kind == Submission.GUEST_MOVED else object_id] = created_at
    ledger_at: dict[int, datetime] = {}
    refunded: dict[int, int] = {}
    for household_id, kind, amount, registered_at, voided_at in Payment.objects.exclude(
        household_id=None
    ).values_list("household_id", "kind", "amount", "registered_at", "voided_at"):
        event_at = voided_at or registered_at
        if household_id not in ledger_at or event_at > ledger_at[household_id]:
            ledger_at[household_id] = event_at
        report_at = reports.get(household_id)
        if (
            kind == Payment.Kind.REFUNDED
            and not voided_at
            and report_at
            and registered_at >= report_at
        ):
            refunded[household_id] = refunded.get(household_id, 0) + amount
    return {
        household_id: AttentionEvents(
            answered_at=sent_at,
            expanded_at=expansions.get(household_id),
            changed_at=changed_at,
            reported_at=reports.get(household_id),
            ledger_changed_at=ledger_at.get(household_id),
            refunded_since_report=refunded.get(household_id, 0),
        )
        for household_id, sent_at, changed_at in Household.objects.values_list(
            "pk", "answer__sent_at", "changed_at"
        )
    }


def _snapshot(facts: Sequence[GuestFacts], positions: Mapping[int, PaymentPosition]):
    consent = dict(Consent.objects.order_by("at", "pk").values_list("guest_id", "at"))
    prices_changed_at = Settings.objects.values_list("prices_changed_at", flat=True).get(pk=1)
    items = attention_items(
        facts, positions, _events(), consent_changed_at=consent, prices_changed_at=prices_changed_at
    )
    marks = {mark.key: mark.handled_at for mark in AttentionMark.objects.all()}
    return items, marks


def _token(item: AttentionItem, mark: datetime | None) -> str:
    return signing.dumps(
        {
            "kind": item.kind,
            "id": item.subject_id,
            "event": item.event_at.isoformat() if item.event_at else None,
            "mark": mark.isoformat() if mark else None,
        },
        salt=_SALT,
    )


def _row(
    item: AttentionItem,
    names: GuestNames,
    mark: datetime | None,
    *,
    just_handled: bool = False,
) -> AttentionRow:
    if item.kind == MISSING_ALLERGY:
        name = names.guests[item.subject_id]
        url = ""
    else:
        name = names.households[item.subject_id]
        if item.kind in (PAYMENT_MISMATCH, REFUND_OWED):
            url = reverse("dashboard:household-payment", args=[item.subject_id])
        else:
            url = reverse("dashboard:household", args=[item.subject_id])
    return AttentionRow(
        key=f"{item.kind}-{item.subject_id}",
        kind=item.kind,
        label=_REASONS[item.kind],
        name=name,
        detail_url=url,
        amount=item.amount,
        action_label="Merk som sett" if item.kind == CHANGED else "Merk som håndtert",
        token=_token(item, mark),
        just_handled=just_handled,
    )


def attention_context(
    request: HttpRequest,
    facts: Sequence[GuestFacts],
    positions: Mapping[int, PaymentPosition],
    names: GuestNames,
    *,
    show_all: bool = False,
    recent: tuple[str, int] | None = None,
    handled_page: bool = False,
) -> dict:
    items, marks = _snapshot(facts, positions)
    active, handled = partition_attention(items, marks)
    visible = handled if handled_page else active
    if not show_all and not handled_page:
        visible = visible[:2]
    rows = [_row(item, names, marks[item.key] if handled_page else None) for item in visible]
    if recent:
        item = next((item for item in handled if item.key == recent), None)
        if item is not None:
            # Keep the just-handled row in its former position until the page is left.
            index = sum(items.index(other) < items.index(item) for other in visible)
            rows.insert(index, _row(item, names, marks[item.key], just_handled=True))
            if not show_all:
                rows = rows[:2]
    return {
        "attention_rows": rows,
        "attention_count": len(active),
        "attention_all": show_all,
        "attention_handled": handled_page,
        "attention_can_edit": request.user.role == User.Role.COUPLE,
    }


@admin_required
@require_safe
def handled_attention(request: HttpRequest) -> HttpResponse:
    with transaction.atomic():
        facts = guest_facts()
        positions = payment_positions(
            household_totals(facts, form_prices()), answered_households(facts)
        )
        context = attention_context(request, facts, positions, guest_names(), handled_page=True)
    return render(
        request, "dashboard/attention_handled.html", {**frame(request, "home"), **context}
    )


@admin_required
@require_POST
@transaction.atomic
def change_attention(request: HttpRequest) -> HttpResponse:
    if request.user.role != User.Role.COUPLE:
        raise PermissionDenied
    try:
        payload = signing.loads(request.POST.get("item", ""), salt=_SALT, max_age=60 * 60 * 20)
        key = (payload["kind"], payload["id"])
        mark_at = parse_datetime(payload["mark"]) if payload["mark"] else None
    except signing.BadSignature, KeyError, TypeError, ValueError:
        raise PermissionDenied from None

    facts = guest_facts()
    positions = payment_positions(
        household_totals(facts, form_prices()), answered_households(facts)
    )
    items, _ = _snapshot(facts, positions)
    item = next((item for item in items if item.key == key), None)
    recent = None
    actor = AdminActor(request.user)
    if mark_at:
        unmark_attention(actor, *key, handled_at=mark_at)
    elif item:
        item_event = item.event_at.isoformat() if item.event_at else None
        if item_event == payload["event"]:
            mark_attention(actor, item)
            recent = key
    show_all = request.POST.get("show_all") == "1"
    handled_page = request.POST.get("handled") == "1"
    if request.headers.get("X-Attention-Fragment") == "1" and not handled_page:
        context = attention_context(
            request, facts, positions, guest_names(), show_all=show_all, recent=recent
        )
        return render(request, "dashboard/overview/_attention_panel.html", context)
    if handled_page:
        return redirect("dashboard:attention-handled")
    if recent:
        request.session["attention_recent"] = list(recent)
    url = reverse("dashboard:home")
    return redirect(f"{url}?oppfolging=alle" if show_all else url)
