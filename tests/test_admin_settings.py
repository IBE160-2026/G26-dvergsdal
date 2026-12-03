"""Settings page and one-time confirmation (Story 4.5, FR-64, AD-10)."""

import datetime
import re
import time
from unittest import mock

import pytest
from django.utils import timezone

from tests.helpers import log_in_as, page_text
from wedding.models import Household, HouseholdAnswer, Settings, Submission
from wedding.rules.price_changes import changed_total_count
from wedding.selectors import form_prices, sent_answer
from wedding.services.settings import PRICE_FIELDS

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


def field_value(html, name):
    return re.search(rf'name="{name}" value="([^"]*)"', html).group(1)


@pytest.mark.django_db
def test_unrelated_household_change_keeps_a_price_preview_valid(seeded_with_answers):
    """8.4 P2: a revision bump that moves no total (consent, rename) no longer refuses."""
    client = log_in_as("testpar")
    preview = client.post(URL, settings_post_data(price_cabin_weekend="2468"))
    token = confirmation_token(preview.content.decode())
    Household.objects.update(revision=9)

    response = client.post(URL, {"action": "confirm", "confirmation": token})

    assert response.status_code == 302
    assert Settings.objects.get().price_cabin_weekend == 2468


@pytest.mark.django_db
def test_an_answer_that_moves_a_total_requires_a_fresh_price_preview(seeded_with_answers):
    from wedding.models import PersonAnswer

    client = log_in_as("testpar")
    before = Settings.objects.get()
    preview = client.post(URL, settings_post_data(price_cabin_weekend="2468"))
    token = confirmation_token(preview.content.decode())
    row = PersonAnswer.objects.filter(coming=True).order_by("pk").first()
    PersonAnswer.objects.filter(pk=row.pk).update(cabin=not row.cabin)

    response = client.post(URL, {"action": "confirm", "confirmation": token})
    html = response.content.decode()

    assert response.status_code == 200
    assert "Svarene har endret seg siden dere så over endringene" in page_text(html)
    assert field_value(html, "price_cabin_weekend") == "2468"
    assert Settings.objects.get().price_cabin_weekend == before.price_cabin_weekend
    assert Submission.objects.filter(kind=Submission.SETTINGS).count() == 0


@pytest.mark.django_db
def test_stale_current_prices_require_a_fresh_price_preview(seeded_with_answers):
    client = log_in_as("testpar")
    preview = client.post(URL, settings_post_data(price_cabin_weekend="2468"))
    token = confirmation_token(preview.content.decode())
    Settings.objects.update(price_cabin_weekend=1800)

    response = client.post(URL, {"action": "confirm", "confirmation": token})
    html = response.content.decode()

    assert response.status_code == 200
    assert "endringene: prisen for hytte hele helgen. Feltene viser" in page_text(html)
    assert field_value(html, "price_cabin_weekend") == "1800"
    assert Settings.objects.get().price_cabin_weekend == 1800
    assert Submission.objects.filter(kind=Submission.SETTINGS).count() == 0


@pytest.mark.django_db
def test_contact_preview_never_restores_prices_saved_in_another_tab(seeded_with_answers):
    """4.5 acceptance review P1 / 8.4 P1: the two-tab case loses neither change."""
    tab_a = log_in_as("testpar")
    tab_b = log_in_as("testpar")
    contact = tab_a.post(URL, settings_post_data(contact_1_phone="400 00 001"))
    prices = tab_b.post(URL, settings_post_data(price_friday_dinner="555"))
    tab_b.post(
        URL, {"action": "confirm", "confirmation": confirmation_token(prices.content.decode())}
    )

    response = tab_a.post(
        URL, {"action": "confirm", "confirmation": confirmation_token(contact.content.decode())}
    )
    html = response.content.decode()
    text = page_text(html)

    assert response.status_code == 200
    assert "Innstillingene ble endret et annet sted etter at dere så over endringene" in text
    assert "endringene: prisen for middag fredag. Feltene viser" in text
    assert "kontaktperson 1" not in text.split("Feltene viser")[0]
    assert field_value(html, "price_friday_dinner") == "555"
    assert field_value(html, "contact_1_phone") == "400 00 001"
    stored = Settings.objects.get()
    assert stored.price_friday_dinner == 555
    assert stored.contact_1_phone != "400 00 001"
    assert Submission.objects.filter(kind=Submission.SETTINGS).count() == 1
    again = tab_a.post(URL, settings_post_data(contact_1_phone="400 00 001"))
    tab_a.post(
        URL, {"action": "confirm", "confirmation": confirmation_token(again.content.decode())}
    )
    stored = Settings.objects.get()
    assert (stored.price_friday_dinner, stored.contact_1_phone) == (555, "400 00 001")


