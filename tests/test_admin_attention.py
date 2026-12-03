"""Story 6.2: attention panel, persistence and read-only access through HTTP."""

import re
from dataclasses import replace
from datetime import timedelta
from uuid import uuid4

import pytest
from django.urls import reverse
from django.utils import timezone

from tests.helpers import log_in_as, log_in_as_new_couple, page_text
from wedding.actors import AdminActor
from wedding.models import AttentionMark, Guest, Settings, User
from wedding.rules.attention import PAYMENT_MISMATCH
from wedding.rules.households import NOT_ANSWERED
from wedding.services.households import NewGuest, profile_version, update_household
from wedding.services.moves import move_guest
from wedding.services.settings import SettingsValues, update_settings

pytestmark = pytest.mark.django_db


def _items(response):
    return response.context["attention_rows"]


def test_overview_shows_two_items_then_offers_the_full_list(seeded_with_answers):
    client = log_in_as("testpar")
    overview = client.get(reverse("dashboard:home"))
    row, refund = _items(overview)
    assert row.kind == PAYMENT_MISMATCH
    assert row.name.startswith("Jonas")
    assert refund.name == "Eva"
    assert refund.amount == 260
    assert overview.context["attention_count"] > 2

    full = client.get(reverse("dashboard:home"), {"oppfolging": "alle"})
    assert len(_items(full)) == overview.context["attention_count"]
    assert any(row.name.startswith("Mona") for row in _items(full))
    assert any(row.kind == "missing_allergy" for row in _items(full))


def test_mark_can_be_undone_on_the_same_page_or_from_handled_items(seeded_with_answers):
    client = log_in_as("testpar")
    home = reverse("dashboard:home")
    action = reverse("dashboard:attention-change")
    handled = reverse("dashboard:attention-handled")
    original = _items(client.get(home))[0]
    marked = client.post(action, {"item": original.token}, follow=True)
    row = _items(marked)[0]
    assert row.key == original.key
    assert row.just_handled
    assert "Merket som håndtert." in page_text(marked.content.decode())
    assert re.search(r"<button[^>]*autofocus[^>]*>\s*Angre", marked.content.decode())
    assert original.key not in {row.key for row in _items(client.get(home))}
    assert _items(client.get(handled))[0].key == original.key

    restored = client.post(action, {"item": row.token}, follow=True)
    assert _items(restored)[0].key == original.key
    assert not AttentionMark.objects.exists()


def test_fragment_supports_in_place_undo_and_helper_cannot_post(seeded_with_answers):
    client = log_in_as("testpar")
    helper = log_in_as("testhjelper")
    action = reverse("dashboard:attention-change")
    home = reverse("dashboard:home")
    row = _items(client.get(home))[0]
    assert "Merk som håndtert" not in helper.get(home).content.decode()
    assert helper.post(action, {"item": row.token}).status_code == 403
    assert not AttentionMark.objects.exists()

    fragment = client.post(action, {"item": row.token}, headers={"X-Attention-Fragment": "1"})
    assert fragment.status_code == 200
    assert fragment.templates[0].name == "dashboard/overview/_attention_panel.html"
    assert _items(fragment)[0].just_handled
    assert client.post(action, {"item": "bad-token"}).status_code == 403


def test_empty_attention_panel_still_links_to_handled_items(local_env):
    response = log_in_as_new_couple().get(reverse("dashboard:home"))
    text = page_text(response.content.decode())
    assert "Ingenting trenger oppfølging nå" in text
    assert "Vis håndterte" in text


def test_adding_an_unanswered_guest_adds_an_attention_item(seeded_with_answers):
    client = log_in_as("testpar")
    home = reverse("dashboard:home") + "?oppfolging=alle"
    household = Guest.objects.get(name="Arild").household
    key = f"{NOT_ANSWERED}-{household.pk}"
    assert key not in {row.key for row in _items(client.get(home))}

    members = list(household.guests.all())
    update_household(
        AdminActor(User.objects.get(username="testpar")),
        household_id=household.pk,
        guests=[
            *(NewGuest(member.name, member.phone, member.email) for member in members),
            NewGuest("Ny gjest"),
        ],
        version=profile_version(household, members),
        submission=uuid4(),
    )

    row = next(row for row in _items(client.get(home)) if row.key == key)
    assert row.label == "Ikke svart"
    assert row.detail_url == reverse("dashboard:household", args=[household.pk])


