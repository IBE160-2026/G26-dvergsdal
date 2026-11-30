"""Consent recorded by the couple keeps its channel, version and attribution (FR-31)."""

from uuid import UUID

import pytest
from django.core import signing
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from tests.helpers import log_in_as, main_html
from wedding.models import Consent, Guest, Submission, User
from wedding.selectors import sent_answer
from wedding.services.consent import CONSENT_TEXT_VERSION

pytestmark = pytest.mark.django_db


def _url(guest):
    return reverse("dashboard:consent-register", args=[guest.household_id, guest.pk])


def _review(client, guest, channel="phone"):
    url = _url(guest)
    response = client.post(url, {"channel": channel})
    assert response.status_code == 200
    assert "Bekreft samtykke" in response.content.decode()
    return response


def test_couple_records_channel_actor_text_version_and_time(seeded_with_answers):
    guest = Guest.objects.get(name="Synne")
    client = log_in_as("testpar")
    review = _review(client, guest)
    before = timezone.now()
    response = client.post(_url(guest), {"confirmation": review.context["confirmation"]})

    event = guest.consents.latest("at", "pk")
    assert response.status_code == 302
    assert event.event == Consent.GIVEN
    assert event.channel == Consent.PHONE
    assert event.given_by_user == User.objects.get(username="testpar")
    assert event.given_by_name == "testpar"
    assert event.text_version == CONSENT_TEXT_VERSION
    assert event.at >= before
    assert sent_answer(guest.household).consent[guest.pk] is True
    allergies_page = client.get(f"/admin/husstand/{guest.household_id}/svar/allergier/")
    assert f'name="allergies_{guest.pk}"' in main_html(allergies_page.content.decode())
    payload = signing.loads(review.context["confirmation"], salt="dashboard.register-consent.v1")
    recorded = Submission.objects.get(key=UUID(payload["submission"]))
    assert recorded.kind == Submission.CONSENT_REGISTERED
    household_page = client.get(reverse("dashboard:household", args=[guest.household_id]))
    assert "Samtykke for Synne er registrert via Telefon" in household_page.content.decode()
    assert f"Registrer samtykke for {guest.name}" not in main_html(household_page.content.decode())


def test_registration_preserves_history_and_reconsents_after_withdrawal(seeded_with_answers):
    guest = Guest.objects.get(name="Synne")
    history_before = list(guest.consents.order_by("at", "pk").values_list("event", "channel"))
    client = log_in_as("testpar")
    review = _review(client, guest, "email")
    client.post(_url(guest), {"confirmation": review.context["confirmation"]})

    history_after = list(guest.consents.order_by("at", "pk").values_list("event", "channel"))

    assert history_after[:-1] == history_before
    assert history_after[-1] == (Consent.GIVEN, Consent.EMAIL)
    assert guest.consents.count() == len(history_before) + 1


def test_active_consent_cannot_be_registered_twice(seeded_with_answers):
    guest = Guest.objects.get(name="bestemor")
    client = log_in_as("testpar")
    before = guest.consents.count()
    review = _review(client, guest)
    response = client.post(_url(guest), {"confirmation": review.context["confirmation"]})

    assert response.status_code == 200
    assert "Samtykket er allerede aktivt" in response.content.decode()
    assert guest.consents.count() == before


def test_channel_must_be_selected_before_review(seeded_with_answers):
    guest = Guest.objects.get(name="Synne")
    client = log_in_as("testpar")
    initial = client.get(_url(guest))
    response = client.post(_url(guest), {"channel": ""})

    assert "Velg kanal" in initial.content.decode()
    assert response.status_code == 200
    assert not response.context["confirmation"]
    assert response.context["channel_form"].errors


def test_stale_confirmation_after_guest_profile_change_writes_nothing(seeded_with_answers):
    guest = Guest.objects.get(name="Synne")
    client = log_in_as("testpar")
    review = _review(client, guest)
    before = guest.consents.count()
    guest.phone = "000"
    guest.save(update_fields=["phone"])

    response = client.post(_url(guest), {"confirmation": review.context["confirmation"]})

    assert response.status_code == 200
    assert "har endret seg" in response.content.decode()
    assert guest.consents.count() == before


def test_helpers_cannot_record_consent(seeded_with_answers):
    guest = Guest.objects.get(name="Synne")

    assert log_in_as("testhjelper").get(_url(guest)).status_code == 403


def test_consent_registration_requires_csrf(seeded_with_answers):
    guest = Guest.objects.get(name="Synne")
    client = Client(enforce_csrf_checks=True)
    client.force_login(User.objects.get(username="testpar"))
    url = _url(guest)
    initial = client.get(url)
    selection = client.post(
        url,
        {"channel": "phone", "csrfmiddlewaretoken": client.cookies["csrftoken"].value},
    )
    assert initial.status_code == selection.status_code == 200
    review_confirmation = selection.context["confirmation"]

    assert client.post(url, {"confirmation": review_confirmation}).status_code == 403


def test_registration_confirmation_replay_is_idempotent(seeded_with_answers):
    guest = Guest.objects.get(name="Synne")
    client = log_in_as("testpar")
    url = _url(guest)
    review = _review(client, guest)
    confirmation = review.context["confirmation"]
    assert client.post(url, {"confirmation": confirmation}).status_code == 302
    first = guest.consents.latest("at", "pk").pk

    replay = client.post(url, {"confirmation": confirmation})

    assert replay.status_code == 302
    assert guest.consents.latest("at", "pk").pk == first
