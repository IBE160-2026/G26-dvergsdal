"""Guest payment reports: authorized writes and the report/correction flow."""

import datetime
from uuid import uuid4

import pytest
from django.utils import timezone

from tests.helpers import page_text
from wedding.actors import GuestActor
from wedding.links import resolve_code
from wedding.models import PaymentReport, Settings
from wedding.rules.answer import Answer
from wedding.rules.money import MAX_REPORTED_AMOUNT
from wedding.services.answers import send_answer
from wedding.services.exceptions import InvalidPaymentReport, NotAllowed
from wedding.services.payment_reports import report_payment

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


def test_highest_reported_amount_is_saved(client, seeded_with_answers):
    response = client.post(f"/{SIGMUND}/svar/betal/", {"amount": "10 000 000 kr", "method": "bank"})

    assert response.status_code == 302
    report = PaymentReport.objects.get(household=resolve_code(SIGMUND).household)
    assert report.amount == MAX_REPORTED_AMOUNT == 10_000_000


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
    assert "Beløpet kan være høyst 10 000 000 kr." in page_text(page)
    report = PaymentReport.objects.get(household=actor.household)
    assert (report.amount, report.method, report.payer_name) == (900, "vipps", "Marie")


def test_service_refuses_amount_above_the_bound(seeded_with_answers):
    actor = resolve_code(SIGMUND)
    report_payment(actor, amount=900, method="vipps")

    with pytest.raises(InvalidPaymentReport, match=r"høyst 10\s000\s000\skr\.$"):
        report_payment(actor, amount=MAX_REPORTED_AMOUNT + 1, method="bank")

    assert PaymentReport.objects.get(household=actor.household).amount == 900
    assert report_payment(actor, amount=MAX_REPORTED_AMOUNT, method="bank").amount == (
        MAX_REPORTED_AMOUNT
    )
