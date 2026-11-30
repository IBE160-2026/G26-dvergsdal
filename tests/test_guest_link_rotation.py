"""Couple-only link rotation, retired-link privacy and isolation (FR-53)."""

from unittest.mock import patch

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from tests.helpers import log_in_as, main_html
from wedding.actors import SYSTEM
from wedding.models import (
    Allergy,
    Consent,
    DeactivatedGuestLink,
    Guest,
    PersonAnswer,
    Submission,
    User,
)
from wedding.services.households import NewGuest, create_household

pytestmark = pytest.mark.django_db


def _rotation_url(guest):
    return reverse("dashboard:guest-link-rotate", args=[guest.household_id, guest.pk])


def test_couple_can_rotate_one_guest_link_and_old_link_is_private(seeded_with_answers):
    guest = Guest.objects.get(name="bestemor")
    household_guest_ids = set(guest.household.guests.values_list("pk", flat=True))
    other_codes = dict(guest.household.guests.exclude(pk=guest.pk).values_list("pk", "code"))
    old_code = guest.code
    answers_before = list(PersonAnswer.objects.filter(guest_id__in=household_guest_ids).values())
    allergies_before = list(Allergy.objects.filter(guest_id__in=household_guest_ids).values())
    consents_before = list(Consent.objects.filter(guest_id__in=household_guest_ids).values())
    client = log_in_as("testpar")
    review = client.get(_rotation_url(guest))

    assert review.status_code == 200
    assert "bestemor" in review.content.decode()
    assert "De andre i husstanden beholder sine" in review.content.decode()
    assert "confirmation" in review.context
    changed = client.post(_rotation_url(guest), {"confirmation": review.context["confirmation"]})

    guest.refresh_from_db()
    assert changed.status_code == 302
    assert guest.code != old_code
    assert DeactivatedGuestLink.objects.get(code=old_code).guest_id == guest.pk
    assert set(guest.household.guests.exclude(pk=guest.pk).values_list("pk", flat=True)) == set(
        other_codes
    )
    assert (
        dict(guest.household.guests.exclude(pk=guest.pk).values_list("pk", "code")) == other_codes
    )
    assert (
        list(PersonAnswer.objects.filter(guest_id__in=household_guest_ids).values())
        == answers_before
    )
    assert (
        list(Allergy.objects.filter(guest_id__in=household_guest_ids).values()) == allergies_before
    )
    assert (
        list(Consent.objects.filter(guest_id__in=household_guest_ids).values()) == consents_before
    )

    old_page = client.get(f"/{old_code}/")
    unknown_page = client.get("/aaaaaaaaaaaaaaaaaaaaaa/")
    assert old_page.status_code == unknown_page.status_code == 404
    assert old_code not in old_page.content.decode()
    assert "bestemor" not in old_page.content.decode()
    assert main_html(old_page.content.decode()) == main_html(unknown_page.content.decode())
    assert "Ny lenke til bestemor er laget" in client.get(changed["Location"]).content.decode()


def test_a_retired_code_is_never_used_as_a_replacement(seeded_with_answers):
    guest = Guest.objects.get(name="bestemor")
    review = log_in_as("testpar").get(_rotation_url(guest))
    with patch("wedding.links.new_code", side_effect=[guest.code, "z" * 22]) as create:
        response = log_in_as("testpar").post(
            _rotation_url(guest), {"confirmation": review.context["confirmation"]}
        )

    guest.refresh_from_db()
    assert response.status_code == 302
    assert guest.code == "z" * 22
    assert create.call_count == 2


def test_new_households_never_receive_a_retired_code(seeded_with_answers):
    retired = "x" * 22
    DeactivatedGuestLink.objects.create(code=retired, deactivated_at=timezone.now())
    with patch("wedding.links.new_code", side_effect=[retired, "y" * 22]) as create:
        household = create_household(SYSTEM, [NewGuest("Nytt navn")])

    assert household.guests.get().code == "y" * 22
    assert create.call_count == 2


def test_rotation_confirmation_is_stale_after_guest_profile_changes(seeded_with_answers):
    guest = Guest.objects.get(name="bestemor")
    old_code = guest.code
    client = log_in_as("testpar")
    review = client.get(_rotation_url(guest))
    guest.name = "Bestemor oppdatert"
    guest.save(update_fields=["name"])

    response = client.post(_rotation_url(guest), {"confirmation": review.context["confirmation"]})

    guest.refresh_from_db()
    assert response.status_code == 200
    assert "Husstanden har endret seg" in response.content.decode()
    assert guest.code == old_code
    assert not DeactivatedGuestLink.objects.filter(code=old_code).exists()


def test_helpers_cannot_open_rotation_confirmation(seeded_with_answers):
    guest = Guest.objects.get(name="bestemor")

    assert log_in_as("testhjelper").get(_rotation_url(guest)).status_code == 403


def test_rotation_confirmation_requires_csrf(seeded_with_answers):
    guest = Guest.objects.get(name="bestemor")
    client = Client(enforce_csrf_checks=True)
    client.force_login(User.objects.get(username="testpar"))
    url = _rotation_url(guest)
    review = client.get(url)

    assert client.post(url, {"confirmation": review.context["confirmation"]}).status_code == 403


def test_successful_rotation_submission_is_idempotent(seeded_with_answers):
    guest = Guest.objects.get(name="bestemor")
    old_code = guest.code
    client = log_in_as("testpar")
    url = _rotation_url(guest)
    review = client.get(url)
    data = {"confirmation": review.context["confirmation"]}
    assert client.post(url, data).status_code == 302
    guest.refresh_from_db()
    rotated_code = guest.code

    replay = client.post(url, data)
    guest.refresh_from_db()

    assert replay.status_code == 302
    assert guest.code == rotated_code
    assert DeactivatedGuestLink.objects.filter(code=old_code).count() == 1
    assert (
        Submission.objects.filter(kind=Submission.GUEST_LINK_ROTATED, object_id=guest.pk).count()
        == 1
    )
