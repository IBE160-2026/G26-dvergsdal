"""Story 5.3 (FR-54, FR-60, FR-61): payment pages against the hand-counted fixture."""

import re
from uuid import uuid4

import pytest
from django.test import Client
from django.urls import reverse

from tests.helpers import (
    HELPER_LINE,
    load_expected,
    log_in_as,
    log_in_as_new_couple,
    main_html,
    page_text,
)
from dashboard.payments import build_payments_list
from wedding.actors import SYSTEM
from wedding.models import Guest, Payment
from wedding.rules.payments import PaymentPosition
from wedding.services.payments import register_payment, void_payment

EXPECTED = load_expected()
STATUS_LABELS = {
    "not_answered": "Ikke svart",
    "nothing_to_pay": "Ingenting å betale",
    "not_paid": "Ikke betalt",
    "part_paid": "Delbetalt",
    "paid": "Betalt",
    "refund_owed": "Skal ha penger tilbake",
}


def _household_id(key):
    return Guest.objects.get(name__iexact=key).household_id


def _detail_url(key):
    return reverse("dashboard:household-payment", args=[_household_id(key)])


def _main(response):
    assert response.status_code == 200
    return main_html(response.content.decode())


def _amount(amount):
    return f"{amount:,} kr".replace(",", " ")


def _has_status(html, status):
    label = re.escape(STATUS_LABELS[status])
    return bool(re.search(rf'class="status-tag">\s*{label}\s*(?:·|</span>)', html))


def _list_rows(html):
    return [
        (link[1], row)
        for row in re.findall(r"<li\b[^>]*>(.*?)</li>", html, re.DOTALL)
        if (link := re.search(r'href="(/admin/husstand/\d+/betaling/)"', row))
    ]


@pytest.fixture
def couple(seeded_with_answers):
    return log_in_as("testpar")


def test_payment_list_order_rows_and_aggregates_match_expected(couple):
    html = _main(couple.get(reverse("dashboard:payments")))
    text = page_text(html)
    keys = ("jonas", "eva", "arild", "sigmund")
    rows = _list_rows(html)

    assert [link for link, _ in rows] == [_detail_url(key) for key in keys]
    for key, (_, row) in zip(keys, rows, strict=True):
        expected = EXPECTED["households"][key]
        row_text = page_text(row)
        assert _has_status(row, expected["payment_status"])
        assert f"Totalt {_amount(expected['total'])}" in row_text
        assert f"mottatt {_amount(expected['received'])}" in row_text.lower()
        assert ("Stemmer ikke" in row_text) == (expected.get("report_matches") is False)
        for amount_key in ("missing", "refund"):
            if amount_key in expected:
                assert _amount(expected[amount_key]) in row_text

    households = EXPECTED["households"].values()
    assert "Til sammen" in text
    assert f"Skal betales {_amount(sum(row['total'] for row in households))}" in text
    assert f"Mottatt {_amount(sum(row['received'] for row in households))}" in text
    missing = sum(max(row["total"] - row["received"], 0) for row in households)
    refund = sum(row.get("refund", 0) for row in households)
    assert f"Mangler {_amount(missing)}" in text
    assert f"Skal betales tilbake {_amount(refund)}" in text


def test_pc_table_has_headers_and_the_phone_list_remains_available(couple):
    html = _main(couple.get(reverse("dashboard:payments")))
    assert '<table class="admin-desktop-table">' in html
    assert '<th scope="col">Husstand</th>' in html
    assert '<th scope="col">Meldt betalt</th>' in html
    assert '<ul class="guest-list admin-mobile-list">' in html


@pytest.mark.parametrize("key", EXPECTED["households"])
def test_every_household_detail_shows_its_expected_status_and_report_match(couple, key):
    html = _main(couple.get(_detail_url(key)))
    expected = EXPECTED["households"][key]

    assert _has_status(html, expected["payment_status"])
    assert ("Stemmer ikke" in page_text(html)) == (expected.get("report_matches") is False)


