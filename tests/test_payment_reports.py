"""Guest payment reports: authorized writes and the report/correction flow."""

import datetime
from uuid import uuid4

import pytest
from django.utils import timezone

from tests.helpers import page_text
from wedding.actors import GuestActor
from wedding.links import resolve_code
from wedding.models import PaymentReport, Settings
from wedding.rsvp.payment_forms import PaymentReportForm
from wedding.rules.answer import Answer
from wedding.rules.money import MAX_REPORTED_AMOUNT
from wedding.services.answers import send_answer
from wedding.services.exceptions import InvalidPaymentReport, NotAllowed
from wedding.services.payment_reports import AMOUNT_TOO_LARGE, report_payment
from wedding.templatetags.money import kroner

SIGMUND = "test-sigmund0000000000"
SYNNE = "test-synne000000000000"
MONA = "test-mona0000000000000"

pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("local_env")]


def test_guest_can_report_and_correct_one_current_row(client, seeded_with_answers):
    actor = resolve_code(SIGMUND)
    first_time = timezone.now() - datetime.timedelta(days=1)
    report = report_payment(actor, amount=900, method="vipps", payer_name="Marie", now=first_time)
    original_pk = report.pk

    response = client.post(
        f"/{SIGMUND}/svar/betal/", {"amount": "1 450 kr", "method": "bank", "payer_name": "Arild"}
    )

    assert response.status_code == 302
    assert response["Location"] == f"/{SIGMUND}/#status"
    reports = PaymentReport.objects.filter(household=actor.household)
    assert reports.count() == 1
    report.refresh_from_db()
    assert report.pk == original_pk
    assert (report.amount, report.method, report.payer_name) == (1450, "bank", "Arild")
    assert report.reported_at > first_time
    status = client.get(f"/{SIGMUND}/")
    assert status.context["payment_report"] is not None
    assert "Meldt betalt: 1 450 kr" in page_text(status.content.decode())


def test_payment_form_prefills_report_and_keeps_invalid_values(client, seeded_with_answers):
    actor = resolve_code(SIGMUND)
    report_payment(actor, amount=900, method="vipps", payer_name="Marie")

    page = client.get(f"/{SIGMUND}/svar/betal/").content.decode()
    assert 'value="900"' in page
    assert 'value="Marie"' in page
    assert "Endre betalingsopplysningene" in page

    response = client.post(
        f"/{SIGMUND}/svar/betal/", {"amount": "-4", "method": "bank", "payer_name": "Endret"}
    )
    assert response.status_code == 200
    assert 'value="-4"' in response.content.decode()
    assert "helt kronebeløp" in response.content.decode()
    report = PaymentReport.objects.get(household=actor.household)
    assert (report.amount, report.method, report.payer_name) == (900, "vipps", "Marie")


def test_guest_can_correct_after_balance_is_covered(client, seeded_with_answers):
    actor = resolve_code(SIGMUND)
    report_payment(actor, amount=5000, method="bank")
    page = client.get(f"/{SIGMUND}/svar/betal/")
    assert page.status_code == 200
    status = client.get(f"/{SIGMUND}/")
    assert status.context["payment_report"] is not None
    assert "Meldt betalt: 5 000 kr" in page_text(status.content.decode())
    assert "Endre betalingsopplysningene" in page_text(status.content.decode())


@pytest.mark.parametrize(
    ("cabin_price", "message", "expected_remaining"),
    [
        (1600, "Du har 200 kr igjen å betale.", 200),
        (1500, "Meldt betalt: 4 720 kr", 0),
        (1400, "Rikke og Valdemar har fått beskjed og betaler tilbake 200 kr.", 0),
    ],
)
def test_guest_payment_position_follows_the_current_total(
    client, seeded_with_answers, cabin_price, message, expected_remaining
):
    # Both guests buy the cabin; the seeded report and registered receipt are
    # each 4 720 kr. Only the report and the current total belong to the guest.
    Settings.objects.update(price_cabin_weekend=cabin_price)
    urls = [f"/{SIGMUND}/", f"/{SIGMUND}/svar/sendt/", f"/{SIGMUND}/svar/betal/"]
    for url in urls:
        page = client.get(url)
        assert page.status_code == 200
        html = page.content.decode()
        text = page_text(html)
        assert text.count(message) == 1
        assert ("Du har 200 kr igjen å betale." in text) == (cabin_price > 1500)
        assert ("betaler tilbake" in text) == (cabin_price < 1500)
        if url.endswith("/betal/"):
            assert 'value="4720"' in html
            assert ("Kopier beløpet" in html) == bool(expected_remaining)
            if expected_remaining:
                assert f'data-copy="{expected_remaining}"' in html
            else:
                assert "Vipps-nummer" not in text
                assert "Kontonummer" not in text


