"""A10: adjust the message the guest uses with a payment (Story 5.5, FR-71)."""

from uuid import uuid4

from django import forms
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from dashboard.access import admin_required
from dashboard.navigation import frame
from wedding.actors import AdminActor
from wedding.models import Household, User
from wedding.rules.households import PAYMENT_MESSAGE_MAX_LENGTH, household_names, payment_message
from wedding.services.exceptions import InvalidPaymentMessage, NotAllowed
from wedding.services.payment_messages import save_payment_message


class PaymentMessageForm(forms.Form):
    submission = forms.UUIDField(
        widget=forms.HiddenInput,
        error_messages={
            "required": "Åpne siden på nytt før du lagrer betalingsmeldingen.",
            "invalid": "Åpne siden på nytt før du lagrer betalingsmeldingen.",
        },
    )
    message = forms.CharField(
        label="Betalingsmelding",
        max_length=PAYMENT_MESSAGE_MAX_LENGTH,
        required=False,
        help_text="Tøm feltet for å bruke meldingen som lages fra navnene i husstanden.",
        widget=forms.TextInput(attrs={"class": "settings-form__input"}),
        error_messages={
            "max_length": f"Betalingsmeldingen kan ha høyst {PAYMENT_MESSAGE_MAX_LENGTH} tegn."
        },
    )


@admin_required
@require_http_methods(["GET", "HEAD", "POST"])
def edit_payment_message(request: HttpRequest, household_id: int) -> HttpResponse:
    """Open the current message and validate changes before saving."""
    can_edit = request.user.role == User.Role.COUPLE
    if request.method == "POST" and not can_edit:
        raise PermissionDenied
    household = get_object_or_404(Household, pk=household_id)
    names = list(household.guests.values_list("name", flat=True))
    current_message = payment_message(names, household.payment_message_override)
    form = PaymentMessageForm(
        request.POST if request.method == "POST" else None,
        initial={"message": current_message, "submission": uuid4()} if can_edit else None,
    )
    if form.is_valid():
        try:
            save_payment_message(
                AdminActor(request.user),
                household_id=household.pk,
                override=form.cleaned_data["message"],
                submission=form.cleaned_data["submission"],
            )
        except InvalidPaymentMessage as error:
            form.add_error("message", error.message)
        except NotAllowed:
            raise PermissionDenied from None
        else:
            messages.success(request, "Betalingsmeldingen er lagret.")
            return redirect("dashboard:payment-message", household_id=household.pk)
    return render(
        request,
        "dashboard/payment_message.html",
        {
            **frame(request, "payments"),
            "household_id": household.pk,
            "names": household_names(names),
            "current_message": current_message,
            "can_edit": can_edit,
            "form": form,
        },
    )
