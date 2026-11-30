"""Rate-limit the public admin login before Django authenticates (Story 6.6)."""

from unicodedata import normalize

from django.contrib.auth.views import LoginView
from django.http import HttpRequest, HttpResponse

from wedding.services.rate_limits import Limit, finish_attempt, rate_limit_address, reserve_attempt

THROTTLED_TEXT = "For mange innloggingsforsøk. Prøv igjen om litt."


def _login_limits(username: str, remote_addr: str) -> tuple[Limit, ...]:
    name = normalize("NFKC", username.strip()).casefold()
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
        attempt, retry_after = reserve_attempt(
            _login_limits(username, request.META.get("REMOTE_ADDR", ""))
        )
        if attempt is None:
            # An unbound form keeps the username visible without calling authenticate.
            form = self.get_form_class()(request=request, initial={"username": username})
            context = self.get_context_data(form=form)
            context["problems"] = [THROTTLED_TEXT]
            return self.render_to_response(
                context, status=429, headers={"Retry-After": str(retry_after)}
            )

        failed = False
        try:
            response = super().post(request, *args, **kwargs)
            failed = not request.user.is_authenticated
            return response
        finally:
            finish_attempt(attempt, failed=failed)
