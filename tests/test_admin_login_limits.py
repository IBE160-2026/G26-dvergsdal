"""The shared limiter and admin POST flow on the migrated database (Story 6.6 and its
follow-up: a full store or a lost write refuses, and failed logins are logged)."""

import logging
import threading
import time
from unittest.mock import patch

import psycopg
import pytest
from django.core.cache import caches
from django.db import OperationalError, ProgrammingError, connection, transaction
from django.test import Client
from django.urls import reverse

from config.logging_filters import LogBudget
from dashboard.forms import LOGIN_FAILED
from dashboard.login_limits import THROTTLED_TEXT, UNAVAILABLE_TEXT
from tests.helpers import PASSWORD, page_text
from wedding.models import Guest
from wedding.services.rate_limits import (
    UNAVAILABLE_RETRY_SECONDS,
    Limit,
    LimiterUnavailable,
    begin_link_request,
    end_link_request,
    finish_attempt,
    is_blocked,
    lock_key,
    record_unknown_link_code,
    reserve_attempt,
    reserve_attempt_or_raise,
)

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


def test_address_blocks_twenty_failures_even_when_forwarded_headers_change(
    client, seeded_with_answers, clock
):
    for i in range(1, 21):
        denied = _post(
            client,
            f"missing{i}",
            HTTP_X_FORWARDED_FOR=f"198.51.100.{i}",
            HTTP_X_REAL_IP=f"203.0.113.{i}",
        )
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


# Story 6.6 follow-up: the limiter refuses rather than forgets, and failed logins
# are logged without a name, an address or a password.


@pytest.fixture
def small_store(settings):
    """A store of twelve rows, so each scope's share is three (MAX_ENTRIES // 4)."""
    rate_limits = settings.CACHES["rate_limits"]
    options = {**rate_limits["OPTIONS"], "MAX_ENTRIES": 12}
    settings.CACHES = {**settings.CACHES, "rate_limits": {**rate_limits, "OPTIONS": options}}
    caches["rate_limits"].clear()
    yield
    caches["rate_limits"].clear()


def _rows():
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM wedding_rate_limits")
        return cursor.fetchone()[0]


def _expire_rows(pattern="%"):
    with connection.cursor() as cursor:
        cursor.execute(
            "UPDATE wedding_rate_limits SET expires = %s WHERE cache_key LIKE %s",
            ["2000-01-01 00:00:00", pattern],
        )


def _fill(scope, names, threshold=5):
    for name in names:
        attempt, _ = reserve_attempt((Limit(scope, name, threshold),))
        finish_attempt(attempt, failed=True)


def test_a_full_scope_refuses_new_rows_and_keeps_every_lock(small_store, clock, caplog):
    locked = Limit("capacity-test", "locked", 1)
    _fill("capacity-test", ["locked"], threshold=1)
    _fill("capacity-test", ["second", "third"])
    assert _rows() == 3

    with caplog.at_level(logging.ERROR, logger="wedding.rate_limits"):
        assert reserve_attempt((Limit("capacity-test", "fourth", 5),)) == (
            None,
            UNAVAILABLE_RETRY_SECONDS,
        )
    assert "Rate limit store is full for capacity-test" in caplog.text
    assert reserve_attempt((locked,)) == (None, 900)
    assert is_blocked(Limit("capacity-test", "fourth", 5))
    assert not is_blocked(Limit("other-scope", "fourth", 5))

    tracked, retry = reserve_attempt((Limit("capacity-test", "second", 5),))
    assert tracked is not None
    assert retry == 0
    other, _ = reserve_attempt((Limit("other-scope", "fourth", 5),))
    assert other is not None


def test_expired_rows_free_the_scope_and_the_cull_never_removes_a_live_lock(small_store, clock):
    _fill("capacity-test", ["one", "two", "three"])
    _expire_rows()
    _fill("capacity-test", ["locked"], threshold=1)
    for i in range(12):
        caches["rate_limits"].set(f"expired-{i}", 1, 60)
    _expire_rows("%expired-%")
    assert _rows() > 12

    # Writing past MAX_ENTRIES makes Django cull: only the expired rows go.
    _fill("other-scope", ["a", "b"])
    assert _rows() <= 12
    assert reserve_attempt((Limit("capacity-test", "locked", 1),)) == (None, 900)