def test_only_mismatched_reports_are_tagged_in_overview_and_guest_rows(couple):
    mismatches = {
        key for key, row in EXPECTED["households"].items() if row.get("report_matches") is False
    }
    overview = _main(couple.get(reverse("dashboard:home")))
    guests = _main(couple.get(reverse("dashboard:guests")))
    guest_rows = dict(re.findall(r'<li id="husstand-(\d+)">(.*?)</li>', guests, re.DOTALL))

    assert overview.count("Stemmer ikke") == len(mismatches)
    assert re.search(
        r'class="status-tag status-tag--error">\s*<svg[^>]*aria-hidden="true"', overview
    )
    for key in mismatches:
        assert Guest.objects.get(name__iexact=key).name in page_text(overview)
    assert {int(id_) for id_, row in guest_rows.items() if "Stemmer ikke" in row} == {
        _household_id(key) for key in mismatches
    }


def test_active_money_keeps_a_declined_household_listed_until_receipt_is_voided(couple):
    url = reverse("dashboard:payments")
    detail_url = _detail_url("tor")
    assert detail_url not in _main(couple.get(url))

    receipt = register_payment(
        SYSTEM,
        household_id=_household_id("tor"),
        kind=Payment.Kind.RECEIVED,
        amount=500,
        submission=uuid4(),
    )

    row = dict(_list_rows(_main(couple.get(url))))[detail_url]
    assert _has_status(row, "refund_owed")
    assert "500 kr" in page_text(row)

    void_payment(SYSTEM, payment_id=receipt.pk, submission=uuid4())

    assert Payment.objects.filter(pk=receipt.pk, voided_at__isnull=False).exists()
    assert detail_url not in _main(couple.get(url))


def test_report_matches_when_net_is_at_least_the_report_and_mismatches_below_it(couple):
    key = "sigmund"
    url = _detail_url(key)
    household_id = _household_id(key)
    register_payment(
        SYSTEM,
        household_id=household_id,
        kind=Payment.Kind.RECEIVED,
        amount=100,
        submission=uuid4(),
    )
    assert "Stemmer ikke" not in page_text(_main(couple.get(url)))

    register_payment(
        SYSTEM,
        household_id=household_id,
        kind=Payment.Kind.REFUNDED,
        amount=101,
        submission=uuid4(),
    )
    assert "Stemmer ikke" in page_text(_main(couple.get(url)))


def test_refund_preview_uses_the_resulting_status_without_saving(couple):
    expected = EXPECTED["households"]["eva"]
    url = _detail_url("eva")
    assert _has_status(_main(couple.get(url)), expected["payment_status"])

    preview = couple.post(
        url, {"action": "preview", "kind": Payment.Kind.REFUNDED, "amount": expected["refund"]}
    )

    assert "Bekreft betaling" in page_text(_main(preview))
    assert _has_status(_main(preview), "paid")
    assert _has_status(_main(couple.get(url)), expected["payment_status"])

    saved = couple.post(
        url, {"action": "confirm", "confirmation": preview.context["confirmation"]}, follow=True
    )

    assert _has_status(_main(saved), "paid")
    assert not _has_status(_main(saved), "refund_owed")


def test_helpers_see_the_same_list_and_logged_out_visitors_are_redirected(couple):
    url = reverse("dashboard:payments")
    helper = log_in_as("testhjelper").get(url)
    assert HELPER_LINE in helper.content.decode()
    assert page_text(_main(helper)) == page_text(_main(couple.get(url)))
    assert Client().get(url)["Location"] == f"/admin/logg-inn/?next={url}"


def test_no_payments_has_an_empty_state(local_env, db):
    html = _main(log_in_as_new_couple().get(reverse("dashboard:payments")))

    assert "Ingen betalinger registrert ennå." in page_text(html)
    assert _list_rows(html) == []


def test_not_paid_sorts_before_a_fully_refunded_nothing_to_pay_row():
    """Story 5.3 P3: a row whose money was received and fully refunded keeps its listed rank,
    after «Ikke betalt», although its name comes first in the alphabet."""
    not_paid = PaymentPosition(answered=True, total=4200)
    refunded = PaymentPosition(answered=True, total=0, received=500, refunded=500)
    assert (not_paid.status, refunded.status) == ("not_paid", "nothing_to_pay")

    listed = build_payments_list([], {1: "Øystein", 2: "Anne"}, {2: refunded, 1: not_paid})

    assert [(row.names, row.label) for row in listed.rows] == [
        ("Øystein", "Ikke betalt"),
        ("Anne", "Ingenting å betale"),
    ]
    assert listed.has_registrations
    assert dict(listed.totals)["Mangler"] == 4200
