"""Derived payment position for the couple (FR-60 and FR-61)."""

from __future__ import annotations

from dataclasses import dataclass, replace

from wedding.rules.money import payment_status

MAX_REGISTERED_AMOUNT = 2_147_483_647
REFUND_EXCEEDS_RECEIPTS = "Refusjonen kan ikke være større enn mottatt beløp."
UNDO_FUNDS_REFUND = "Betalingen kan ikke angres fordi en refusjon fortsatt må dekkes."


@dataclass(frozen=True)
class PaymentPosition:
    answered: bool
    total: int
    received: int = 0
    refunded: int = 0
    reported: int | None = None

    @property
    def net(self) -> int:
        return self.received - self.refunded

    @property
    def status(self) -> str:
        return payment_status(self.answered, self.total, self.received, self.refunded)

    @property
    def missing(self) -> int:
        return max(self.total - self.net, 0)

    @property
    def refund(self) -> int:
        return max(self.net - self.total, 0)

    @property
    def report_matches(self) -> bool | None:
        if self.reported is None:
            return None
        return self.net >= self.reported

    def after_registration(self, *, received: int = 0, refunded: int = 0) -> PaymentPosition:
        return replace(self, received=self.received + received, refunded=self.refunded + refunded)

    def after_undo(self, kind: str, amount: int) -> PaymentPosition:
        """The position once one registered row of `kind` ("received" or "refunded") is voided."""
        if kind == "received":
            return replace(self, received=self.received - amount)
        if kind == "refunded":
            return replace(self, refunded=self.refunded - amount)
        raise ValueError(f"unknown payment kind: {kind!r}")
