"""Shared rolling rate limits backed by the Django DatabaseCache (NFR-4).

The limiter refuses rather than forgets (Story 6.6 follow-up): Django's
DatabaseCache culls live rows once it holds more than `MAX_ENTRIES`, and drops a
write that fails, so a reservation that would pass the capacity, or that did not
persist, is refused instead of silently losing a lock. Each scope (admin
usernames, admin addresses, guest-link addresses) has its own share of the
store, so spraying unknown link codes can never fill the admin login's share.
"""

import logging
from collections.abc import Sequence
from contextvars import ContextVar
from dataclasses import dataclass, replace
from ipaddress import IPv6Address, ip_address, ip_network
from math import ceil
from time import time
from uuid import uuid4
from zlib import crc32

from django.core.cache import caches
from django.db import DatabaseError, connections, router, transaction
from django.utils import timezone
from django.utils.crypto import salted_hmac

CACHE_ALIAS = "rate_limits"
WINDOW_SECONDS = 15 * 60
_PENDING_SECONDS = 60
_CACHE_SECONDS = WINDOW_SECONDS + _PENDING_SECONDS
# Retry-After when the store is full or a write was lost; rows expire within minutes.
UNAVAILABLE_RETRY_SECONDS = 60
# Each scope may hold at most MAX_ENTRIES // _SCOPE_SHARE live rows. Three scopes
# are in use, so their rows and «full» markers stay below MAX_ENTRIES together.
_SCOPE_SHARE = 4

# PostgreSQL advisory locks that make the limiter's transactions take turns, one
# lock per scope: `pg_advisory_xact_lock(_LOCK_CLASS, crc32(scope))`. Advisory
# lock ids are shared by everything on the database (also anything else on the
# Neon branch), so the first key is a fixed number this project uses for nothing
# else; it spells «RATE» in ASCII.
_LOCK_CLASS = 0x52415445
# How long a request waits for another request's limiter transaction before it
# is refused like a full store (fail closed), instead of queueing forever.
_LOCK_TIMEOUT = "5s"
# PostgreSQL's SQLSTATE for `lock_not_available`, raised when `_LOCK_TIMEOUT` passes.
_LOCK_NOT_AVAILABLE = "55P03"
# Errors that mean other limiter transactions were in the way, which is what many
# simultaneous attempts look like: a lock timeout, a deadlock or a serialisation
# failure on PostgreSQL, and a busy or locked database on SQLite. They refuse as
# «too many attempts»; any other database error makes the login say it is down (DW-107).
_CONTENTION_CODES = frozenset(
    {_LOCK_NOT_AVAILABLE, "40P01", "40001", "SQLITE_BUSY", "SQLITE_LOCKED"}
)
# A failed connection's message lists every address libpq tried; this keeps the
# reason after a long Neon host name while the log line stays bounded.
_LOGGED_MESSAGE_LENGTH = 500

_log = logging.getLogger("wedding.rate_limits")


class _NotStored(Exception):
    """A reservation write did not persist; the transaction is rolled back."""


class LimiterUnavailable(Exception):
    """The limiter's database failed, so the attempt was refused for that reason (DW-107).

    Raised only by `reserve_attempt_or_raise`, after the error is logged.
    Contention (`_CONTENTION_CODES`) is not this.
    """


def _error_code(error: DatabaseError) -> str | None:
    """The driver's SQLSTATE, or SQLite's error name, of a Django database error."""
    cause = error.__cause__ or error
    return getattr(cause, "sqlstate", None) or getattr(cause, "sqlite_errorname", None)


def _is_contention(error: DatabaseError) -> bool:
    """Whether other limiter transactions were in the way, not a database that is down."""
    return _error_code(error) in _CONTENTION_CODES


def _log_database_error(error: DatabaseError, outcome: str) -> None:
    """Log why the limiter's transaction failed, without guessing.

    Only a PostgreSQL lock timeout is a lock that was not granted. Anything else
    (a connection that failed, a missing table, SQLite's «database is locked») is
    logged with the driver's exception class, its code (SQLSTATE, or SQLite's
    error name) and its message on one line, so the host's log names the cause.
    libpq puts the real reason of a failed connection on a later line, so every
    line is kept. Driver messages name the server and the database role, never a
    password, a guest or the attempted username. Each outcome has its own log
    budget, so refused link codes cannot hide a lost result.
    """
    cause = error.__cause__ or error
    code = _error_code(error)
    extra = {"budget_key": outcome}
    if code == _LOCK_NOT_AVAILABLE:
        _log.error(
            "Rate limit lock was not granted in time (sqlstate=%s); %s", code, outcome, extra=extra
        )
        return
    message = " | ".join(line.strip() for line in str(error).splitlines() if line.strip())
    _log.error(
        "Rate limit database error (%s, sqlstate=%s): %s; %s",
        type(cause).__name__,
        code or "-",
        message[:_LOGGED_MESSAGE_LENGTH] or "-",
        outcome,
        extra=extra,
    )


