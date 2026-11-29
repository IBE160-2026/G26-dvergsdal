"""Shared rolling rate limits backed by the Django DatabaseCache (NFR-4)."""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from ipaddress import ip_address
from math import ceil
from time import time
from uuid import uuid4

from django.core.cache import caches
from django.db import transaction
from django.utils.crypto import salted_hmac

CACHE_ALIAS = "rate_limits"
WINDOW_SECONDS = 15 * 60
_PENDING_SECONDS = 60
_CACHE_SECONDS = WINDOW_SECONDS + _PENDING_SECONDS


def rate_limit_address(remote_addr: str) -> str:
    """Canonicalise the server-provided remote address, including equivalent IPv6 forms."""
    try:
        address = ip_address(remote_addr)
    except ValueError:
        return ""
    mapped = getattr(address, "ipv4_mapped", None)
    return str(mapped or address)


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
        return f"attempt:v1:{digest}"


@dataclass(frozen=True)
class Attempt:
    token: str
    limits: tuple[tuple[str, int], ...]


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


def _state(value: tuple | None, now: float) -> _State:
    return _State(*value).at(now) if value else _State()


def _store(cache, key: str, state: _State) -> None:
    if state.failures or state.pending or state.blocked_until:
        cache.set(key, (state.failures, state.pending, state.blocked_until), _CACHE_SECONDS)
    else:
        cache.delete(key)


@transaction.atomic
def reserve_attempt(limits: Sequence[Limit]) -> tuple[Attempt | None, int]:
    """Reserve all thresholds together and return HTTP Retry-After seconds when refused.

    SQLite's configured IMMEDIATE transactions serialise these short updates across
    workers. The caller authenticates or resolves a link after the reservation commits.
    """
    entries = tuple((limit._key(), limit.threshold) for limit in limits)
    cache = caches[CACHE_ALIAS]
    now = time()
    values = cache.get_many(tuple(key for key, _ in entries))
    states = [(_state(values.get(key), now), key, threshold) for key, threshold in entries]
    retry = max((state.retry_after(now, threshold) for state, _, threshold in states), default=0)
    if retry:
        return None, retry

    token = uuid4().hex
    for state, key, _ in states:
        _store(cache, key, replace(state, pending=(*state.pending, (token, now))))
    return Attempt(token, entries), 0


@transaction.atomic
def finish_attempt(attempt: Attempt, *, failed: bool) -> None:
    """Release a reservation, starting a fixed lock when the last allowed attempt fails."""
    cache = caches[CACHE_ALIAS]
    now = time()
    values = cache.get_many(tuple(key for key, _ in attempt.limits))
    for key, threshold in attempt.limits:
        state = _state(values.get(key), now)
        pending = tuple((token, held) for token, held in state.pending if token != attempt.token)
        if pending == state.pending:
            continue
        failures = (*state.failures, now) if failed else state.failures
        blocked_until = now + WINDOW_SECONDS if len(failures) >= threshold else state.blocked_until
        _store(cache, key, _State(failures, pending, blocked_until))
