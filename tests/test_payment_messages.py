"""Story 5.5 (FR-71): one effective payment message per household."""

from io import StringIO
from uuid import uuid4

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client
from django.urls import reverse

from tests.helpers import log_in_as, make_admin
from wedding.models import Guest, Household, Payment, Settings, Submission, User
from wedding.services.exceptions import InvalidPaymentMessage, NotAllowed
from wedding.services.households import NewGuest, create_household
from wedding.services.payment_messages import save_payment_message

pytestmark = pytest.mark.django_db


def _save(actor, household, message):
    save_payment_message(actor, household_id=household.pk, override=message, submission=uuid4())


def _post(client, edit, message, *, follow=False):
    key = client.get(edit).context["form"]["submission"].value()
    return client.post(edit, {"message": message, "submission": key}, follow=follow)


def test_the_default_is_derived_and_an_override_reaches_the_guest(client, seeded_with_answers):
    couple = log_in_as("testpar")
    guest = Guest.objects.get(name="Eva")
    household = guest.household
    detail = reverse("dashboard:household-payment", args=[household.pk])
    edit = reverse("dashboard:payment-message", args=[household.pk])
    guest_payment = f"/{guest.code}/svar/betal/"
    assert household.payment_message_override == ""
    page = couple.get(detail)
    assert "Bryllup Eva" in page.content.decode()
    assert f'href="{edit}"' in page.content.decode()
    assert couple.get(edit).context["form"]["message"].value() == "Bryllup Eva"

    saved = _post(couple, edit, "  Bryllup med Eva  ", follow=True)
    assert "Betalingsmeldingen er lagret." in saved.content.decode()
    household.refresh_from_db()
    assert household.payment_message_override == "Bryllup med Eva"
    assert "Bryllup med Eva" in couple.get(detail).content.decode()
    payer = client.get(guest_payment)
    assert 'data-copy="Bryllup med Eva"' in payer.content.decode()

    assert _post(couple, edit, "").status_code == 302
    household.refresh_from_db()
    assert household.payment_message_override == ""
    assert 'data-copy="Bryllup Eva"' in client.get(guest_payment).content.decode()


@pytest.mark.parametrize("conflict_kind", ["derived", "adjusted"])
def test_duplicate_warning_names_the_other_household_and_retains_input(conflict_kind):
    couple = make_admin(User.Role.COUPLE)
    eva = create_household(couple, [NewGuest("Eva")])
    kari = create_household(couple, [NewGuest("Kari"), NewGuest("Ola")])
    edit = reverse("dashboard:payment-message", args=[eva.pk])
    if conflict_kind == "adjusted":
        conflict = "En egen betalingsmelding"
        _save(couple, kari, conflict)
    else:
        conflict = "Bryllup Kari og Ola"
    client = Client()
    client.force_login(couple.user)

    response = _post(client, edit, conflict)

    assert response.status_code == 200
    html = response.content.decode()
    assert "brukes allerede av Kari og Ola" in html
    assert "Velg en annen betalingsmelding." in html
    assert 'aria-invalid="true"' in html
    assert response.context["form"]["message"].value() == conflict
    eva.refresh_from_db()
    assert eva.payment_message_override == ""


def test_create_household_checks_the_same_effective_message_and_writes_nothing():
    couple = make_admin(User.Role.COUPLE)
    existing = create_household(couple, [NewGuest("Kari")])
    with pytest.raises(InvalidPaymentMessage, match="brukes allerede av Kari"):
        create_household(couple, [NewGuest("Kari")])
    _save(couple, existing, "Bryllup Anders")
    with pytest.raises(InvalidPaymentMessage, match="brukes allerede av Kari"):
        create_household(couple, [NewGuest("Anders")])

    assert Household.objects.count() == Guest.objects.count() == 1


def test_clearing_checks_the_default_and_saving_a_default_does_not_store_it():
    couple = make_admin(User.Role.COUPLE)
    kari = create_household(couple, [NewGuest("Kari")])
    _save(couple, kari, "Bryllup Kari")
    kari.refresh_from_db()
    assert kari.payment_message_override == ""

    _save(couple, kari, "Kari A")
    other = create_household(couple, [NewGuest("Kari")])
    with pytest.raises(InvalidPaymentMessage, match="brukes allerede av Kari"):
        _save(couple, kari, "")

    kari.refresh_from_db()
    assert kari.payment_message_override == "Kari A"
    _save(couple, other, "Kari B")
    _save(couple, kari, "  ")
    kari.refresh_from_db()
    assert kari.payment_message_override == ""


