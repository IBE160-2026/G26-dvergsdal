"""Register consent the couple has received outside the website (FR-31, AD-18)."""

from datetime import datetime
from uuid import UUID

from django.db import transaction
from django.utils import timezone

from wedding.actors import Actor, AdminActor
from wedding.models import Consent, Household, Submission
from wedding.services.changes import mark_changed
from wedding.services.consent import CONSENT_TEXT_VERSION
from wedding.services.exceptions import InvalidConsent, NotAllowed
from wedding.services.households import profile_version
from wedding.services.permissions import require_couple


@transaction.atomic
def register_consent(
    actor: Actor,
    *,
    household_id: int,
    guest_id: int,
    channel: str,
    expected_latest_id: int | None,
    version: str,
    revision: int,
    submission: UUID,
    now: datetime | None = None,
) -> Consent:
    """Append one GIVEN event with couple, channel and current text version."""
    require_couple(actor)
    if not isinstance(actor, AdminActor):
        raise NotAllowed()
    if channel not in {value for value, _ in Consent.CHANNELS} or channel == Consent.WEBSITE:
        raise InvalidConsent("Velg hvordan samtykket ble gitt.")

    prior = Submission.objects.filter(key=submission).first()
    if prior is not None:
        if prior.kind != Submission.CONSENT_REGISTERED:
            raise NotAllowed()
        previous = Consent.objects.filter(
            pk=prior.object_id, guest_id=guest_id, given_by_user=actor.user
        ).first()
        if previous is None:
            raise NotAllowed()
        return previous

    household = Household.objects.select_for_update().filter(pk=household_id).first()
    if household is None:
        raise InvalidConsent("Husstanden finnes ikke.")
    members = list(household.guests.select_for_update().all())
    guest = next((member for member in members if member.pk == guest_id), None)
    if guest is None:
        raise InvalidConsent("Personen tilhører ikke denne husstanden.")
    latest = guest.consents.order_by("-at", "-pk").first()
    latest_id = latest.pk if latest else None
    if (
        household.revision != revision
        or profile_version(household, members) != version
        or latest_id != expected_latest_id
    ):
        raise InvalidConsent("Husstanden eller samtykket har endret seg. Se gjennom på nytt.")
    if latest is not None and latest.event == Consent.GIVEN:
        raise InvalidConsent("Samtykket er allerede aktivt.")

    at = max(now or timezone.now(), latest.at) if latest else (now or timezone.now())
    display_name = actor.user.get_full_name().strip() or actor.user.get_username()
    event = Consent.objects.create(
        guest=guest,
        event=Consent.GIVEN,
        channel=channel,
        at=at,
        given_by_user=actor.user,
        given_by_name=display_name,
        text_version=CONSENT_TEXT_VERSION,
    )
    household.revision += 1
    household.save(update_fields=["revision"])
    mark_changed(household, at)
    Submission.objects.create(
        key=submission,
        kind=Submission.CONSENT_REGISTERED,
        object_id=event.pk,
        created_at=at,
    )
    return event
