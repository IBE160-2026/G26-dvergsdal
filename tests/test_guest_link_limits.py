"""Story 8.6: slow link-code guessing without locking out a real invitation."""

from unittest.mock import patch

import pytest
from django.core.cache import caches
from django.test import Client
from django.urls import reverse

from wedding.models import Guest

pytestmark = pytest.mark.django_db


@pytest.fixture
def clock(monkeypatch):
    now = [10_000]
    monkeypatch.setattr("wedding.services.rate_limits.time", lambda: now[0])

    def advance(seconds):
        now[0] += seconds

    return advance


def test_twenty_unknown_codes_delay_later_valid_code_but_allow_it(seeded, clock):
    caches["rate_limits"].clear()
    client = Client()
    for index in range(20):
        code = f"{index:022d}"
        response = client.get(f"/{code}/", REMOTE_ADDR="192.0.2.90")
        assert response.status_code == 404

    code = Guest.objects.order_by("pk").first().code
    with patch("config.middleware.sleep") as delay:
        response = client.get(
            reverse("guests:front_page", args=[code]),
            REMOTE_ADDR="192.0.2.90",
            HTTP_X_FORWARDED_FOR="198.51.100.1",
        )
        unknown = client.get("/aaaaaaaaaaaaaaaaaaaaaa/", REMOTE_ADDR="192.0.2.90")
    assert response.status_code == 200
    assert unknown.status_code == 404
    assert delay.call_count == 2
    delay.assert_called_with(1)


def test_other_address_is_not_delayed(seeded, clock):
    caches["rate_limits"].clear()
    client = Client()
    for index in range(20):
        client.get(f"/{index:022d}/", REMOTE_ADDR="192.0.2.91")

    valid_code = Guest.objects.order_by("pk").first().code
    with patch("config.middleware.sleep") as delay:
        response = client.get(
            reverse("guests:front_page", args=[valid_code]), REMOTE_ADDR="192.0.2.92"
        )
    assert response.status_code == 200
    delay.assert_not_called()


def test_the_delay_expires_after_fifteen_minutes(seeded, clock):
    caches["rate_limits"].clear()
    client = Client()
    for index in range(20):
        client.get(f"/{index:022d}/", REMOTE_ADDR="192.0.2.93")
    clock(900)

    valid_code = Guest.objects.order_by("pk").first().code
    with patch("config.middleware.sleep") as delay:
        response = client.get(
            reverse("guests:front_page", args=[valid_code]), REMOTE_ADDR="192.0.2.93"
        )
    assert response.status_code == 200
    delay.assert_not_called()


@pytest.mark.parametrize(
    ("remote_addr", "shape"),
    [
        ("", "empty"),
        ("198.51.100.7, 203.0.113.5", "not a plain IP address"),
        ("198.51.100.7:443", "not a plain IP address"),
    ],
)
def test_production_without_a_client_address_warns_without_the_value(
    settings, caplog, remote_addr, shape
):
    """DW-108: the address limits are off, and the log says so (never the raw value)."""
    settings.IS_PRODUCTION = True
    caplog.set_level("WARNING", logger="wedding.rate_limits")
    Client().get("/robots.txt", REMOTE_ADDR=remote_addr)
    [record] = [r for r in caplog.records if "no client address" in r.getMessage()]
    assert record.getMessage() == (
        f"Rate limit has no client address ({shape}): address limits are off"
    )
    assert record.budget_key == "no-address"
    for part in ("198.51.100.7", "203.0.113.5"):
        assert part not in caplog.text


@pytest.mark.parametrize(
    ("production", "remote_addr"),
    [(True, "192.0.2.4"), (True, "2001:db8::1"), (False, ""), (False, "ikke en adresse")],
)
def test_no_address_warning_with_an_address_or_outside_production(
    settings, caplog, production, remote_addr
):
    settings.IS_PRODUCTION = production
    caplog.set_level("WARNING", logger="wedding.rate_limits")
    Client().get("/robots.txt", REMOTE_ADDR=remote_addr)
    assert "no client address" not in caplog.text
