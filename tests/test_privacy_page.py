"""Story 7.1 (FR-66, NFR-3, UX-DR21, UX-DR31): the privacy page and draft-safe entry."""

import re
from pathlib import Path

import pytest
from django.core import signing
from django.urls import reverse

from tests.helpers import checked_radios, main_html, page_text, tag_attrs, ticked_boxes
from tests.test_rsvp_allergies import SIGMUND, _sigmund_to_allergies
from tests.test_rsvp_hike_check import _sigmund_to_check
from wedding.models import Allergy, Consent, HouseholdAnswer, Submission
from wedding.rsvp.draft import COOKIE_NAME, MAX_AGE, SALT

HEADINGS = (
    "Hva vi lagrer, og hvorfor",
    "Hvem som ser det",
    "Når det slettes",
    "Rettighetene dine",
    "Trekke samtykket",
)


def _privacy(code=None):
    if code is None:
        return reverse("guests:privacy_public")
    return reverse("guests:privacy", args=[code])


def test_the_public_page_explains_the_policy_without_household_access(
    client, seeded_with_answers, django_assert_num_queries
):
    with django_assert_num_queries(0):
        response = client.get(_privacy())

    html = response.content.decode()
    text = page_text(main_html(html))
    assert response.status_code == 200
    assert response["X-Robots-Tag"] == "noindex"
    assert "no-store" in response["Cache-Control"]
    assert "Personvern" in text
    for title in HEADINGS:
        assert title in text
    for private in ("Rikke", "Valdemar", "Sigmund", "bestemor", "Hardingasete", "tel:", SIGMUND):
        assert private not in html
    assert 'href="data:,"' in html
    assert 'aria-label="Invitasjonen"' not in html
    assert response.context["back_url"] == reverse("guests:private_invitation")
    g1 = client.get(reverse("guests:private_invitation")).content.decode()
    assert re.search(rf'<a\b[^>]*href="{_privacy()}"[^>]*>Personvern</a>', g1)


def test_the_invitation_page_has_context_and_only_the_configured_back_links(
    client, seeded_with_answers
):
    response = client.get(_privacy(SIGMUND), {"next": "https://example.com", "fra": "evil"})
    html = response.content.decode()
    text = page_text(main_html(html))

    assert response.status_code == 200
    assert response.context["back_url"] == reverse("guests:front_page", args=[SIGMUND])
    assert "Rikke og Valdemar har felles ansvar" in text
    assert "Hardingasete" in text
    assert "Google Maps" in text
    assert "Googles personvernregler" in text
    assert "tel:" in html
    for phrase in (
        "berettigede interesse",
        "uttrykkelig samtykke",
        "rettslig plikt",
        "31. august 2028",
        "30 dager",
        "klage til Datatilsynet",
    ):
        assert phrase in text
    anchor = re.search(r'<a\b[^>]*href="https://www.datatilsynet.no/[^>]*>', html)
    assert anchor
    assert 'rel="noreferrer"' in anchor[0]
    assert "example.com" not in html
    assert COOKIE_NAME not in response.cookies


def test_unknown_personal_link_keeps_the_public_fallback(client, seeded_with_answers):
    response = client.get(_privacy("unknown"))

    assert response.status_code == 404
    assert "Dette er en privat invitasjon" in response.content.decode()
    assert _privacy() in response.content.decode()


@pytest.mark.parametrize(
    "route", ["front_page", "programme", "practical", "our_story", "rsvp_sent"]
)
def test_guest_footers_open_the_same_qualified_privacy_page(client, seeded_with_answers, route):
    url = reverse(f"guests:{route}", args=[SIGMUND])
    html = client.get(url).content.decode()

    footer = html[html.index("<footer") : html.index("</footer>")]
    assert re.search(rf'<a\b[^>]*href="{_privacy(SIGMUND)}"[^>]*>Personvern</a>', footer)


