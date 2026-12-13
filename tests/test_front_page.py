"""The invitation's front page under `/<code>/` (Story 1.5, G2).

FR-2, FR-3, FR-6, FR-7, FR-8, FR-41, UX-DR6 to UX-DR9, UX-DR51. Every row of
the story's I/O matrix for `/<code>/`: two, one and four invited, an unsafe
name, the deadline, the phones, and no writes over HTTP (FR-3, also for the
three info pages). Besides: the order of the sections and of the hero, one
`h1`, the «Les mer» links and their accessible names, each seeded household
seeing only its own names, exactly the planned images and no script but the
envelope's (its markup is in test_envelope.py). Unknown
codes are in test_private_invitation.py and test_info_pages.py, the headers
and link previews in test_guest_privacy.py. How the page looks and behaves in
a browser is MT-11 to MT-14 in docs/manual-test-plan.md.
"""

import datetime
import re
from pathlib import Path

import pytest
from django.contrib.sessions.models import Session
from django.db import connection
from django.test.utils import CaptureQueriesContext

from tests.helpers import FRONT_PAGE, load_seed, page_text, row_counts, tel_rows
from wedding.links import new_code
from wedding.models import Guest, Household, Settings
from wedding.rules.households import household_names

SEED = load_seed()
SEED_NAMES = [guest["name"] for household in SEED["households"] for guest in household["guests"]]

SIGMUND = "test-sigmund0000000000"
SYNNE = "test-synne000000000000"
ARILD = "test-arild000000000000"
NAMES_H1 = (
    '<h1 class="display-names hero__names">'
    "<span>Rikke</span> <span>&amp;</span> <span>Valdemar</span></h1>"
)
INFO_PATHS = ("program/", "praktisk/", "historie/")

pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("local_env")]


def _page(client, code: str, path: str = "") -> str:
    response = client.get(f"/{code}/{path}")
    assert response.status_code == 200
    return response.content.decode()


# The I/O matrix


@pytest.mark.parametrize(
    ("code", "household", "word"),
    [
        (SIGMUND, "Sigmund og bestemor", "dere"),
        (SYNNE, "Synne", "deg"),
        (ARILD, "Arild, Marie, Filippa og Leone", "dere"),
    ],
)
def test_household_line_and_du_or_dere(client, seeded, code, household, word):
    """FR-7, UX-DR51: the hero names the household; «deg» to one invited person,
    «dere» to two or more, in the invites line and the lead-in."""
    text = page_text(_page(client, code))
    assert f"Kjære {household}" in text
    assert f"inviterer {word} til sitt bryllup" in text
    assert f"Vi gleder oss til å feire med {word}" in text
    other = "deg" if word == "dere" else "dere"
    assert f"inviterer {other}" not in text
    assert f"feire med {other}" not in text


def test_an_unsafe_name_is_escaped(client):
    """NFR-4: a guest name is text, never HTML."""
    household = Household.objects.create()
    guest = Guest.objects.create(household=household, name="<b>Ola</b>", code=new_code())
    html = _page(client, guest.code)
    assert "&lt;b&gt;Ola&lt;/b&gt;" in html
    assert "<b>Ola</b>" not in html


@pytest.mark.parametrize(
    ("deadline", "short", "full"),
    [
        (
            datetime.date(2028, 1, 4),
            "Svar innen 4. januar 2028",
            "Svar innen tirsdag 4. januar 2028 kl. 23:59",
        ),
        (
            datetime.date(2027, 12, 31),
            "Svar innen 31. desember 2027",
            "Svar innen fredag 31. desember 2027 kl. 23:59",
        ),
    ],
)
def test_deadline_short_in_the_hero_and_full_in_the_rsvp_sheet(
    client, seeded, deadline, short, full
):
    """FR-41: the hero's deadline line has no weekday or time; the RSVP sheet has
    both. Plain spaces only, so the date can wrap at 180 CSS px."""
    Settings.objects.filter(pk=1).update(rsvp_deadline=deadline)
    html = _page(client, SIGMUND)
    hero = html[html.index('class="paper-sheet hero"') : html.index('class="lead-in"')]
    rsvp = html[html.index('id="svar"') :]
    assert short in page_text(hero)
    assert full not in page_text(hero)
    assert full in page_text(rsvp)
    assert "&nbsp;" not in html
    assert "\xa0" not in html


