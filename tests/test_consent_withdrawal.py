"""FR-30, AD-9 and AD-18: the consent event, privacy, retries and obsolete drafts."""

from dataclasses import replace
from datetime import timedelta
from uuid import uuid4

import pytest
from django.utils import timezone

from wedding.links import resolve_code
from wedding.models import Allergy, Consent, Guest, Settings, Submission
from wedding.rsvp.draft import Draft
from wedding.rsvp.withdrawal import clear_withdrawn_allergies
from wedding.rules.allergies import AllergyEntry
from wedding.rules.money import household_total
from wedding.selectors import form_prices, sent_answer, withdrawable_guests
from wedding.services.answers import send_answer
from wedding.services.consent import CONSENT_TEXT_VERSION, withdraw_consent
from wedding.services.exceptions import NotAllowed, RevisionConflict

pytestmark = pytest.mark.django_db


@pytest.fixture
def household_guests(seeded_with_answers):
    sigmund = Guest.objects.get(name="Sigmund")
    bestemor = Guest.objects.get(name="bestemor")
    return resolve_code(sigmund.code), bestemor


def _withdraw(actor, guest_id, key=None):
    return withdraw_consent(
        actor, household=actor.household, guest_id=guest_id, submission=key or uuid4()
    )


def test_withdrawal_is_available_from_privacy_and_the_receipt(client, household_guests):
    actor, bestemor = household_guests
    base = f"/{actor.guest.code}/"
    privacy = client.get(base + "personvern/")
    assert "Trekk samtykket for bestemor" in privacy.content.decode()
    assert "Trekk samtykket for bestemor" in client.get(base + "svar/sendt/").content.decode()

    response = client.post(
        base + "personvern/",
        {"guest": bestemor.pk, "submission": privacy.context["withdrawal_submission"]},
    )
    assert response.status_code == 200
    assert "Allergiopplysningene til bestemor er slettet." in response.content.decode()
    assert not Allergy.objects.filter(guest=bestemor).exists()


def test_withdrawal_after_deadline_affects_only_the_selected_person_and_sets_the_marker(
    household_guests,
):
    actor, bestemor = household_guests
    household = actor.household
    revision = household.revision
    Settings.objects.update(rsvp_deadline=timezone.localdate() - timedelta(days=1))
    assert withdrawable_guests(household) == (
        (actor.guest.pk, "Sigmund"),
        (bestemor.pk, "bestemor"),
    )

    event = _withdraw(actor, bestemor.pk)

    household.refresh_from_db()
    assert not Allergy.objects.filter(guest=bestemor).exists()
    assert Allergy.objects.get(guest=actor.guest).none
    assert event.event == Consent.WITHDRAWN
    assert event.given_by == actor.guest
    assert event.given_by_name == "Sigmund"
    assert event.text_version == CONSENT_TEXT_VERSION
    assert household.revision == event.withdrawn_revision == revision + 1
    assert household.changed_at == event.at
    assert bestemor.answer.coming
    assert withdrawable_guests(household) == ((actor.guest.pk, "Sigmund"),)


def test_guest_cannot_withdraw_for_a_different_household(household_guests):
    actor, _ = household_guests
    eva = Guest.objects.select_related("household").get(name="Eva")
    before = eva.household.revision
    with pytest.raises(NotAllowed):
        _withdraw(actor, eva.pk)
    with pytest.raises(NotAllowed):
        withdraw_consent(actor, household=eva.household, guest_id=eva.pk, submission=uuid4())
    assert Allergy.objects.filter(guest=eva).exists()
    eva.household.refresh_from_db()
    assert eva.household.revision == before


def test_old_draft_is_refused_and_its_only_affected_entries_are_cleared(household_guests):
    actor, bestemor = household_guests
    household = actor.household
    revision = household.revision
    old_answer = sent_answer(household)
    draft = replace(
        Draft.new(revision=revision, respondent=actor.guest.pk, now=timezone.now()),
        alg=old_answer.allergies,
        cons=old_answer.consent,
        conf=[bestemor.pk],
        long=[bestemor.pk],
    )
    _withdraw(actor, bestemor.pk)

    with pytest.raises(RevisionConflict):
        send_answer(
            actor,
            household=household,
            respondent=actor.guest.pk,
            answer=old_answer,
            now=timezone.now(),
            submission=uuid4(),
            revision=revision,
            shown_total=household_total(old_answer, form_prices()),
            consent_version=CONSENT_TEXT_VERSION,
        )

    rebased = clear_withdrawn_allergies(draft, household)
    assert bestemor.pk not in rebased.alg
    assert bestemor.pk not in rebased.cons
    assert rebased.conf == rebased.long == []
    assert rebased.alg == {actor.guest.pk: AllergyEntry(none=True)}
    assert rebased.cons == {actor.guest.pk: True}
    assert not Allergy.objects.filter(guest=bestemor).exists()


def test_repeating_an_earlier_withdrawal_keeps_fresh_consent_and_data(household_guests):
    actor, bestemor = household_guests
    household = actor.household
    key = uuid4()
    withdrawal = _withdraw(actor, bestemor.pk, key)
    household.refresh_from_db()
    base = sent_answer(household)
    renewed = replace(
        base,
        allergies={**base.allergies, bestemor.pk: AllergyEntry(cats=("gluten",))},
        consent={bestemor.pk: True},
        confirmed=frozenset({bestemor.pk}),
    )
    send_answer(
        actor,
        household=household,
        respondent=actor.guest.pk,
        answer=renewed,
        now=timezone.now(),
        submission=uuid4(),
        revision=household.revision,
        shown_total=household_total(renewed, form_prices()),
        consent_version=CONSENT_TEXT_VERSION,
    )

    assert _withdraw(actor, bestemor.pk, key) == withdrawal
    assert Allergy.objects.get(guest=bestemor).gluten
    assert bestemor.consents.latest("at", "pk").event == Consent.GIVEN
    assert Submission.objects.filter(key=key, kind=Submission.CONSENT_WITHDRAWN).count() == 1
