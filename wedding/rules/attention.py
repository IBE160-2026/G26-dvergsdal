"""Current reasons to follow up and the effect of handled marks (FR-56, AD-19)."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime

from wedding.rules.allergies import NOTHING_STORED
from wedding.rules.households import NOT_ANSWERED
from wedding.rules.money import REFUND_OWED, guest_balance
from wedding.rules.payments import PaymentPosition
from wedding.rules.summary import GuestFacts, allergy_state_ids, households_by_state

PAYMENT_MISMATCH = "payment_mismatch"
MISSING_ALLERGY = "missing_allergy"
CHANGED = "changed"
ATTENTION_KINDS = (PAYMENT_MISMATCH, REFUND_OWED, NOT_ANSWERED, MISSING_ALLERGY, CHANGED)


@dataclass(frozen=True)
class AttentionEvents:
    """Timestamps of the household facts that can cause a new item."""

    answered_at: datetime | None = None
    changed_at: datetime | None = None
    reported_at: datetime | None = None
    ledger_changed_at: datetime | None = None
    refunded_since_report: int = 0
    expanded_at: datetime | None = None


@dataclass(frozen=True)
class AttentionItem:
    """The kind identifies whether the subject is a household or an individual guest."""

    kind: str
    subject_id: int
    event_at: datetime | None
    amount: int | None = None

    @property
    def key(self) -> tuple[str, int]:
        return self.kind, self.subject_id


def _latest(*dates: datetime | None) -> datetime | None:
    return max((date for date in dates if date is not None), default=None)


def _payment_items(
    household_id: int,
    position: PaymentPosition,
    events: AttentionEvents,
    prices_changed_at: datetime | None,
) -> list[AttentionItem]:
    items = []
    if position.report_matches is False:
        items.append(
            AttentionItem(
                PAYMENT_MISMATCH,
                household_id,
                _latest(events.reported_at, events.ledger_changed_at),
            )
        )
    if position.answered:
        report_refund = -guest_balance(position.total, position.reported)
        refund = max(position.refund, report_refund - events.refunded_since_report)
        if refund:
            items.append(
                AttentionItem(
                    REFUND_OWED,
                    household_id,
                    _latest(
                        events.answered_at,
                        events.changed_at,
                        events.reported_at,
                        events.ledger_changed_at,
                        prices_changed_at,
                    ),
                    refund,
                )
            )
    return items


def attention_items(
    facts: Sequence[GuestFacts],
    positions: Mapping[int, PaymentPosition],
    events: Mapping[int, AttentionEvents],
    *,
    consent_changed_at: Mapping[int, datetime],
    prices_changed_at: datetime | None = None,
) -> tuple[AttentionItem, ...]:
    """FR-36, FR-56, FR-61, AD-19: derive items from their latest relevant facts."""
    unanswered = set(households_by_state(facts, NOT_ANSWERED))
    unanswered.update(fact.household_id for fact in facts if fact.coming is None)
    items = [
        AttentionItem(
            NOT_ANSWERED, household_id, events.get(household_id, AttentionEvents()).expanded_at
        )
        for household_id in unanswered
    ]
    for household_id, position in positions.items():
        items.extend(
            _payment_items(
                household_id,
                position,
                events.get(household_id, AttentionEvents()),
                prices_changed_at,
            )
        )
    household_by_guest = {fact.guest_id: fact.household_id for fact in facts}
    for guest_id in allergy_state_ids(facts, NOTHING_STORED):
        household = events.get(household_by_guest[guest_id], AttentionEvents())
        event_at = _latest(household.answered_at, consent_changed_at.get(guest_id))
        items.append(AttentionItem(MISSING_ALLERGY, guest_id, event_at))
    for household_id, event in events.items():
        if event.changed_at is not None:
            items.append(AttentionItem(CHANGED, household_id, event.changed_at))
    return tuple(
        sorted(items, key=lambda item: (ATTENTION_KINDS.index(item.kind), item.subject_id))
    )


def is_handled(item: AttentionItem, handled_at: datetime | None) -> bool:
    """AD-19: a later event puts the same reason and subject back on the list."""
    return handled_at is not None and (item.event_at is None or item.event_at <= handled_at)


def partition_attention(
    items: Sequence[AttentionItem], marks: Mapping[tuple[str, int], datetime]
) -> tuple[tuple[AttentionItem, ...], tuple[AttentionItem, ...]]:
    """FR-56, AD-19: partition current items into active and handled without changing order."""
    active, handled = [], []
    for item in items:
        target = handled if is_handled(item, marks.get(item.key)) else active
        target.append(item)
    return tuple(active), tuple(handled)
