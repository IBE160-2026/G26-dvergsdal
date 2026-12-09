"""Round five 2a (spec-runde-fem-skjema-tekst.md): the RSVP form's pop-ups, the
overnight question in «du»/«dere», «Se over svarene» and the wood forward button.

Rikke, 2026-12-09: the days step opens the programme, the overnight step
Praktisk's «Hardingasete og hyttene» and the allergy step the privacy text in a
«pop up vindu som kan krysses ut igjen». Each pop-up shows the page's own
include, so there is one source per text; without JavaScript the buttons go to
the pages (AD-1).
"""

import re
from pathlib import Path

import pytest
from django.test import Client

from tests.helpers import log_in_as, main_html, page_text, tag_attrs
from wedding.models import Guest, Household, Settings

SIGMUND = "test-sigmund0000000000"
SYNNE = "test-synne000000000000"  # one invited, «deg»
ROOT = Path(__file__).resolve().parent.parent

pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("local_env")]


def _ids(code: str) -> list[int]:
    household = Guest.objects.get(code=code).household
    return list(household.guests.order_by("id").values_list("id", flat=True))


def _url(code: str, slug: str = "") -> str:
    return f"/{code}/svar/{slug}/" if slug else f"/{code}/svar/"


def _get(client, code: str, slug: str = "") -> str:
    response = client.get(_url(code, slug))
    assert response.status_code == 200
    return response.content.decode()


def _to_overnight(client, code: str) -> list[int]:
    """Everyone «Kommer», the whole weekend."""
    ids = _ids(code)
    client.post(_url(code), {f"attendance_{guest_id}": "yes" for guest_id in ids})
    client.post(_url(code, "dager"), {"whole": "yes"})
    return ids


def _to_allergies(client, code: str) -> list[int]:
    ids = _to_overnight(client, code)
    client.post(_url(code, "overnatting"), {f"overnight_{guest_id}": "no" for guest_id in ids})
    response = client.post(_url(code, "maltider"), {"action": "continue"})
    assert response["Location"] == _url(code, "allergier")
    return ids


def _dialog(html: str, dialog_id: str) -> str:
    """The `<dialog>` with `dialog_id`, from its tag to its end."""
    start = html.index(f'id="{dialog_id}"')
    start = html.rindex("<dialog", 0, start)
    return html[start : html.index("</dialog>", start) + len("</dialog>")]


def _opener(html: str, dialog_id: str) -> dict[str, str]:
    tag = re.search(rf'<(?:a|button)\b[^>]*data-info-dialog="{dialog_id}"[^>]*>', html).group(0)
    return tag_attrs(tag)


def _opener_html(html: str, dialog_id: str) -> str:
    """The opener link from its tag to `</a>`."""
    start = html.index(f'data-info-dialog="{dialog_id}"')
    start = html.rindex("<a", 0, start)
    return html[start : html.index("</a>", start)]


def _assert_new_tab_hint(html: str, dialog_id: str) -> None:
    """Without JavaScript the link opens a new tab, and says so to screen readers."""
    assert '<span class="visually-hidden" data-new-tab> (åpnes i ny fane)</span>' in _opener_html(
        html, dialog_id
    )


def _include(name: str) -> str:
    return (ROOT / "guests" / "templates" / "guests" / "includes" / name).read_text("utf-8")


def _assert_dialog_frame(html: str, dialog_id: str, title: str) -> str:
    """The pop-up pattern: a modal paper sheet after the form, its heading and an
    cross button named «Lukk» at the top, a body that scrolls and takes focus, no form inside."""
    dialog = _dialog(html, dialog_id)
    attrs = tag_attrs(re.match(r"<dialog\b[^>]*>", dialog).group(0))
    assert attrs["class"] == "guest-dialog paper-sheet info-dialog"
    assert attrs["aria-labelledby"] == f"{dialog_id}-tittel"
    assert f'<h2 id="{dialog_id}-tittel">{title}</h2>' in dialog
    close = re.search(r"<button\b[^>]*data-info-dialog-close[^>]*>", dialog).group(0)
    assert tag_attrs(close)["aria-label"] == "Lukk"
    assert tag_attrs(close)["type"] == "button"
    assert dialog.index("data-info-dialog-close") < dialog.index('class="info-dialog__body"')
    body = re.search(r'<div class="info-dialog__body"[^>]*>', dialog).group(0)
    assert tag_attrs(body)["tabindex"] == "0"
    assert "<form" not in dialog
    assert html.index("</form>") < html.index(dialog)
    assert html.count("<dialog") == 2  # this one and the leave warning
    return dialog


