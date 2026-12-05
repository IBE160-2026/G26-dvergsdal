"""FR-30, AD-9 and AD-18: the consent event, privacy, retries and obsolete drafts."""

from dataclasses import replace
from datetime import timedelta
from uuid import uuid4

import pytest
from django.contrib.staticfiles import finders
from django.core import signing
from django.test import Client
from django.utils import timezone

from wedding.links import resolve_code
from wedding.models import Allergy, Consent, Guest, Household, Settings, Submission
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
        {
            "guest": bestemor.pk,
            "submission": privacy.context["withdrawal_submission"],
            "confirm": "1",
        },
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
        f"/{actor.guest.code}/personvern/",
        {"guest": bestemor.pk, "submission": uuid4(), "confirm": "1"},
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


# Story 7.2 follow-up: the first POST only asks; «Slett allergiopplysningene» deletes.


def _privacy_url(actor):
    return f"/{actor.guest.code}/personvern/"


def _ask(client, actor, guest_id, **extra):
    return client.post(_privacy_url(actor), {"guest": guest_id, "submission": uuid4(), **extra})


def _confirm_fields(response):
    confirm = response.context["withdrawal_confirm"]
    return {"guest": confirm["guest"], "submission": confirm["submission"], "confirm": "1"}


def _withdrawn_events(guest):
    return Consent.objects.filter(guest=guest, event=Consent.WITHDRAWN).count()


def test_asking_shows_the_confirmation_and_changes_nothing(client, household_guests):
    actor, bestemor = household_guests
    revision = actor.household.revision
    submissions = Submission.objects.count()

    response = _ask(client, actor, bestemor.pk)

    assert response.status_code == 200
    html = response.content.decode()
    assert 'aria-labelledby="withdrawal-confirm-heading"' in html
    assert 'aria-describedby="withdrawal-confirm-copy"' in html
    assert '<h3 id="withdrawal-confirm-heading">Trekke samtykket for bestemor?</h3>' in html
    assert (
        "Allergiopplysningene til bestemor slettes. Dersom kjøkkenet allerede har fått dem, "
        "ber vi kjøkkenet slette dem også." in html
    )
    assert ">Avbryt</a>" in html
    assert ">Slett allergiopplysningene</button>" in html
    assert '<input type="hidden" name="confirm" value="1">' in html
    assert f'<input type="hidden" name="guest" value="{bestemor.pk}">' in html
    submission = response.context["withdrawal_confirm"]["submission"]
    assert f'<input type="hidden" name="submission" value="{submission}">' in html
    assert '<link rel="stylesheet" href="/static/css/guest-dialog.css">' in html
    assert finders.find("css/guest-dialog.css") is not None
    assert '<script src="/static/js/withdrawal-confirm.js" defer>' in html
    assert "Trekk samtykket for bestemor" not in html
    assert Allergy.objects.filter(guest=bestemor).exists()
    assert _withdrawn_events(bestemor) == 0
    assert Submission.objects.count() == submissions
    actor.household.refresh_from_db()
    assert actor.household.revision == revision


def test_the_plain_privacy_page_does_not_load_the_dialog_script(client, household_guests):
    actor, _ = household_guests
    assert "withdrawal-confirm.js" not in client.get(_privacy_url(actor)).content.decode()


@pytest.mark.parametrize(
    ("origin", "cancel"),
    [
        ({}, "personvern/#trekke-samtykket"),
        ({"fra": "svar"}, "svar/sendt/"),
        ({"fra": "ukjent"}, "personvern/#trekke-samtykket"),
    ],
)
def test_confirming_deletes_and_cancel_returns_to_the_start(
    client, household_guests, origin, cancel
):
    actor, bestemor = household_guests
    asked = _ask(client, actor, bestemor.pk, **origin)
    assert asked.context["withdrawal_confirm"]["cancel_url"] == f"/{actor.guest.code}/{cancel}"
    assert client.get(f"/{actor.guest.code}/{cancel.split('#')[0]}").status_code == 200
    assert Allergy.objects.filter(guest=bestemor).exists()

    confirmed = client.post(_privacy_url(actor), _confirm_fields(asked))

    assert confirmed.status_code == 200
    assert "Allergiopplysningene til bestemor er slettet." in confirmed.content.decode()
    assert "withdrawal_confirm" not in confirmed.context
    assert not Allergy.objects.filter(guest=bestemor).exists()
    assert _withdrawn_events(bestemor) == 1


@pytest.mark.parametrize("page", ["personvern/", "svar/sendt/"])
def test_the_question_has_an_address_of_its_own(client, household_guests, page):
    """«Avbryt» to #trekke-samtykket must load a page; at the same address it would only scroll."""
    actor, _ = household_guests
    html = client.get(f"/{actor.guest.code}/{page}").content.decode()
    assert f'action="/{actor.guest.code}/personvern/?bekreft#trekke-samtykket"' in html
    origin = '<input type="hidden" name="fra" value="svar">'
    assert (origin in html) == (page == "svar/sendt/")


def test_repeating_the_confirmation_is_idempotent(client, household_guests):
    actor, bestemor = household_guests
    fields = _confirm_fields(_ask(client, actor, bestemor.pk))

    first = client.post(_privacy_url(actor), fields)
    second = client.post(_privacy_url(actor), fields)

    for response in (first, second):
        assert response.status_code == 200
        assert "Allergiopplysningene til bestemor er slettet." in response.content.decode()
    assert _withdrawn_events(bestemor) == 1
    key = fields["submission"]
    assert Submission.objects.filter(key=key, kind=Submission.CONSENT_WITHDRAWN).count() == 1


@pytest.mark.parametrize("confirm", [{}, {"confirm": "1"}])
def test_a_guest_from_another_household_is_refused(client, household_guests, confirm):
    actor, _ = household_guests
    eva = Guest.objects.get(name="Eva")
    response = _ask(client, actor, eva.pk, **confirm)
    assert response.status_code == 403
    assert "Trekke samtykket for Eva" not in response.content.decode()
    assert Allergy.objects.filter(guest=eva).exists()
    assert _withdrawn_events(eva) == 0


@pytest.mark.parametrize("confirm", [{}, {"confirm": "1"}])
def test_an_own_guest_already_withdrawn_elsewhere_gets_a_notice(client, household_guests, confirm):
    """Another tab or household member withdrew first: ordinary use, so a notice, not 403."""
    actor, bestemor = household_guests
    _withdraw(actor, bestemor.pk)
    revision = Household.objects.get(pk=actor.household.pk).revision

    response = _ask(client, actor, bestemor.pk, **confirm)

    assert response.status_code == 200
    html = response.content.decode()
    assert "Samtykket er ikke lenger aktivt." in html
    assert "Trekke samtykket for bestemor" not in html
    assert "withdrawal_confirm" not in response.context
    assert "Trekk samtykket for bestemor" not in html
    assert _withdrawn_events(bestemor) == 1
    assert Household.objects.get(pk=actor.household.pk).revision == revision


@pytest.mark.parametrize("confirm", [{}, {"confirm": "1"}])
@pytest.mark.parametrize(
    "fields", [{"guest": "bestemor"}, {"guest": ""}, {"submission": "ikke-en-nøkkel"}]
)
def test_malformed_withdrawal_input_is_refused(client, household_guests, fields, confirm):
    actor, bestemor = household_guests
    data = {"guest": bestemor.pk, "submission": uuid4()} | fields | confirm
    response = client.post(_privacy_url(actor), data)
    assert response.status_code == 403
    assert Allergy.objects.filter(guest=bestemor).exists()
