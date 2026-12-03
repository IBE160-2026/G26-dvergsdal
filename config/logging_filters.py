"""Logging filters that keep link codes and guest searches out of the logs
(Story 1.4c, Story 6.3 follow-up, FR-4, NFR-4, AD-15).

A guest's link code is their only login, so a log line such as
«Not Found: /<code>/» or the development server's «"GET /<code>/ HTTP/1.1" 404»
would put a working login in the terminal and in any log file. `MaskLinkCodes`
sits first on every handler in `LOGGING` (config/settings.py) and rewrites the
first segment of every path in the message, the exception text and the stack
to `[code]`, and any bare 22-character code (Story 3.1 widened both). It also
hides what the couple typed into the guest search (`?q=<name>` becomes
`?q=[search]`, a Story 6.3 follow-up), since that is a guest's name.
`BelowWarning` keeps the debug-only console handler to INFO, since
the `errors` handler already writes WARNING and above. `LogBudget` caps repeated
WARNING and ERROR lines on that handler (Story 6.6 follow-up).
"""

import logging
import re
import threading
import time
from collections.abc import Callable

# First path segments that are never link codes, so they stay readable in the
# log (Story 3.1 adds `admin`). Anything not listed here is masked: masking too
# much only makes a log line less helpful, masking too little leaks a login.
# tests/test_admin_routing.py checks that every reserved first segment of the
# root URLconf is listed.
NOT_LINK_CODES = frozenset({"static", "stil", "robots.txt", "admin", "personvern"})

# Query parameters whose value is free text typed by the couple, here the guest
# search on Gjester (Story 6.3, `dashboard/templates/dashboard/guest_search.html`).
# Every other parameter in the app is a fixed token (`steg`, `fra`, `feil`,
# `sending`, `svar`, `lagret`, `oppfolging`, `betal`, `next`) and stays readable.
FREE_TEXT_PARAMS = frozenset({"q"})

# `wedding.links.CODE_LENGTH`; a test keeps the two equal, as for `Guest.code`.
CODE_LENGTH = 22

# A path is one or more slashes (`/`, or `%2F` when the path sits percent-encoded
# in a query such as `?next=%2F<code>%2F`) either after `scheme://host` (a full
# URL, as in Django's CSRF «Referer checking failed - 'https://host/<code>/' …»)
# or at the start of the message or after whitespace, a quote, a bracket, `(`,
# `=`, `:`, `,`, `{`, `<`, `;` or `|` (`?next=/<code>/`, `[/<code>/]`,
# `path:/<code>/`). Its first segment runs to the next slash, space, query,
# fragment or quote. `HTTP/1.1` is not a path: its `/` follows a letter.
_SLASH = r"(?:/|%2[Ff])"
_PATH = re.compile(
    r"""(?:(?P<origin>\b[A-Za-z][\w+.-]*://[^/\s?#"']*)|(?<![^\s"'(=:,{<;|\[]))"""
    rf"""(?P<slashes>{_SLASH}+)(?P<segment>(?:(?!{_SLASH})[^\s?#"'])+)"""
)

# A link code with no slash around it («code=<code>», «{'path': '<code>/x/'}»):
# exactly CODE_LENGTH URL-safe characters, not part of a longer word, with an
# uppercase letter or a digit so an ordinary lower-case word is left alone.
_BARE_CODE = re.compile(
    rf"(?<![\w-])(?=[A-Za-z0-9_-]*[A-Z0-9])[A-Za-z0-9_-]{{{CODE_LENGTH}}}(?![\w-])"
)


# A free-text parameter and its value, written plain (`?q=Synne+N`, `&q=…`) or
# percent-encoded inside another parameter (`?next=%2Fadmin%2Fgjester%2F%3Fq%3DSynne`).
# The value runs to the next `&` (or `%26` when encoded), space, quote or `#`.
# An empty value has nothing to hide and is left alone.
_NAMES = "|".join(re.escape(name) for name in sorted(FREE_TEXT_PARAMS))
_FREE_TEXT = re.compile(
    rf"""(?P<plain>[?&](?:{_NAMES})=)[^&\s"'#]+"""
    rf"""|(?P<encoded>(?:%3[Ff]|%26)(?:{_NAMES})%3[Dd])(?:(?!%26)[^&\s"'#])+"""
)


