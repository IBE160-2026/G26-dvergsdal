"""Project middleware (Story 1.4c).

`noindex_middleware` keeps every page out of search engines (FR-4, NFR-4,
AD-15). It sits first, before `SecurityMiddleware` and WhiteNoise, so static
files, redirects (also the redirect to HTTPS in production, DW-07) and
`/robots.txt` carry the header too. Under
`runserver`, `whitenoise.runserver_nostatic` in INSTALLED_APPS stops Django's
own static handler, which would answer before any middleware runs.
"""

import logging
from collections.abc import Callable
from time import sleep

from django.conf import settings
from django.http import HttpRequest, HttpResponse

from wedding.links import CODE_LENGTH, is_code_format
from wedding.services.rate_limits import (
    Limit,
    begin_link_request,
    end_link_request,
    is_blocked,
    rate_limit_address,
)

GUEST_LINK_THRESHOLD = 20

_rate_log = logging.getLogger("wedding.rate_limits")


def _warn_without_address(remote_addr: str) -> None:
    """DW-108: in production a missing client address turns the address limits off.

    The raw value is never logged, since it could hold addresses (AD-15).
    """
    # Its own log budget: a platform change gives about 20 lines a minute, not one per request.
    _rate_log.warning(
        "Rate limit has no client address (%s): address limits are off",
        "empty" if not remote_addr else "not a plain IP address",
        extra={"budget_key": "no-address"},
    )


def guest_link_throttle_middleware(
    get_response: Callable[[HttpRequest], HttpResponse],
) -> Callable[[HttpRequest], HttpResponse]:
    """Count unknown link codes per remote IP and delay code requests while locked."""

    def middleware(request: HttpRequest) -> HttpResponse:
        segment = request.path_info.lstrip("/").split("/", 1)[0]
        remote_addr = request.META.get("REMOTE_ADDR", "")
        address = rate_limit_address(remote_addr)
        if not address and settings.IS_PRODUCTION:
            _warn_without_address(remote_addr)
        limit = Limit("guest-link", address, GUEST_LINK_THRESHOLD) if address else None
        code_path = len(segment) == CODE_LENGTH and is_code_format(segment)
        if code_path and limit and is_blocked(limit):
            sleep(1)
        token = begin_link_request(address) if code_path and address else None
        try:
            return get_response(request)
        finally:
            if token is not None:
                end_link_request(token)

    return middleware


def noindex_middleware(
    get_response: Callable[[HttpRequest], HttpResponse],
) -> Callable[[HttpRequest], HttpResponse]:
    """AD-15: `X-Robots-Tag: noindex` on every response.

    The header repeats the robots meta tag in `wedding/base.html` for responses
    that are not HTML (images, redirects, robots.txt). Only `noindex`: crawlers
    may still fetch the pages, since a crawler that may not fetch a page never
    reads its `noindex`.
    """

    def middleware(request: HttpRequest) -> HttpResponse:
        response = get_response(request)
        response["X-Robots-Tag"] = "noindex"
        return response

    return middleware
