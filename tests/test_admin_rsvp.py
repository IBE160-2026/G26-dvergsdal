"""The couple's mount of the shared answer form (Story 4.4, FR-63, AD-7, AD-10)."""

import datetime
import re

import pytest
from django.core import signing
from django.test import Client
from django.utils import timezone

from tests.helpers import checked_radios, log_in_as, main_html, page_text, tag_attrs
from wedding.models import Consent, Household, HouseholdAnswer, PersonAnswer, Settings
from wedding.rsvp.draft import COOKIE_NAME, SALT
from wedding.rules.days import MEAL_KEYS

pytestmark = pytest.mark.django_db


def _url(household, suffix=""):
    return f"/admin/husstand/{household.pk}/svar/{suffix}"


def _send_check(client, household):
    check_url = _url(household, "se-over/")
    html = client.get(check_url).content.decode()
    hidden = {
        attrs["name"]: attrs["value"]
        for tag in re.findall(r"<input[^>]+>", html)
        if (attrs := tag_attrs(tag)).get("name") in {"innsending", "sum"}
    }
    return client.post(check_url, hidden | {"action": "send"}), hidden


def test_couple_opens_the_prefilled_form_without_a_respondent_switch(seeded_with_answers):
    sent = HouseholdAnswer.objects.select_related("household").first()
    household = sent.household
    html = log_in_as("testpar").get(_url(household)).content.decode()
    main = main_html(html)

    assert "Jeg er <strong>Rikke og Valdemar</strong>" in main
    assert "Bytt" not in main
    assert f'name="revisjon" value="{household.revision}"' in main
    assert re.search(r'<button\b[^>]*name="action"[^>]*value="continue"', main)


def test_the_couple_form_stays_open_after_the_guest_deadline(seeded_with_answers):
    sent = HouseholdAnswer.objects.select_related("household").first()
    Settings.objects.filter(pk=1).update(
        rsvp_deadline=datetime.date.today() - datetime.timedelta(days=2)
    )

    response = log_in_as("testpar").get(_url(sent.household))

    assert response.status_code == 200
    assert "Jeg er <strong>Rikke og Valdemar</strong>" in main_html(response.content.decode())


def test_the_couple_can_record_a_first_answer_through_the_shared_form(seeded):
    household = Household.objects.first()
    guest = household.guests.first()
    client = log_in_as("testpar")

    response = client.post(
        _url(household),
        {f"attendance_{guest.pk}": "no" for guest in household.guests.all()},
    )
    assert response.status_code == 302
    sent, _ = _send_check(client, household)

    assert sent.status_code == 303
    answer = HouseholdAnswer.objects.get(household=household)
    person = PersonAnswer.objects.get(guest=guest)
    assert answer.sent_by_name == "Rikke og Valdemar"
    assert answer.sent_by_user.username == "testpar"
    assert person.coming is False
    household.refresh_from_db()
    assert household.changed_at is None


def _draft_of(response):
    return signing.loads(response.cookies[COOKIE_NAME].value, salt=SALT)


def test_the_couples_new_draft_names_the_first_member_and_the_households_revision(seeded):
    """DW-32: with no draft, the couple's mount starts one whose respondent is the
    household's first member and whose revision is the household's; a guest's own
    link names that guest instead. A draft that exists is kept as it is."""
    household = next(h for h in Household.objects.all() if h.guests.count() > 1)
    first, second = household.guests.order_by("id")[:2]
    assert second.code
    Household.objects.filter(pk=household.pk).update(revision=3)
    attendance = {f"attendance_{guest.pk}": "no" for guest in household.guests.all()}

    client = log_in_as("testpar")
    couple = client.post(_url(household), attendance)
    assert couple.status_code == 302
    assert (_draft_of(couple)["resp"], _draft_of(couple)["rev"]) == (first.pk, 3)

    own = Client().post(f"/{second.code}/svar/", attendance)
    assert own.status_code == 302
    assert (_draft_of(own)["resp"], _draft_of(own)["rev"]) == (second.pk, 3)

    # The couple's next post reads the draft it already has, so a newer
    # revision does not restart it.
    Household.objects.filter(pk=household.pk).update(revision=4)
    again = client.post(_url(household), attendance)
    assert (_draft_of(again)["resp"], _draft_of(again)["rev"]) == (first.pk, 3)


