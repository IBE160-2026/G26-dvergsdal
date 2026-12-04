"""Search, the household detail and invite link controls (Story 6.3, FR-51 and FR-57)."""

import re

import pytest
from django.urls import reverse
from django.utils import timezone

from tests.helpers import log_in_as, main_html, page_text
from tests.test_design_system import _css, _declarations
from wedding.actors import SYSTEM
from wedding.models import Consent, Guest
from wedding.services.households import NewGuest, create_household

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    ("search", "expected"),
    [("  øys  ", "Øystein"), ("JÆR", "Kjærli"), ("a\N{COMBINING RING ABOVE}s", "Åse")],
)
def test_the_guest_search_matches_norwegian_name_fragments(seeded_with_answers, search, expected):
    household = create_household(SYSTEM, [NewGuest("Øystein"), NewGuest("Kjærli"), NewGuest("Åse")])
    guest = household.guests.get(name=expected)
    response = log_in_as("testpar").get(reverse("dashboard:guests"), {"q": search})
    main = main_html(response.content.decode())

    assert response.status_code == 200
    assert 'id="guest-search-status" role="status">1 treff' in main
    assert f'href="/admin/husstand/{household.pk}/">{expected}</a>' in main
    assert f'href="/admin/husstand/{household.pk}/#lenke-{guest.pk}"' in main
    assert "Ikke svart" in main
    assert guest.code not in main


def test_search_empty_message_and_clearing(seeded_with_answers):
    client = log_in_as("testhjelper")
    url = reverse("dashboard:guests")
    empty = main_html(client.get(url, {"q": "Finnes ikke"}).content.decode())
    results = main_html(client.get(url, {"q": "synn"}).content.decode())
    cleared = main_html(client.get(url, {"q": "  "}).content.decode())

    assert 'role="status">Fant ingen med det navnet.' in empty
    assert 'role="status">1 treff' in results
    assert "Synne" in results
    assert "Finn lenken" not in results
    assert "Sigmund" not in results
    assert "Sigmund" in cleared


def test_household_shows_answers_contacts_payment_position_and_selectable_link(
    seeded_with_answers,
):
    guest = Guest.objects.get(name="Sigmund")
    url = reverse("dashboard:household", args=[guest.household_id])
    response = log_in_as("testpar").get(url)
    assert response.status_code == 200
    assert "no-store" in response["Cache-Control"]
    main = main_html(response.content.decode())
    text = page_text(main)
    assert "Sigmund og bestemor" in text
    assert "Sendt av Sigmund" in text
    assert "bestemor: gluten" in text
    assert "Totalt 4 720 kr" in text
    assert "Betalt" in text
    assert "Se betalingene" in text
    assert "Endre svaret" in text
    assert f'href="tel:+4700000111">{guest.phone}</a>' in main
    assert f'href="mailto:{guest.email}">{guest.email}</a>' in main
    assert f'data-copy="http://testserver/{guest.code}/"' in main
    assert f"data-copy-value>http://testserver/{guest.code}/</span>" in main
    assert 'aria-label="Kopier lenke til Sigmund"' in main
    assert f'/admin/husstand/{guest.household_id}/gjest/{guest.pk}/ny-lenke/"' in main
    assert "Lag ny lenke til Sigmund" in main
    # DW-98: the rotate link is a spaced line of its own under «Kopier lenke».
    copy = main.index('aria-label="Kopier lenke til Sigmund"')
    assert main.index('<p class="pay-list__after">', copy) < main.index("Lag ny lenke til Sigmund")
    assert "margin-top: var(--space-2);" in _declarations(_css(), ".admin-panel .pay-list__after")
    assert "Trykk og hold for å kopiere" in text
    assert all(name in text for name in ("Svar", "Betaling", "Lenker", "Husstanden"))


def test_helper_can_read_household_and_never_receives_codes(seeded_with_answers):
    guest = Guest.objects.get(name="Sigmund")
    url = reverse("dashboard:household", args=[guest.household_id])
    response = log_in_as("testhjelper").get(url)
    html = response.content.decode()
    main = main_html(html)
    assert response.status_code == 200

    assert "Sendt av Sigmund" in main
    assert "Endre svaret" not in main
    assert "Se betalingene" in main
    assert "bestemor: gluten" in main
    assert all(code not in html for code in guest.household.guests.values_list("code", flat=True))
    assert "Kopier lenke" not in html
    assert "Lag ny lenke" not in html
    assert "rsvp-copy.js" not in html


def test_household_suppresses_a_stale_allergy_row_when_consent_withdrawn(seeded_with_answers):
    guest = Guest.objects.get(name="bestemor")
    Consent.objects.create(
        guest=guest, event=Consent.WITHDRAWN, at=timezone.now(), given_by_name="bestemor"
    )
    response = log_in_as("testpar").get(reverse("dashboard:household", args=[guest.household_id]))
    assert response.status_code == 200
    assert "gluten" not in main_html(response.content.decode())


def test_unanswered_household_and_count_navigation(seeded_with_answers):
    guest = Guest.objects.get(name="Mona")
    url = reverse("dashboard:household", args=[guest.household_id])
    client = log_in_as("testpar")
    text = page_text(main_html(client.get(url).content.decode()))
    assert "Husstanden har ikke svart ennå." in text
    assert "Ikke svart" in text
    assert "Sendt av" not in text
    for name in ("ikke-svart-husstander", "ikke-svart-personer"):
        count = client.get(reverse("dashboard:count", args=[name]))
        assert count.status_code == 200
        assert re.search(rf'href="{url}"', main_html(count.content.decode()))


def test_the_household_page_requires_admin_sign_in(client, seeded_with_answers):
    guest = Guest.objects.get(name="Synne")
    url = reverse("dashboard:household", args=[guest.household_id])
    response = client.get(url)
    assert response.status_code == 302
    assert "/admin/logg-inn/" in response["Location"]
    assert guest.code not in response["Location"]
