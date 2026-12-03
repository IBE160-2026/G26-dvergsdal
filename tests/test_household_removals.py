"""FR-49, AD-4, AD-9: typed, scoped removal with consistent related data."""

from io import StringIO
from uuid import uuid4

import pytest
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from tests.helpers import log_in_as, make_admin
from wedding.actors import SYSTEM
from wedding.models import (
    Allergy,
    Consent,
    Guest,
    Household,
    HouseholdAnswer,
    Payment,
    PersonAnswer,
    Submission,
    User,
)
from wedding.services.consent import withdraw_consent
from wedding.services.consent_registration import register_consent
from wedding.services.exceptions import (
    InvalidConsent,
    InvalidHousehold,
    InvalidPaymentMessage,
    NotAllowed,
)
from wedding.services.households import NewGuest, create_household, profile_version
from wedding.services.payment_messages import save_payment_message
from wedding.services.payments import register_payment, void_payment
from wedding.services.removals import CONSENT_KINDS, remove_invitation

pytestmark = pytest.mark.django_db


def _target(household, guest=None):
    household.refresh_from_db()
    return {
        "household_id": household.pk,
        "guest_id": guest.pk if guest else None,
        "revision": household.revision,
        "version": profile_version(household, list(household.guests.all())),
        "submission": uuid4(),
    }


def test_remove_respondent_preserves_the_other_guests_answer_and_consent(seeded_with_answers):
    couple = make_admin(User.Role.COUPLE)
    sigmund = Guest.objects.get(name="Sigmund")
    bestemor = Guest.objects.get(name="bestemor")
    household = sigmund.household
    target = _target(household, sigmund)
    payment = household.payments.get()
    void_payment(couple, payment_id=payment.pk, submission=uuid4())

    remove_invitation(couple, **target)
    remove_invitation(couple, **target)

    answer = household.answer
    assert answer.sent_by_id is None
    assert answer.sent_by_name == "Sigmund"
    assert bestemor.answer.coming
    assert bestemor.allergy.gluten
    consent = bestemor.consents.get()
    assert consent.given_by_id is None
    assert consent.given_by_name == "Sigmund"
    assert not Guest.objects.filter(pk=target["guest_id"]).exists()
    assert not PersonAnswer.objects.filter(guest_id=target["guest_id"]).exists()
    assert not Allergy.objects.filter(guest_id=target["guest_id"]).exists()
    assert not Consent.objects.filter(guest_id=target["guest_id"]).exists()
    household.refresh_from_db()
    assert household.revision == target["revision"] + 1
    assert household.payments.get().voided_at is not None
    assert Submission.objects.filter(key=target["submission"]).count() == 1


@pytest.mark.parametrize("guest_only", [False, True])
def test_a_payment_blocks_both_whole_household_and_guest_removal(guest_only, seeded_with_answers):
    couple = make_admin(User.Role.COUPLE)
    sigmund = Guest.objects.get(name="Sigmund")
    household = sigmund.household
    target = _target(household, sigmund if guest_only else None)

    with pytest.raises(InvalidHousehold, match="Angre betalingen"):
        remove_invitation(couple, **target)

    assert household.guests.count() == 2
    assert household.payments.get().voided_at is None
    assert not Submission.objects.filter(key=target["submission"]).exists()

    client = log_in_as("testpar")
    path = (
        reverse("dashboard:guest-remove", args=[household.pk, sigmund.pk])
        if guest_only
        else reverse("dashboard:household-remove", args=[household.pk])
    )
    confirmation = client.get(path).context["confirmation"]
    response = client.post(path, {"word": "FJERN", "confirmation": confirmation})
    assert response.status_code == 200
    assert "Angre betalingen" in response.content.decode()
    assert household.guests.count() == 2


def test_no_wrong_household_last_guest_or_stale_removal():
    couple = make_admin(User.Role.COUPLE)
    first = create_household(couple, [NewGuest("Anne")])
    second = create_household(couple, [NewGuest("Bo"), NewGuest("Celine")])
    last_guest = first.guests.get()
    other_guest = second.guests.get(name="Bo")

    with pytest.raises(InvalidHousehold, match="Fjern husstanden i stedet"):
        remove_invitation(couple, **_target(first, last_guest))
    with pytest.raises(InvalidHousehold, match="tilhører ikke"):
        remove_invitation(couple, **_target(second, last_guest))
    pending = _target(second, other_guest)
    Household.objects.filter(pk=second.pk).update(revision=second.revision + 1)
    with pytest.raises(InvalidHousehold, match="har endret seg"):
        remove_invitation(couple, **pending)

    assert Household.objects.count() == 2
    assert Guest.objects.count() == 3


