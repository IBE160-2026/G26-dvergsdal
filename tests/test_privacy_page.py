"""Story 7.1 (FR-66, NFR-3, UX-DR21, UX-DR31): the privacy page and draft-safe entry."""

import re

import pytest
from django.core import signing
from django.urls import reverse

from tests.helpers import checked_radios, main_html, page_text, ticked_boxes
from tests.test_rsvp_allergies import SIGMUND, _sigmund_to_allergies
from wedding.models import Allergy, Consent, HouseholdAnswer, Submission
from wedding.rsvp.draft import COOKIE_NAME, SALT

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
    assert re.search(
        r'<button\b[^>]*name="action"[^>]*value="privacy"[^>]*>\s*Personvern\s*</button>', html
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
