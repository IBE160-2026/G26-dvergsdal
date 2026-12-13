"""Site review 2026-12-13: every field the couple can leave empty or get wrong
says what to do in the couple's own words, never Django's «Feltet er
påkrevet.» or «Velg et gyldig valg» (DESIGN.md, Messages: clear
feedback)."""

import pytest
from django.utils.translation import gettext

from dashboard.forms import PaymentForm, SettingsForm
from dashboard.moves import MoveChoiceForm

DJANGO_REQUIRED = gettext("This field is required.")


def _messages(form):
    return [message for errors in form.errors.values() for message in errors]


@pytest.mark.parametrize(
    "form",
    [
        PaymentForm(data={}),
        SettingsForm(data={}),
        MoveChoiceForm(data={}, households=[]),
        MoveChoiceForm(data={"target_id": "999"}, households=[]),
    ],
    ids=["payment", "settings", "move-empty", "move-unknown"],
)
def test_empty_admin_forms_never_show_djangos_own_messages(form):
    messages = _messages(form)
    assert messages
    assert DJANGO_REQUIRED not in messages
    assert not any("gyldig valg" in message for message in messages)


def test_an_empty_payment_names_both_fields():
    form = PaymentForm(data={})
    assert form.errors["kind"] == ["Velg om betalingen er mottatt eller tilbakebetalt."]
    assert form.errors["amount"] == ["Skriv beløpet i hele kroner."]


def test_an_empty_price_asks_for_a_number_or_zero():
    form = SettingsForm(data={})
    assert form.errors["price_friday_dinner"] == ["Skriv en pris i hele kroner, eller 0."]
