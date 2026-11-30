"""FR-36, FR-56, FR-61 and AD-19: follow up from current facts and event times."""

from datetime import UTC, datetime, timedelta

from wedding.rules.allergies import AllergyEntry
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
from wedding.rules.summary import GuestFacts

ANSWERED = datetime(2026, 11, 26, 10, 0, tzinfo=UTC)
REPORTED = ANSWERED + timedelta(hours=1)
CHANGED_AT = REPORTED + timedelta(hours=1)
LEDGER_UPDATED = CHANGED_AT + timedelta(hours=1)


def test_current_reasons_keep_payment_mismatches_first_and_only_flag_coming_guests():
    facts = [
        GuestFacts(1, 10, True, True, allergy=AllergyEntry(none=True), consent=True),
        GuestFacts(2, 10, True, False),
        GuestFacts(3, 20, True, True),
        GuestFacts(4, 30, False, None),
        GuestFacts(5, 30, False, None),
    ]
    events = {
        10: AttentionEvents(answered_at=ANSWERED, changed_at=CHANGED_AT, reported_at=REPORTED),
        20: AttentionEvents(answered_at=ANSWERED, ledger_changed_at=LEDGER_UPDATED),
    }
    positions = {
        10: PaymentPosition(answered=True, total=100, reported=150),
        20: PaymentPosition(answered=True, total=50, received=200, refunded=100),
    }
    assert attention_items(facts, positions, events, consent_changed_at={3: REPORTED}) == (
        AttentionItem(PAYMENT_MISMATCH, 10, REPORTED),
        AttentionItem(REFUND_OWED, 10, CHANGED_AT, 50),
        AttentionItem(REFUND_OWED, 20, LEDGER_UPDATED, 50),
        AttentionItem(NOT_ANSWERED, 30, None),
        AttentionItem(MISSING_ALLERGY, 3, REPORTED),
        AttentionItem(CHANGED, 10, CHANGED_AT),
    )


def test_refunds_since_report_reduce_provisional_amount_and_a_settled_refund_leaves_the_list():
    position = PaymentPosition(answered=True, total=100, received=150, refunded=25, reported=150)
    events = AttentionEvents(
        reported_at=REPORTED, ledger_changed_at=LEDGER_UPDATED, refunded_since_report=25
    )
    items = attention_items([], {1: position}, {1: events}, consent_changed_at={})
    assert [item.amount for item in items if item.kind == REFUND_OWED] == [25]

    position = PaymentPosition(answered=True, total=100, received=150, refunded=50, reported=150)
    events = AttentionEvents(
        reported_at=REPORTED, ledger_changed_at=LEDGER_UPDATED, refunded_since_report=50
    )
    items = attention_items([], {1: position}, {1: events}, consent_changed_at={})
    assert [item.kind for item in items] == [PAYMENT_MISMATCH]


def test_a_new_event_reopens_only_the_item_for_that_kind_and_subject():
    handled_at = CHANGED_AT
    items = (
        AttentionItem(PAYMENT_MISMATCH, 1, LEDGER_UPDATED),
        AttentionItem(REFUND_OWED, 1, handled_at, 25),
        AttentionItem(NOT_ANSWERED, 2, None),
        AttentionItem(MISSING_ALLERGY, 1, None),
    )
    marks = {
        (PAYMENT_MISMATCH, 1): handled_at,
        (REFUND_OWED, 1): handled_at,
        (NOT_ANSWERED, 2): handled_at,
    }

    assert partition_attention(items, marks) == ((items[0], items[3]), (items[1], items[2]))