def test_locked_answer_shows_the_refund_after_the_household_declines(client, seeded_with_answers):
    actor = resolve_code(SIGMUND)
    # The couple's receipt stays at 4 720 kr while the guest has reported 5 000 kr.
    report_payment(actor, amount=5000, method="bank")
    members = actor.household.guests.values_list("pk", flat=True)
    send_answer(
        actor,
        household=actor.household,
        respondent=actor.guest.pk,
        answer=Answer(dict.fromkeys(members, False), whole=None),
        now=timezone.now(),
        submission=uuid4(),
        revision=actor.household.revision,
        shown_total=0,
        consent_version=None,
    )
    Settings.objects.update(rsvp_deadline=timezone.localdate() - datetime.timedelta(days=1))
    page = client.get(f"/{SIGMUND}/svar/sendt/")
    text = page_text(page.content.decode())
    assert page.status_code == 200
    assert "Hele svaret" in text
    assert "Totalt for husstanden: 0 kr" in text
    assert "Rikke og Valdemar har fått beskjed og betaler tilbake 5 000 kr." in text
    assert "Betal nå" not in text


def test_guest_can_report_after_the_rsvp_deadline(client, seeded_with_answers):
    actor = resolve_code(SIGMUND)
    Settings.objects.update(rsvp_deadline=timezone.localdate() - datetime.timedelta(days=1))
    response = client.post(
        f"/{SIGMUND}/svar/betal/", {"amount": "900", "method": "vipps", "payer_name": ""}
    )

    assert response.status_code == 302
    assert PaymentReport.objects.get(household=actor.household).amount == 900


def test_unanswered_and_nothing_owed_forged_posts_write_nothing(client, seeded_with_answers):
    before = PaymentReport.objects.count()
    unanswered = client.post(f"/{MONA}/svar/betal/", {"amount": "900", "method": "vipps"})
    nothing_owed = client.post(f"/{SYNNE}/svar/betal/", {"amount": "900", "method": "vipps"})
    assert unanswered.status_code == 302
    assert nothing_owed.status_code == 302
    assert PaymentReport.objects.count() == before


def test_service_refuses_actor_for_another_household(seeded_with_answers):
    before = PaymentReport.objects.count()
    actor = resolve_code(SIGMUND)
    other = resolve_code(SYNNE)
    forged = GuestActor(guest=actor.guest, household=other.household)
    with pytest.raises(NotAllowed):
        report_payment(forged, amount=900, method="vipps")
    assert PaymentReport.objects.count() == before


def test_service_refuses_unanswered_household(seeded_with_answers):
    before = PaymentReport.objects.count()
    actor = resolve_code(MONA)
    with pytest.raises(NotAllowed):
        report_payment(actor, amount=900, method="vipps")
    assert PaymentReport.objects.count() == before


@pytest.mark.parametrize(
    ("amount", "method", "payer_name"),
    [(True, "vipps", ""), (0, "vipps", ""), (900, "cash", ""), (900, "bank", "x" * 101)],
)
def test_service_refuses_invalid_stored_payment_facts(
    seeded_with_answers, amount, method, payer_name
):
    before = PaymentReport.objects.count()
    with pytest.raises(InvalidPaymentReport):
        report_payment(resolve_code(SIGMUND), amount=amount, method=method, payer_name=payer_name)
    assert PaymentReport.objects.count() == before


@pytest.mark.parametrize("typed", ["10000000", "10 000 000", "10000000 kr"])
def test_highest_reported_amount_is_saved(client, seeded_with_answers, typed):
    response = client.post(f"/{SIGMUND}/svar/betal/", {"amount": typed, "method": "bank"})

    assert response.status_code == 302
    report = PaymentReport.objects.get(household=resolve_code(SIGMUND).household)
    assert report.amount == MAX_REPORTED_AMOUNT == 10_000_000


def test_form_bound_is_an_amount_field_error():
    accepted = PaymentReportForm({"amount": "10 000 000", "method": "vipps"})
    rejected = PaymentReportForm({"amount": "10 000 001", "method": "vipps"})

    assert accepted.is_valid()
    assert not rejected.is_valid()
    assert rejected.errors == {"amount": [AMOUNT_TOO_LARGE]}
    assert f"Beløpet kan være høyst {kroner(10_000_000)}." == AMOUNT_TOO_LARGE