def test_footer_shows_both_phones_as_tel_links(client, seeded):
    """FR-6: «Spørsmål? Send oss en melding:» and one `tel:` row per contact,
    contact 1 first, with the number as typed and the link with digits only."""
    html = _page(client, SIGMUND)
    footer = html[html.index("<footer") : html.index("</footer>")]
    assert "Spørsmål? Send oss en melding:" in footer
    assert tel_rows(html) == [
        ("tel:+4700000101", "Rikke +47 000 00 101"),
        ("tel:+4700000102", "Valdemar +47 000 00 102"),
    ]


@pytest.mark.parametrize("phone", ["", "ukjent"])
def test_footer_leaves_out_a_contact_without_a_phone(client, seeded, phone):
    """FR-6: a phone with no digit, blank or not, gives no row for that contact."""
    Settings.objects.filter(pk=1).update(contact_2_phone=phone)
    html = _page(client, SIGMUND)
    assert re.findall(r'href="tel:[^"]*"', html) == ['href="tel:+4700000101"']
    assert "Valdemar" not in html[html.index("<footer") :]


def test_without_any_phone_the_footer_still_links_to_privacy(client):
    """FR-6, FR-66: skip blank phones and keep the privacy link."""
    household = Household.objects.create()
    guest = Guest.objects.create(household=household, name="Ola", code=new_code())
    html = _page(client, guest.code)
    assert f'href="/{guest.code}/personvern/"' in html.split("<footer", 1)[1]
    assert "tel:" not in html


def test_without_a_digit_in_either_phone_the_footer_still_links_to_privacy(client, seeded):
    """FR-6, FR-66: skip unusable phone values and keep the privacy link."""
    Settings.objects.filter(pk=1).update(contact_1_phone="ukjent", contact_2_phone="ukjent")
    html = _page(client, SIGMUND)
    assert f'href="/{SIGMUND}/personvern/"' in html.split("<footer", 1)[1]
    assert "tel:" not in html


@pytest.mark.parametrize(("path", "queries"), [("", 4), *((path, 3) for path in INFO_PATHS)])
def test_opening_a_guest_page_never_writes(client, seeded, path, queries):
    """FR-2, FR-3 over HTTP: a GET of the front page runs five SELECTs (the
    resolver, the household's guest names, the settings row, the answer check of
    Story 2.8) and of an info page three (the resolver, the settings row, the
    answer check), and nothing else: it creates and changes no row (household revisions
    included), sets no cookie and makes no session."""
    before = row_counts()
    revisions = list(Household.objects.values_list("id", "revision"))
    with CaptureQueriesContext(connection) as captured:
        response = client.get(f"/{SIGMUND}/{path}")
    assert response.status_code == 200
    sql = [query["sql"] for query in captured.captured_queries]
    assert len(sql) == queries + 1  # the shared link-rate-limit cache check
    assert all(statement.lstrip().upper().startswith("SELECT") for statement in sql)
    assert row_counts() == before
    assert list(Household.objects.values_list("id", "revision")) == revisions
    assert not response.cookies
    assert "Set-Cookie" not in response
    assert Session.objects.count() == 0


# Structure


def test_sections_come_in_the_approved_order(client, seeded):
    """FR-8, UX-DR6 to UX-DR9, DESIGN.md > Front page: nav bar, hero sheet, lead-in,
    «Alt om helgen», RSVP sheet, footer band."""
    html = _page(client, SIGMUND)
    marks = [
        '<nav class="nav-bar" aria-label="Invitasjonen">',
        'class="paper-sheet hero"',
        'class="lead-in"',
        "Alt om helgen",
        'id="svar"',
        "<footer",
    ]
    positions = [html.index(mark) for mark in marks]
    assert positions == sorted(positions)
    main = html[html.index("<main") : html.index("</main>")]
    for mark in marks[1:5]:
        assert mark in main, mark