def test_spraying_link_codes_never_fills_the_admin_logins_share(
    small_store, client, seeded_with_answers, clock
):
    for i in range(10):
        Client().get(f"/{i:022d}/", REMOTE_ADDR=f"2001:db8:{i}::1")
    response = _post(client, "testpar", PASSWORD, address="2001:db8:ffff::1")
    assert response.status_code == 302


def test_a_full_admin_share_refuses_the_login_and_logs_it(
    small_store, client, seeded_with_answers, clock, caplog
):
    for i in range(3):
        _post(Client(), f"missing{i}", address=f"192.0.2.{i}")
    with caplog.at_level(logging.WARNING):
        response = _post(client, "testpar", PASSWORD, address="192.0.2.99")
    assert response.status_code == 429
    assert response["Retry-After"] == str(UNAVAILABLE_RETRY_SECONDS)
    assert THROTTLED_TEXT in _text(response)
    assert "Rate limit store is full for admin-login-name" in caplog.text
    assert f" retry_after={UNAVAILABLE_RETRY_SECONDS}" in caplog.text


def test_an_ipv6_network_counts_as_one_address(client, seeded_with_answers, clock):
    for i in range(1, 21):
        _post(client, f"missing{i}", address=f"2001:db8:1:2::{i:x}")
    response = _post(client, "testpar", PASSWORD, address="2001:db8:1:2:ffff::9")
    assert response.status_code == 429
    assert _post(client, "testpar", PASSWORD, address="2001:db8:1:3::9").status_code == 302


def test_a_reservation_that_is_not_stored_is_refused(clock, caplog):
    limit = Limit("lost-write", "someone", 5)
    with (
        patch.object(type(caches["rate_limits"]), "set", lambda *args, **kwargs: None),
        caplog.at_level(logging.ERROR, logger="wedding.rate_limits"),
    ):
        assert reserve_attempt((limit,)) == (None, UNAVAILABLE_RETRY_SECONDS)
    assert "reservation was not stored" in caplog.text
    assert caches["rate_limits"].get(limit._key()) is None


def test_a_lost_failure_is_logged(clock, caplog):
    attempt, _ = reserve_attempt((Limit("lost-write", "someone", 5),))
    with (
        patch.object(type(caches["rate_limits"]), "set", lambda *args, **kwargs: None),
        caplog.at_level(logging.ERROR, logger="wedding.rate_limits"),
    ):
        finish_attempt(attempt, failed=True)
    assert "result was not stored" in caplog.text


def _failing_database(driver_error, django_error=OperationalError):
    """Raise as Django does: its own error, caused by psycopg's (`raise ... from`)."""

    def fail(*args, **kwargs):
        raise django_error(str(driver_error)) from driver_error

    return fail


def test_a_database_error_refuses_the_login_and_logs_the_real_cause(
    client, seeded_with_answers, clock, caplog
):
    # Hosting follow-up 2026-12-04: on Vercel a failed database call was logged
    # as a lock timeout, which hid the real cause of a 429 on the first attempt.
    # libpq puts the reason on the second line.
    failing = _failing_database(
        psycopg.OperationalError(
            'connection failed: connection to server at "db.example", port 5432 failed\n'
            "FATAL: too many connections"
        )
    )
    with (
        patch("wedding.services.rate_limits._serialise", failing),
        caplog.at_level(logging.WARNING),
    ):
        response = _post(client, "testpar", PASSWORD)
    # DW-107: nobody tried too often, so the page says the login is down, with 503.
    assert response.status_code == 503
    assert response["Retry-After"] == str(UNAVAILABLE_RETRY_SECONDS)
    assert "no-store" in response["Cache-Control"]
    assert UNAVAILABLE_TEXT in _text(response)
    assert THROTTLED_TEXT not in _text(response)
    assert 'value="testpar"' in response.content.decode()
    assert PASSWORD not in response.content.decode()
    assert f" retry_after={UNAVAILABLE_RETRY_SECONDS} reason=unavailable" in caplog.text
    assert "192.0.2.1" not in caplog.text
    assert "lock was not granted" not in caplog.text
    assert (
        "Rate limit database error (OperationalError, sqlstate=-): connection failed: "
        'connection to server at "db.example", port 5432 failed | '
        "FATAL: too many connections; attempt refused"
    ) in caplog.text
    assert "testpar" not in caplog.text


