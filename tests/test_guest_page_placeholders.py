"""No guest page shows an editorial placeholder except the approved ones (DW-37, Story 7.4).

Every guest address is opened for every guest, before and after the
deadline, and every square-bracket token with a letter in it («[stilling]»,
«[forslag]», «[tid]») is collected from the HTML outside `script` and `style`,
so a placeholder in visible text and in an attribute (`alt`, `aria-label`,
`content`) both count. Only three pages may have any, and exactly the approved
ones: Rikke's job title on Vår historie (her decision 2026-11-23: it stays
until after hand-in) and the unknown facts on Program and Praktisk informasjon
(her approval 2026-11-29, spec-7-4). The match is exact, so filling in a fact
fails here until its exception is removed, and a new placeholder anywhere
fails until it is approved and listed. The same rule is checked on every guest
template's source, which also covers states a GET cannot reach.
"""

import datetime
import re
from pathlib import Path

import pytest
from django.test import Client
from django.utils import timezone

from wedding.models import Guest, Settings

pytestmark = pytest.mark.django_db

ROOT = Path(__file__).resolve().parent.parent

# Each guest-page address under /<code>/ (guests/urls.py), the RSVP steps
# (wedding/rsvp/steps.py) and «Svaret er sendt» and «Slik betaler du» included.
GUEST_PATHS = (
    "",
    "program/",
    "praktisk/",
    "historie/",
    "personvern/",
    "svar/",
    "svar/dager/",
    "svar/overnatting/",
    "svar/maltider/",
    "svar/allergier/",
    "svar/fjelltur/",
    "svar/se-over/",
    "svar/sendt/",
    "svar/betal/",
)

# The approved placeholders, also listed in the PRD changelog (2026-12-04).
APPROVED = {
    "historie/": {"[stilling]"},
    "program/": {"[tid]", "[turmål og møtested]"},
    "praktisk/": {
        "[adresse]",
        "[antall minutter]",
        "[antall timer]",
        "[antrekk]",
        "[kollektivtransport og eventuell skyss]",
        "[parkeringsinformasjon]",
        "[rute]",
        "[tid]",
        "[transport til og fra kirka]",
        "[turmål]",
        "[veibeskrivelse]",
    },
}

# The 404 page under a valid code, the privacy page's way back to a step, and
# «Betal senere» on the sent page are other renderings of the same templates.
EXTRA_GUEST_PATHS = ("svar/ukjent/", "personvern/?steg=dager", "svar/sendt/?betal=senere")
# Pages without a code and the status each must answer with.
PLAIN_PATHS = {"/": 200, "/personvern/": 200, "/ukjent0000000000000000/": 404, "/robots.txt": 200}
# Every template a guest can be shown, also in states a GET cannot reach (a draft
# offer, a conflict, an error after «Fortsett»): read as source, comments removed.
GUEST_TEMPLATE_DIRS = (
    ROOT / "guests" / "templates",
    ROOT / "wedding" / "rsvp" / "templates",
    ROOT / "wedding" / "templates",
)
APPROVED_TEMPLATES = {
    "our_story.html": APPROVED["historie/"],
    "programme.html": APPROVED["program/"],
    "practical.html": APPROVED["praktisk/"],
}

# A bracketed run with at least one letter, or an editorial «[?]», «[…]» or «[...]»
# (the PRD's 2026-11-29 changelog forbids `[? ...]`); `[]`, `[0]` and template
# braces are not placeholders.
PLACEHOLDER = re.compile(
    r"\[[^\[\]<>{}\"]*[A-Za-zÆØÅæøå][^\[\]<>{}\"]*\]|\[\s*(?:\?+|…|\.\.\.)\s*\]"
)


def placeholders(html: str) -> set[str]:
    """Placeholders in rendered HTML, outside `script`, `style` and HTML comments."""
    shown = re.sub(r"<(script|style)\b.*?</\1>", " ", html, flags=re.DOTALL | re.IGNORECASE)
    shown = re.sub(r"<!--.*?-->", " ", shown, flags=re.DOTALL)
    return set(PLACEHOLDER.findall(shown))


def template_placeholders(source: str) -> set[str]:
    """Placeholders in a template's source, outside Django comments."""
    source = re.sub(r"{%\s*comment\b.*?{%\s*endcomment\s*%}", " ", source, flags=re.DOTALL)
    source = re.sub(r"{#.*?#}", " ", source, flags=re.DOTALL)
    return placeholders(source)


def _codes() -> list[str]:
    """Every guest's link code in the database, so a guest the seed adds is never missed."""
    return list(Guest.objects.order_by("pk").values_list("code", flat=True))


def _found_per_path() -> dict[str, set[str]]:
    """The placeholders on each path, over all guests. A redirect is skipped, but every
    path must render (200) for some guest, so no path drops out of the check."""
    found: dict[str, set[str]] = {}
    for code in _codes():
        for path in (*GUEST_PATHS, *EXTRA_GUEST_PATHS):
            response = Client().get(f"/{code}/{path}")
            if 300 <= response.status_code < 400:
                continue
            expected = 404 if path == "svar/ukjent/" else 200
            assert response.status_code == expected, (code, path, response.status_code)
            found.setdefault(path, set()).update(placeholders(response.content.decode()))
    assert set(found) == {*GUEST_PATHS, *EXTRA_GUEST_PATHS}
    for path, status in PLAIN_PATHS.items():
        response = Client().get(path)
        assert response.status_code == status, path
        found[path] = placeholders(response.content.decode())
    return found


def test_the_pattern_finds_placeholders_and_ignores_code_and_comments():
    assert placeholders(
        '<p>Rikke er [stilling].</p><img alt="[bilde]"><meta content="[forslag]">'
    ) == {"[stilling]", "[bilde]", "[forslag]"}
    assert placeholders("<SCRIPT>const a = [x];</SCRIPT><p>[]</p><p>[0]</p><!-- [y] -->") == set()
    assert placeholders("<p>[Åse]</p>") == {"[Åse]"}
    assert placeholders("<p>[?]</p><p>[…]</p><p>[...]</p><p>[? tid]</p>") == {
        "[?]",
        "[…]",
        "[...]",
        "[? tid]",
    }
    assert template_placeholders("{# [a] #}{% comment %}[b]{% endcomment %}<p>[c]</p>") == {"[c]"}


@pytest.mark.parametrize("closed", [False, True], ids=["open", "after-deadline"])
def test_only_the_approved_placeholders_are_on_guest_pages(seeded_with_answers, closed):
    if closed:
        updated = Settings.objects.filter(pk=1).update(
            rsvp_deadline=timezone.localdate() - datetime.timedelta(days=2)
        )
        assert updated == 1
    found = _found_per_path()
    unexpected = {
        path: tokens - APPROVED.get(path, set())
        for path, tokens in found.items()
        if tokens - APPROVED.get(path, set())
    }
    assert unexpected == {}
    # The approved ones are still there: a filled-in fact must take its exception with it.
    for path, tokens in APPROVED.items():
        assert found[path] == tokens, path


def test_no_guest_template_has_an_unapproved_placeholder_in_any_state():
    """The same rule for the templates' source, which also covers what only a draft
    cookie, a POST or a conflict shows."""
    found = {
        path.relative_to(ROOT).as_posix(): tokens
        for directory in GUEST_TEMPLATE_DIRS
        for path in directory.rglob("*.html")
        if (tokens := template_placeholders(path.read_text(encoding="utf-8")))
        != APPROVED_TEMPLATES.get(path.name, set())
    }
    assert found == {}