def test_removing_a_guest_checks_the_new_default_and_preserves_an_override():
    couple = make_admin(User.Role.COUPLE)
    household = create_household(couple, [NewGuest("Anne"), NewGuest("Ola")])
    create_household(couple, [NewGuest("Anne")])
    ola = household.guests.get(name="Ola")

    with pytest.raises(InvalidPaymentMessage, match="brukes allerede av Anne"):
        remove_invitation(couple, **_target(household, ola))
    assert household.guests.count() == 2
    save_payment_message(
        couple, household_id=household.pk, override="Bryllup Anne B", submission=uuid4()
    )
    remove_invitation(couple, **_target(household, ola))

    household.refresh_from_db()
    assert list(household.guests.values_list("name", flat=True)) == ["Anne"]
    assert household.payment_message_override == "Bryllup Anne B"


def test_detached_real_payments_survive_seed_and_detached_fixture_payments_do_not(
    seeded_with_answers,
):
    couple = make_admin(User.Role.COUPLE)
    real = create_household(couple, [NewGuest("Real")])
    fixture = create_household(SYSTEM, [NewGuest("Fixture")])
    detached = []
    for household in (real, fixture):
        payment = register_payment(
            couple,
            household_id=household.pk,
            kind=Payment.Kind.RECEIVED,
            amount=100,
            submission=uuid4(),
        )
        void_payment(couple, payment_id=payment.pk, submission=uuid4())
        target = _target(household)
        remove_invitation(couple, **target)
        payment.refresh_from_db()
        assert payment.household_id is None
        assert payment.removed_household_id == target["household_id"]
        assert payment.removed_household_is_test_data == household.is_test_data
        assert payment.voided_at is not None
        assert not Household.objects.filter(pk=target["household_id"]).exists()
        detached.append(payment.pk)

    call_command("seed_testdata", stdout=StringIO())

    assert (
        list(Payment.objects.filter(pk__in=detached).values_list("pk", flat=True)) == detached[:1]
    )


def test_database_rejects_detaching_a_live_payment():
    with pytest.raises(IntegrityError), transaction.atomic():
        Payment.objects.create(
            removed_household_id=1,
            kind=Payment.Kind.RECEIVED,
            amount=100,
            registered_at=timezone.now(),
        )


def test_replaying_the_original_creation_cannot_restore_a_removed_household():
    couple = make_admin(User.Role.COUPLE)
    guests = [NewGuest("Anne")]
    creation = uuid4()
    household = create_household(couple, guests, submission=creation)
    remove_invitation(couple, **_target(household))

    with pytest.raises(NotAllowed):
        create_household(couple, guests, submission=creation)

    assert Submission.objects.filter(key=creation, kind=Submission.HOUSEHOLD_CREATED).exists()
    assert not Household.objects.filter(pk=household.pk).exists()
    assert not Guest.objects.filter(name="Anne").exists()


def test_confirmation_word_and_success_notice_follow_the_normal_guest_removal_path(
    seeded_with_answers,
):
    couple = log_in_as("testpar")
    guest = Guest.objects.get(name="Mona")
    path = reverse("dashboard:guest-remove", args=[guest.household_id, guest.pk])
    page = couple.get(path)
    text = page.content.decode()
    assert page.status_code == 200
    for attr in ('autocapitalize="off"', 'autocorrect="off"', 'spellcheck="false"'):
        assert attr in text
    confirmation = page.context["confirmation"]
    wrong = couple.post(path, {"word": "ja", "confirmation": confirmation})
    assert wrong.status_code == 200
    assert "Skriv FJERN for å bekrefte." in wrong.context["form"]["word"].errors
    assert Guest.objects.filter(pk=guest.pk).exists()

    saved = couple.post(path, {"word": "  fJeRn  ", "confirmation": confirmation}, follow=True)
    assert saved.redirect_chain[-1][0] == reverse("dashboard:guests")
    assert "Personen er fjernet." in saved.content.decode()
    assert 'role="status" tabindex="-1" autofocus' in saved.content.decode()
    assert not Guest.objects.filter(pk=guest.pk).exists()
    assert "Personen er fjernet." not in couple.get(reverse("dashboard:guests")).content.decode()