@pytest.mark.django_db
def test_an_own_edit_to_a_field_saved_elsewhere_shows_the_stored_value_and_names_it(
    seeded_with_answers,
):
    tab_a = log_in_as("testpar")
    tab_b = log_in_as("testpar")
    deadline = (timezone.localdate() + datetime.timedelta(days=40)).isoformat()
    own = tab_a.post(URL, settings_post_data(price_friday_dinner="600"))
    other = tab_b.post(URL, settings_post_data(price_friday_dinner="555", rsvp_deadline=deadline))
    tab_b.post(
        URL, {"action": "confirm", "confirmation": confirmation_token(other.content.decode())}
    )

    response = tab_a.post(
        URL, {"action": "confirm", "confirmation": confirmation_token(own.content.decode())}
    )
    html = response.content.decode()

    assert "endringene: prisen for middag fredag, svarfrist. Feltene viser" in page_text(html)
    assert field_value(html, "price_friday_dinner") == "555"
    assert field_value(html, "rsvp_deadline") == deadline
    assert Settings.objects.get().price_friday_dinner == 555


@pytest.mark.django_db
def test_a_replay_after_another_tab_saved_changes_nothing(seeded_with_answers):
    tab_a = log_in_as("testpar")
    tab_b = log_in_as("testpar")
    own = tab_a.post(URL, settings_post_data(contact_1_name="Fra A"))
    token = confirmation_token(own.content.decode())
    tab_a.post(URL, {"action": "confirm", "confirmation": token})
    other = tab_b.post(URL, settings_post_data(contact_1_name="Fra B"))
    tab_b.post(
        URL, {"action": "confirm", "confirmation": confirmation_token(other.content.decode())}
    )

    replay = tab_a.post(URL, {"action": "confirm", "confirmation": token})

    assert replay.status_code == 302
    assert Settings.objects.get().contact_1_name == "Fra B"
    assert Submission.objects.filter(kind=Submission.SETTINGS).count() == 2


@pytest.mark.django_db
def test_an_answer_change_that_moves_no_total_keeps_a_price_preview_valid(seeded_with_answers):
    from wedding.models import PersonAnswer

    client = log_in_as("testpar")
    preview = client.post(URL, settings_post_data(price_cabin_weekend="2468"))
    token = confirmation_token(preview.content.decode())
    row = PersonAnswer.objects.filter(coming=True).order_by("pk").first()
    PersonAnswer.objects.filter(pk=row.pk).update(hike="" if row.hike else "no")

    response = client.post(URL, {"action": "confirm", "confirmation": token})

    assert response.status_code == 302
    assert Settings.objects.get().price_cabin_weekend == 2468


@pytest.mark.django_db
def test_a_confirmation_without_a_baseline_is_stale_not_saved(seeded_with_answers):
    from django.core import signing

    from dashboard.views import SETTINGS_SIGNING_SALT

    data = settings_post_data(contact_1_name="Gammel fane")
    data.pop("action")
    data["submission"] = "00000000-0000-4000-8000-000000000001"
    # The price keys a preview signed before baselines existed (Story 8.4).
    data |= {"price_change_count": 0, "price_snapshot": {}, "answer_revisions": []}
    token = signing.dumps(data, salt=SETTINGS_SIGNING_SALT)

    response = log_in_as("testpar").post(URL, {"action": "confirm", "confirmation": token})

    assert response.status_code == 200
    assert "Forhåndsvisningen er for gammel." in page_text(response.content.decode())
    stored = Settings.objects.get().contact_1_name
    assert stored != "Gammel fane"
    assert field_value(response.content.decode(), "contact_1_name") == stored
    assert Submission.objects.filter(kind=Submission.SETTINGS).count() == 0


@pytest.mark.django_db
def test_saved_page_has_the_fields_for_the_next_change(seeded_with_answers):
    """4.5 acceptance review P2: the success page is editable, and a second edit works."""
    client = log_in_as("testpar")
    preview = client.post(URL, settings_post_data(contact_2_name="Første"))
    saved = client.post(
        URL,
        {"action": "confirm", "confirmation": confirmation_token(preview.content.decode())},
        follow=True,
    )
    html = saved.content.decode()

    assert "Innstillingene er lagret." in page_text(html)
    assert field_value(html, "contact_2_name") == "Første"
    second = client.post(URL, settings_post_data(contact_2_name="Andre"))
    client.post(
        URL, {"action": "confirm", "confirmation": confirmation_token(second.content.decode())}
    )
    assert Settings.objects.get().contact_2_name == "Andre"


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