def test_hero_holds_the_invitation_in_order(client, seeded):
    """FR-7, UX-DR7: illustration, «Kjære <household>», names, invites line, a
    swelled rule, date, place, a second rule, deadline line, as approved (the
    greeting moved above the names in the family user test, 2026-12-06; the seal
    and the gypsophila gave way to the rules in round two, 2026-12-08)."""
    html = _page(client, SIGMUND)
    hero = html[html.index('class="paper-sheet hero"') : html.index('class="lead-in"')]
    rules = [match.start() for match in re.finditer('class="hero__rule"', hero)]
    assert len(rules) == 2
    marks = [
        "illustrasjon.jpg",
        '<p class="hero__invites hero__greeting">Kjære Sigmund og bestemor</p>',
        "<h1",
        "inviterer",
        'class="hero__rule"',
        "Lørdag 27. mai 2028",
        "Hardingasete <span",
        "innen",
    ]
    positions = [hero.index(mark) for mark in marks]
    assert positions == sorted(positions)
    assert hero.index("Hardingasete <span") < rules[1] < hero.index("hero__deadline")
    assert NAMES_H1 in hero
    assert 'alt="Akvarell av tunet på Hardingasete."' in hero
    assert 'Hardingasete <span aria-hidden="true">·</span> Hardanger' in hero
    assert '<a href="#svar">Svar</a> innen' in hero
    assert "for <span" not in hero
    assert "hero__household" not in hero
    assert "small-caps hero__date" in hero
    assert "small-caps hero__place" in hero


def test_hero_has_no_seal_and_gypsophila_in_two_corners(client, seeded):
    """Round two, R6 and R7 (spec-runde-to-nytt-utseende.md): no seal on the
    invitation; Rikke's gypsophila branches lie top-left and bottom-right, as
    decoration; the two swelled rules are hidden from screen readers."""
    html = _page(client, SIGMUND)
    hero = html[html.index('class="paper-sheet hero"') : html.index('class="lead-in"')]
    assert "hero__seal" not in html
    assert "segl" not in hero
    # The seal is only on the envelope, drawn by the stylesheet (test_envelope.py).
    assert "<img" not in html[: html.index('class="paper-sheet hero"')]
    corners = re.findall(
        r'<img class="hero__corner hero__corner--(\w+)"\s+src="/static/img/([\w-]+\.png)"\s+alt=""',
        hero,
    )
    assert corners == [("top", "hjorne-oppe.png"), ("bottom", "hjorne-nede.png")]
    rules = re.findall(r'<svg class="hero__rule"[^>]*>', hero)
    assert len(rules) == 2
    for rule in rules:
        for attribute in ('aria-hidden="true"', 'width="84"', 'height="4"'):
            assert attribute in rule, attribute


def test_details_and_rsvp_carry_the_round_two_images(client, seeded):
    """Round two, R8 to R10: the light flower line above and below «Alt om
    helgen», each of the three photos in the oak frame, and the gypsophila still
    on the RSVP sheet."""
    html = _page(client, SIGMUND)
    details = html[html.index('<section class="details"') : html.index("</section>")]
    lines = re.findall(r'class="details__divider details__divider--(\w+)"\s+src="([^"]+)"', details)
    line = "/static/img/blomsterlinje.png"
    assert lines == [("top", line), ("bottom", line)]
    assert details.index("details__divider--top") < details.index('id="alt-om-helgen"')
    assert details.index("details__divider--bottom") > details.rindex("topic-row")
    assert details.count('<div class="photo-frame">') == 3
    assert details.count('src="/static/img/ramme-eik.png"') == 3
    rsvp = html[html.index('id="svar"') :]
    assert 'class="rsvp__flowers"' in rsvp
    assert "/static/img/brudeslor.png" in rsvp


