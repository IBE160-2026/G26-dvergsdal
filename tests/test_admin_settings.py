"""Settings page and one-time confirmation (Story 4.5, FR-64, AD-10)."""

import datetime
import re

import pytest
from django.utils import timezone

from tests.helpers import log_in_as, page_text
from wedding.models import Household, HouseholdAnswer, Settings, Submission
from wedding.rules.price_changes import changed_total_count
from wedding.selectors import form_prices, sent_answer

URL = "/admin/innstillinger/"


def settings_post_data(**changes):
    row = Settings.objects.get()
    values = {
        "contact_1_name": row.contact_1_name,
        "contact_1_phone": row.contact_1_phone,
        "contact_2_name": row.contact_2_name,
        "contact_2_phone": row.contact_2_phone,
        "price_cabin_weekend": str(row.price_cabin_weekend),
        "price_friday_dinner": str(row.price_friday_dinner),
        "price_saturday_breakfast": str(row.price_saturday_breakfast),
        "price_sunday_breakfast": str(row.price_sunday_breakfast),
        "rsvp_deadline": row.rsvp_deadline.isoformat(),
        "vipps_number": row.vipps_number,
        "account_number": row.account_number,
        "action": "preview",
    }
    return values | changes


def confirmation_token(html):
    return re.search(r'name="confirmation" value="([^"]+)"', html).group(1)


@pytest.mark.django_db
def test_couple_get_shows_every_settings_field_and_active_nav(seeded_with_answers):
    response = log_in_as("testpar").get(URL)
    html = response.content.decode()

    assert response.status_code == 200
    for field in (
        "contact_1_name",
        "contact_1_phone",
        "contact_2_name",
        "contact_2_phone",
        "price_cabin_weekend",
        "price_friday_dinner",
        "price_saturday_breakfast",
        "price_sunday_breakfast",
        "rsvp_deadline",
        "vipps_number",
        "account_number",
    ):
        assert f'name="{field}"' in html
    assert re.search(r'href="/admin/innstillinger/"[^>]*aria-current="page"', html)


@pytest.mark.django_db
def test_preview_is_read_only_and_confirm_saves_once_even_when_replayed(seeded_with_answers):
    client = log_in_as("testpar")
    before = Settings.objects.get()
    changed = settings_post_data(price_cabin_weekend="2468", contact_1_name="  Rikke  ")
    proposed = Settings.objects.get()
    proposed.price_cabin_weekend = 2468
    expected_impact = changed_total_count(
        [sent_answer(row.household) for row in HouseholdAnswer.objects.select_related("household")],
        form_prices(before),
        form_prices(proposed),
    )
    preview = client.post(URL, changed)

    assert preview.status_code == 200
    assert "2 468 kr" in page_text(preview.content.decode())
    assert "Ingenting er lagret ennå." in preview.content.decode()
    assert f"{expected_impact} husstander som har svart" in page_text(preview.content.decode())
    assert Settings.objects.get().price_cabin_weekend == before.price_cabin_weekend
    assert Submission.objects.filter(kind=Submission.SETTINGS).count() == 0
    token = confirmation_token(preview.content.decode())

    first = client.post(URL, {"action": "confirm", "confirmation": token})
    second = client.post(URL, {"action": "confirm", "confirmation": token})

    assert first.status_code == second.status_code == 302
    assert Settings.objects.get().price_cabin_weekend == 2468
    assert Settings.objects.get().contact_1_name == "Rikke"
    assert Submission.objects.filter(kind=Submission.SETTINGS).count() == 1


@pytest.mark.django_db
def test_invalid_values_stay_on_bound_form_and_never_preview(seeded_with_answers):
    client = log_in_as("testpar")
    before = Settings.objects.get().price_friday_dinner
    response = client.post(
        URL,
        settings_post_data(price_friday_dinner="-1", contact_1_name="", rsvp_deadline=""),
    )
    text = page_text(response.content.decode())

    assert response.status_code == 200
    assert "Prisen kan ikke være negativ." in text
    assert "Fyll inn et navn." in text
    assert "Velg en svarfrist." in text
    assert "Bekreft og lagre" not in text
    assert Settings.objects.get().price_friday_dinner == before
    assert Submission.objects.filter(kind=Submission.SETTINGS).count() == 0


@pytest.mark.django_db
def test_altered_confirmation_is_refused_without_a_write(seeded_with_answers):
    client = log_in_as("testpar")
    preview = client.post(URL, settings_post_data(price_cabin_weekend="2468"))
    token = confirmation_token(preview.content.decode())
    altered = token[:-1] + ("a" if token[-1] != "a" else "b")

    response = client.post(URL, {"action": "confirm", "confirmation": altered})

    assert response.status_code == 403
    assert Settings.objects.get().price_cabin_weekend != 2468
    assert Submission.objects.filter(kind=Submission.SETTINGS).count() == 0


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["helper"])
def test_helper_can_read_but_cannot_post_either_action(seeded_with_answers, role):
    client = log_in_as("testhjelper")
    response = client.get(URL)
    assert response.status_code == 200
    assert "Se over endringene" not in response.content.decode()
    assert "testpar" not in response.content.decode()

    assert client.post(URL, {"action": "preview"}).status_code == 403
    assert client.post(URL, {"action": "confirm", "confirmation": "bad"}).status_code == 403
    assert Submission.objects.filter(kind=Submission.SETTINGS).count() == 0