def test_a_database_error_with_a_sqlstate_names_it(clock, caplog):
    failing = _failing_database(psycopg.errors.TooManyConnections("too many connections"))
    with (
        patch("wedding.services.rate_limits._serialise", failing),
        caplog.at_level(logging.ERROR, logger="wedding.rate_limits"),
    ):
        assert reserve_attempt((Limit("db-test", "someone", 5),)) == (
            None,
            UNAVAILABLE_RETRY_SECONDS,
        )
    assert caplog.messages == [
        "Rate limit database error (TooManyConnections, sqlstate=53300): "
        "too many connections; attempt refused"
    ]


def test_a_missing_table_is_refused_too_not_a_server_error(clock, caplog):
    # psycopg raises a missing table as ProgrammingError, not OperationalError.
    failing = _failing_database(
        psycopg.errors.UndefinedTable('relation "wedding_rate_limits" does not exist'),
        ProgrammingError,
    )
    with (
        patch("wedding.services.rate_limits._serialise", failing),
        caplog.at_level(logging.ERROR, logger="wedding.rate_limits"),
    ):
        assert reserve_attempt((Limit("db-test", "someone", 5),)) == (
            None,
            UNAVAILABLE_RETRY_SECONDS,
        )
    assert "(UndefinedTable, sqlstate=42P01)" in caplog.text


def test_only_a_lock_timeout_is_logged_as_a_lock_not_granted(clock, caplog):
    failing = _failing_database(
        psycopg.errors.LockNotAvailable("canceling statement due to lock timeout")
    )
    with (
        patch("wedding.services.rate_limits._serialise", failing),
        caplog.at_level(logging.ERROR, logger="wedding.rate_limits"),
    ):
        refused = reserve_attempt((Limit("lock-test", "someone", 5),))
    assert refused == (None, UNAVAILABLE_RETRY_SECONDS)
    assert caplog.messages == [
        "Rate limit lock was not granted in time (sqlstate=55P03); attempt refused"
    ]


@pytest.mark.parametrize(
    "driver_error",
    [
        psycopg.errors.LockNotAvailable("canceling statement due to lock timeout"),
        psycopg.errors.DeadlockDetected("deadlock detected"),
        psycopg.errors.SerializationFailure("could not serialize access"),
    ],
    ids=["lock-timeout", "deadlock", "serialisation"],
)
def test_contention_is_a_plain_refusal_not_unavailable(clock, driver_error):
    """DW-107: other limiter transactions in the way look like many attempts."""
    with patch("wedding.services.rate_limits._serialise", _failing_database(driver_error)):
        assert reserve_attempt_or_raise((Limit("db-test", "someone", 5),)) == (
            None,
            UNAVAILABLE_RETRY_SECONDS,
        )


@pytest.mark.parametrize(
    ("driver_error", "django_error"),
    [
        (psycopg.OperationalError("server closed the connection"), OperationalError),
        (psycopg.errors.UndefinedTable('relation "x" does not exist'), ProgrammingError),
    ],
    ids=["connection", "missing-table"],
)
def test_a_database_that_is_down_raises_unavailable_for_the_login(
    clock, driver_error, django_error
):
    """DW-107: any other database error raises `LimiterUnavailable`, caused by
    it, while `reserve_attempt` (the guest-link counter) still just refuses."""
    limits = (Limit("db-test", "someone", 5),)
    with patch(
        "wedding.services.rate_limits._serialise", _failing_database(driver_error, django_error)
    ):
        with pytest.raises(LimiterUnavailable) as raised:
            reserve_attempt_or_raise(limits)
        assert isinstance(raised.value.__cause__, django_error)
        assert reserve_attempt(limits) == (None, UNAVAILABLE_RETRY_SECONDS)


def test_a_database_that_is_down_never_breaks_a_guest_link(clock):
    """The guest-link counter keeps refusing quietly (DW-107 changes only the login)."""
    failing = _failing_database(psycopg.OperationalError("server closed the connection"))
    token = begin_link_request("192.0.2.5")
    try:
        with patch("wedding.services.rate_limits._serialise", failing):
            record_unknown_link_code("unknown-code")
    finally:
        end_link_request(token)


def test_a_lock_timeout_still_refuses_the_login_as_too_many_attempts(
    client, seeded_with_answers, clock, caplog
):
    failing = _failing_database(
        psycopg.errors.LockNotAvailable("canceling statement due to lock timeout")
    )
    with (
        patch("wedding.services.rate_limits._serialise", failing),
        caplog.at_level(logging.WARNING),
    ):
        response = _post(client, "testpar", PASSWORD)
    assert response.status_code == 429
    assert response["Retry-After"] == str(UNAVAILABLE_RETRY_SECONDS)
    assert THROTTLED_TEXT in _text(response)
    assert UNAVAILABLE_TEXT not in _text(response)
    assert f" retry_after={UNAVAILABLE_RETRY_SECONDS}" in caplog.text
    assert "reason=unavailable" not in caplog.text