@pytest.mark.django_db
def test_an_expired_confirmation_returns_the_stored_form_not_a_403(seeded_with_answers):
    client = log_in_as("testpar")
    preview = client.post(URL, settings_post_data(contact_1_name="Sent bekreftet"))
    token = confirmation_token(preview.content.decode())

    an_hour_later = time.time() + 60 * 60 + 1
    with mock.patch("django.core.signing.time.time", return_value=an_hour_later):
        response = client.post(URL, {"action": "confirm", "confirmation": token})

    assert response.status_code == 200
    assert "Forhåndsvisningen er for gammel." in page_text(response.content.decode())
    assert Settings.objects.get().contact_1_name != "Sent bekreftet"
    assert Submission.objects.filter(kind=Submission.SETTINGS).count() == 0


@pytest.mark.django_db
def test_the_same_value_saved_in_another_tab_is_no_conflict(seeded_with_answers):
    tab_a = log_in_as("testpar")
    tab_b = log_in_as("testpar")
    first = tab_a.post(URL, settings_post_data(contact_2_phone="400 00 002"))
    second = tab_b.post(URL, settings_post_data(contact_2_phone="400 00 002"))
    tab_b.post(
        URL, {"action": "confirm", "confirmation": confirmation_token(second.content.decode())}
    )

    response = tab_a.post(
        URL, {"action": "confirm", "confirmation": confirmation_token(first.content.decode())}
    )

    assert response.status_code == 302
    assert Settings.objects.get().contact_2_phone == "400 00 002"


@pytest.mark.django_db
@pytest.mark.parametrize("field", ["contact_1_phone", "contact_2_phone"])
@pytest.mark.parametrize("phone", ["ring meg", "(0)"])
def test_a_phone_without_digits_is_a_field_error_not_a_preview(seeded_with_answers, field, phone):
    """DW-22: the footer cannot dial it, so the contact would vanish from every guest page.

    «(0)» is the trunk prefix `tel_number` drops, so it leaves nothing to dial either.
    """
    before = Settings.objects.get()
    response = log_in_as("testpar").post(URL, settings_post_data(**{field: phone}))
    text = page_text(response.content.decode())

    assert "Skriv et telefonnummer som kan ringes, eller la feltet stå tomt." in text
    assert "Bekreft og lagre" not in text
    assert getattr(Settings.objects.get(), field) == getattr(before, field)


@pytest.mark.django_db
@pytest.mark.parametrize("field", list(PRICE_FIELDS))
def test_a_price_above_the_bound_is_a_field_error_not_a_preview(seeded_with_answers, field):
    before = getattr(Settings.objects.get(), field)
    response = log_in_as("testpar").post(URL, settings_post_data(**{field: "100001"}))
    text = page_text(response.content.decode())

    assert "Prisen kan være høyst 100 000 kr." in text
    assert "Bekreft og lagre" not in text
    assert getattr(Settings.objects.get(), field) == before


@pytest.mark.django_db
def test_the_latest_date_as_deadline_keeps_settings_and_guest_pages_working(seeded_with_answers):
    """DW-35: 9999-12-31 is saved, and no page overflows on the day after it."""
    client = log_in_as("testpar")
    preview = client.post(URL, settings_post_data(rsvp_deadline="9999-12-31"))
    saved = client.post(
        URL, {"action": "confirm", "confirmation": confirmation_token(preview.content.decode())}
    )

    assert saved.status_code == 302
    assert Settings.objects.get().rsvp_deadline == datetime.date.max
    assert client.get(URL).status_code == 200
    assert client.get("/admin/").status_code == 200
    front = client.get("/test-marie000000000000/")
    assert front.status_code == 200
    assert "fram til fredag 31. desember 9999 kl. 23:59" in page_text(front.content.decode())
    form = client.get("/test-sigmund0000000000/svar/")
    assert form.status_code == 200
    assert "Hvem kommer?" in page_text(form.content.decode())


@pytest.mark.django_db
def test_the_bounds_themselves_reach_the_preview(seeded_with_answers):
    """The inclusive price bound, a free meal, a dialable and a blank phone pass the form."""
    response = log_in_as("testpar").post(
        URL,
        settings_post_data(
            price_cabin_weekend="100000",
            price_friday_dinner="0",
            contact_1_phone="+47 400 00 001",
            contact_2_phone="  ",
        ),
    )

    assert "Bekreft og lagre" in page_text(response.content.decode())