@pytest.mark.parametrize("check_suffix", ["", "?fra=se-over"])
def test_consent_button_saves_a_draft_and_opens_privacy_without_validating(
    client, seeded, check_suffix
):
    sigmund, bestemor = _sigmund_to_allergies(client)
    step = reverse("guests:rsvp_step", args=[SIGMUND, "allergier"]) + check_suffix
    html = client.get(step).content.decode()
    target_models = (Allergy, Consent, HouseholdAnswer, Submission)
    before = [model.objects.count() for model in target_models]
    # Round five 2a: «Les mer om personvern» opens the privacy pop-up with
    # JavaScript; without it, it is still this submit (AD-1).
    assert re.search(
        r'<button\b(?=[^>]*name="action")(?=[^>]*value="privacy")(?=[^>]*formnovalidate)'
        r'(?=[^>]*data-info-dialog="info-personvern")[^>]*>\s*Les mer om personvern\s*</button>',
        html,
    )

    response = client.post(
        step,
        {
            "action": "privacy",
            f"allergy_none_{sigmund}": "yes",
            f"allergies_{bestemor}": "lactose",
            f"note_{bestemor}": "Mat uten melk",
            f"consent_{bestemor}": "yes",
        },
    )

    assert response.status_code == 303
    assert response["Location"].startswith(_privacy(SIGMUND))
    draft = signing.loads(response.cookies[COOKIE_NAME].value, salt=SALT)
    assert "allergies" not in draft["done"]
    privacy = client.get(response["Location"])
    assert privacy.context["back_url"] == step
    returned = client.get(privacy.context["back_url"]).content.decode()
    assert "Mat uten melk" in returned
    assert f"allergy_none_{sigmund}" in ticked_boxes(returned)
    assert f"allergies_{bestemor}_lactose" in ticked_boxes(returned)
    assert checked_radios(returned)[f"consent_{bestemor}"] == "yes"
    assert "Feil: Kryss av" not in returned
    assert [model.objects.count() for model in target_models] == before


# Story 7.3 follow-up (spec-7-3-no-silent-loss-from-the-form.md): every in-page way
# off a form step keeps what was typed; the footer «Personvern» saves unvalidated.

FOOTER_BUTTON = re.compile(
    r'<button\b(?=[^>]*form="rsvp-form")(?=[^>]*name="action")(?=[^>]*value="privacy")'
    r"(?=[^>]*formnovalidate)[^>]*>Personvern</button>"
)
# Round five 2a (Rikke, 2026-12-09): the line about when the step is kept left the
# allergy step with the rest of the long text.
KEPT_LINE = "Det du skriver her, blir tatt vare på"


def _form_url(slug=""):
    return reverse("guests:rsvp", args=[SIGMUND]) + (f"{slug}/" if slug else "")


def _footer(html):
    return html[html.index("<footer") : html.index("</footer>")]


def _to_step(client, slug):
    """Sigmund's household through every step before `slug`; returns (sigmund, bestemor)."""
    sigmund, bestemor = _sigmund_to_allergies(client)
    if slug == "fjelltur":
        client.post(
            _form_url("overnatting"),
            {f"overnight_{sigmund}": "yes", f"overnight_{bestemor}": "yes"},
        )
        client.post(_form_url("maltider"), {"action": "continue"})
        client.post(_form_url("allergier"), {"action": "continue"})
    return sigmund, bestemor


@pytest.mark.parametrize(
    ("slug", "label", "posted"),
    [
        ("", "Tilbake til hvem kommer", lambda s, b: {f"attendance_{s}": "yes"}),
        ("dager", "Tilbake til dager", lambda s, b: {"whole": "no"}),
        ("overnatting", "Tilbake til overnatting", lambda s, b: {f"overnight_{s}": "yes"}),
        ("maltider", "Tilbake til måltider", lambda s, b: {f"meals_{s}": "friday_dinner"}),
        ("fjelltur", "Tilbake til fjelltur fredag", lambda s, b: {f"hike_{s}": "maybe"}),
    ],
)
def test_footer_privacy_keeps_an_unfinished_step_and_returns_to_it(
    client, seeded, slug, label, posted
):
    sigmund, bestemor = _to_step(client, slug)
    step = _form_url(slug)
    footer = _footer(client.get(step).content.decode())
    assert FOOTER_BUTTON.search(footer)
    data = posted(sigmund, bestemor)

    response = client.post(step, data | {"action": "privacy"})

    assert response.status_code == 303
    assert response["Location"] == f"{_privacy(SIGMUND)}?steg={slug or 'hvem-kommer'}"
    privacy = client.get(response["Location"])
    assert privacy.context["back_url"] == step
    assert privacy.context["back_label"] == label
    returned = client.get(step).content.decode()
    for name, value in data.items():
        assert checked_radios(returned)[name] == value
    assert "Feil:" not in returned


def test_footer_privacy_from_allergies_keeps_an_unfinished_note(client, seeded):
    _, bestemor = _sigmund_to_allergies(client)
    step = _form_url("allergier")
    html = client.get(step).content.decode()
    assert FOOTER_BUTTON.search(_footer(html))
    assert KEPT_LINE not in page_text(main_html(html))

    response = client.post(step, {"action": "privacy", f"note_{bestemor}": "Tål ikke selleri"})

    assert response.status_code == 303
    assert response["Location"] == f"{_privacy(SIGMUND)}?steg=allergier"
    assert "allergies" not in signing.loads(response.cookies[COOKIE_NAME].value, salt=SALT)["done"]
    privacy = client.get(response["Location"])
    assert privacy.context["back_label"] == "Tilbake til allergier og matbehov"
    assert "Tål ikke selleri" in client.get(privacy.context["back_url"]).content.decode()


