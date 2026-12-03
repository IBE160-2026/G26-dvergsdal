"""Link codes never reach the logs (Story 1.4c, FR-4, NFR-4, AD-15).

The log rows of the story's I/O matrix: `mask_link_codes` on Django's 404,
CSRF and development-server lines, on full URLs and on the paths that stay
readable; the filter on exception text and stacks; every handler in `LOGGING`
carries the filter first and none mails; and end to end, the configured
handlers' output after a 404, a seeded link's 200 (Story 1.5), a CSRF failure
and a server line (DEBUG on) and
after an error with DEBUG off holds `/[code]/` and never the code. That
`NOT_LINK_CODES` covers every fixed route is in test_guest_privacy.py. What the
terminal shows is MT-9 in docs/manual-test-plan.md.
"""

import logging
import sys
import tomllib
from io import StringIO
from pathlib import Path

import pytest
from django.core.management import call_command
from django.test import Client

from config.logging_filters import CODE_LENGTH, MaskLinkCodes, mask_link_codes
from wedding.links import CODE_LENGTH as LINK_CODE_LENGTH
from wedding.models import User

SEED_FILE = Path(__file__).resolve().parent.parent / "wedding" / "fixtures" / "seed.toml"
SEED = tomllib.loads(SEED_FILE.read_text(encoding="utf-8"))
CODE = SEED["households"][0]["guests"][0]["code"]
UNKNOWN_CODE = "AAAAAAAAAAAAAAAAAAAAAA"
SERVER_LINE = '"%s" %s %s'


@pytest.mark.parametrize(
    ("message", "masked"),
    [
        (f"Not Found: /{CODE}/", "Not Found: /[code]/"),
        (
            f"Forbidden (CSRF cookie not set.): /{CODE}/",
            "Forbidden (CSRF cookie not set.): /[code]/",
        ),
        (f'"GET /{CODE}/svar/?x=1 HTTP/1.1" 404 0', '"GET /[code]/svar/?x=1 HTTP/1.1" 404 0'),
        (f"/{CODE}", "/[code]"),
        (f"('/{CODE}/',)", "('/[code]/',)"),
        ("Not Found: /hei/", "Not Found: /[code]/"),  # a mistyped code is masked too
        ("Not Found: /favicon.ico", "Not Found: /[code]"),
        (f'"GET //{CODE}/ HTTP/1.1" 404 0', '"GET //[code]/ HTTP/1.1" 404 0'),
        (
            f"Forbidden (Referer checking failed - 'https://example.org/{CODE}/' does not "
            "match any trusted origins.): /x/",
            "Forbidden (Referer checking failed - 'https://example.org/[code]/' does not "
            "match any trusted origins.): /[code]/",
        ),
        (f"http://127.0.0.1:8000/{CODE}/svar/", "http://127.0.0.1:8000/[code]/svar/"),
        (f"Not Found: /x/?next=/{CODE}/", "Not Found: /[code]/?next=/[code]/"),
    ],
)
def test_first_path_segment_is_masked(message, masked):
    """NFR-4, AD-15: the first segment of a request path becomes `[code]`, whatever
    its length; the rest of the path and the query stay readable."""
    assert mask_link_codes(message) == masked


@pytest.mark.parametrize(
    ("message", "masked"),
    [
        (f"Not Found: /x/?next=%2F{CODE}%2F", "Not Found: /[code]/?next=%2F[code]%2F"),
        (f"?next=%2f{CODE}%2f", "?next=%2f[code]%2f"),
        (f"[/{CODE}/]", "[/[code]/]"),
        (f"path:/{CODE}/", "path:/[code]/"),
        (f"code={CODE}", "code=[code]"),
        (f"{{'path': '{CODE}/x/'}}", "{'path': '[code]/x/'}"),
        (f"a,/{CODE}/ b;/{CODE}/ <{CODE}>", "a,/[code]/ b;/[code]/ <[code]>"),
        ("path:/hei/", "path:/[code]/"),  # a mistyped code in the new shapes
        ("[/hei/]", "[/[code]/]"),
        ("?next=%2Fhei%2F", "?next=%2F[code]%2F"),
    ],
)
def test_every_shape_of_a_link_code_is_masked(message, masked):
    """FR-4, NFR-4, AD-15 (Story 3.1): a code written percent-encoded, in brackets, after
    a colon, a comma or a brace, with no slash (`code=…`, a dict value), or mistyped in
    those places, still shows `[code]`. Closes sprint action epic-1-retro-item-4."""
    assert mask_link_codes(message) == masked


