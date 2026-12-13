"""Story 6.4 (FR-49, AD-9, AD-20): create, preview and edit household rosters."""

import pytest
from django.test import Client
from django.urls import reverse

from tests.helpers import log_in_as, main_html, page_text
from wedding.models import Guest, Household, PersonAnswer, Submission


@pytest.fixture
def couple(seeded_with_answers):
    return log_in_as("testpar")


def _household(name):
    return Guest.objects.get(name=name).household


def _add():
    return reverse("dashboard:household-add")


def _edit(household):
    return reverse("dashboard:household-edit", args=[household.pk])


def _roster_data(client, url, names, *, action="save", existing=0):
    return {
        "state": client.get(url).context["state"],
        "action": action,
        "form-INITIAL_FORMS": existing,
        "form-TOTAL_FORMS": len(names),
    } | {f"form-{index}-name": name for index, name in enumerate(names)}


def test_create_with_contact_details_and_repeat_is_one_household(couple):
    url = _add()
    before = Household.objects.count()
    data = _roster_data(couple, url, ["Sondre", "Pia"]) | {
        "form-0-phone": "+47 000 00 000",
        "form-1-email": "pia@example.com",
    }

    created = couple.post(url, data)
    repeated = couple.post(url, data)

    assert created.status_code == 302
    assert repeated["Location"] == created["Location"]
    assert Household.objects.count() == before + 1
    household = _household("Sondre")
    assert created["Location"] == reverse("dashboard:household", args=[household.pk])
    assert list(household.guests.values_list("name", "phone", "email")) == [
        ("Sondre", "+47 000 00 000", ""),
        ("Pia", "", "pia@example.com"),
    ]
    codes = list(household.guests.values_list("code", flat=True))
    assert len(set(codes)) == 2
    assert all(len(code) == 22 for code in codes)
    assert (
        Submission.objects.filter(kind=Submission.HOUSEHOLD_CREATED, object_id=household.pk).count()
        == 1
    )


def test_invalid_fields_are_named_and_entered_contacts_are_kept(couple):
    url = _add()
    before = Household.objects.count()
    data = _roster_data(couple, url, ["", "Pia"]) | {
        "form-0-phone": "+47 000 00 000",
        "form-1-email": "ikke-e-post",
    }

    response = couple.post(url, data)
    html = response.content.decode()

    assert response.status_code == 200
    assert "Kontroller opplysningene" in html
    assert 'href="#id_form-0-name"' in html
    assert 'href="#id_form-1-email"' in html
    assert 'aria-describedby="id_form-1-email-error"' in html
    assert response.context["formset"].forms[0]["phone"].value() == "+47 000 00 000"
    assert response.context["formset"].forms[1]["email"].value() == "ikke-e-post"
    assert Household.objects.count() == before


def test_server_fallback_adds_a_focused_person_and_caps_tampered_count(couple):
    url = _add()
    before = Household.objects.count()
    data = _roster_data(couple, url, ["Pia"], action="add-person")

    editor = couple.post(url, data)

    assert editor.context["formset"].total_form_count() == 2
    assert editor.context["formset"].forms[0]["name"].value() == "Pia"
    assert editor.context["formset"].forms[1].fields["name"].widget.attrs["autofocus"]
    assert "Kontroller opplysningene" not in editor.content.decode()

    response = couple.post(url, _roster_data(couple, url, [f"Person {i}" for i in range(9)]))

    assert response.context["formset"].total_form_count() == 8
    assert response.context["formset"].non_form_errors()
    assert Household.objects.count() == before


def test_edit_previews_actual_changes_then_adds_one_unanswered_person(couple):
    household = _household("Sigmund")
    url = _edit(household)
    before = household.revision
    old_code = household.guests.get(name="Sigmund").code
    data = _roster_data(couple, url, ["Sigurd", "bestemor", "Pia"], action="preview", existing=2)
    data["form-0-email"] = "sigurd@example.com"

    preview = couple.post(url, data)
    text = page_text(main_html(preview.content.decode()))
    assert household.guests.count() == 2
    assert "Sigmund → Sigurd" in text
    assert "sigurd@example.com" in text
    assert "Betalingsmeldingen endres" in text
    assert "Bryllup Sigurd, bestemor og Pia" in text
    token = preview.context["confirmation"]
    back = couple.post(url, {"action": "back", "confirmation": token})
    assert back.context["formset"].forms[2]["name"].value() == "Pia"
    assert household.guests.count() == 2

    response = couple.post(url, {"action": "confirm", "confirmation": token})
    repeated = couple.post(url, {"action": "confirm", "confirmation": token})
    household.refresh_from_db()

    assert response.status_code == 302
    assert repeated["Location"] == response["Location"]
    assert household.revision == before + 1
    assert household.guests.count() == 3
    sigurd = household.guests.get(name="Sigurd")
    assert sigurd.code == old_code
    assert sigurd.email == "sigurd@example.com"
    assert PersonAnswer.objects.filter(guest=sigurd).exists()
    assert not PersonAnswer.objects.filter(guest=household.guests.get(name="Pia")).exists()
    assert (
        Submission.objects.filter(
            kind=Submission.HOUSEHOLD_EXPANDED, object_id=household.pk
        ).count()
        == 1
    )