def rate_limit_address(remote_addr: str) -> str:
    """Canonicalise the server-provided remote address for a limit.

    An IPv4-mapped IPv6 address counts as its IPv4 address. Any other IPv6
    address counts as its /64 network, since one connection usually has a whole
    /64 and could otherwise try from millions of addresses.
    """
    try:
        address = ip_address(remote_addr)
    except ValueError:
        return ""
    if isinstance(address, IPv6Address):
        if address.ipv4_mapped:
            return str(address.ipv4_mapped)
        return str(ip_network(f"{address}/64", strict=False))
    return str(address)


@dataclass(frozen=True)
class Limit:
    scope: str
    identity: str
    threshold: int

    def _key(self) -> str:
        # A keyed digest also protects low-entropy names and network addresses.
        digest = salted_hmac(
            "wedding.rate_limits", f"{self.scope}:{self.identity}", algorithm="sha256"
        ).hexdigest()
        return f"{_scope_prefix(self.scope)}{digest}"


def _scope_prefix(scope: str) -> str:
    # The scope is a fixed name, not personal data; it lets each scope be counted.
    return f"attempt:v2:{scope}:"


def _full_key(scope: str) -> str:
    """A short-lived marker that the scope's share was full at the last reservation."""
    return f"{_scope_prefix(scope)}full"


@dataclass(frozen=True)
class Attempt:
    token: str
    limits: tuple[tuple[str, int], ...]
    scopes: tuple[str, ...]


@dataclass(frozen=True)
class _State:
    failures: tuple[float, ...] = ()
    pending: tuple[tuple[str, float], ...] = ()
    blocked_until: float = 0

    def at(self, now: float) -> _State:
        """Keep the sliding window and expire reservations abandoned by a worker."""
        return _State(
            tuple(failed for failed in self.failures if failed > now - WINDOW_SECONDS),
            tuple((token, held) for token, held in self.pending if held > now - _PENDING_SECONDS),
            self.blocked_until if self.blocked_until > now else 0,
        )

    def retry_after(self, now: float, threshold: int) -> int:
        if self.blocked_until:
            return ceil(self.blocked_until - now)
        # A simultaneous result might release a slot straight away.
        return int(len(self.failures) + len(self.pending) >= threshold)


@dataclass
class LinkRequest:
    """Request-local deduplication for resolver calls made by error handlers too."""

    address: str
    seen_codes: set[str]


_link_request: ContextVar[LinkRequest | None] = ContextVar("guest_link_request", default=None)


def begin_link_request(address: str):
    """Set the address used by code resolution for this request; return reset token."""
    return _link_request.set(LinkRequest(address=address, seen_codes=set()))


def end_link_request(token) -> None:
    _link_request.reset(token)


def record_unknown_link_code(code: str, *, threshold: int = 20) -> None:
    """Count a failed code resolution once per request, without storing the code."""
    context = _link_request.get()
    if context is None or code in context.seen_codes:
        return
    context.seen_codes.add(code)
    attempt, _ = reserve_attempt((Limit("guest-link", context.address, threshold),))
    if attempt is not None:
        finish_attempt(attempt, failed=True)


def _state(value: tuple | None, now: float) -> _State:
    return _State(*value).at(now) if value else _State()


def _store(cache, key: str, state: _State) -> None:
    if state.failures or state.pending or state.blocked_until:
        cache.set(key, (state.failures, state.pending, state.blocked_until), _CACHE_SECONDS)
    else:
        cache.delete(key)


def _has_room(cache, scope: str, new_rows: int) -> bool:
    """Whether `new_rows` more rows keep the scope within its share of `MAX_ENTRIES`.

    Django 6.1's `DatabaseCache._cull` deletes expired rows first and live rows
    only while more than `MAX_ENTRIES` live rows remain, so staying inside the
    limit means a lock or reservation is never culled. The count uses the
    database clock, as the cache's own expiry does.
    """
    capacity = cache._max_entries // _SCOPE_SHARE
    # The write alias, so the count runs in the same locked transaction.
    connection = connections[router.db_for_write(cache.cache_model_class)]
    quote = connection.ops.quote_name
    now = connection.ops.adapt_datetimefield_value(timezone.now().replace(microsecond=0))
    with connection.cursor() as cursor:
        cursor.execute(
            f"SELECT COUNT(*) FROM {quote(cache._table)} "
            f"WHERE {quote('cache_key')} LIKE %s AND {quote('expires')} >= %s",
            [cache.make_key(_scope_prefix(scope)) + "%", now],
        )
        live = cursor.fetchone()[0]
    return live + new_rows <= capacity


def lock_key(scope: str) -> tuple[int, int]:
    """The two int4 keys of a scope's PostgreSQL advisory lock."""
    return _LOCK_CLASS, crc32(scope.encode()) - 2**31


