"""FR-30, AD-9 and AD-18: the consent event, privacy, retries and obsolete drafts."""

from dataclasses import replace
from datetime import timedelta
from uuid import uuid4

import pytest
from django.core import signing
from django.test import Client
from django.utils import timezone

from wedding.links import resolve_code
from wedding.models import Allergy, Consent, Guest, Settings, Submission
from wedding.rsvp.draft import COOKIE_NAME, SALT, Draft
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


def _review_allergy_step(actor):
    return f"/{actor.guest.code}/svar/allergier/?fra=se-over"


def _open_newer_draft(client, actor, bestemor, *, fresh_allergies=None):
    step = _review_allergy_step(actor)
    old_revision = client.get(step).context["opened_revision"]
    withdrawal = Client().post(
        f"/{actor.guest.code}/personvern/", {"guest": bestemor.pk, "submission": uuid4()}
    )
    assert withdrawal.status_code == 200
    current = client.get(step).context["opened_revision"]
    assert current == old_revision + 1
    saved = client.post(
        step,
        {
            "action": "privacy",
            "revisjon": current,
            "csrfmiddlewaretoken": client.cookies["csrftoken"].value,
            **(fresh_allergies or {}),
        },
    )
    assert saved.status_code == 303
    return old_revision, current


def _allergy_post(guest_id, category, note):
    return {
        f"allergies_{guest_id}": category,
        f"note_{guest_id}": note,
        f"consent_{guest_id}": "yes",
        f"confirm_{guest_id}": "yes",
    }


@pytest.mark.parametrize("revision_field", ["older", "missing"])
def test_old_allergy_form_cannot_restore_consent_on_a_newer_draft(
    client, household_guests, revision_field
):
    actor, bestemor = household_guests
    old_revision, current = _open_newer_draft(client, actor, bestemor)
    step = _review_allergy_step(actor)
    assert client.get(step).context["opened_revision"] == current
    revision = {"revisjon": old_revision} if revision_field == "older" else {}

    response = client.post(
        step,
        {"action": "continue", **revision}
        | _allergy_post(bestemor.pk, "gluten", "Gammel merknad")
        | _allergy_post(actor.guest.pk, "nuts", "Gyldig felt for en annen person"),
    )

    draft = signing.loads(response.cookies[COOKIE_NAME].value, salt=SALT)
    assert draft["rev"] == current
    assert str(bestemor.pk) not in draft["alg"]
    assert str(bestemor.pk) not in draft["cons"]
    assert bestemor.pk not in draft["conf"]
    assert draft["alg"][str(actor.guest.pk)]["t"] == "Gyldig felt for en annen person"

    check_url = f"/{actor.guest.code}/svar/se-over/"
    check = client.get(check_url)
    sent = client.post(
        check_url,
        {
            "action": "send",
            "innsending": check.context["submission"],
            "sum": check.context["total"],
        },
    )
    assert sent["Location"] == f"/{actor.guest.code}/svar/sendt/"
    assert not Allergy.objects.filter(guest=bestemor).exists()
    assert bestemor.consents.latest("at", "pk").event == Consent.WITHDRAWN


def test_csrf_recovery_does_not_show_stale_withdrawn_data_or_overwrite_fresh_input(
    household_guests,
):
    actor, bestemor = household_guests
    client = Client(enforce_csrf_checks=True)
    fresh = _allergy_post(bestemor.pk, "shellfish", "Ny merknad etter samtykke")
    old_revision, current = _open_newer_draft(client, actor, bestemor, fresh_allergies=fresh)

    response = client.post(
        _review_allergy_step(actor),
        {"action": "continue", "revisjon": old_revision}
        | _allergy_post(bestemor.pk, "gluten", "Gammel merknad")
        | _allergy_post(actor.guest.pk, "nuts", "Gyldig felt for en annen person"),
    )

    assert response.status_code == 403
    assert response.context["opened_revision"] == current
    assert COOKIE_NAME not in response.cookies
    html = response.content.decode()
    assert "Gammel merknad" not in html
    assert "Ny merknad etter samtykke" in html
    assert "Gyldig felt for en annen person" in html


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
