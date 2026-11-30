"""The shared limiter and admin POST flow on the migrated database (Story 6.6)."""

from unittest.mock import patch

import pytest
from django.test import Client
from django.urls import reverse

from dashboard.forms import LOGIN_FAILED
from dashboard.login_limits import THROTTLED_TEXT
from tests.helpers import PASSWORD, page_text
from wedding.services.rate_limits import Limit, finish_attempt, reserve_attempt

pytestmark = pytest.mark.django_db


@pytest.fixture
def clock(monkeypatch):
    elapsed = [10_000]
    monkeypatch.setattr("wedding.services.rate_limits.time", lambda: elapsed[0])

    def advance(seconds):
        elapsed[0] += seconds

    return advance


def _post(client, username, password="incorrect", address="192.0.2.1", **headers):
    return client.post(
        reverse("dashboard:login"),
        {"username": username, "password": password},
        REMOTE_ADDR=address,
        **headers,
    )


def _text(response):
    return page_text(response.content.decode())


def test_fifth_failure_locks_username_across_addresses_and_expires(
    client, seeded_with_answers, clock
):
    for i in range(1, 6):
        denied = _post(client, "testpar", address=f"192.0.2.{i}")
        assert denied.status_code == 200
        assert LOGIN_FAILED in _text(denied)

    with patch("django.contrib.auth.forms.authenticate") as authenticate:
        response = _post(client, "testpar", PASSWORD, address="192.0.2.200")
        authenticate.assert_not_called()
    assert response.status_code == 429
    assert response["Retry-After"] == "900"
    assert "no-store" in response["Cache-Control"]
    assert THROTTLED_TEXT in _text(response)
    assert 'value="testpar"' in response.content.decode()
    assert PASSWORD not in response.content.decode()

    clock(899)
    response = _post(client, "TESTPAR", address="192.0.2.201")
    assert response.status_code == 429
    assert response["Retry-After"] == "1"

    clock(1)
    response = _post(client, "testpar", PASSWORD, address="192.0.2.201")
    assert response.status_code == 302
    assert response["Location"] == reverse("dashboard:home")


def test_address_blocks_twenty_failures_even_when_forwarded_header_changes(
    client, seeded_with_answers, clock
):
    for i in range(1, 21):
        denied = _post(client, f"missing{i}", HTTP_X_FORWARDED_FOR=f"198.51.100.{i}")
        assert denied.status_code == 200
        assert LOGIN_FAILED in _text(denied)

    response = _post(client, "testpar", PASSWORD, HTTP_X_FORWARDED_FOR="198.51.100.200")
    assert response.status_code == 429
    assert response["Retry-After"] == "900"
    assert THROTTLED_TEXT in _text(response)
    assert _post(Client(), "testpar", PASSWORD, address="192.0.2.200").status_code == 302
    clock(900)
    assert _post(client, "testpar", PASSWORD).status_code == 302


def test_window_is_rolling_and_a_refusal_does_not_extend_the_lock(clock):
    limit = Limit("shared-test", "some identity", 2)
    attempt, _ = reserve_attempt((limit,))
    finish_attempt(attempt, failed=True)
    clock(899)
    attempt, _ = reserve_attempt((limit,))
    finish_attempt(attempt, failed=False)
    clock(1)
    attempt, _ = reserve_attempt((limit,))
    finish_attempt(attempt, failed=True)
    attempt, _ = reserve_attempt((limit,))
    finish_attempt(attempt, failed=True)

    assert reserve_attempt((limit,)) == (None, 900)
    clock(899)
    assert reserve_attempt((limit,)) == (None, 1)
    clock(1)
    attempt, retry = reserve_attempt((limit,))
    assert attempt is not None
    assert retry == 0


def test_pending_attempts_share_slots_and_success_releases_the_reservation(clock):
    limit = Limit("shared-test", "some identity", 2)
    first, _ = reserve_attempt((limit,))
    second, _ = reserve_attempt((limit,))
    assert first is not None
    assert second is not None
    assert reserve_attempt((limit,)) == (None, 1)

    finish_attempt(first, failed=False)
    third, _ = reserve_attempt((limit,))
    assert third is not None
    finish_attempt(second, failed=True)
    finish_attempt(third, failed=True)
    assert reserve_attempt((limit,)) == (None, 900)


def test_one_attempt_cannot_be_counted_twice_or_leak_a_plain_text_identifier(clock):
    identity = "someone@private.invalid"
    limit = Limit("scope-a", identity, 2)
    attempt, _ = reserve_attempt((limit,))
    assert attempt is not None
    key, _ = attempt.limits[0]
    assert identity not in key
    assert key != Limit("scope-b", identity, 2)._key()

    finish_attempt(attempt, failed=True)
    finish_attempt(attempt, failed=True)
    available, _ = reserve_attempt((limit,))
    assert available is not None