def test_a_lost_write_still_refuses_the_login_as_too_many_attempts(
    client, seeded_with_answers, clock
):
    """The 6.6 review: a lost write must not tell an attacker about the store."""
    with patch.object(type(caches["rate_limits"]), "set", lambda *args, **kwargs: None):
        response = _post(client, "testpar", PASSWORD)
    assert response.status_code == 429
    assert THROTTLED_TEXT in _text(response)


def test_a_database_error_after_authentication_is_logged(clock, caplog):
    attempt, _ = reserve_attempt((Limit("lost-write", "someone", 5),))
    with (
        patch(
            "wedding.services.rate_limits._serialise",
            _failing_database(psycopg.OperationalError("server closed the connection")),
        ),
        caplog.at_level(logging.ERROR, logger="wedding.rate_limits"),
    ):
        finish_attempt(attempt, failed=True)
    assert caplog.messages == [
        "Rate limit database error (OperationalError, sqlstate=-): "
        "server closed the connection; result not stored"
    ]


def test_a_long_or_empty_driver_message_stays_one_bounded_line(clock, caplog):
    for message in ("x" * 2000, ""):
        failing = _failing_database(psycopg.OperationalError(message))
        with (
            patch("wedding.services.rate_limits._serialise", failing),
            caplog.at_level(logging.ERROR, logger="wedding.rate_limits"),
        ):
            reserve_attempt((Limit("db-test", "someone", 5),))
    long, empty = caplog.messages
    assert long == f"Rate limit database error (OperationalError, sqlstate=-): {'x' * 500}; " + (
        "attempt refused"
    )
    assert empty == "Rate limit database error (OperationalError, sqlstate=-): -; attempt refused"


def test_refused_attempts_cannot_use_up_the_lost_result_log_budget(clock):
    # The two outcomes are logged from one line; each keeps its own budget.
    records = []
    handler = logging.Handler()
    handler.emit = records.append
    handler.addFilter(LogBudget())
    logger = logging.getLogger("wedding.rate_limits")
    logger.addHandler(handler)
    failing = _failing_database(psycopg.OperationalError("server closed the connection"))
    try:
        attempt, _ = reserve_attempt((Limit("budget-test", "someone", 5),))
        with patch("wedding.services.rate_limits._serialise", failing):
            for _ in range(25):
                reserve_attempt((Limit("budget-test", "someone", 5),))
            finish_attempt(attempt, failed=True)
    finally:
        logger.removeHandler(handler)
    assert records[-1].getMessage().endswith("; result not stored")


def test_a_full_link_share_delays_link_codes_but_still_opens_the_invitation(
    small_store, seeded, clock
):
    for i in range(4):
        Client().get(f"/{i:022d}/", REMOTE_ADDR=f"198.51.100.{i}")

    code = Guest.objects.order_by("pk").first().code
    with patch("config.middleware.sleep") as delay:
        response = Client().get(
            reverse("guests:front_page", args=[code]), REMOTE_ADDR="203.0.113.9"
        )
    delay.assert_called_once_with(1)
    assert response.status_code == 200


def test_failed_and_refused_logins_are_logged_without_name_address_or_password(
    client, seeded_with_answers, clock, caplog
):
    with caplog.at_level(logging.WARNING, logger="dashboard.login"):
        for _ in range(5):
            _post(client, " TestPar ", "wrong-secret", address="192.0.2.77")
        refused = _post(client, "testpar", PASSWORD, address="192.0.2.77")
        _post(client, "", "wrong-secret", address="not an address")
    assert refused.status_code == 429

    records = [record for record in caplog.records if record.name == "dashboard.login"]
    messages = [record.getMessage() for record in records]
    assert len(messages) == 7
    assert all(record.levelno == logging.WARNING for record in records)
    assert messages[0] == messages[4]
    assert messages[0].startswith("Admin login failed: user=")
    assert messages[5].startswith(messages[0].replace("failed", "refused"))
    assert messages[5].endswith(" retry_after=900")
    assert messages[6] == "Admin login failed: user=- address=-"
    for secret in ("testpar", "TestPar", "192.0.2.77", "wrong-secret", PASSWORD):
        assert secret not in caplog.text


