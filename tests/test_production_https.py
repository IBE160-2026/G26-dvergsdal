"""HTTPS behaviour with the production settings (hosting story, DW-06, DW-07, DW-24).

`tests/test_settings_guard.py` proves which values `APP_ENV=production` gives. Here
the same values are applied to requests through the test client: behind the host's
proxy a request is HTTPS, a plain HTTP request is redirected with `noindex`, and the
cookies Django sets are `Secure`.
"""

import re

import pytest
from django.test import Client, override_settings

PRODUCTION_HTTPS = override_settings(
    SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO", "https"),
    SECURE_SSL_REDIRECT=True,
    SESSION_COOKIE_SECURE=True,
    CSRF_COOKIE_SECURE=True,
    SECURE_HSTS_SECONDS=3600,
)
# A real request through the proxy carries a Host header; without one the test
# client builds the host from SERVER_PORT 80, which a proxy never sends with https.
BEHIND_PROXY = {"HTTP_X_FORWARDED_PROTO": "https", "HTTP_HOST": "testserver"}


def _og_image(html: str) -> str:
    return re.search(r'property="og:image"\s+content="([^"]+)"', html).group(1)


@pytest.mark.django_db
@PRODUCTION_HTTPS
def test_plain_http_is_redirected_to_https_with_noindex(client):
    """DW-07, AD-15: the noindex middleware is first, so Django's own redirect to
    HTTPS carries `X-Robots-Tag` like every other response."""
    response = client.get("/robots.txt")
    assert response.status_code == 301
    assert response["Location"] == "https://testserver/robots.txt"
    assert response["X-Robots-Tag"] == "noindex"


@pytest.mark.django_db
@PRODUCTION_HTTPS
def test_the_proxy_header_makes_the_request_https(client):
    """DW-06: `X-Forwarded-Proto: https` from the proxy means HTTPS, so there is no
    redirect loop and the link preview image is `https://`."""
    response = client.get("/", **BEHIND_PROXY)
    assert response.status_code == 200
    assert _og_image(response.content.decode()).startswith("https://testserver/")
    assert response["Strict-Transport-Security"] == "max-age=3600"
    assert response["X-Robots-Tag"] == "noindex"


@pytest.mark.django_db
@PRODUCTION_HTTPS
def test_a_proxy_header_saying_http_is_still_redirected(client):
    """Only `https` in the header counts; anything else is plain HTTP."""
    response = client.get("/", HTTP_X_FORWARDED_PROTO="http")
    assert response.status_code == 301
    assert response["Location"].startswith("https://")


@pytest.mark.django_db
@PRODUCTION_HTTPS
def test_the_csrf_cookie_is_secure_in_production(client):
    """DW-24, NFR-4: the login page's CSRF cookie is only sent over HTTPS."""
    response = client.get("/admin/logg-inn/", **BEHIND_PROXY)
    assert response.status_code == 200
    assert response.cookies["csrftoken"]["secure"] is True


@pytest.mark.django_db
def test_local_requests_stay_plain_http(client):
    """NFR-8: without APP_ENV=production nothing redirects and no cookie is Secure."""
    response = client.get("/admin/logg-inn/")
    assert response.status_code == 200
    assert not response.cookies["csrftoken"]["secure"]
    assert "Strict-Transport-Security" not in response


@pytest.mark.django_db
@PRODUCTION_HTTPS
@override_settings(CSRF_TRUSTED_ORIGINS=["https://testserver"])
@pytest.mark.parametrize(
    ("origin", "status"), [("https://testserver", 200), ("https://other.vercel.app", 403)]
)
def test_forms_are_accepted_from_the_site_only(origin, status):
    """DW-24: behind the proxy a form posted from the site itself passes the CSRF
    check (the login form answers 200 with its error), one from another site does not."""
    client = Client(enforce_csrf_checks=True)
    client.get("/admin/logg-inn/", **BEHIND_PROXY)
    token = client.cookies["csrftoken"].value
    response = client.post(
        "/admin/logg-inn/",
        {"username": "nobody", "password": "wrong", "csrfmiddlewaretoken": token},
        HTTP_ORIGIN=origin,
        **BEHIND_PROXY,
    )
    assert response.status_code == status