def _serialise(cache, scopes: Sequence[str]) -> None:
    """Make this transaction the only limiter transaction for these scopes until it ends.

    SQLite's IMMEDIATE transactions already do this. PostgreSQL runs READ
    COMMITTED, where two requests could both pass a scope's count or overwrite
    each other's failures, so it takes a transaction-scoped advisory lock per
    scope, in sorted order so two requests cannot deadlock. A scope's count and
    keys never cross scopes, so link-code traffic never waits on the admin login.
    The locks are released at commit or rollback, also behind a transaction
    pooler; a wait longer than `_LOCK_TIMEOUT` raises `OperationalError`.
    """
    connection = connections[router.db_for_write(cache.cache_model_class)]
    if connection.vendor != "postgresql":
        return
    if not connection.in_atomic_block:
        raise RuntimeError("The limiter lock only holds inside transaction.atomic.")
    with connection.cursor() as cursor:
        cursor.execute(f"SET LOCAL lock_timeout = '{_LOCK_TIMEOUT}'")
        for scope in sorted(set(scopes)):
            cursor.execute("SELECT pg_advisory_xact_lock(%s, %s)", lock_key(scope))


def is_blocked(limit: Limit) -> bool:
    """Return whether a limit is locked, or is untracked while its scope is full."""
    cache = caches[CACHE_ALIAS]
    key, full = limit._key(), _full_key(limit.scope)
    values = cache.get_many((key, full))
    if key not in values:
        return full in values
    return bool(_state(values[key], time()).blocked_until)


def reserve_attempt(limits: Sequence[Limit]) -> tuple[Attempt | None, int]:
    """Reserve all thresholds together and return HTTP Retry-After seconds when refused.

    SQLite's configured IMMEDIATE transactions, and advisory locks on PostgreSQL,
    serialise these short updates across workers. The caller authenticates or
    resolves a link after the reservation commits. A full store, a lost write, a
    lock that is not granted in time or any other database error refuses the
    attempt (fail closed).
    """
    try:
        return reserve_attempt_or_raise(limits)
    except LimiterUnavailable:
        return None, UNAVAILABLE_RETRY_SECONDS


def reserve_attempt_or_raise(limits: Sequence[Limit]) -> tuple[Attempt | None, int]:
    """`reserve_attempt`, but a database error other than contention raises
    `LimiterUnavailable`, so a caller can say the service is down instead of
    «too many attempts» (DW-107). A full store and a lost write are still plain
    refusals: the 6.6 review decided an attacker must not learn the store is full.
    """
    try:
        return _reserve(limits)
    except _NotStored:
        _log.error("Rate limit reservation was not stored; attempt refused")
    except DatabaseError as error:
        _log_database_error(error, "attempt refused")
        if not _is_contention(error):
            raise LimiterUnavailable from error
    return None, UNAVAILABLE_RETRY_SECONDS


@transaction.atomic
def _reserve(limits: Sequence[Limit]) -> tuple[Attempt | None, int]:
    entries = tuple((limit._key(), limit.threshold) for limit in limits)
    keys = tuple(key for key, _ in entries)
    cache = caches[CACHE_ALIAS]
    scopes = tuple(limit.scope for limit in limits)
    _serialise(cache, scopes)
    now = time()
    values = cache.get_many(keys)
    states = [(_state(values.get(key), now), key, threshold) for key, threshold in entries]
    retry = max((state.retry_after(now, threshold) for state, _, threshold in states), default=0)
    if retry:
        return None, retry
    for limit in limits:
        key = limit._key()
        if key not in values and not _has_room(cache, limit.scope, 1):
            cache.set(_full_key(limit.scope), True, UNAVAILABLE_RETRY_SECONDS)
            _log.error("Rate limit store is full for %s; attempt refused", limit.scope)
            return None, UNAVAILABLE_RETRY_SECONDS

    token = uuid4().hex
    expected = {}
    for state, key, _ in states:
        reserved = replace(state, pending=(*state.pending, (token, now)))
        _store(cache, key, reserved)
        expected[key] = (reserved.failures, reserved.pending, reserved.blocked_until)
    if cache.get_many(keys) != expected:
        raise _NotStored
    return Attempt(token, entries, scopes), 0


def finish_attempt(attempt: Attempt, *, failed: bool) -> None:
    """Release a reservation, starting a fixed lock when the last allowed attempt fails.

    Authentication already happened, so a lock that is not granted in time, or
    another database error, is only logged; the reservation expires after a minute.
    """
    try:
        _finish(attempt, failed=failed)
    except DatabaseError as error:
        _log_database_error(error, "result not stored")


@transaction.atomic
def _finish(attempt: Attempt, *, failed: bool) -> None:
    cache = caches[CACHE_ALIAS]
    _serialise(cache, attempt.scopes)
    now = time()
    keys = tuple(key for key, _ in attempt.limits)
    values = cache.get_many(keys)
    expected = {}
    for key, threshold in attempt.limits:
        state = _state(values.get(key), now)
        pending = tuple((token, held) for token, held in state.pending if token != attempt.token)
        if pending == state.pending:
            continue
        failures = (*state.failures, now) if failed else state.failures
        blocked_until = now + WINDOW_SECONDS if len(failures) >= threshold else state.blocked_until
        finished = _State(failures, pending, blocked_until)
        _store(cache, key, finished)
        if finished.failures or finished.pending or finished.blocked_until:
            expected[key] = (finished.failures, finished.pending, finished.blocked_until)
    stored = cache.get_many(tuple(expected))
    if stored != expected:
        # Authentication already happened; the failure count or lock may be lost.
        _log.error("Rate limit result was not stored")