def test_a_successful_login_is_not_logged(client, seeded_with_answers, clock, caplog):
    with caplog.at_level(logging.WARNING, logger="dashboard.login"):
        assert _post(client, "testpar", PASSWORD).status_code == 302
    assert not [record for record in caplog.records if record.name == "dashboard.login"]


# Story 6.6 follow-up: on PostgreSQL the limiter's transactions take turns per
# scope. SQLite serialises them with IMMEDIATE transactions, so these tests run in
# CI's PostgreSQL job and skip locally.

# `serialized_rollback` keeps the teardown flush from recreating content types,
# which would collide with test_settings_model's serialized_rollback test.
postgresql_only = pytest.mark.django_db(transaction=True, serialized_rollback=True)


@pytest.fixture
def lock_holder():
    """Hold a scope's advisory lock in another thread; the returned call lets go."""
    if connection.vendor != "postgresql":
        pytest.skip("SQLite serialises the limiter with IMMEDIATE transactions")
    held, release, threads = threading.Event(), threading.Event(), []

    def hold(scope):
        try:
            with transaction.atomic(), connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_xact_lock(%s, %s)", lock_key(scope))
                held.set()
                release.wait(10)
        finally:
            connection.close()

    def start(scope):
        thread = threading.Thread(target=hold, args=(scope,))
        threads.append(thread)
        thread.start()
        assert held.wait(10), "the test could not take the lock"
        return release.set

    yield start
    release.set()
    for thread in threads:
        thread.join(10)
    caches["rate_limits"].clear()


def _in_thread(function, *args, **kwargs):
    """Run `function` in a thread with its own connection; return (thread, outcome)."""
    outcome = {}

    def run():
        try:
            outcome["value"] = function(*args, **kwargs)
        except Exception as error:  # kept for the test's assertion
            outcome["error"] = error
        finally:
            connection.close()

    thread = threading.Thread(target=run)
    thread.start()
    return thread, outcome


def _a_session_waits_for_an_advisory_lock(seconds=5.0):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM pg_locks WHERE locktype = 'advisory' AND NOT granted"
            )
            if cursor.fetchone()[0]:
                return True
        time.sleep(0.05)
    return False


@postgresql_only
def test_on_postgresql_a_reservation_waits_for_its_scopes_lock(lock_holder):
    release = lock_holder("lock-test")
    thread, outcome = _in_thread(reserve_attempt, (Limit("lock-test", "someone", 5),))
    assert _a_session_waits_for_an_advisory_lock()
    assert not outcome, "the reservation did not wait for the lock"
    release()
    thread.join(10)
    attempt, retry = outcome["value"]
    assert attempt is not None
    assert retry == 0


@postgresql_only
def test_on_postgresql_finishing_an_attempt_waits_for_the_lock(lock_holder):
    attempt, _ = reserve_attempt((Limit("lock-test", "someone", 1),))
    release = lock_holder("lock-test")
    thread, outcome = _in_thread(finish_attempt, attempt, failed=True)
    assert _a_session_waits_for_an_advisory_lock()
    assert not outcome, "finishing did not wait for the lock"
    release()
    thread.join(10)
    assert "error" not in outcome
    assert reserve_attempt((Limit("lock-test", "someone", 1),)) == (None, 900)


@postgresql_only
def test_on_postgresql_link_codes_never_wait_for_the_admin_login(lock_holder):
    lock_holder("admin-login-address")
    thread, outcome = _in_thread(reserve_attempt, (Limit("guest-link", "192.0.2.5", 20),))
    thread.join(10)
    attempt, retry = outcome["value"]
    assert attempt is not None
    assert retry == 0


@postgresql_only
def test_on_postgresql_a_lock_not_granted_in_time_refuses(lock_holder, monkeypatch, caplog):
    monkeypatch.setattr("wedding.services.rate_limits._LOCK_TIMEOUT", "200ms")
    lock_holder("lock-test")
    with caplog.at_level(logging.ERROR, logger="wedding.rate_limits"):
        refused = reserve_attempt((Limit("lock-test", "someone", 5),))
    assert refused == (None, UNAVAILABLE_RETRY_SECONDS)
    assert "lock was not granted in time" in caplog.text


def test_without_an_address_the_username_limit_still_holds(client, seeded_with_answers, clock):
    """DW-108: a missing address turns only the address limits off."""
    for _ in range(5):
        assert _post(client, "testpar", address="").status_code == 200
    response = _post(client, "testpar", PASSWORD, address="")
    assert response.status_code == 429
    assert THROTTLED_TEXT in _text(response)