def test_the_couples_draft_of_an_answered_household_names_the_first_member(
    seeded_with_answers,
):
    """DW-32: a draft started from a stored answer also has the first member as respondent."""
    sent = next(
        answer
        for answer in HouseholdAnswer.objects.select_related("household")
        if answer.household.guests.count() > 1
    )
    first = sent.household.guests.order_by("id").first()
    household = sent.household
    data = {f"attendance_{guest.pk}": "yes" for guest in household.guests.all()}
    response = log_in_as("testpar").post(_url(household), data | {"revisjon": household.revision})
    assert response.status_code == 302
    draft = signing.loads(response.cookies[COOKIE_NAME].value, salt=SALT)
    assert (draft["resp"], draft["rev"]) == (first.pk, household.revision)


def test_the_couple_can_send_the_shared_form_after_the_deadline(seeded_with_answers):
    sent = HouseholdAnswer.objects.select_related("household").first()
    household = sent.household
    Settings.objects.filter(pk=1).update(
        rsvp_deadline=datetime.date.today() - datetime.timedelta(days=2)
    )
    client = log_in_as("testpar")
    client.post(
        _url(household),
        {
            f"attendance_{person.guest_id}": "yes" if person.coming else "no"
            for person in PersonAnswer.objects.filter(guest__household=household)
        },
    )
    check_url = _url(household, "se-over/")
    response, hidden = _send_check(client, household)

    sent.refresh_from_db()
    assert response.status_code == 303
    assert response["Location"] == f"/admin/gjester/?svar=lagret#husstand-{household.pk}"
    assert sent.sent_by_user.username == "testpar"
    assert sent.sent_by_name == "Rikke og Valdemar"
    assert sent.sent_by_id is None
    success = client.get(response["Location"])
    assert success.status_code == 200
    assert "Svaret er lagret." in success.content.decode()
    guest_code = household.guests.order_by("id").values_list("code", flat=True).first()
    guest_page = client.get(f"/{guest_code}/").content.decode()
    assert "Rikke og Valdemar" in guest_page
    assert "testpar" not in guest_page
    household.refresh_from_db()
    revision = household.revision

    repeat = client.post(check_url, hidden | {"action": "send"})
    household.refresh_from_db()
    sent.refresh_from_db()
    assert repeat.status_code == 303
    assert repeat["Location"] == response["Location"]
    assert household.revision == revision
    assert sent.sent_by_user_id is not None


def test_the_couple_can_change_meals_through_the_shared_form(seeded_with_answers):
    person = next(
        person
        for person in PersonAnswer.objects.filter(coming=True).select_related("guest__household")
        if any(getattr(person, meal) for meal in MEAL_KEYS)
    )
    household = person.guest.household
    client = log_in_as("testpar")
    assert client.get(_url(household, "maltider/")).status_code == 200

    changed = client.post(_url(household, "maltider/"), {"action": "continue"})
    assert changed.status_code == 302
    response, _ = _send_check(client, household)

    assert response.status_code == 303
    person.refresh_from_db()
    assert all(not getattr(person, meal) for meal in MEAL_KEYS)


@pytest.mark.parametrize("suffix", ["", "allergier/", "se-over/"])
def test_a_helper_reads_the_answer_instead_of_getting_edit_controls(seeded_with_answers, suffix):
    household = HouseholdAnswer.objects.select_related("household").first().household

    response = log_in_as("testhjelper").get(_url(household, suffix))
    html = response.content.decode()
    main = main_html(html)

    assert response.status_code == 200
    assert "Du kan se alt, men ikke endre noe." in html
    text = page_text(main)
    assert "Svar fra Sigmund og bestemor" in text
    assert "Sendt av Sigmund" in text
    assert "Sigmund: kommer" in text
    assert "bestemor: gluten" in text
    assert "Totalt for husstanden: 4 720 kr" in text
    assert re.search(r"<(?:form|input|button)\b", main) is None
    assert f'href="/admin/gjester/#husstand-{household.pk}"' in main


