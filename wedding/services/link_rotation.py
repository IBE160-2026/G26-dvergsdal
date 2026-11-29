"""Rotate one personal invitation link without changing guest or RSVP data (FR-53)."""

from uuid import UUID

from django.db import transaction
from django.utils import timezone

from wedding.actors import Actor
from wedding.links import new_code
from wedding.models import DeactivatedGuestLink, Guest, Household, Submission
from wedding.services.exceptions import InvalidHousehold, NotAllowed
from wedding.services.households import profile_version
from wedding.services.permissions import require_couple


@transaction.atomic
def rotate_guest_link(
    actor: Actor,
    *,
    household_id: int,
    guest_id: int,
    expected_code: str,
    version: str,
    revision: int,
    submission: UUID,
) -> str:
    """Retire the reviewed code and issue a fresh one exactly once."""
    require_couple(actor)
    prior = Submission.objects.filter(key=submission).first()
    if prior is not None:
        if (prior.kind, prior.object_id) != (Submission.GUEST_LINK_ROTATED, guest_id):
            raise NotAllowed()
        return ""

    household = Household.objects.select_for_update().filter(pk=household_id).first()
    if household is None:
        raise InvalidHousehold("Husstanden finnes ikke.")
    members = list(household.guests.select_for_update().all())
    guest = next((member for member in members if member.pk == guest_id), None)
    if guest is None:
        raise InvalidHousehold("Personen tilhører ikke denne husstanden.")
    if (
        revision != household.revision
        or version != profile_version(household, members)
        or expected_code != guest.code
    ):
        raise InvalidHousehold("Husstanden har endret seg. Åpne bekreftelsen på nytt.")

    DeactivatedGuestLink.objects.create(
        code=guest.code,
        guest=guest,
        deactivated_at=timezone.now(),
    )
    replacement = new_code()
    while (
        Guest.objects.filter(code=replacement).exists()
        or DeactivatedGuestLink.objects.filter(code=replacement).exists()
    ):
        replacement = new_code()
    Guest.objects.filter(pk=guest.pk).update(code=replacement)
    Submission.objects.create(
        key=submission,
        kind=Submission.GUEST_LINK_ROTATED,
        object_id=guest.pk,
        created_at=timezone.now(),
    )
    return replacement