def test_footer_privacy_from_the_check_page_sends_nothing_and_returns(client, seeded):
    _sigmund_to_check(client)
    check = _form_url("se-over")
    assert FOOTER_BUTTON.search(_footer(client.get(check).content.decode()))
    stored = (Allergy, Consent, HouseholdAnswer, Submission)
    counts = [model.objects.count() for model in stored]

    response = client.post(check, {"action": "privacy"})

    assert response.status_code == 303
    assert response["Location"] == f"{_privacy(SIGMUND)}?steg=se-over"
    assert COOKIE_NAME not in response.cookies
    assert [model.objects.count() for model in stored] == counts
    privacy = client.get(response["Location"])
    assert privacy.context["back_url"] == check
    assert privacy.context["back_label"] == "Tilbake til svaret ditt"

    # «Send svaret» still works with the fields the returned page renders.
    client.handler.enforce_csrf_checks = True
    returned = client.get(privacy.context["back_url"]).content.decode()
    hidden = [
        tag_attrs(tag) for tag in re.findall(r"<input\b[^>]*>", returned) if 'type="hidden"' in tag
    ]
    fields = {attributes["name"]: attributes["value"] for attributes in hidden}
    assert {"csrfmiddlewaretoken", "innsending", "sum"} <= fields.keys()
    sent = client.post(check, fields | {"action": "send"})

    assert sent.status_code == 303
    assert sent["Location"] == reverse("guests:rsvp_sent", args=[SIGMUND])
    assert HouseholdAnswer.objects.count() == counts[stored.index(HouseholdAnswer)] + 1


def test_footer_privacy_on_the_check_page_without_a_draft_is_harmless(client, seeded):
    response = client.post(_form_url("se-over"), {"action": "privacy"})

    assert response.status_code == 303
    assert response["Location"] == f"{_privacy(SIGMUND)}?steg=se-over"
    assert COOKIE_NAME not in response.cookies
    assert Submission.objects.count() == 0


def test_footer_privacy_from_a_step_opened_by_endre_keeps_fra(client, seeded):
    _sigmund_to_allergies(client)
    step = _form_url("dager") + "?fra=se-over"

    response = client.post(step, {"action": "privacy", "whole": "yes"})

    assert response["Location"] == f"{_privacy(SIGMUND)}?steg=dager&fra=se-over"
    assert client.get(response["Location"]).context["back_url"] == step


@pytest.mark.parametrize("steg", ["finnes-ikke", "sum", "sendt", ""])
def test_an_unknown_step_on_the_privacy_page_goes_back_to_the_invitation(
    client, seeded_with_answers, steg
):
    response = client.get(_privacy(SIGMUND), {"steg": steg, "fra": "se-over"})

    assert response.context["back_url"] == reverse("guests:front_page", args=[SIGMUND])
    assert response.context["back_label"] == "Tilbake til invitasjonen"


def test_the_footer_stays_a_link_off_the_form(client, seeded):
    html = client.get(reverse("guests:front_page", args=[SIGMUND])).content.decode()

    assert not FOOTER_BUTTON.search(html)
    assert re.search(rf'<a\b[^>]*href="{_privacy(SIGMUND)}"[^>]*>Personvern</a>', _footer(html))


@pytest.mark.parametrize("guest_link", [False, True])
def test_the_draft_paragraph_matches_how_the_draft_is_kept(client, seeded_with_answers, guest_link):
    """Story 7.1 follow-up (DW-47): the «Kladd» text states the facts the code enforces.

    The behaviour behind each sentence is tested elsewhere: consent-gated storage on send
    (Story 2.6b, tests/test_rsvp_send*.py), «Nei, begynn på nytt» (Story 2.9) and the
    deadline (Story 4.3). `write_draft` re-signs the cookie on every save, so the 90 days
    count from the last save.
    """
    url = _privacy(SIGMUND) if guest_link else reverse("guests:privacy_public")
    html = client.get(url).content.decode()
    match = re.search(r'<div id="kladd">(.*?)</div>', html, re.S)
    assert match, "the privacy page has no «Kladd» block"
    text = " ".join(re.sub(r"<[^>]+>", " ", match.group(1)).split())
    assert f"{MAX_AGE.days} dager etter at du sist lagret noe i den" in text
    assert "allergier du har skrevet inn uten å gi samtykke, også for andre i husstanden" in text
    assert "Den som åpner invitasjonen i samme nettleser, kan se kladden." in text
    assert "Vi lagrer det ikke hos oss før du sender svaret." in text
    assert "når du åpner invitasjonen etter svarfristen" in text
    assert "Allergier uten samtykke blir ikke lagret hos oss når du sender." in text
    assert "forsvinner når du lukker nettleseren" in text
    assert "«Nei, begynn på nytt»" in text
    offer = Path(__file__).parent.parent / "wedding/rsvp/templates/rsvp/draft_offer.html"
    assert "Nei, begynn på nytt" in offer.read_text(encoding="utf-8")