@pytest.mark.parametrize(
    "message",
    [
        "/admin/",
        "/admin/logg-inn/?next=/admin/",
        '"GET /admin/logg-inn/?next=/admin/ HTTP/1.1" 200 1234',
        "?next=%2Fadmin%2F",
        "HTTP/1.1",
        "Starting development server at http://127.0.0.1:8000/",
        '"GET /static/css/site.css HTTP/1.1" 200 5',
        "a long-lowercase-word-here-xx is not a code",
    ],
)
def test_admin_paths_and_other_text_stay_readable(message):
    """NFR-4 (Story 3.1): `/admin/…` is a reserved route, and neither it, `HTTP/1.1`, a
    full address nor a long lower-case word is mistaken for a link code."""
    assert mask_link_codes(message) == message


def test_the_filter_code_length_equals_the_link_code_length():
    """NFR-4: the filter keeps its own constant, as `Guest.code` does; they must agree."""
    assert CODE_LENGTH == LINK_CODE_LENGTH


@pytest.mark.parametrize(
    "message",
    [
        "/",
        '"GET / HTTP/1.1" 200 1234',
        "/static/css/site.css",
        '"GET /static/img/forhandsvisning.jpg HTTP/1.1" 200 79719',
        "/stil/",
        "/robots.txt",
        "HTTP/1.1",
        "Starting development server at http://127.0.0.1:8000/",
        "http://127.0.0.1:8000/static/css/site.css",
        "https://example.org/robots.txt",
    ],
)
def test_fixed_paths_are_left_alone(message):
    """NFR-4: `/`, a bare site address, static files, the style sample, robots.txt
    and `HTTP/1.1` are not link codes, so they stay readable."""
    assert mask_link_codes(message) == message


def test_filter_formats_masks_and_keeps_the_record():
    """AD-15: the filter formats the message with its arguments, masks it, leaves
    no arguments behind and never drops the record."""
    record = logging.LogRecord(
        "django.request", logging.WARNING, __file__, 1, "Not Found: %s", (f"/{CODE}/",), None
    )
    assert MaskLinkCodes().filter(record) is True
    assert record.msg == "Not Found: /[code]/"
    assert record.args == ()
    assert record.getMessage() == "Not Found: /[code]/"


def test_filter_masks_the_traceback_and_the_stack():
    """AD-15: an exception whose text holds a code is formatted into `exc_text`,
    masked, and `exc_info` cleared, so no formatter prints it again unmasked; the
    stack is masked too."""
    try:
        raise ValueError(f"no guest for /{CODE}/")
    except ValueError:
        record = logging.getLogger("django.request").makeRecord(
            "django.request",
            logging.ERROR,
            __file__,
            1,
            "Internal Server Error: %s",
            (f"/{CODE}/",),
            sys.exc_info(),
            sinfo=f"Stack (most recent call last):\n  /{CODE}/",
        )
    assert MaskLinkCodes().filter(record) is True
    assert record.exc_info is None
    assert "ValueError: no guest for /[code]/" in record.exc_text
    assert record.stack_info.endswith("/[code]/")
    text = logging.Formatter().format(record)
    assert CODE not in text
    assert text.startswith("Internal Server Error: /[code]/")


def test_filter_passes_a_broken_record_on_unchanged():
    """AD-15: a record whose arguments do not fit its message is passed on as it is
    instead of raising inside the request."""
    record = logging.LogRecord("x", logging.WARNING, __file__, 1, "%s %s", ("one",), None)
    assert MaskLinkCodes().filter(record) is True
    assert record.msg == "%s %s"
    assert record.args == ("one",)


def test_every_handler_masks_first_and_none_sends_mail(settings):
    """NFR-4, AD-15: every handler in LOGGING, the root logger's too, carries
    `mask_link_codes` as its first filter, so no other filter can reject a record
    that then goes on unmasked; there is no `mail_admins` handler, whose mail would
    carry the whole request; and WARNING and above reach a handler whatever DEBUG
    is."""
    logging_config = settings.LOGGING
    assert logging_config["filters"]["mask_link_codes"] == {
        "()": "config.logging_filters.MaskLinkCodes"
    }
    for name, handler in logging_config["handlers"].items():
        assert handler["filters"][0] == "mask_link_codes", name
        assert handler["class"] != "django.utils.log.AdminEmailHandler", name
    assert "mail_admins" not in logging_config["handlers"]
    assert logging_config["root"] == {"handlers": ["errors"], "level": "WARNING"}
    errors = logging_config["handlers"]["errors"]
    assert errors["level"] == "WARNING"
    # No DEBUG filter; the budget caps floods (Story 6.6 follow-up).
    assert errors["filters"] == ["mask_link_codes", "log_budget"]
    assert logging_config["loggers"]["django"]["handlers"] == ["console"]
    configured = [
        handler
        for name in ("", "django", "django.server")
        for handler in logging.getLogger(name).handlers
        if handler.name in logging_config["handlers"]
    ]
    assert {handler.name for handler in configured} == set(logging_config["handlers"])
    for handler in configured:
        assert isinstance(handler.filters[0], MaskLinkCodes), handler.name


