"""Consent version and withdrawal (FR-26, FR-29, FR-30, AD-18).

AD-18: each recorded consent names the version of the text the guest read.
The text is `wedding/rsvp/templates/rsvp/includes/consent_text.html`; change
this constant in the same commit as the text (a test pairs the version with
a hash of the template). Story 2.6b records it with each `Consent`
(`wedding.services.answers.send_answer`). Story 2.6c: the draft keeps the
version shown on step 5 (`cv`), and `send_answer` refuses a consent answer
given to another version (`ConsentTextChanged`).
"""

from datetime import datetime
from uuid import UUID

from django.db import transaction
from django.utils import timezone

from wedding.actors import GuestActor, SystemActor
from wedding.models import Allergy, Consent, Guest, Household, Submission
from wedding.services.changes import mark_changed
from wedding.services.exceptions import NotAllowed, ServiceError

# Round five 2a (2026-12-09): Rikke's shorter text; it was "2026-11-23".
CONSENT_TEXT_VERSION = "2026-12-09"


@transaction.atomic
def withdraw_consent(
    actor: GuestActor | SystemActor,
    *,
    household: Household,
    guest_id: int,
    submission: UUID,
    now: datetime | None = None,
) -> Consent:
    """FR-30, AD-3, AD-9, AD-18, AD-19: withdraw one current consent after any deadline."""
    if not isinstance(actor, GuestActor | SystemActor):
        raise NotAllowed()
    if isinstance(actor, GuestActor) and actor.household.pk != household.pk:
        raise NotAllowed()

    current = Household.objects.select_for_update().filter(pk=household.pk).first()
    if current is None or (isinstance(actor, SystemActor) and not current.is_test_data):
        raise NotAllowed()
    guests = {guest.pk: guest for guest in Guest.objects.filter(household=current)}
    target = guests.get(guest_id)
    author = guests.get(actor.guest.pk) if isinstance(actor, GuestActor) else target
    if target is None or author is None:
        raise NotAllowed()

    submitted = Submission.objects.filter(key=submission).first()
    if submitted is not None:
        if submitted.kind != Submission.CONSENT_WITHDRAWN:
            raise NotAllowed()
        previous = Consent.objects.filter(pk=submitted.object_id, guest=target).first()
        if previous is None:
            raise NotAllowed()
        return previous

    latest = target.consents.order_by("-at", "-pk").first()
    if latest is None or latest.event != Consent.GIVEN:
        raise ServiceError("Samtykket er ikke lenger aktivt.")
    at = max(now or timezone.now(), latest.at)
    Allergy.objects.filter(guest=target).delete()
    current.revision += 1
    current.save(update_fields=["revision"])
    withdrawal = Consent.objects.create(
        guest=target,
        event=Consent.WITHDRAWN,
        channel=Consent.WEBSITE,
        at=at,
        given_by=author,
        given_by_name=author.name,
        text_version=latest.text_version,
        withdrawn_revision=current.revision,
    )
    mark_changed(current, at)
    Submission.objects.create(
        key=submission, kind=Submission.CONSENT_WITHDRAWN, object_id=withdrawal.pk, created_at=at
    )
    return withdrawal
