"""What is owed and the payment message (Story 2.7; FR-34, FR-36, FR-71, AD-2, AD-4, AD-12).

The «Rules» row of the story's I/O matrix: `guest_balance` is the total less
the reported amount; `payment_message` is «Bryllup » and the
household's names.
"""

import pytest
from django.db.backends.base.operations import BaseDatabaseOperations

from wedding.models import Settings
from wedding.rules.answer import Answer
from wedding.rules.days import MEAL_KEYS
from wedding.rules.households import MAX_HOUSEHOLD_SIZE, payment_message
from wedding.rules.money import (
    MAX_REPORTED_AMOUNT,
    digits_only,
    guest_balance,
    household_total,
    parse_guest_amount,
    payment_status,
)
from wedding.rules.payments import MAX_REGISTERED_AMOUNT, PaymentPosition
from wedding.selectors import form_prices
from wedding.services.settings import MAX_PRICE, PRICE_FIELDS


@pytest.mark.parametrize(
    ("value", "expected"),
    [("900", 900), ("900 kr", 900), ("1 450", 1450), ("1\u00a0450 kr", 1450)],
)
def test_parse_guest_amount_accepts_whole_kroner(value, expected):
    assert parse_guest_amount(value) == expected


@pytest.mark.parametrize(
    "value", ["", "0", "-900", "+900", "1.50", "1,50", "abc", "1 45", "900 øre"]
)
def test_parse_guest_amount_rejects_invalid_values(value):
    assert parse_guest_amount(value) is None


@pytest.mark.parametrize(
    ("total", "report", "difference"),
    [
        (4720, None, 4720),
        (4720, 1000, 3720),
        (4720, 4720, 0),
        (4720, 5000, -280),
        (0, None, 0),
        (0, 5000, -5000),
    ],
)
def test_guest_balance(total, report, difference):
    """FR-34, FR-36, AD-12: a negative result is a refund."""
    assert guest_balance(total, report) == difference


@pytest.mark.parametrize(
    ("names", "message"),
    [
        (["Synne"], "Bryllup Synne"),
        (["Sigmund", "bestemor"], "Bryllup Sigmund og bestemor"),
        (["Arild", "Marie", "Filippa", "Leone"], "Bryllup Arild, Marie, Filippa og Leone"),
    ],
)
def test_payment_message(names, message):
    """FR-71, AD-4: derived from the names in order, as the hero names the household."""
    assert payment_message(names) == message


@pytest.mark.parametrize(
    ("text", "digits"), [("1234.56.78900", "12345678900"), ("000 00", "00000"), ("", "")]
)
def test_digits_only(text, digits):
    """FR-34, FR-64: the account and Vipps numbers copy as digits only."""
    assert digits_only(text) == digits


@pytest.mark.parametrize(
    ("answered", "total", "received", "refunded", "status"),
    [
        (True, 4720, 4720, 0, "paid"),
        (True, 6480, 4000, 0, "part_paid"),
        (True, 0, 0, 0, "nothing_to_pay"),
        (True, 4200, 0, 0, "not_paid"),
        (True, 1840, 2300, 200, "refund_owed"),
        (True, 1840, 1840, 0, "paid"),
        (True, 1840, 2040, 200, "paid"),
        (True, 0, 100, 0, "refund_owed"),
        (True, 1000, 100, 100, "not_paid"),
        # DW-74: refunded above received cannot be stored (`register_payment` and
        # `void_payment` refuse it), but the pure rule still falls back to
        # «Ikke betalt», also with nothing to pay.
        (True, 1000, 100, 200, "not_paid"),
        (True, 0, 100, 200, "not_paid"),
        (False, 0, 0, 0, "not_answered"),
        (False, 4200, 4200, 0, "not_answered"),
    ],
)
def test_payment_status(answered, total, received, refunded, status):
    """FR-60, AD-2: all five statuses and «not answered»; net equal to total is paid,
    total 0 with money received is a refund, and no answer ignores the amounts."""
    assert payment_status(answered, total, received, refunded) == status


def test_reported_amount_bound_covers_every_total_and_fits_the_payment_bound():
    """Story 5.1 review P2: a reachable total is always reportable and matchable.

    The largest household with everything chosen, every price at `MAX_PRICE`,
    through the real `household_total` and `form_prices`.
    """
    members = range(1, MAX_HOUSEHOLD_SIZE + 1)
    answer = Answer(
        attendance=dict.fromkeys(members, True),
        whole="weekend",
        night=dict.fromkeys(members, True),
        meals=dict.fromkeys(members, MEAL_KEYS),
    )
    prices = form_prices(Settings(**dict.fromkeys(PRICE_FIELDS, MAX_PRICE)))
    largest = household_total(answer, prices)

    assert largest == MAX_HOUSEHOLD_SIZE * MAX_PRICE * (1 + len(MEAL_KEYS))
    assert largest <= MAX_REPORTED_AMOUNT <= MAX_REGISTERED_AMOUNT
    # The column type of `PaymentReport.amount` and `Payment.amount` on PostgreSQL.
    assert (
        BaseDatabaseOperations.integer_field_ranges["PositiveIntegerField"][1]
        >= MAX_REGISTERED_AMOUNT
    )


@pytest.mark.parametrize(
    ("kind", "amount", "expected"),
    [("received", 1000, (4000, 200, "part_paid")), ("refunded", 200, (5000, 0, "refund_owed"))],
)
def test_after_undo_takes_one_row_out_of_its_own_side(kind, amount, expected):
    """Pretest polish, part 3: the status the older-undo confirmation shows."""
    position = PaymentPosition(answered=True, total=4800, received=5000, refunded=200)
    assert position.status == "paid"
    after = position.after_undo(kind, amount)
    assert (after.received, after.refunded, after.status) == expected


def test_after_undo_refuses_an_unknown_kind():
    with pytest.raises(ValueError, match="unknown payment kind"):
        PaymentPosition(answered=True, total=0).after_undo("other", 1)