def test_one_h1_with_the_names(client, seeded):
    """NFR-5, EXPERIENCE.md > Accessibility Floor: one `h1` per page, the names."""
    html = _page(client, SIGMUND)
    assert html.count("<h1") == 1
    assert NAMES_H1 in html


def test_nav_bar_words_and_svar(client, seeded):
    """FR-8, UX-DR6: the three nav words go to the info pages, with no separator
    characters and no current word on the front page; «Svar» jumps to #svar."""
    html = _page(client, SIGMUND)
    nav = html[html.index("<nav") : html.index("</nav>")]
    words = re.findall(r'<a href="([^"]+)"\s*>([^<]+)</a>', nav)
    assert words == [
        (f"/{SIGMUND}/program/", "Program"),
        (f"/{SIGMUND}/praktisk/", "Praktisk"),
        (f"/{SIGMUND}/historie/", "Vår historie"),
    ]
    assert re.search(r'<a class="nav-bar__svar"\s+href="#svar">Svar</a>', nav)
    assert "aria-current" not in nav
    assert "·" not in nav
    assert "|" not in nav


def test_les_mer_links_have_their_pages_and_accessible_names(client, seeded):
    """FR-8, UX-DR8: each topic's «Les mer» is an outlined button on green to its
    page, and screen readers hear which topic it is for."""
    html = _page(client, SIGMUND)
    links = re.findall(
        r'<a class="button button--on-green"\s+href="([^"]+)">'
        r'Les mer<span class="visually-hidden">([^<]+)</span></a>',
        html,
    )
    assert links == [
        (f"/{SIGMUND}/program/", " om programmet"),
        (f"/{SIGMUND}/praktisk/", " om praktisk informasjon"),
        (f"/{SIGMUND}/historie/", " om vår historie"),
    ]
    text = page_text(html)
    for title, line in (
        ("Programmet", "Hele helgen, dag for dag."),
        ("Praktisk informasjon", "Reise, hyttene, tunet og området rundt."),
        ("Vår historie", "Fra vi møttes til i dag."),
    ):
        assert f"<h3>{title}</h3>" in html
        assert line in text


def test_rsvp_sheet_is_the_jump_target(client, seeded):
    """FR-41, UX-DR7: the RSVP sheet is `#svar`, focusable by a link only and
    labelled by its heading."""
    html = _page(client, SIGMUND)
    rsvp = html[html.index('<section class="paper-sheet rsvp"') : html.index("</main>")]
    assert re.search(
        r'<section class="paper-sheet rsvp"\s+id="svar"\s+tabindex="-1"\s+'
        r'aria-labelledby="svar-heading">',
        rsvp,
    )
    assert '<h2 id="svar-heading">Svar på invitasjonen</h2>' in rsvp
    assert "Barnefritt bryllup" in rsvp
    assert re.search(r'<img[^>]*brudeslor\.png[^>]*width="180"', rsvp)


@pytest.mark.parametrize("code", [SIGMUND, SYNNE, ARILD])
def test_rsvp_sheet_links_to_the_form(client, seeded, code):
    """FR-12, FR-14, UX-DR7 (Story 2.1): every household's RSVP sheet ends with the
    primary link «Svar på invitasjonen» to its own `/<code>/svar/`, after the
    deadline line. It is a link, not a button: opening the form posts nothing.
    The page's one button is the envelope (test_envelope.py)."""
    html = _page(client, code)
    rsvp = html[html.index('<section class="paper-sheet rsvp"') : html.index("</main>")]
    link = f'<a class="button" href="/{code}/svar/">Svar på invitasjonen</a>'
    assert link in rsvp
    assert rsvp.index('class="rsvp__deadline"') < rsvp.index(link)
    assert html.count("/svar/") == 1
    assert re.findall(r"<button\b[^>]*>", html) == [
        '<button class="envelope" type="button" aria-label="Åpne invitasjonen">'
    ]
    assert "<form" not in html


