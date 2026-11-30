"""Couple edits and the shared duplicate check for effective payment messages (FR-71)."""

from uuid import UUID

from django.db import transaction
from django.utils import timezone

from wedding.actors import Actor
from wedding.models import Household, Submission
from wedding.rules.households import PAYMENT_MESSAGE_MAX_LENGTH, household_names, payment_message
from wedding.services.exceptions import InvalidPaymentMessage, NotAllowed
from wedding.services.permissions import require_couple


def ensure_unique_payment_message(message: str, *, household_id: int | None = None) -> None:
    """Call inside the write transaction, which serializes edits and creation on SQLite."""
    others = Household.objects.exclude(pk=household_id).prefetch_related("guests")
    for other in others:
        names = [guest.name for guest in other.guests.all()]
        if payment_message(names, other.payment_message_override) == message:
            raise InvalidPaymentMessage(
                f"Betalingsmeldingen «{message}» brukes allerede av {household_names(names)}. "
                "Velg en annen betalingsmelding."
            )


@transaction.atomic
def save_payment_message(
    actor: Actor, *, household_id: int, override: str, submission: UUID
) -> None:
    """Save a custom message once. Clearing it restores the default if available."""
    require_couple(actor)
    prior = Submission.objects.filter(key=submission).first()
    if prior is not None:
        if prior.kind != Submission.PAYMENT_MESSAGE or prior.object_id != household_id:
            raise NotAllowed()
        return
    if any(char in override for char in "\n\r\0"):
        raise InvalidPaymentMessage("Skriv betalingsmeldingen på én linje.")
    override = override.strip()
    if len(override) > PAYMENT_MESSAGE_MAX_LENGTH:
        raise InvalidPaymentMessage(
            f"Betalingsmeldingen kan ha høyst {PAYMENT_MESSAGE_MAX_LENGTH} tegn."
        )
    household = Household.objects.filter(pk=household_id).first()
    if household is None:
        raise InvalidPaymentMessage("Husstanden finnes ikke.")
    names = list(household.guests.values_list("name", flat=True))
    default = payment_message(names)
    ensure_unique_payment_message(override or default, household_id=household_id)
    household.payment_message_override = "" if override == default else override
    household.save(update_fields=["payment_message_override"])
    Submission.objects.create(
        key=submission,
        kind=Submission.PAYMENT_MESSAGE,
        object_id=household_id,
        created_at=timezone.now(),
    )