def test_the_days_step_opens_the_programme_in_a_pop_up(client, seeded):
    """«Se programmet» replaces the list of days; the pop-up shows the programme's
    «komme tidligere» sheet and the three day sheets with their prices."""
    _to_overnight(client, SIGMUND)
    html = _get(client, SIGMUND, "dager")
    opener = _opener(html, "info-programmet")
    assert opener["href"] == f"/{SIGMUND}/program/"
    assert opener["target"] == "_blank"
    assert opener["rel"] == "noopener"
    assert "button--secondary" in opener["class"]
    assert "Se programmet" in page_text(main_html(html))
    _assert_new_tab_hint(html, "info-programmet")
    dialog = _assert_dialog_frame(html, "info-programmet", "Programmet")
    text = page_text(dialog)
    assert "For de som ønsker å komme tidligere" in text
    assert "Dette er ikke noe vi forventer." in text
    # The parts' headings are one level below the pop-up's h2.
    for day in ("Fredag", "Lørdag", "Søndag"):
        assert f'-overskrift">{day}</h3>' in dialog
    assert dialog.count("<h2") == 1
    assert dialog.count("<h4>Godt å vite</h4>") == 3
    assert "Badstue, stamp og mingling" in text
    assert "Middagen betales selv: 340 kr." in text
    # In the pop-up the parts have no paper sheet of their own.
    assert 'class="paper-sheet' not in dialog.split(">", 1)[1]


def test_the_overnight_step_opens_hardingasete_in_a_pop_up(client, seeded):
    _to_overnight(client, SIGMUND)
    html = _get(client, SIGMUND, "overnatting")
    opener = _opener(html, "info-hardingasete")
    assert opener["href"] == f"/{SIGMUND}/praktisk/#stedet"
    assert (opener["target"], opener["rel"]) == ("_blank", "noopener")
    assert "Praktisk informasjon om Hardingasete" in page_text(main_html(html))
    _assert_new_tab_hint(html, "info-hardingasete")
    dialog = _assert_dialog_frame(html, "info-hardingasete", "Praktisk informasjon")
    text = page_text(dialog)
    assert '-overskrift">Hardingasete og hyttene</h3>' in dialog
    assert "<h4>Vil dere bo et annet sted?</h4>" in dialog
    assert "Vi skal feire bryllupet på Hardingasete, et gammelt gårdstun i Hardanger." in text
    assert "Sengetøy og håndklær er inkludert." in text
    # The step says it already, so the pop-up leaves out the «Nei» line.
    assert "Svar da «Nei» på overnatting i svarskjemaet." not in text
    # Outside links open a new tab, so the form stays.
    for link in re.findall(r'<a href="https://[^"]*"[^>]*>', dialog):
        assert (tag_attrs(link)["target"], tag_attrs(link)["rel"]) == (
            "_blank",
            "noopener noreferrer",
        )
    assert len(re.findall(r'<a href="https://', dialog)) == 2


def test_the_pages_keep_their_own_headings_and_lines(client, seeded):
    """Outside the pop-ups the includes render as before."""
    html = client.get(f"/{SIGMUND}/praktisk/").content.decode()
    assert '<h2 id="stedet-overskrift">Hardingasete og hyttene</h2>' in html
    assert "Svar da «Nei» på overnatting i svarskjemaet." in page_text(html)
    assert '<a href="https://www.hardingasete.no/" rel="noreferrer">' in html
    html = client.get(f"/{SIGMUND}/personvern/").content.decode()
    assert '<h2 id="sletting-overskrift">Når det slettes</h2>' in html


def test_the_allergy_step_opens_the_privacy_text_in_a_pop_up(client, seeded):
    """The privacy page's sections, without the withdrawal buttons, which post to
    the privacy page; without JavaScript the button is the privacy submit."""
    _to_allergies(client, SIGMUND)
    html = _get(client, SIGMUND, "allergier")
    opener = _opener(html, "info-personvern")
    assert (opener["type"], opener["name"], opener["value"]) == ("submit", "action", "privacy")
    assert re.search(r'<button\b[^>]*formnovalidate[^>]*data-info-dialog="info-personvern"', html)
    dialog = _assert_dialog_frame(html, "info-personvern", "Personvern")
    text = page_text(dialog)
    for heading in (
        "Hva vi lagrer, og hvorfor",
        "Hvem som ser det",
        "Når det slettes",
        "Rettighetene dine",
        "Trekke samtykket",
    ):
        assert heading in text
    assert "Trekk samtykket for" not in text
    assert "Ingen allergiopplysninger lagret." not in text
    # The pop-up covers the page's bottom, so the contact line points elsewhere.
    assert "nederst på siden" not in text
    datatilsynet = re.search(r'<a href="https://www.datatilsynet.no[^>]*>', dialog).group(0)
    assert tag_attrs(datatilsynet)["target"] == "_blank"


def test_the_csrf_failure_page_has_the_programme_prices_and_no_lone_privacy_pop_up(seeded):
    """The CSRF-failure page renders the steps too: the programme pop-up shows the
    meal prices, and the allergy step, which has no privacy button there, no pop-up."""
    client = Client()
    _to_overnight(client, SIGMUND)
    client.handler.enforce_csrf_checks = True
    response = client.post(_url(SIGMUND, "dager"), {"whole": "yes"})
    assert response.status_code == 403
    text = page_text(_dialog(response.content.decode(), "info-programmet"))
    assert "Middagen betales selv: 340 kr." in text