def test_images_are_exactly_the_front_page_set(client, seeded):
    """NFR-7, UX-DR4: the page shows exactly the nine planned front-page images
    (their budget is in test_images.py), each with a size; everything below the
    hero loads lazily."""
    html = _page(client, SIGMUND)
    tags = re.findall(r"<img\b[^>]*>", html)
    sources = {re.search(r'src="/static/img/([^"]+)"', tag).group(1) for tag in tags}
    assert sources == set(FRONT_PAGE)
    for tag in tags:
        assert re.search(r'\swidth="\d+"', tag), tag
        assert re.search(r'\sheight="\d+"', tag), tag
    below_hero = html.index('class="lead-in"')
    for match in re.finditer(r"<img\b[^>]*>", html):
        lazy = 'loading="lazy"' in match.group(0)
        assert lazy == (match.start() > below_hero), match.group(0)


def test_no_script_but_the_envelope_no_form_and_only_our_own_host(
    client, seeded, assert_loads_only_own_host
):
    """AD-15, Story 1.5, AD-21, AD-22: no JavaScript but the paper sheets' edge
    and the envelope's two files (spec-konvolutt-apning.md), no CSRF token (so
    no cookie), and every absolute address is our own host (`tel:` links reach
    no site)."""
    html = _page(client, SIGMUND)
    assert re.findall(r"<script\b[^>]*>", html) == [
        '<script src="/static/js/paper-sheet.js" defer>',
        '<script src="/static/js/envelope-gate.js">',
        '<script src="/static/js/envelope.js" defer>',
    ]
    assert "csrfmiddlewaretoken" not in html
    assert_loads_only_own_host(html)


@pytest.mark.parametrize("index", range(len(SEED["households"])))
def test_each_household_sees_only_its_own_names(client, seeded, index):
    """FR-2: a seeded household's link shows its own names in the hero and no
    other seeded guest's name anywhere on the page."""
    household = SEED["households"][index]
    own = [guest["name"] for guest in household["guests"]]
    html = _page(client, household["guests"][0]["code"])
    assert f"Kjære {household_names(own)}" in page_text(html)
    for name in SEED_NAMES:
        if name not in own:
            assert not re.search(rf"\b{re.escape(name)}\b", html), name


def test_the_scroll_hint_sits_under_the_hero(client, seeded):
    """Family user test 2026-12-06 (Rikke chose variant C): under the hero sheet, a
    link to «Alt om helgen» with a decorative arrow and a hidden text, before the
    lead-in."""
    html = _page(client, SIGMUND)
    hint = re.search(r'<a class="scroll-hint" href="#alt-om-helgen">(.*?)</a>', html, re.DOTALL)
    assert hint
    assert html.index('class="paper-sheet hero"') < hint.start() < html.index('class="lead-in"')
    assert 'aria-hidden="true"' in hint.group(1)
    assert page_text(hint.group(1)) == "Bla ned til resten av invitasjonen"
    assert 'id="alt-om-helgen"' in html


def test_the_bottom_sheet_primary_buttons_are_the_wood_buttons(client, seeded):
    """Round three: the primary buttons in the front page's bottom sheet («Svar på
    invitasjonen», «Se eller endre svar», «Se hele svaret») are plain `.button`
    links inside `.rsvp`, the elements the stylesheet lays the walnut plaque on
    (`.rsvp .button:not(.button--secondary)`); the secondary button stays
    outlined, and no other plain `.button` is on the page."""
    html = _page(client, "test-mona0000000000000")
    sheet = html[html.index('class="paper-sheet rsvp') :]
    sheet = sheet[: sheet.index("</section>")]
    assert re.search(r'<a class="button" href="[^"]+">Svar på invitasjonen</a>', sheet)
    source = (
        Path(__file__).resolve().parent.parent
        / "guests"
        / "templates"
        / "guests"
        / "front_page.html"
    ).read_text(encoding="utf-8")
    labels = re.findall(r'<a class="button" href="[^"]+">([^<]+)</a>', source)
    assert labels == ["Se eller endre svar", "Se hele svaret", "Svar på invitasjonen"]
    first_sheet = source.index('class="paper-sheet rsvp')
    assert all(source.index(f">{label}</a>") > first_sheet for label in labels)
