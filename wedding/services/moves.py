"""Move one guest between households without losing person-owned records."""

from uuid import UUID

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from wedding.actors import Actor
from wedding.models import Guest, Household, PersonAnswer, Submission
from wedding.rules.households import (
    MAX_HOUSEHOLD_SIZE,
    household_names,
    move_name_problem,
    payment_message,
)
from wedding.services.exceptions import InvalidHousehold, InvalidPaymentMessage, NotAllowed
from wedding.services.households import profile_version
from wedding.services.permissions import require_couple


def move_target_problem(target: Household, guest: Guest) -> str | None:
    """Why `guest` cannot join `target` as it is now (size, then a same-reading name)."""
    target_names = [member.name for member in target.guests.all()]
    if len(target_names) >= MAX_HOUSEHOLD_SIZE:
        return f"Mål-husstanden kan ha høyst {MAX_HOUSEHOLD_SIZE} personer."
    return move_name_problem(target_names, guest.name)


def _check_replay(
    prior: Submission, *, guest_id: int, source_household_id: int, target_household_id: int
) -> None:
    """A used one-time id counts as done only for the move it recorded."""
    guest = Guest.objects.filter(pk=guest_id).first()
    if (
        prior.kind != Submission.GUEST_MOVED
        or prior.object_id != guest_id
        or prior.source_household_id != source_household_id
        or prior.target_household_id != target_household_id
        or guest is None
        or guest.household_id != target_household_id
    ):
        raise NotAllowed()


@transaction.atomic
def move_guest(
    actor: Actor,
    *,
    source_household_id: int,
    target_household_id: int,
    guest_id: int,
    source_version: str,
    target_version: str,
    source_revision: int,
    target_revision: int,
    submission: UUID,
) -> bool:
    """Move a reviewed guest once, clearing only their per-person answer.

    Returns True when this call moved the guest and False when the same
    confirmation had already moved them (a replay changes nothing).
    """
    require_couple(actor)
    replay = {
        "guest_id": guest_id,
        "source_household_id": source_household_id,
        "target_household_id": target_household_id,
    }
    prior = Submission.objects.filter(key=submission).first()
    if prior is not None:
        _check_replay(prior, **replay)
        return False

    if source_household_id == target_household_id:
        raise InvalidHousehold("Velg en annen husstand.")

    # Lock in a consistent order so overlapping moves serialize predictably.
    locked = {
        household.pk: household
        for household in Household.objects.select_for_update()
        .filter(pk__in=(source_household_id, target_household_id))
        .order_by("pk")
    }
    source = locked.get(source_household_id)
    target = locked.get(target_household_id)
    if source is None or target is None:
        raise InvalidHousehold("Husstanden finnes ikke lenger.")
    # A double-click's second post waits on the locks above; by now the first
    # post may have recorded the move, which makes this one a replay.
    prior = Submission.objects.filter(key=submission).first()
    if prior is not None:
        _check_replay(prior, **replay)
        return False

    source_members = list(source.guests.all())
    target_members = list(target.guests.all())
    if (
        source.revision != source_revision
        or profile_version(source, source_members) != source_version
    ):
        raise InvalidHousehold("Husstanden har endret seg. Åpne bekreftelsen på nytt.")
    if (
        target.revision != target_revision
        or profile_version(target, target_members) != target_version
    ):
        raise InvalidHousehold("Mål-husstanden har endret seg. Åpne bekreftelsen på nytt.")

    guest = next((member for member in source_members if member.pk == guest_id), None)
    if guest is None:
        raise InvalidHousehold("Personen tilhører ikke kilde-husstanden.")
    if len(source_members) == 1:
        raise InvalidHousehold(
            "Husstanden kan ikke stå tom. Rediger eller fjern husstanden i stedet."
        )
    if problem := move_target_problem(target, guest):
        raise InvalidHousehold(problem)

    source_names = [member.name for member in source_members if member.pk != guest_id]
    target_names = [member.name for member in target_members] + [guest.name]
    source_message = payment_message(source_names, source.payment_message_override)
    target_message = payment_message(target_names, target.payment_message_override)
    if source_message == target_message:
        raise InvalidPaymentMessage(
            f"Betalingsmeldingen «{source_message}» blir lik for begge husstandene "
            f"({household_names(source_names)} og {household_names(target_names)}). "
            "Endre en betalingsmelding før du flytter personen."
        )
    for message in (
        source_message,
        target_message,
    ):
        others = Household.objects.exclude(pk__in=(source_household_id, target_household_id))
        for other in others.prefetch_related("guests"):
            names = [member.name for member in other.guests.all()]
            if payment_message(names, other.payment_message_override) == message:
                raise InvalidPaymentMessage(
                    f"Betalingsmeldingen «{message}» brukes allerede av "
                    f"{household_names(names)}. Endre betalingsmeldingen før du flytter personen."
                )

    PersonAnswer.objects.filter(guest_id=guest_id).delete()
    Guest.objects.filter(pk=guest_id, household_id=source_household_id).update(
        household_id=target_household_id
    )
    Household.objects.filter(pk__in=(source_household_id, target_household_id)).update(
        revision=F("revision") + 1
    )
    Submission.objects.create(
        key=submission,
        kind=Submission.GUEST_MOVED,
        object_id=guest_id,
        source_household_id=source_household_id,
        target_household_id=target_household_id,
        created_at=timezone.now(),
    )
    return True