def test_only_a_real_price_change_reopens_a_handled_refund(seeded_with_answers, monkeypatch):
    client = log_in_as("testpar")
    home = reverse("dashboard:home") + "?oppfolging=alle"

    def eva_refund():
        return next(
            (
                row
                for row in _items(client.get(home))
                if row.kind == "refund_owed" and row.name == "Eva"
            ),
            None,
        )

    refund = eva_refund()
    assert refund.amount == 260
    client.post(
        reverse("dashboard:attention-change"), {"item": refund.token, "show_all": "1"}, follow=True
    )
    assert eva_refund() is None

    actor = AdminActor(User.objects.get(username="testpar"))
    current = Settings.objects.get()
    values = SettingsValues(
        **{field: getattr(current, field) for field in SettingsValues.__dataclass_fields__}
    )
    changed_at = AttentionMark.objects.get().handled_at + timedelta(seconds=1)
    monkeypatch.setattr("wedding.services.settings.timezone.now", lambda: changed_at)
    contact_only = replace(values, contact_1_name="Nytt kontaktnavn")
    saved = update_settings(actor, contact_only, submission=uuid4())
    assert saved.prices_changed_at == current.prices_changed_at
    assert eva_refund() is None

    cheaper_cabin = replace(contact_only, price_cabin_weekend=values.price_cabin_weekend - 100)
    saved = update_settings(actor, cheaper_cabin, submission=uuid4())
    assert saved.prices_changed_at == changed_at
    assert eva_refund().amount == 360


def _move(guest_name, destination, moved_at, monkeypatch):
    guest = Guest.objects.get(name=guest_name)
    source = guest.household
    destination.refresh_from_db()
    monkeypatch.setattr("wedding.services.moves.timezone.now", lambda: moved_at)
    move_guest(
        AdminActor(User.objects.get(username="testpar")),
        source_household_id=source.pk,
        target_household_id=destination.pk,
        guest_id=guest.pk,
        source_version=profile_version(source, list(source.guests.all())),
        target_version=profile_version(destination, list(destination.guests.all())),
        source_revision=source.revision,
        target_revision=destination.revision,
        submission=uuid4(),
    )


def _mark(client, home, key):
    row = next(row for row in _items(client.get(home)) if row.key == key)
    client.post(
        reverse("dashboard:attention-change"), {"item": row.token, "show_all": "1"}, follow=True
    )
    assert key not in {row.key for row in _items(client.get(home))}
    return AttentionMark.objects.get(household_id=int(key.rsplit("-", 1)[1])).handled_at


def test_a_move_into_a_handled_unanswered_household_reopens_it(seeded_with_answers, monkeypatch):
    client = log_in_as("testpar")
    home = reverse("dashboard:home") + "?oppfolging=alle"
    destination = Guest.objects.get(name="Mona").household
    key = f"{NOT_ANSWERED}-{destination.pk}"
    handled_at = _mark(client, home, key)

    _move("Hilde", destination, handled_at + timedelta(seconds=1), monkeypatch)

    row = next(row for row in _items(client.get(home)) if row.key == key)
    assert row.label == "Ikke svart"
    assert key not in {
        row.key for row in _items(client.get(reverse("dashboard:attention-handled")))
    }


def test_a_move_before_the_mark_or_out_of_a_household_keeps_it_handled(
    seeded_with_answers, monkeypatch
):
    client = log_in_as("testpar")
    home = reverse("dashboard:home") + "?oppfolging=alle"
    mona_household = Guest.objects.get(name="Mona").household
    tor_household = Guest.objects.get(name="Tor").household
    key = f"{NOT_ANSWERED}-{mona_household.pk}"
    _move("Hilde", mona_household, timezone.now() - timedelta(hours=1), monkeypatch)
    monkeypatch.undo()
    handled_at = _mark(client, home, key)

    # Moving Mona out (into Tor's answered household) gives her old household no new event.
    _move("Mona", tor_household, handled_at + timedelta(seconds=1), monkeypatch)

    assert key not in {row.key for row in _items(client.get(home))}
    assert f"{NOT_ANSWERED}-{tor_household.pk}" in {row.key for row in _items(client.get(home))}