def test_the_programme_pop_up_says_who_covers_a_free_meal(client, seeded):
    Settings.objects.update(price_friday_dinner=0)
    _to_overnight(client, SIGMUND)
    text = page_text(_dialog(_get(client, SIGMUND, "dager"), "info-programmet"))
    assert "Middagen betales selv" not in text


@pytest.mark.parametrize(
    ("include", "page"),
    [
        ("programme-days.html", "guests/programme.html"),
        ("programme-early.html", "guests/programme.html"),
        ("practical-hardingasete.html", "guests/practical.html"),
        ("privacy-sections.html", "guests/privacy_page.html"),
    ],
)
def test_the_pages_and_the_pop_ups_share_one_include(include, page):
    """One source per text: the page renders the include the pop-up renders."""
    page_source = (ROOT / "guests" / "templates" / page).read_text("utf-8")
    dialogs = (
        ROOT / "wedding" / "rsvp" / "templates" / "rsvp" / "includes" / "info-dialogs.html"
    ).read_text("utf-8")
    assert f'{{% include "guests/includes/{include}" %}}' in page_source
    assert f'"guests/includes/{include}"' in dialogs
    assert _include(include).count("{% if not in_dialog %}paper-sheet {% endif %}") >= 1


def test_the_script_and_the_dialog_styles_are_loaded(client, seeded):
    _to_overnight(client, SIGMUND)
    html = _get(client, SIGMUND, "dager")
    assert '<script src="/static/js/rsvp-info-dialog.js" defer></script>' in html
    assert '<link rel="stylesheet" href="/static/css/guest-dialog.css">' in html
    script = (ROOT / "static" / "js" / "rsvp-info-dialog.js").read_text("utf-8")
    for part in ("showModal", "data-info-dialog-close", 'setAttribute("role", "button")'):
        assert part in script


def test_the_who_step_has_no_pop_up(client, seeded):
    html = _get(client, SIGMUND)
    assert "data-info-dialog" not in html
    assert html.count("<dialog") == 1


def test_the_couple_s_form_has_no_pop_ups(seeded):
    """The couple's mount has no guest code for the pages, so no pop-ups."""
    household = Household.objects.get(guests__code=SIGMUND)
    client = log_in_as("testpar")
    base = f"/admin/husstand/{household.pk}/svar/"
    client.post(base, {f"attendance_{guest_id}": "yes" for guest_id in _ids(SIGMUND)})
    response = client.get(f"{base}dager/")
    assert response.status_code == 200
    html = response.content.decode()
    assert "data-info-dialog" not in html
    assert "<dialog" not in html


def test_the_overnight_question_says_du_to_one_and_dere_to_more(client, seeded):
    """UX-DR51: Synne alone is «du», Sigmund and bestemor «dere»."""
    _to_overnight(client, SYNNE)
    html = _get(client, SYNNE, "overnatting")
    assert '<h1 id="sporsmal">Skal du bo på Hardingasete?</h1>' in html
    _to_overnight(client, SIGMUND)
    html = _get(client, SIGMUND, "overnatting")
    assert '<h1 id="sporsmal">Skal dere bo på Hardingasete?</h1>' in html


def _forward(html: str) -> str:
    match = re.search(
        r'<button class="button button--wood"[^>]*value="continue">([^<]*)</button>', html
    )
    assert match, "no wood forward button"
    return match.group(1)


def test_only_the_last_step_before_the_check_page_says_se_over_svarene(client, seeded):
    """Sigmund's household comes Friday, so the hike is the last step."""
    _to_allergies(client, SIGMUND)
    for slug in ("", "dager", "overnatting", "maltider", "allergier"):
        assert _forward(_get(client, SIGMUND, slug)) == "Fortsett", slug
    client.post(_url(SIGMUND, "allergier"), {"action": "continue"})
    html = _get(client, SIGMUND, "fjelltur")
    assert _forward(html) == "Se over svarene"
    assert '<button type="submit" hidden>Se over svarene</button>' in html


def test_the_who_step_never_says_se_over_svarene(client, seeded):
    """With nobody coming the who step is the last before the check page, but
    ticking «Kommer» there leads on to the days."""
    ids = _ids(SIGMUND)
    client.post(_url(SIGMUND), {f"attendance_{guest_id}": "no" for guest_id in ids})
    assert _forward(_get(client, SIGMUND)) == "Fortsett"


def test_without_friday_the_allergy_step_says_se_over_svarene(client, seeded):
    (synne,) = _ids(SYNNE)
    client.post(_url(SYNNE), {f"attendance_{synne}": "yes"})
    client.post(
        _url(SYNNE, "dager"),
        {"whole": "no", "day_groups": "shown", f"days_{synne}": ["sat", "sun"]},
    )
    client.post(_url(SYNNE, "overnatting"), {f"overnight_{synne}": "no"})
    client.post(_url(SYNNE, "maltider"), {"action": "continue"})
    assert _forward(_get(client, SYNNE, "allergier")) == "Se over svarene"