@pytest.mark.parametrize("typed", ["10 000 001", "9" * 30])
def test_too_large_report_is_a_field_error_and_keeps_the_old_report(
    client, seeded_with_answers, typed
):
    actor = resolve_code(SIGMUND)
    report_payment(actor, amount=900, method="vipps", payer_name="Marie")

    response = client.post(
        f"/{SIGMUND}/svar/betal/", {"amount": typed, "method": "bank", "payer_name": "Endret"}
    )

    assert response.status_code == 200
    page = response.content.decode()
    assert f'value="{typed}"' in page
    assert response.context["form"].errors == {"amount": [AMOUNT_TOO_LARGE]}
    assert 'aria-invalid="true"' in page
    report = PaymentReport.objects.get(household=actor.household)
    assert (report.amount, report.method, report.payer_name) == (900, "vipps", "Marie")


@pytest.mark.parametrize("earlier", [None, 900])
@pytest.mark.parametrize("amount", [MAX_REPORTED_AMOUNT + 1, 10**30])
def test_service_refuses_amount_above_the_bound(seeded_with_answers, earlier, amount):
    actor = resolve_code(SIGMUND)
    if earlier:
        report_payment(actor, amount=earlier, method="vipps")
    before = list(PaymentReport.objects.values_list("household_id", "amount"))

    with pytest.raises(InvalidPaymentReport) as refused:
        report_payment(actor, amount=amount, method="bank")

    assert str(refused.value) == AMOUNT_TOO_LARGE
    assert list(PaymentReport.objects.values_list("household_id", "amount")) == before


# The form follows DESIGN.md's text field and choice control (pretest polish, DW-89 to DW-95)


def test_payment_form_uses_a_fieldset_choice_rows_and_text_fields(client, seeded_with_answers):
    """WCAG 1.3.1, DW-89 to DW-92: the method question is the legend of a fieldset with
    «Vipps» and «Bank» as choice rows, the labels have no colon, and the amount field
    asks for the number keyboard."""
    page = client.get(f"/{SIGMUND}/svar/betal/").content.decode()
    fieldset = page[page.index('<fieldset class="form-group"') : page.index("</fieldset>")]
    assert "<legend>Hvordan betalte du?</legend>" in fieldset
    assert fieldset.count('<label class="choice">') == 2
    assert 'type="radio" name="method" value="vipps"' in fieldset
    assert "Vipps" in fieldset
    assert "Bank" in fieldset
    assert "<label>Hvordan betalte du?</label>" not in page
    assert '<label class="text-field__label" for="id_amount">Beløp du har betalt</label>' in page
    assert 'for="id_payer_name">Hvem betalte? (valgfritt)</label>' in page
    assert "):" not in page_text(page)
    assert ":</label>" not in page
    amount = page[page.index('name="amount"') - 200 : page.index('name="amount"') + 200]
    assert 'inputmode="numeric"' in amount
    assert 'class="text-field__input"' in amount


def test_payment_form_errors_are_linked_error_lines(client, seeded_with_answers):
    """DESIGN.md, Text field and Choice control: an error is «Feil: …» between the label
    and the field, and the field points at it with `aria-describedby`."""
    response = client.post(f"/{SIGMUND}/svar/betal/", {"amount": "-4", "payer_name": ""})
    page = response.content.decode()
    assert 'class="text-field text-field--error"' in page
    assert '<p class="field-error" id="id_amount_error">' in page
    assert "Feil: Skriv et helt kronebeløp over 0" in page_text(page)
    assert 'aria-describedby="id_amount_error"' in page
    assert 'aria-invalid="true"' in page
    assert 'aria-describedby="id_method_error"' in page
    assert "Feil: Velg Vipps eller bank." in page_text(page)
    assert page.index("<legend>Hvordan betalte du?</legend>") < page.index('id="id_method_error"')


def test_closing_line_shows_only_after_a_report(client, seeded_with_answers):
    """DW-95: «Du kan nå trygt lukke invitasjonen.» is true once the guest has
    reported a payment, not on the first visit to the payment page."""
    closing = "Du kan nå trygt lukke invitasjonen."
    PaymentReport.objects.filter(household=resolve_code(SIGMUND).household).delete()
    before = client.get(f"/{SIGMUND}/svar/betal/")
    assert before.status_code == 200
    assert closing not in page_text(before.content.decode())
    report_payment(resolve_code(SIGMUND), amount=900, method="vipps")
    after = client.get(f"/{SIGMUND}/svar/betal/").content.decode()
    assert closing in page_text(after)
    failed = client.post(f"/{SIGMUND}/svar/betal/", {"amount": "abc", "method": "bank"})
    assert "Feil:" in page_text(failed.content.decode())
    assert closing not in page_text(failed.content.decode())


def test_payment_form_labels_have_no_colon():
    """DW-91: the form itself has no label suffix, so `label_tag` (used anywhere the
    form is rendered with Django's helpers) writes no colon either."""
    form = PaymentReportForm()
    for name in ("amount", "method", "payer_name"):
        assert ":</label>" not in str(form[name].label_tag()), name