def test_changed_members_or_contacts_invalidate_old_edits_without_writes(couple):
    household = _household("Synne")
    url = _edit(household)
    data = _roster_data(couple, url, ["Synne"], action="preview", existing=1)
    preview = couple.post(url, data | {"form-0-phone": "111"})
    later = couple.post(url, data | {"form-0-phone": "222"})

    assert (
        couple.post(
            url, {"action": "confirm", "confirmation": preview.context["confirmation"]}
        ).status_code
        == 302
    )
    stale = couple.post(url, {"action": "confirm", "confirmation": later.context["confirmation"]})

    assert "Opplysningene er endret siden skjemaet ble åpnet" in stale.content.decode()
    assert household.guests.get().phone == "111"
    assert household.guests.count() == 1
    manipulated = couple.post(
        url, _roster_data(couple, url, ["Synne"], action="preview", existing=0)
    )
    assert manipulated.context["formset"].non_form_errors()


def test_payment_message_duplicates_are_rejected_at_preview_and_confirm(couple):
    household = _household("Synne")
    url = _edit(household)
    data = _roster_data(couple, url, ["Eva"], action="preview", existing=1)

    duplicate = couple.post(url, data)

    assert "brukes allerede av Eva" in duplicate.content.decode()
    assert "confirmation" not in duplicate.context
    preview = couple.post(url, data | {"form-0-name": "Pia"})
    created = couple.post(_add(), _roster_data(couple, _add(), ["Pia"]))
    assert created.status_code == 302
    failed = couple.post(
        url, {"action": "confirm", "confirmation": preview.context["confirmation"]}
    )

    assert "brukes allerede av Pia" in failed.content.decode()
    assert household.guests.get().name == "Synne"


def test_helpers_cannot_open_or_submit_either_editor(couple):
    household = _household("Synne")
    helper = log_in_as("testhjelper")

    for url in (_add(), _edit(household)):
        assert helper.get(url).status_code == 403
        assert helper.post(url, {"state": couple.get(url).context["state"]}).status_code == 403
        assert Client().get(url).status_code == 302


def test_a_name_equal_to_an_earlier_persons_is_named_and_nothing_is_saved(couple):
    """DW-33: the guest's form names each person, so the couple must tell equal names apart."""
    url = _add()
    before = Household.objects.count()
    data = _roster_data(couple, url, ["Ola Hansen", "Pia", " ola  HANSEN "])

    response = couple.post(url, data)
    html = response.content.decode()

    assert response.status_code == 200
    assert Household.objects.count() == before
    assert 'href="#id_form-2-name"' in html
    assert 'href="#id_form-0-name"' not in html
    assert "Navnet er likt navnet til person 1. Skriv noe som skiller dem" in page_text(html)
    # «person 1» is the number in the first person's own legend.
    assert "Person 1" in page_text(html)
    assert 'aria-describedby="id_form-2-name-error"' in html
    assert 'id="id_form-2-name-error"' in html


def test_an_edit_that_makes_two_names_equal_gets_no_preview(couple):
    household = _household("Sigmund")
    url = _edit(household)
    data = _roster_data(couple, url, ["Sigmund", "sigmund"], action="preview", existing=2)

    response = couple.post(url, data)

    assert response.status_code == 200
    assert "confirmation" not in response.context
    assert "Navnet er likt navnet til person 1" in page_text(response.content.decode())
    assert list(household.guests.values_list("name", flat=True)) == ["Sigmund", "bestemor"]


def test_people_with_the_same_first_name_can_be_told_apart(couple):
    url = _add()
    response = couple.post(url, _roster_data(couple, url, ["Ola Hansen", "Ola d.y."]))
    assert response.status_code == 302
    assert list(_household("Ola d.y.").guests.values_list("name", flat=True)) == [
        "Ola Hansen",
        "Ola d.y.",
    ]


def test_an_empty_household_is_explained_in_the_couples_words(couple):
    """Site review 2026-12-13: submitting «Legg til husstand» with no name says
    «Legg til minst én person» and «Skriv inn navnet», never Django's own
    «Vennligst send inn minst 1 skjema»; nothing is saved."""
    url = _add()
    before = Household.objects.count()

    response = couple.post(url, _roster_data(couple, url, [""]))

    text = page_text(main_html(response.content.decode()))
    assert response.status_code == 200
    assert "Legg til minst én person." in text
    assert "Skriv inn navnet." in text
    assert "skjema" not in text.lower()
    assert Household.objects.count() == before


def test_too_many_people_is_explained_in_the_couples_words(couple):
    """A tampered count above the cap gets a plain sentence, not Django's «maks … skjemaer»."""
    url = _add()
    names = [f"Person {number}" for number in range(1, 10)]

    response = couple.post(url, _roster_data(couple, url, names))

    text = page_text(main_html(response.content.decode()))
    assert "En husstand kan ha høyst 8 personer." in text
    assert "skjemaer" not in text
