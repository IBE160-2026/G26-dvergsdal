"""Guest-facing payment report form (Story 5.1)."""

from django import forms

from wedding.models import PaymentReport
from wedding.rules.money import parse_guest_amount


class PaymentReportForm(forms.Form):
    amount = forms.CharField(
        label="Beløp du har betalt",
        max_length=30,
        error_messages={"required": "Skriv inn beløpet du har betalt."},
    )
    method = forms.ChoiceField(
        label="Hvordan betalte du?",
        choices=PaymentReport.Method.choices,
        widget=forms.RadioSelect,
        error_messages={"required": "Velg Vipps eller bank."},
    )
    payer_name = forms.CharField(
        label="Hvem betalte? (valgfritt)", max_length=100, required=False
    )

    def clean_amount(self) -> int:
        amount = parse_guest_amount(self.cleaned_data["amount"])
        if amount is None:
            raise forms.ValidationError(
                "Skriv et helt kronebeløp over 0, for eksempel 900 eller 1 450 kr."
            )
        return amount