def test_helper_sees_current_message_without_an_edit_action(seeded_with_answers):
    helper = log_in_as("testhjelper")
    household = Household.objects.get(guests__name="Eva")
    detail = reverse("dashboard:household-payment", args=[household.pk])
    edit = reverse("dashboard:payment-message", args=[household.pk])

    response = helper.get(detail)
    assert "Bryllup Eva" in response.content.decode()
    assert "Endre betalingsmeldingen" not in response.content.decode()
    assert "Bryllup Eva" in helper.get(edit).content.decode()
    assert helper.post(edit, {"message": "Skal ikke lagres"}).status_code == 403

    actor = make_admin(User.Role.HELPER, "test-helper")
    with pytest.raises(NotAllowed):
        _save(actor, household, "Skal ikke lagres")
    household.refresh_from_db()
    assert household.payment_message_override == ""


def test_edit_requires_login_and_csrf(seeded_with_answers):
    household = Household.objects.get(guests__name="Eva")
    edit = reverse("dashboard:payment-message", args=[household.pk])
    client = Client(enforce_csrf_checks=True)

    assert client.get(edit).status_code == 302
    assert client.login(username="testpar", password="bryllup-test-2028")
    assert client.post(edit, {"message": "Skal ikke lagres"}).status_code == 403
    household.refresh_from_db()
    assert household.payment_message_override == ""


def test_seed_rolls_back_a_conflicting_reset(seeded_with_answers):
    couple = make_admin(User.Role.COUPLE)
    sigmund = Household.objects.get(guests__name="Sigmund")
    _save(couple, sigmund, "Sigmunds testmelding")
    kept = create_household(couple, [NewGuest("Sigmund"), NewGuest("bestemor")])
    household_ids = list(Household.objects.values_list("pk", flat=True))
    payment_ids = list(Payment.objects.values_list("pk", flat=True))
    settings_before = list(Settings.objects.values())

    with pytest.raises(CommandError, match="brukes allerede av Sigmund og bestemor"):
        call_command("seed_testdata", stdout=StringIO())

    assert list(Household.objects.values_list("pk", flat=True)) == household_ids
    assert list(Payment.objects.values_list("pk", flat=True)) == payment_ids
    assert list(Settings.objects.values()) == settings_before
    assert Household.objects.filter(pk=kept.pk, is_test_data=False).exists()


def test_repeating_an_old_submission_does_not_revert_a_new_message():
    couple = make_admin(User.Role.COUPLE)
    household = create_household(couple, [NewGuest("Kari")])
    other = create_household(couple, [NewGuest("Eva")])
    key = uuid4()
    original = {"override": "Første melding", "submission": key}
    save_payment_message(couple, household_id=household.pk, **original)
    _save(couple, household, "En nyere melding")

    save_payment_message(couple, household_id=household.pk, **original)
    with pytest.raises(NotAllowed):
        save_payment_message(couple, household_id=other.pk, **original)

    household.refresh_from_db()
    assert household.payment_message_override == "En nyere melding"
    assert Submission.objects.filter(key=key, kind=Submission.PAYMENT_MESSAGE).count() == 1


def test_seed_cleans_edit_submissions_only_for_test_households(seeded_with_answers):
    couple = make_admin(User.Role.COUPLE)
    test_household = Household.objects.get(guests__name="Eva")
    real = create_household(couple, [NewGuest("Kari")])
    _save(couple, test_household, "Testmelding")
    _save(couple, real, "Karis betalingsmelding")
    surviving = Submission.objects.get(kind=Submission.PAYMENT_MESSAGE, object_id=real.pk)

    call_command("seed_testdata", stdout=StringIO())

    assert list(Submission.objects.filter(kind=Submission.PAYMENT_MESSAGE)) == [surviving]
    assert Household.objects.get(pk=real.pk).payment_message_override == "Karis betalingsmelding"
    assert Household.objects.get(guests__name="Eva").payment_message_override == ""