@pytest.fixture
def log_output():
    """Every handler LOGGING put on the root, `django` and `django.server` loggers
    writes to one StringIO for the length of the test; the old streams are put
    back after. (pytest adds handlers of its own, which are left alone.)"""
    output = StringIO()
    handlers = [
        handler
        for name in ("", "django", "django.server")
        for handler in logging.getLogger(name).handlers
        if handler.name in {"errors", "console", "django.server"}
    ]
    assert [handler.name for handler in handlers] == ["errors", "console", "django.server"]
    old_streams = [handler.setStream(output) for handler in handlers]
    try:
        yield output
    finally:
        for handler, stream in zip(handlers, old_streams, strict=True):
            handler.setStream(stream)


@pytest.mark.django_db
def test_configured_handlers_never_write_the_code(settings, monkeypatch, log_output):
    """FR-4, NFR-4, AD-15: with DEBUG on (as on the developer's machine), a 404 for an
    unknown code, a seeded link that opens the invitation, a CSRF failure on it and
    a development-server line all reach the configured handlers with `/[code]/`
    and never a code."""
    monkeypatch.delenv("APP_ENV", raising=False)
    call_command("seed_testdata", stdout=StringIO())
    settings.DEBUG = True

    assert Client().get(f"/{UNKNOWN_CODE}/").status_code == 404
    assert Client().get(f"/{CODE}/").status_code == 200
    response = Client(enforce_csrf_checks=True).post(f"/{CODE}/")
    assert response.status_code == 403
    logging.getLogger("django.server").info(SERVER_LINE, f"GET /{CODE}/svar/?x=1 HTTP/1.1", 404, 0)

    text = log_output.getvalue()
    assert CODE not in text
    assert UNKNOWN_CODE not in text
    assert text.count("Not Found: /[code]/") == 1  # never by both console and errors
    assert "Forbidden (" in text
    assert "): /[code]/" in text
    assert '"GET /[code]/svar/?x=1 HTTP/1.1" 404 0' in text


def test_with_debug_off_errors_still_reach_a_masked_handler(settings, log_output):
    """NFR-4, AD-15: with DEBUG off (production) the debug console stays quiet, but
    an error from Django and a warning from our own code still reach the `errors`
    handler, masked, instead of Python's unmasked last-resort handler."""
    settings.DEBUG = False
    logging.getLogger("django.request").error("Internal Server Error: %s", f"/{CODE}/")
    logging.getLogger("wedding").warning("Slow page: %s", f"/{CODE}/svar/")
    logging.getLogger("django.request").info("Only with DEBUG: %s", f"/{CODE}/")

    text = log_output.getvalue()
    assert CODE not in text
    assert "Internal Server Error: /[code]/" in text
    assert "Slow page: /[code]/svar/" in text
    assert "Only with DEBUG" not in text


@pytest.mark.django_db
def test_a_login_redirect_and_the_admin_404_never_write_a_code(settings, log_output):
    """FR-4, NFR-4, AD-15 (Story 3.1): a link code carried in `?next=` to the login page,
    percent-encoded or not, and an unknown admin page named after a code, reach the
    configured handlers masked, while `/admin/…` itself stays readable."""
    settings.DEBUG = True
    User.objects.create_user(username="rikke", password="bryllup-test-2028", role="couple")
    client = Client()
    client.login(username="rikke", password="bryllup-test-2028")

    assert client.get(f"/admin/logg-inn/?next=/{CODE}/").status_code == 302
    assert client.get(f"/admin/logg-inn/?next=%2F{CODE}%2F").status_code == 302
    assert client.get(f"/admin/{CODE}/").status_code == 404
    assert client.get("/admin/hei/").status_code == 404
    logging.getLogger("django.server").info(
        SERVER_LINE, f"GET /admin/logg-inn/?next=%2F{CODE}%2F HTTP/1.1", 200, 0
    )

    text = log_output.getvalue()
    assert CODE not in text
    assert "Not Found: /admin/[code]/" in text
    assert "Not Found: /admin/hei/" in text
    assert '"GET /admin/logg-inn/?next=%2F[code]%2F HTTP/1.1" 200 0' in text


