"""No guest page shows an editorial placeholder except the approved ones (DW-37, Story 7.4).

Every guest address is opened for every seed guest, before and after the
deadline, and every square-bracket token with a letter in it («[stilling]»,
«[forslag]», «[tid]») is collected from the HTML outside `script` and `style`,
so a placeholder in visible text and in an attribute (`alt`, `aria-label`,
`content`) both count. Only three pages may have any, and exactly the approved
ones: Rikke's job title on Vår historie (her decision 2026-11-23: it stays
until after hand-in) and the unknown facts on Program and Praktisk informasjon
(her approval 2026-11-29, spec-7-4). The match is exact, so filling in a fact
fails here until its exception is removed, and a new placeholder anywhere
fails until it is approved and listed.
"""

import datetime
import re

import pytest
from django.test import Client

from tests.helpers import load_seed
from wedding.models import Settings

pytestmark = pytest.mark.django_db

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
# The pages without a code: G1, the public privacy page and G1 for an unknown code.
PLAIN_PATHS = ("/", "/personvern/", "/ukjent0000000000000000/")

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

# A bracketed run with at least one letter; `[]`, `[0]` and template braces are not placeholders.
PLACEHOLDER = re.compile(r"\[[^\[\]<>{}\"]*[A-Za-zÆØÅæøå][^\[\]<>{}\"]*\]")


def placeholders(html: str) -> set[str]:
    outside_code = re.sub(r"<(script|style)\b.*?</\1>", " ", html, flags=re.DOTALL)
    return set(PLACEHOLDER.findall(outside_code))


def _codes() -> list[str]:
    return [
        guest["code"]
        for household in load_seed()["households"]
        for guest in household["guests"]
        if guest.get("code")
    ]


def _found_per_path() -> dict[str, set[str]]:
    """The placeholders on each path, over all seed guests; redirects are skipped."""
    found: dict[str, set[str]] = {}
    for code in _codes():
        for path in GUEST_PATHS:
            response = Client().get(f"/{code}/{path}")
            assert response.status_code < 500, (code, path)
            if 300 <= response.status_code < 400:
                continue
            found.setdefault(path, set()).update(placeholders(response.content.decode()))
    for path in PLAIN_PATHS:
        found[path] = placeholders(Client().get(path).content.decode())
    return found


def test_the_pattern_finds_placeholders_and_ignores_code():
    assert placeholders('<p>Rikke er [stilling].</p><img alt="[bilde]">') == {
        "[stilling]",
        "[bilde]",
    }
    assert placeholders("<script>const a = [x];</script><p>[]</p><p>[0]</p>") == set()


@pytest.mark.parametrize("closed", [False, True], ids=["open", "after-deadline"])
def test_only_the_approved_placeholders_are_on_guest_pages(seeded_with_answers, closed):
    if closed:
        Settings.objects.filter(pk=1).update(
            rsvp_deadline=datetime.date.today() - datetime.timedelta(days=2)
        )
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