def test_remove_action_is_couple_only_and_confirmation_cannot_be_used_for_another_person(
    seeded_with_answers,
):
    couple = log_in_as("testpar")
    helper = log_in_as("testhjelper")
    guest = Guest.objects.get(name="Mona")
    household = guest.household
    whole = reverse("dashboard:household-remove", args=[household.pk])
    person = reverse("dashboard:guest-remove", args=[household.pk, guest.pk])
    confirmation = couple.get(whole).context["confirmation"]
    payload = {"word": "FJERN", "confirmation": confirmation}
    assert helper.get(whole).status_code == 403
    assert helper.post(whole, payload).status_code == 403
    assert couple.post(person, payload).status_code == 403
    assert Household.objects.filter(pk=household.pk).exists()
    assert Guest.objects.filter(pk=guest.pk).exists()
    with pytest.raises(NotAllowed):
        remove_invitation(make_admin(User.Role.HELPER), **_target(household))


def test_whole_household_removal_requires_csrf_and_invalidates_both_invitation_links(
    seeded_with_answers,
):
    household = Household.objects.get(guests__name="Mona")
    codes = list(household.guests.values_list("code", flat=True))
    client = Client(enforce_csrf_checks=True)
    client.force_login(User.objects.get(username="testpar"))
    address = reverse("dashboard:household-remove", args=[household.pk])
    review = client.get(address)
    data = {"word": "FJERN", "confirmation": review.context["confirmation"]}

    assert client.post(address, data).status_code == 403
    assert Household.objects.filter(pk=household.pk).exists()
    data["csrfmiddlewaretoken"] = client.cookies["csrftoken"].value
    saved = client.post(address, data, follow=True)

    assert "Husstanden er fjernet." in saved.content.decode()
    assert not Household.objects.filter(pk=household.pk).exists()
    for code in codes:
        assert client.get(f"/{code}/").status_code == 404


# DW-58 (Story 6.5 follow-up): which one-time ids outlive a removal.
DATA_KINDS = (Submission.ANSWER, *CONSENT_KINDS)


def _void_all(couple, household):
    for payment in household.payments.filter(voided_at__isnull=True):
        void_payment(couple, payment_id=payment.pk, submission=uuid4())


def _register(couple, guest, channel=Consent.PHONE):
    household = Household.objects.get(pk=guest.household_id)
    latest = guest.consents.order_by("-at", "-pk").first()
    key = uuid4()
    register_consent(
        couple,
        household_id=household.pk,
        guest_id=guest.pk,
        channel=channel,
        expected_latest_id=latest.pk if latest else None,
        version=profile_version(household, list(household.guests.all())),
        revision=household.revision,
        submission=key,
    )
    return key


def _dangling_data_ids():
    answers = Submission.objects.filter(kind=Submission.ANSWER).exclude(
        object_id__in=HouseholdAnswer.objects.values("pk")
    )
    consents = Submission.objects.filter(kind__in=CONSENT_KINDS).exclude(
        object_id__in=Consent.objects.values("pk")
    )
    return [*answers.values_list("kind", "object_id"), *consents.values_list("kind", "object_id")]


def test_submission_rows_hold_only_numbers_a_kind_and_a_time():
    """AD-20, DW-58: a kept id holds nothing sensitive; a new text field must fail here."""
    fields = {field.name: type(field).__name__ for field in Submission._meta.concrete_fields}

    assert fields == {
        "id": "BigAutoField",
        "key": "UUIDField",
        "kind": "CharField",
        "object_id": "PositiveBigIntegerField",
        "source_household_id": "PositiveBigIntegerField",
        "target_household_id": "PositiveBigIntegerField",
        "created_at": "DateTimeField",
    }