@pytest.mark.parametrize(
    ("message", "masked"),
    [
        (
            '"GET /admin/gjester/?q=Synne HTTP/1.1" 200 0',
            '"GET /admin/gjester/?q=[search] HTTP/1.1" 200 0',
        ),
        ("/admin/gjester/?q=Synne+Nordb%C3%B8", "/admin/gjester/?q=[search]"),
        ("/admin/gjester/?svar=lagret&q=Ola%26Kari#x", "/admin/gjester/?svar=lagret&q=[search]#x"),
        ("/admin/gjester/?q=Synne&svar=lagret", "/admin/gjester/?q=[search]&svar=lagret"),
        (
            "/admin/logg-inn/?next=%2Fadmin%2Fgjester%2F%3Fq%3DSynne",
            "/admin/logg-inn/?next=%2Fadmin%2Fgjester%2F%3Fq%3D[search]",
        ),
        (
            "?next=%2Fadmin%2Fgjester%2F%3fsvar%3Dlagret%26q%3dSynne%26x%3D1",
            "?next=%2Fadmin%2Fgjester%2F%3fsvar%3Dlagret%26q%3d[search]%26x%3D1",
        ),
        (f"/admin/gjester/?q={CODE}", "/admin/gjester/?q=[search]"),
        ("/admin/gjester/?q=Ola&q=Kari", "/admin/gjester/?q=[search]&q=[search]"),
        (
            "/admin/logg-inn/?next=/admin/gjester/%3Fq%3DSynne",
            "/admin/logg-inn/?next=/admin/gjester/%3Fq%3D[search]",
        ),
    ],
)
def test_a_guest_search_is_masked(message, masked):
    """NFR-4, AD-15 (Story 6.3 follow-up): the name the couple searched for on Gjester
    becomes `[search]`, written plain or percent-encoded inside `?next=`, and
    stops at the next parameter, so the rest of the line stays readable."""
    assert mask_link_codes(message) == masked


@pytest.mark.parametrize(
    "message",
    [
        "/admin/gjester/?q=",
        '"GET /admin/gjester/?q= HTTP/1.1" 200 0',
        "/admin/gjester/?faq=Synne",
        "/admin/oppfolging/?oppfolging=alle",
        "/admin/gjester/?svar=lagret",
    ],
)
def test_an_empty_search_and_other_parameters_stay_readable(message):
    """NFR-4 (Story 6.3 follow-up): an empty search has nothing to hide, and the
    fixed parameters (`svar`, `oppfolging`) or a longer name ending in `q` are not
    searches."""
    assert mask_link_codes(message) == message


@pytest.mark.django_db
def test_a_guest_search_never_reaches_the_configured_handlers(settings, log_output):
    """FR-48, NFR-4, AD-15 (Story 6.3 follow-up): Django's own request loggers never
    write the search (they log `request.path`, with no query, as the 404 shows),
    and the development server's lines for a search and for the login redirect
    that carries it in `?next=` reach the configured handlers with `[search]`.
    The test client does not write server lines, so they are logged by hand, as
    in the other end-to-end tests here."""
    settings.DEBUG = True
    User.objects.create_user(username="rikke", password="bryllup-test-2028", role="couple")
    client = Client()
    assert client.get("/admin/gjester/", {"q": "Synne"}).status_code == 302
    client.login(username="rikke", password="bryllup-test-2028")
    assert client.get("/admin/gjester/", {"q": "Synne"}).status_code == 200
    assert client.get("/admin/gjester/finnes-ikke/", {"q": "Synne"}).status_code == 404
    server = logging.getLogger("django.server")
    server.info(SERVER_LINE, "GET /admin/gjester/?q=Synne HTTP/1.1", 302, 0)
    server.info(
        SERVER_LINE, "GET /admin/logg-inn/?next=%2Fadmin%2Fgjester%2F%3Fq%3DSynne HTTP/1.1", 200, 0
    )

    text = log_output.getvalue()
    assert "Synne" not in text
    assert '"GET /admin/gjester/?q=[search] HTTP/1.1" 302 0' in text
    assert "?next=%2Fadmin%2Fgjester%2F%3Fq%3D[search] HTTP/1.1" in text
    assert "Not Found: /admin/gjester/finnes-ikke/" in text
