"""The login form (FR-46, NFR-4, AD-10).

Every way a login can fail, whether the password is wrong, the username is
unknown, the account is inactive or the role is not valid, gives the same
sentence, so the page never says which usernames exist.
"""

from typing import ClassVar

from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError

from wedding.models import Payment, User
from wedding.rules.contacts import tel_number
from wedding.rules.money import parse_guest_amount
from wedding.rules.payments import MAX_REGISTERED_AMOUNT, REFUND_EXCEEDS_RECEIPTS
from wedding.services.settings import MAX_PRICE, PRICE_FIELDS, TEXT_FIELDS
from wedding.templatetags.money import kroner

LOGIN_FAILED = "Brukernavnet eller passordet stemmer ikke. Prøv igjen."


class AdminLoginForm(AuthenticationForm):
    """FR-46, NFR-4: Django's login form with Norwegian messages and a role check."""

    error_messages: ClassVar[dict[str, str]] = {
        "invalid_login": LOGIN_FAILED,
        "inactive": LOGIN_FAILED,
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].error_messages["required"] = "Skriv inn brukernavnet."
        self.fields["password"].error_messages["required"] = "Skriv inn passordet."

    def confirm_login_allowed(self, user: User) -> None:
        """AD-10: refuse an inactive account or one without a valid role, with the same text."""
        super().confirm_login_allowed(user)
        if user.role not in User.Role.values:
            raise ValidationError(self.error_messages["invalid_login"], code="invalid_login")


class SettingsForm(forms.Form):
    """FR-64: every settings value, checked before the couple sees confirmation."""

    contact_1_name = forms.CharField(label=TEXT_FIELDS["contact_1_name"], max_length=100)
    contact_1_phone = forms.CharField(
        label=TEXT_FIELDS["contact_1_phone"], max_length=30, required=False
    )
    contact_2_name = forms.CharField(label=TEXT_FIELDS["contact_2_name"], max_length=100)
    contact_2_phone = forms.CharField(
        label=TEXT_FIELDS["contact_2_phone"], max_length=30, required=False
    )
    price_cabin_weekend = forms.IntegerField(
        label="Prisen for hytte hele helgen (kr)", min_value=0, max_value=MAX_PRICE
    )
    price_friday_dinner = forms.IntegerField(
        label=PRICE_FIELDS["price_friday_dinner"] + " (kr)", min_value=0, max_value=MAX_PRICE
    )
    price_saturday_breakfast = forms.IntegerField(
        label=PRICE_FIELDS["price_saturday_breakfast"] + " (kr)", min_value=0, max_value=MAX_PRICE
    )
    price_sunday_breakfast = forms.IntegerField(
        label=PRICE_FIELDS["price_sunday_breakfast"] + " (kr)", min_value=0, max_value=MAX_PRICE
    )
    rsvp_deadline = forms.DateField(
        label="Svarfrist", widget=forms.DateInput(attrs={"type": "date"})
    )
    vipps_number = forms.CharField(label=TEXT_FIELDS["vipps_number"], max_length=20, required=False)
    account_number = forms.CharField(
        label=TEXT_FIELDS["account_number"], max_length=20, required=False
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "settings-form__input"
        for name in ("contact_1_name", "contact_2_name"):
            self.fields[name].error_messages["required"] = "Fyll inn et navn."
        for field in self.fields.values():
            if isinstance(field, forms.CharField):
                field.error_messages["max_length"] = f"Feltet kan ha høyst {field.max_length} tegn."
        self.fields["rsvp_deadline"].error_messages["required"] = "Velg en svarfrist."
        self.fields["rsvp_deadline"].error_messages["invalid"] = "Skriv inn en gyldig dato."
        for name in PRICE_FIELDS:
            self.fields[name].error_messages["required"] = "Skriv en pris i hele kroner, eller 0."
            self.fields[name].error_messages["min_value"] = "Prisen kan ikke være negativ."
            self.fields[name].error_messages["invalid"] = "Skriv et helt antall kroner."
            self.fields[name].error_messages["max_value"] = (
                f"Prisen kan være høyst {kroner(MAX_PRICE)}."
            )

    def _clean_phone(self, name: str) -> str:
        """DW-22: a phone must have a digit, or the footer leaves the contact out."""
        phone = self.cleaned_data[name]
        if phone.strip() and not tel_number(phone):
            raise forms.ValidationError(
                "Skriv et telefonnummer som kan ringes, eller la feltet stå tomt."
            )
        return phone

    def clean_contact_1_phone(self) -> str:
        return self._clean_phone("contact_1_phone")

    def clean_contact_2_phone(self) -> str:
        return self._clean_phone("contact_2_phone")

    def full_clean(self):
        super().full_clean()
        for name, field in self.fields.items():
            if name in self.errors:
                field.widget.attrs["aria-invalid"] = "true"
                field.widget.attrs["aria-describedby"] = f"id_{name}-error"


class PaymentForm(forms.Form):
    """The couple's received/refunded fact, parsed as a positive whole-kroner amount."""

    kind = forms.ChoiceField(
        label="Type betaling",
        choices=Payment.Kind.choices,
        widget=forms.RadioSelect,
    )
    amount = forms.CharField(label="Beløp (kr)", max_length=30)

    def __init__(self, *args, refundable: int | None = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.refundable = refundable
        self.fields["amount"].widget.attrs["inputmode"] = "numeric"
        self.fields["kind"].error_messages["required"] = (
            "Velg om betalingen er mottatt eller tilbakebetalt."
        )
        self.fields["amount"].error_messages["required"] = "Skriv beløpet i hele kroner."

    def clean_amount(self) -> int:
        amount = parse_guest_amount(self.cleaned_data["amount"])
        if amount is None:
            raise forms.ValidationError("Skriv et positivt, helt kronebeløp.")
        if amount > MAX_REGISTERED_AMOUNT:
            raise forms.ValidationError("Beløpet er for stort.")
        if (
            self.cleaned_data.get("kind") == Payment.Kind.REFUNDED
            and self.refundable is not None
            and amount > self.refundable
        ):
            raise forms.ValidationError(REFUND_EXCEEDS_RECEIPTS)
        return amount

    def full_clean(self):
        super().full_clean()
        for name, field in self.fields.items():
            if name in self.errors:
                field.widget.attrs["aria-invalid"] = "true"
                field.widget.attrs["aria-describedby"] = f"id_{name}-error"
