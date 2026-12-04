"""Rate-limit the public admin login before Django authenticates (Story 6.6).

Every failed and every refused login is logged as a WARNING on `dashboard.login`
(DW-71, AD-15). The username and address appear only as a short keyed digest, so
repeated guesses can be told apart and counted without a name, an address or a
password in the log.
"""

import logging
from unicodedata import normalize

from django.contrib.auth.views import LoginView
from django.http import HttpRequest, HttpResponse
from django.utils.crypto import salted_hmac

from wedding.services.rate_limits import (
    UNAVAILABLE_RETRY_SECONDS,
    Limit,
    LimiterUnavailable,
    finish_attempt,
    rate_limit_address,
    reserve_attempt_or_raise,
)

THROTTLED_TEXT = "For mange innloggingsforsøk. Prøv igjen om litt."
# DW-107: the limiter's database failed; nobody tried too often.
UNAVAILABLE_TEXT = "Innloggingen virker ikke akkurat nå. Prøv igjen om litt."

_log = logging.getLogger("dashboard.login")


def _normalised_name(username: str) -> str:
    return normalize("NFKC", username.strip()).casefold()


def _tag(kind: str, value: str) -> str:
    """A short keyed digest for the log; `-` when there is nothing to name."""
    if not value:
        return "-"
    digest = salted_hmac("dashboard.login.log", f"{kind}:{value}", algorithm="sha256")
    return digest.hexdigest()[:12]


def _log_attempt(outcome: str, username: str, remote_addr: str, suffix: str = "") -> None:
    _log.warning(
        "Admin login %s: user=%s address=%s%s",
        outcome,
        _tag("user", _normalised_name(username)),
        _tag("address", rate_limit_address(remote_addr)),
        suffix,
        # Failed and refused logins get separate log budgets (config/logging_filters.py).
        extra={"budget_key": outcome},
    )


def _login_limits(username: str, remote_addr: str) -> tuple[Limit, ...]:
    name = _normalised_name(username)
    address = rate_limit_address(remote_addr)
    limits = []
    if name:
        limits.append(Limit("admin-login-name", name, 5))
    if address:
        limits.append(Limit("admin-login-address", address, 20))
    return tuple(limits)


class ThrottledLoginView(LoginView):
    def post(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        username = request.POST.get("username", "")
        remote_addr = request.META.get("REMOTE_ADDR", "")
        try:
            attempt, retry_after = reserve_attempt_or_raise(_login_limits(username, remote_addr))
        except LimiterUnavailable:
            _log_attempt(
                "refused",
                username,
                remote_addr,
                f" retry_after={UNAVAILABLE_RETRY_SECONDS} reason=unavailable",
            )
            return self._refused(
                request, username, UNAVAILABLE_TEXT, 503, UNAVAILABLE_RETRY_SECONDS
            )
        if attempt is None:
            _log_attempt("refused", username, remote_addr, f" retry_after={retry_after}")
            return self._refused(request, username, THROTTLED_TEXT, 429, retry_after)

        failed = False
        try:
            response = super().post(request, *args, **kwargs)
            failed = not request.user.is_authenticated
            if failed:
                _log_attempt("failed", username, remote_addr)
            return response
        finally:
            finish_attempt(attempt, failed=failed)

    def _refused(
        self, request: HttpRequest, username: str, text: str, status: int, retry_after: int
    ) -> HttpResponse:
        # An unbound form keeps the username visible without calling authenticate.
        form = self.get_form_class()(request=request, initial={"username": username})
        context = self.get_context_data(form=form)
        context["problems"] = [text]
        return self.render_to_response(
            context, status=status, headers={"Retry-After": str(retry_after)}
        )
