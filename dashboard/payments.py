"""Admin presentation for derived payment positions (Story 5.3, UX A9)."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from dashboard.counts import PAYMENTS, households
from wedding.rules.households import COMING
from wedding.rules.money import NOT_PAID, NOTHING_TO_PAY, PAID, PART_PAID, REFUND_OWED
from wedding.rules.payments import PaymentPosition
from wedding.rules.summary import GuestFacts, households_by_state

_LABELS = {status: label for status, _, label in PAYMENTS}
_ORDER = (REFUND_OWED, PART_PAID, NOT_PAID, PAID, NOTHING_TO_PAY)


def status_label(position: PaymentPosition) -> str:
    return _LABELS.get(position.status, "Ikke svart")


@dataclass(frozen=True)
class PaymentRow:
    household_id: int
    names: str
    position: PaymentPosition

    @property
    def label(self) -> str:
        return status_label(self.position)


@dataclass(frozen=True)
class PaymentsList:
    coming: str
    totals: tuple[tuple[str, int], ...]
    rows: tuple[PaymentRow, ...]
    has_registrations: bool


def payment_mismatches(
    names: Mapping[int, str], positions: Mapping[int, PaymentPosition]
) -> tuple[PaymentRow, ...]:
    rows = (
        PaymentRow(household_id, names[household_id], position)
        for household_id, position in positions.items()
        if position.report_matches is False
    )
    return tuple(sorted(rows, key=lambda row: (row.names.casefold(), row.household_id)))


def _row_order(row: PaymentRow) -> tuple[int, str, int]:
    status = row.position.status
    rank = (
        0
        if row.position.report_matches is False
        else (_ORDER.index(status) + 1 if status in _ORDER else len(_ORDER) + 1)
    )
    return rank, row.names.casefold(), row.household_id


def build_payments_list(
    facts: Sequence[GuestFacts],
    names: Mapping[int, str],
    positions: Mapping[int, PaymentPosition],
) -> PaymentsList:
    rows = [
        PaymentRow(household_id, names[household_id], position)
        for household_id, position in positions.items()
        if position.total or position.received or position.refunded
    ]
    rows.sort(key=_row_order)
    return PaymentsList(
        coming=households(len(households_by_state(facts, COMING))),
        totals=(
            ("Skal betales", sum(row.position.total for row in rows)),
            ("Mottatt", sum(row.position.net for row in rows)),
            ("Mangler", sum(row.position.missing for row in rows)),
            ("Skal betales tilbake", sum(row.position.refund for row in rows)),
        ),
        rows=tuple(rows),
        has_registrations=any(row.position.received or row.position.refunded for row in rows),
    )