@pytest.mark.django_db
@pytest.mark.parametrize("offset", [-1, 0, 14])
def test_near_or_past_deadline_preview_names_date_and_unanswered_households(
    seeded_with_answers, offset
):
    deadline = timezone.localdate() + datetime.timedelta(days=offset)
    response = log_in_as("testpar").post(
        URL, settings_post_data(rsvp_deadline=deadline.isoformat())
    )
    text = page_text(response.content.decode())

    assert deadline.strftime("%Y") in text
    if offset < 0:
        assert f"{Household.objects.count() - 6} husstander som ikke har svart, er låst ute" in text
        assert "blir låst ute" not in text
    else:
        assert f"{Household.objects.count() - 6} husstander har ikke svart og blir låst ute" in text


@pytest.mark.django_db
def test_deadline_more_than_fourteen_days_away_has_no_lockout_count(seeded_with_answers):
    deadline = timezone.localdate() + datetime.timedelta(days=15)
    response = log_in_as("testpar").post(
        URL, settings_post_data(rsvp_deadline=deadline.isoformat())
    )

    assert "husstander har ikke svart" not in page_text(response.content.decode())


@pytest.mark.django_db
def test_price_preview_has_no_impact_warning_when_only_contact_changes(seeded_with_answers):
    response = log_in_as("testpar").post(URL, settings_post_data(contact_1_name="Rikke ny"))

    assert response.status_code == 200
    assert "Endring i husstandenes summer" not in response.content.decode()


@pytest.mark.django_db
def test_price_preview_reports_zero_when_answered_totals_do_not_change(seeded_with_answers):
    from wedding.models import PersonAnswer

    PersonAnswer.objects.update(
        cabin=False,
        friday_dinner=False,
        saturday_breakfast=False,
        sunday_breakfast=False,
    )
    response = log_in_as("testpar").post(URL, settings_post_data(price_cabin_weekend="2000"))

    assert response.status_code == 200
    assert "Ingen husstander som har svart, får endret total" in page_text(
        response.content.decode()
    )


@pytest.mark.django_db
def test_price_preview_reports_zero_when_no_households_have_answered(seeded):
    response = log_in_as("testpar").post(URL, settings_post_data(price_cabin_weekend="2000"))

    assert response.status_code == 200
    assert "Ingen husstander som har svart, får endret total" in page_text(
        response.content.decode()
    )


@pytest.mark.django_db
def test_stale_answer_revision_requires_a_fresh_price_preview(seeded_with_answers):
    client = log_in_as("testpar")
    before = Settings.objects.get()
    preview = client.post(URL, settings_post_data(price_cabin_weekend="2468"))
    token = confirmation_token(preview.content.decode())
    Household.objects.filter(answer__isnull=False).update(revision=9)

    response = client.post(URL, {"action": "confirm", "confirmation": token})

    assert response.status_code == 200
    assert "endret seg siden forhåndsvisningen" in response.content.decode()
    assert Settings.objects.get().price_cabin_weekend == before.price_cabin_weekend
    assert Submission.objects.filter(kind=Submission.SETTINGS).count() == 0


@pytest.mark.django_db
def test_stale_current_prices_require_a_fresh_price_preview(seeded_with_answers):
    client = log_in_as("testpar")
    preview = client.post(URL, settings_post_data(price_cabin_weekend="2468"))
    token = confirmation_token(preview.content.decode())
    Settings.objects.update(price_cabin_weekend=1800)

    response = client.post(URL, {"action": "confirm", "confirmation": token})

    assert response.status_code == 200
    assert "endret seg siden forhåndsvisningen" in response.content.decode()
    assert Settings.objects.get().price_cabin_weekend == 1800
    assert Submission.objects.filter(kind=Submission.SETTINGS).count() == 0


@pytest.mark.django_db
def test_deadline_change_locks_guests_but_couple_page_remains_editable(seeded_with_answers):
    client = log_in_as("testpar")
    deadline = timezone.localdate() - datetime.timedelta(days=1)
    preview = client.post(URL, settings_post_data(rsvp_deadline=deadline.isoformat()))
    client.post(
        URL, {"action": "confirm", "confirmation": confirmation_token(preview.content.decode())}
    )

    guest_page = client.get("/test-marie000000000000/")

    assert "Se hele svaret" in page_text(guest_page.content.decode())
    assert client.get(URL).status_code == 200


@pytest.mark.django_db
def test_settings_saved_page_only_allows_safe_requests(seeded_with_answers):
    client = log_in_as("testpar")

    assert client.post(f"{URL}lagret/").status_code == 405