def _mask(match: re.Match[str]) -> str:
    if match["segment"] in NOT_LINK_CODES:
        return match[0]
    before = match.string[match.start() - 1 : match.start()]
    if before == ":" and match["slashes"].startswith("//") and not match["origin"]:
        return match[0]  # the `//` of a `scheme://host` address, not a path
    return f"{match['origin'] or ''}{match['slashes']}[code]"


def mask_link_codes(message: str) -> str:
    """NFR-4, AD-15: `message` with every link code as `[code]` and every guest
    search as `[search]`.

    First the value of every `FREE_TEXT_PARAMS` parameter, so a name is never
    read as a path or a code. Then two passes for link codes. First the first
    segment of every path, whatever its length, because a mistyped code is
    nearly a real one, and whether the slashes are
    written `/` or `%2F` and follow a space, a bracket, a colon or similar. That
    includes the first folder of a file path (the autoreloader's «/home/user/…»
    becomes «/[code]/user/…»), which is harmless. Then any bare 22-character
    code with no slash around it. `/`, `http://127.0.0.1:8000/`, `HTTP/1.1` and
    paths under `NOT_LINK_CODES` (`/admin/logg-inn/?next=/admin/`) are left as
    they are.
    """
    message = _FREE_TEXT.sub(lambda m: f"{m['plain'] or m['encoded']}[search]", message)
    return _BARE_CODE.sub("[code]", _PATH.sub(_mask, message))


class MaskLinkCodes(logging.Filter):
    """NFR-4, AD-15: masks link codes and guest searches in every record a handler
    writes.

    The message is formatted first (`getMessage()`), because Django passes the
    path as an argument, then masked and stored back with no arguments left.
    A traceback is formatted into `exc_text` and masked, and `exc_info` cleared,
    so no formatter prints it again unmasked; `stack_info` is masked too. A
    record whose message cannot be formatted is passed on unchanged, so logging
    never breaks a request. It never drops a record.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            message = record.getMessage()
        except Exception:
            return True
        record.msg = mask_link_codes(message)
        record.args = ()
        if record.exc_info:
            record.exc_text = logging.Formatter().formatException(record.exc_info)
            record.exc_info = None
        if record.exc_text:
            record.exc_text = mask_link_codes(record.exc_text)
        if record.stack_info:
            record.stack_info = mask_link_codes(record.stack_info)
        return True


class BelowWarning(logging.Filter):
    """AD-15: passes only records below WARNING, so the debug console and the
    `errors` handler never print the same line twice."""

    def filter(self, record: logging.LogRecord) -> bool:
        return record.levelno < logging.WARNING


class LogBudget(logging.Filter):
    """Story 6.6 follow-up: caps repeated records so a flood cannot bury the rest.

    At most `per_window` records pass per window of `window` seconds (a fixed
    window from its first record) for each source: logger, level, file and line,
    plus the response status Django puts on `django.request` records and an
    optional `budget_key` from `extra`. A source is fixed in the code, so the
    refused-login lines with their different digests, or Django's 404s for any
    path, share one budget, also after `MaskLinkCodes` has formatted the message,
    while 404, 403, 429 and 500 lines, and failed and refused logins, each keep
    their own. The record that reaches the cap passes with a note that further
    lines are dropped, and the first record of a later window says how many were.
    Each process keeps its own count; on Vercel that is per function instance.
    """

    def __init__(
        self,
        per_window: int = 20,
        window: float = 60.0,
        clock: Callable[[], float] = time.monotonic,
    ):
        super().__init__()
        self.per_window, self.window, self.clock = per_window, window, clock
        self._lock = threading.Lock()
        # source -> (window start, records passed, records dropped)
        self._budgets: dict[tuple, tuple[float, int, int]] = {}

    def filter(self, record: logging.LogRecord) -> bool:
        source = (
            record.name,
            record.levelno,
            record.pathname,
            record.lineno,
            getattr(record, "status_code", None),
            getattr(record, "budget_key", None),
        )
        now = self.clock()
        with self._lock:
            started, passed, dropped = self._budgets.get(source, (now, 0, 0))
            if now - started >= self.window:
                started, passed = now, 0
            if passed > self.per_window:
                self._budgets[source] = (started, passed, dropped + 1)
                return False
            self._budgets[source] = (started, passed + 1, 0)
        if passed == self.per_window:
            note = "limit reached: similar lines are dropped for the rest of this minute"
        elif dropped:
            note = f"{dropped} similar lines were dropped before this one"
        else:
            return True
        try:
            message = record.getMessage()
        except Exception:
            return True  # an unformattable record passes as it is, without the note
        record.msg = f"{message} ({note})"
        record.args = ()
        return True