def test_a_helper_never_sees_a_stale_allergy_row_after_consent_is_withdrawn(seeded_with_answers):
    """Story 6.1 follow-up (P1): the helper summary reads the consent-filtered answer.

    A withdrawal event without the row deleted is the stale state; the household page has
    the same guard (tests/test_admin_household_details.py).
    """
    household = HouseholdAnswer.objects.select_related("household").first().household
    bestemor = household.guests.get(name="bestemor")
    helper = log_in_as("testhjelper")
    assert "bestemor: gluten" in page_text(main_html(helper.get(_url(household)).content.decode()))
    Consent.objects.create(
        guest=bestemor, event=Consent.WITHDRAWN, at=timezone.now(), given_by_name="bestemor"
    )

    text = page_text(main_html(helper.get(_url(household)).content.decode()))

    assert "Svar fra Sigmund og bestemor" in text
    assert "gluten" not in text
    assert "Totalt for husstanden: 4 720 kr" in text


def test_a_helper_can_see_that_a_household_has_not_answered(seeded_with_answers):
    household = Household.objects.filter(answer__isnull=True).first()
    response = log_in_as("testhjelper").get(_url(household))

    assert response.status_code == 200
    assert "Husstanden har ikke svart ennå." in page_text(main_html(response.content.decode()))


def test_consent_is_read_only_and_the_couple_does_not_confirm_for_guests(seeded_with_answers):
    event = (
        Consent.objects.select_related("guest__household")
        .filter(guest__household__answer__isnull=False)
        .first()
    )
    response = log_in_as("testpar").get(_url(event.guest.household, "allergier/"))
    main = main_html(response.content.decode())

    assert response.status_code == 200
    assert 'name="consent_' not in main
    assert 'name="confirm_' not in main
    assert "lagring er gitt" in main or "lagring er ikke gitt" in main


def test_allergy_fields_are_available_only_for_stored_consent(seeded_with_answers):
    given = Consent.objects.filter(event=Consent.GIVEN).select_related("guest").first().guest
    refused = Consent.objects.filter(event=Consent.REFUSED).select_related("guest").first().guest
    client = log_in_as("testpar")
    given_main = main_html(client.get(_url(given.household, "allergier/")).content.decode())
    refused_main = main_html(client.get(_url(refused.household, "allergier/")).content.decode())

    assert f'name="allergies_{given.pk}"' in given_main
    assert f'name="consent_{given.pk}"' not in given_main
    assert f'name="allergies_{refused.pk}"' not in refused_main
    assert f"om {refused.name}?" in refused_main
    assert "Nei, lagring er ikke gitt." in refused_main


def test_a_helper_cannot_post_to_either_couple_form_endpoint(seeded_with_answers):
    household = Household.objects.first()
    client = log_in_as("testhjelper")

    assert client.post(_url(household), {"attendance_1": "no"}).status_code == 403
    assert (
        client.post(_url(household, "sum/?steg=overnatting"), {"overnight_1": "yes"}).status_code
        == 403
    )


def test_running_total_with_an_empty_household_returns_no_content(seeded_with_answers):
    household = Household.objects.create()
    client = log_in_as("testpar")

    response = client.post(_url(household, "sum/?steg=overnatting"))

    assert response.status_code == 204


def test_csrf_failure_renders_couple_choices_again(seeded_with_answers):
    household = Household.objects.first()
    guest = household.guests.first()
    client = log_in_as("testpar")
    client.handler.enforce_csrf_checks = True
    client.get(_url(household))

    response = client.post(_url(household), {f"attendance_{guest.pk}": "no"})

    assert response.status_code == 403
    html = main_html(response.content.decode())
    assert f'name="attendance_{guest.pk}"' in html
    assert checked_radios(html)[f"attendance_{guest.pk}"] == "no"
    assert "Skjemaet ble ikke sendt" in html


def test_unknown_household_and_step_use_the_admin_error_page(seeded_with_answers):
    client = log_in_as("testpar")

    assert client.get("/admin/husstand/999999/svar/").status_code == 404
    assert client.get("/admin/husstand/1/svar/ukjent/").status_code == 404


def test_anonymous_user_is_sent_to_login(seeded_with_answers):
    household = Household.objects.first()
    response = Client().get(_url(household))

    assert response.status_code == 302
    assert response["Location"] == f"/admin/logg-inn/?next={_url(household)}"