def test_removing_a_household_forgets_its_answer_and_consent_ids_and_keeps_the_guards(
    seeded_with_answers,
):
    """FR-49, AD-4, AD-20, DW-58: data ids go with the data; guard ids stay."""
    couple = make_admin(User.Role.COUPLE)
    synne = Guest.objects.get(name="Synne")
    household = synne.household
    registered = _register(couple, synne)
    payment = register_payment(
        couple,
        household_id=household.pk,
        kind=Payment.Kind.RECEIVED,
        amount=100,
        submission=uuid4(),
    )
    void_payment(couple, payment_id=payment.pk, submission=uuid4())
    answer_id = household.answer.pk
    consent_ids = list(synne.consents.values_list("pk", flat=True))
    assert Submission.objects.filter(kind=Submission.CONSENT_WITHDRAWN).filter(
        object_id__in=consent_ids
    )
    target = _target(household)
    before = dict(Submission.objects.values_list("key", "kind"))

    remove_invitation(couple, **target)

    after = set(Submission.objects.values_list("key", flat=True))
    forgotten = {kind for key, kind in before.items() if key not in after}
    assert forgotten == set(DATA_KINDS)
    assert not Submission.objects.filter(kind=Submission.ANSWER, object_id=answer_id).exists()
    assert not Submission.objects.filter(kind__in=CONSENT_KINDS, object_id__in=consent_ids).exists()
    assert not Submission.objects.filter(key=registered).exists()
    assert (
        Submission.objects.filter(
            kind__in=(Submission.PAYMENT, Submission.PAYMENT_VOID), object_id=payment.pk
        ).count()
        == 2
    )
    assert Submission.objects.filter(
        key=target["submission"], kind=Submission.HOUSEHOLD_REMOVED
    ).exists()
    assert _dangling_data_ids() == []


def test_removing_a_person_forgets_only_their_consent_ids(seeded_with_answers):
    """FR-49, AD-20, DW-58: the household's answer id and the others' consent ids stay."""
    couple = make_admin(User.Role.COUPLE)
    marie = Guest.objects.get(name="Marie")
    filippa = Guest.objects.get(name="Filippa")
    household = marie.household
    _void_all(couple, household)
    registered = _register(couple, marie)
    withdrawn = uuid4()
    withdraw_consent(SYSTEM, household=household, guest_id=marie.pk, submission=withdrawn)
    kept = _register(couple, filippa)
    answer_id = household.answer.pk
    target = _target(household, marie)
    before = set(Submission.objects.values_list("key", flat=True))

    remove_invitation(couple, **target)

    after = set(Submission.objects.values_list("key", flat=True))
    assert before - after == {registered, withdrawn}
    assert Submission.objects.filter(key=kept, kind=Submission.CONSENT_REGISTERED).exists()
    assert Submission.objects.filter(kind=Submission.ANSWER, object_id=answer_id).exists()
    assert _dangling_data_ids() == []


def test_a_removed_persons_old_consent_ids_cannot_write_again(seeded_with_answers):
    """AD-20, NFR-1, DW-58: replaying a forgotten id after a removal writes nothing.

    The forgotten key is no longer recognised as a repeat. What stops the write
    is that the person is gone: both services look the guest up in the household
    and refuse. That is the trade-off DW-58 accepts, since the id can only point
    at data that no longer exists."""
    couple = make_admin(User.Role.COUPLE)
    marie = Guest.objects.get(name="Marie")
    household = marie.household
    _void_all(couple, household)
    registered = _register(couple, marie)
    withdrawn = uuid4()
    withdraw_consent(SYSTEM, household=household, guest_id=marie.pk, submission=withdrawn)
    marie_id = marie.pk
    remove_invitation(couple, **_target(household, marie))
    household.refresh_from_db()
    consents_before = Consent.objects.count()

    with pytest.raises(NotAllowed):
        withdraw_consent(SYSTEM, household=household, guest_id=marie_id, submission=withdrawn)
    with pytest.raises(InvalidConsent):
        register_consent(
            couple,
            household_id=household.pk,
            guest_id=marie_id,
            channel=Consent.PHONE,
            expected_latest_id=None,
            version=profile_version(household, list(household.guests.all())),
            revision=household.revision,
            submission=registered,
        )

    assert Consent.objects.count() == consents_before
    assert not Submission.objects.filter(key__in=[registered, withdrawn]).exists()


def test_a_new_consent_never_gets_the_id_of_a_removed_one(seeded_with_answers):
    """AD-20, DW-58: primary keys are not reused, so a kept id cannot reach later data."""
    couple = make_admin(User.Role.COUPLE)
    synne = Guest.objects.get(name="Synne")
    household = synne.household
    _register(couple, synne)
    highest = Consent.objects.order_by("-pk").first().pk
    assert Consent.objects.filter(pk=highest, guest__household=household).exists()
    remove_invitation(couple, **_target(household))

    fresh = create_household(couple, [NewGuest("Ny")])
    newcomer = fresh.guests.get()
    _register(couple, newcomer)

    assert newcomer.consents.get().pk > highest
