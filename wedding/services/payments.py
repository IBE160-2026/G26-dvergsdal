"""Couple writes for durable received and refunded payment facts (Story 5.2)."""

from uuid import UUID

from django.db import transaction
from django.db.utils import IntegrityError
from django.utils import timezone

from wedding.actors import AdminActor, SystemActor
from wedding.models import Household, Payment, Submission
from wedding.rules.payments import MAX_REGISTERED_AMOUNT, REFUND_EXCEEDS_RECEIPTS
from wedding.services.exceptions import InvalidPayment, NotAllowed
from wedding.services.permissions import require_couple


@transaction.atomic
def _may_register(actor: AdminActor | SystemActor) -> None:
    """Only the couple, or the fixture loader's explicit system actor, may write."""
    if isinstance(actor, SystemActor):
        return
    require_couple(actor)


def _prior_payment(submission: UUID, kind: str) -> Payment | None:
    """Return the earlier result for a repeat, but never share ids between operations."""
    prior = Submission.objects.filter(key=submission).first()
    if prior is None:
        return None
    if prior.kind != kind:
        raise NotAllowed()
    try:
        return Payment.objects.get(pk=prior.object_id)
    except Payment.DoesNotExist as error:
        # A submission whose fixture row was reset is never a valid retry.
        raise NotAllowed() from error


def _raced_payment(submission: UUID, kind: str, error: IntegrityError) -> Payment:
    """Read the winner after a competing request claimed this one-time id."""
    payment = _prior_payment(submission, kind)
    if payment is None:  # The integrity error was not the submission key after all.
        raise error
    return payment


def _active_totals(payments) -> tuple[int, int]:
    """Amounts that still affect the derived position, not any historical voids."""
    received = sum(row.amount for row in payments if row.kind == Payment.Kind.RECEIVED)
    refunded = sum(row.amount for row in payments if row.kind == Payment.Kind.REFUNDED)
    return received, refunded


def register_payment(
    actor: AdminActor | SystemActor, *, household_id: int, kind: str, amount: int, submission: UUID
) -> Payment:
    return register_payment_once(
        actor, household_id=household_id, kind=kind, amount=amount, submission=submission
    )[0]


@transaction.atomic
def register_payment_once(
    actor: AdminActor | SystemActor, *, household_id: int, kind: str, amount: int, submission: UUID
) -> tuple[Payment, bool]:
    """Register a payment; the flag is False when the one-time id was already used.

    Story 5.2 follow-up: the couple's page gives the immediate «Angre» only to a
    row this call created, never to the earlier row a repeated post gets back.
    """
    _may_register(actor)
    if type(amount) is not int or amount <= 0 or kind not in Payment.Kind.values:
        raise InvalidPayment("Beløpet må være et positivt, helt antall kroner.")
    if amount > MAX_REGISTERED_AMOUNT:
        raise InvalidPayment("Beløpet er for stort.")
    prior = _prior_payment(submission, Submission.PAYMENT)
    if prior is not None:
        return prior, False
    household = Household.objects.select_for_update().filter(pk=household_id).first()
    if household is None:
        raise InvalidPayment("Husstanden finnes ikke.")
    # Look again under the lock: a double-click's first post may have committed
    # while this one waited, and its refund must not be refused as too large.
    prior = _prior_payment(submission, Submission.PAYMENT)
    if prior is not None:
        return prior, False
    payments = list(
        Payment.objects.select_for_update().filter(household=household, voided_at__isnull=True)
    )
    if kind == Payment.Kind.REFUNDED:
        received, refunded = _active_totals(payments)
        if amount > received - refunded:
            raise InvalidPayment(REFUND_EXCEEDS_RECEIPTS)
    try:
        # This savepoint rolls the just-created payment back if another request
        # wins the unique submission key between our first lookup and create.
        with transaction.atomic():
            payment = Payment.objects.create(
                household_id=household_id,
                kind=kind,
                amount=amount,
                registered_by=actor.user if isinstance(actor, AdminActor) else None,
                registered_at=timezone.now(),
            )
            Submission.objects.create(
                key=submission,
                kind=Submission.PAYMENT,
                object_id=payment.pk,
                created_at=timezone.now(),
            )
            return payment, True
    except IntegrityError as error:
        return _raced_payment(submission, Submission.PAYMENT, error), False


@transaction.atomic
def void_payment(actor: AdminActor | SystemActor, *, payment_id: int, submission: UUID) -> Payment:
    _may_register(actor)
    prior = _prior_payment(submission, Submission.PAYMENT_VOID)
    if prior is not None:
        return prior
    payment = Payment.objects.select_for_update().filter(pk=payment_id).first()
    if payment is None:
        raise InvalidPayment("Betalingen finnes ikke.")
    # Keep the refund invariant true after an undo as well.  A refund can
    # always be undone; a receipt cannot be undone while it funds a refund.
    active = list(
        Payment.objects.select_for_update().filter(
            household_id=payment.household_id, voided_at__isnull=True
        )
    )
    remaining = [row for row in active if row.pk != payment.pk]
    received, refunded = _active_totals(remaining)
    if payment.voided_at is None and refunded > received:
        raise InvalidPayment("Betalingen kan ikke angres fordi en refusjon fortsatt må dekkes.")
    try:
        with transaction.atomic():
            if payment.voided_at is None:
                payment.voided_at = timezone.now()
                payment.save(update_fields=["voided_at"])
            Submission.objects.create(
                key=submission,
                kind=Submission.PAYMENT_VOID,
                object_id=payment.pk,
                created_at=timezone.now(),
            )
            return payment
    except IntegrityError as error:
        return _raced_payment(submission, Submission.PAYMENT_VOID, error)
