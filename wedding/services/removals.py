"""Atomic household and guest removal, with durable payment history (FR-49, AD-4, AD-9)."""

from uuid import UUID

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from wedding.actors import Actor
from wedding.models import Household, Submission
from wedding.rules.households import payment_message
from wedding.services.exceptions import InvalidHousehold, NotAllowed
from wedding.services.households import profile_version
from wedding.services.payment_messages import ensure_unique_payment_message
from wedding.services.permissions import require_couple


def _remove_household(household: Household) -> None:
    household.payments.update(
        removed_household_id=household.pk,
        removed_household_is_test_data=household.is_test_data,
        household=None,
    )
    # Used submission IDs still prevent stale forms from replaying after removal.
    household.delete()


@transaction.atomic
def remove_invitation(
    actor: Actor,
    *,
    household_id: int,
    guest_id: int | None,
    version: str,
    revision: int,
    submission: UUID,
) -> None:
    """FR-49, FR-71, AD-4, AD-9, AD-20: apply the removal reviewed by the couple once."""
    require_couple(actor)
    kind, target_id = (
        (Submission.HOUSEHOLD_REMOVED, household_id)
        if guest_id is None
        else (Submission.GUEST_REMOVED, guest_id)
    )
    prior = Submission.objects.filter(key=submission).first()
    if prior is not None:
        if (prior.kind, prior.object_id) != (kind, target_id):
            raise NotAllowed()
        return

    household = Household.objects.select_for_update().filter(pk=household_id).first()
    if household is None:
        raise InvalidHousehold("Husstanden finnes ikke.")
    members = list(household.guests.all())
    if revision != household.revision or version != profile_version(household, members):
        raise InvalidHousehold("Husstanden har endret seg. Åpne bekreftelsen på nytt.")
    if household.payments.filter(voided_at__isnull=True).exists():
        raise InvalidHousehold(
            "Det er registrert betaling for husstanden. Angre betalingen før du fjerner noen."
        )

    if guest_id is None:
        _remove_household(household)
    else:
        selected = next((guest for guest in members if guest.pk == guest_id), None)
        if selected is None:
            raise InvalidHousehold("Personen tilhører ikke denne husstanden.")
        if len(members) == 1:
            raise InvalidHousehold(
                "Dette er den siste personen i husstanden. Fjern husstanden i stedet."
            )
        remaining_names = [guest.name for guest in members if guest.pk != guest_id]
        message = payment_message(remaining_names, household.payment_message_override)
        ensure_unique_payment_message(message, household_id=household_id)
        selected.delete()
        Household.objects.filter(pk=household_id).update(revision=F("revision") + 1)

    Submission.objects.create(
        key=submission, kind=kind, object_id=target_id, created_at=timezone.now()
    )
