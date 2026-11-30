"""Creating and editing households and their guests (FR-1, FR-49, AD-3, AD-6).

The couple will create households from the admin pages (Story 6.4) and the seed
command with the system actor (Story 1.3). Only the seed command may give a guest
a fixed link code; everyone else gets a fresh one from `wedding.links.new_code()`.
"""

import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID, uuid4

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from wedding.actors import Actor, SystemActor
from wedding.links import is_code_format, new_available_code
from wedding.models import PHONE_MAX_LENGTH, Guest, Household, Submission
from wedding.rules.households import household_size_problem, payment_message
from wedding.services.exceptions import InvalidHousehold, NotAllowed
from wedding.services.payment_messages import ensure_unique_payment_message
from wedding.services.permissions import require_couple

NAME_MAX_LENGTH = Guest._meta.get_field("name").max_length
EMAIL_MAX_LENGTH = Guest._meta.get_field("email").max_length
STALE_PROFILE = "Opplysningene er endret siden skjemaet ble åpnet. Åpne skjemaet på nytt."


@dataclass(frozen=True)
class NewGuest:
    """The submitted details of one person; `code` is for the seed command only."""

    name: str
    phone: str = ""
    email: str = ""
    code: str | None = None


def _details(guest: NewGuest) -> dict[str, str]:
    return {"name": guest.name.strip(), "phone": guest.phone.strip(), "email": guest.email.strip()}


def _create_guest(household: Household, guest: NewGuest) -> None:
    Guest.objects.create(
        household=household, code=guest.code or new_available_code(), **_details(guest)
    )


def _record_submission(key: UUID, kind: str, household_id: int) -> None:
    Submission.objects.create(key=key, kind=kind, object_id=household_id, created_at=timezone.now())


def create_household(
    actor: Actor, guests: list[NewGuest], *, submission: UUID | None = None
) -> Household:
    """FR-1, FR-49, FR-72, AD-3, AD-6, AD-8, AD-9: create a household with 1 to 8 guests.

    Only the system actor or a couple account may create one (AD-10). Each guest
    gets a fresh, unique link code, except that the system actor may set a fixed
    code in the same 22-character format. The household starts at revision 0, and
    one the system actor creates is test data (FR-72, AD-16). Everything is
    written in one transaction. In the admin flow a repeated submission returns
    the same household. A refusal, including a duplicate payment message, leaves
    nothing written.
    """
    with transaction.atomic():
        is_system = isinstance(actor, SystemActor)
        if not is_system:
            require_couple(actor)
            submission = submission or uuid4()
        if submission is not None:
            prior = Submission.objects.filter(key=submission).first()
            if prior is not None:
                if prior.kind != Submission.HOUSEHOLD_CREATED:
                    raise NotAllowed()
                previous = Household.objects.filter(pk=prior.object_id).first()
                if previous is None:
                    raise NotAllowed()
                return previous
        _validate_guests(guests, fixed_codes_allowed=is_system)
        fixed_codes = [guest.code for guest in guests if guest.code is not None]
        if Guest.objects.filter(code__in=fixed_codes).exists():
            raise InvalidHousehold("Lenkekoden er allerede i bruk.")
        ensure_unique_payment_message(payment_message([guest.name.strip() for guest in guests]))
        household = Household.objects.create(is_test_data=is_system)
        for guest in guests:
            _create_guest(household, guest)
        if submission is not None:
            _record_submission(submission, Submission.HOUSEHOLD_CREATED, household.pk)
    return household


def profile_version(household: Household, members: Sequence[Guest]) -> str:
    """Version of the details displayed in an edit form, independent of changes to the RSVP."""
    state = [
        household.payment_message_override,
        [(guest.pk, guest.name, guest.phone, guest.email) for guest in members],
    ]
    return hashlib.sha256(json.dumps(state).encode()).hexdigest()


@transaction.atomic
def update_household(
    actor: Actor,
    *,
    household_id: int,
    guests: list[NewGuest],
    version: str,
    submission: UUID,
) -> None:
    """Update the exact roster reviewed, then add new unanswered guests in form order."""
    require_couple(actor)
    prior = Submission.objects.filter(key=submission).first()
    if prior is not None:
        if prior.kind not in (Submission.HOUSEHOLD_EDITED, Submission.HOUSEHOLD_EXPANDED):
            raise NotAllowed()
        if prior.object_id != household_id:
            raise NotAllowed()
        return

    household = Household.objects.select_for_update().filter(pk=household_id).first()
    if household is None:
        raise InvalidHousehold("Husstanden finnes ikke.")
    members = list(household.guests.all())
    if profile_version(household, members) != version:
        raise InvalidHousehold(STALE_PROFILE)
    if len(guests) < len(members):
        raise InvalidHousehold("Personer må fjernes fra husstanden med «Fjern».")
    _validate_guests(guests, fixed_codes_allowed=False)
    message = payment_message(
        [guest.name.strip() for guest in guests], household.payment_message_override
    )
    ensure_unique_payment_message(message, household_id=household_id)

    for member, guest in zip(members, guests[: len(members)], strict=True):
        details = _details(guest)
        if any(getattr(member, key) != value for key, value in details.items()):
            Guest.objects.filter(pk=member.pk, household_id=household_id).update(**details)

    additions = guests[len(members) :]
    kind = Submission.HOUSEHOLD_EDITED
    if additions:
        for guest in additions:
            _create_guest(household, guest)
        Household.objects.filter(pk=household_id).update(revision=F("revision") + 1)
        kind = Submission.HOUSEHOLD_EXPANDED
    _record_submission(submission, kind, household_id)


def _validate_guests(guests: list[NewGuest], *, fixed_codes_allowed: bool) -> None:
    """FR-49, AD-6, AD-8: raise `InvalidHousehold` for the first problem found.

    `objects.create` runs no validators and SQLite ignores `max_length`, so names,
    phones and emails are checked here.
    """
    problem = household_size_problem(len(guests))
    if problem:
        raise InvalidHousehold(problem)
    for guest in guests:
        name = guest.name.strip()
        if not name:
            raise InvalidHousehold("Hver person må ha et navn.")
        if len(name) > NAME_MAX_LENGTH:
            raise InvalidHousehold(f"Et navn kan ha høyst {NAME_MAX_LENGTH} tegn.")
        if len(guest.phone.strip()) > PHONE_MAX_LENGTH:
            raise InvalidHousehold(f"Et telefonnummer kan ha høyst {PHONE_MAX_LENGTH} tegn.")
        email = guest.email.strip()
        if len(email) > EMAIL_MAX_LENGTH:
            raise InvalidHousehold(f"En e-postadresse kan ha høyst {EMAIL_MAX_LENGTH} tegn.")
        if email:
            try:
                validate_email(email)
            except ValidationError:
                raise InvalidHousehold(f"«{email}» er ikke en gyldig e-postadresse.") from None
    fixed_codes = [guest.code for guest in guests if guest.code is not None]
    if fixed_codes and not fixed_codes_allowed:
        raise InvalidHousehold("Bare testdata kan ha faste lenkekoder.")
    if not all(is_code_format(code) for code in fixed_codes):
        raise InvalidHousehold("En fast lenkekode må ha 22 tegn: bokstaver, tall, - eller _.")
    if len(set(fixed_codes)) != len(fixed_codes):
        raise InvalidHousehold("To personer kan ikke ha samme lenkekode.")
