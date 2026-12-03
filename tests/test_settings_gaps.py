"""The unfilled-settings notice on Oversikt (Story 4.5 follow-up, FR-64).

A fresh database has placeholder settings (all prices 0 kr, no phone numbers,
Vipps or account number). Oversikt must say so, and stay quiet once they are filled in.
"""

import pytest

from tests.helpers import log_in_as, log_in_as_new_couple, main_html, page_text
from wedding.models import Settings
from wedding.rules.settings_gaps import PAYMENT, PHONES, PRICES, settings_gaps

FILLED = {"prices": (3200, 650, 120, 120), "phones": ("+47 900 00 001", "+47 900 00 002")}


def gaps(prices=FILLED["prices"], phones=FILLED["phones"], vipps="12345", account=""):
    return settings_gaps(prices, phones, vipps, account)


def test_filled_in_settings_have_no_gaps():
    assert gaps() == []


def test_all_prices_zero_is_a_gap_but_one_free_item_is_not():
    assert gaps(prices=(0, 0, 0, 0)) == [PRICES]
    assert gaps(prices=(3200, 0, 120, 120)) == []


@pytest.mark.parametrize(
    "phones",
    [("", "+47 900 00 002"), ("+47 900 00 001", "  "), ("", ""), ("ring meg", "+47 900 00 002")],
)
def test_a_blank_phone_number_is_a_gap(phones):
    assert gaps(phones=phones) == [PHONES]


def test_payment_needs_vipps_or_an_account_number_not_both():
    assert gaps(vipps="", account="") == [PAYMENT]
    assert gaps(vipps="", account="1234 56 78903") == []


@pytest.mark.django_db
def test_the_placeholder_row_from_migrate_lists_every_gap():
    row = Settings.objects.get()
    assert settings_gaps(
        (
            row.price_cabin_weekend,
            row.price_friday_dinner,
            row.price_saturday_breakfast,
            row.price_sunday_breakfast,
        ),
        (row.contact_1_phone, row.contact_2_phone),
        row.vipps_number,
        row.account_number,
    ) == [PRICES, PHONES, PAYMENT]


@pytest.mark.django_db
def test_a_fresh_database_shows_the_notice_with_a_link_for_the_couple():
    page = log_in_as_new_couple().get("/admin/").content.decode()
    text = page_text(main_html(page))

    assert "Innstillingene er ikke ferdig utfylt" in text
    assert PRICES in text
    assert '<a href="/admin/innstillinger/">Fyll ut under Innstillinger</a>' in " ".join(
        page.split()
    )


def test_the_seeded_settings_show_no_notice(seeded_with_answers):
    page = log_in_as("testpar").get("/admin/").content.decode()

    assert "ikke ferdig utfylt" not in page
