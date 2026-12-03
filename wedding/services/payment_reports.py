"""Guest writes for the household's one current payment report (Story 5.1)."""

from datetime import datetime

from django.db import transaction
from django.utils import timezone

from wedding.actors import GuestActor
from wedding.models import Household, PaymentReport
from wedding.rules.money import MAX_REPORTED_AMOUNT, guest_balance, household_total
from wedding.selectors import form_prices, household_answer, sent_answer, site_settings
from wedding.services.exceptions import InvalidPaymentReport, NotAllowed
from wedding.templatetags.money import kroner

AMOUNT_TOO_LARGE = f"Beløpet kan være høyst {kroner(MAX_REPORTED_AMOUNT)}."


@transaction.atomic
def report_payment(
    actor: GuestActor,
    *,
    amount: int,
    method: str,
    payer_name: str = "",
    now: datetime | None = None,
) -> PaymentReport:
    """Create or replace this guest's household report, refusing unearned writes."""
    if not isinstance(actor, GuestActor) or actor.guest.household_id != actor.household.pk:
        raise NotAllowed()
    if type(amount) is not int or amount <= 0:
        raise InvalidPaymentReport("Beløpet må være et helt kronebeløp over 0.")
    if amount > MAX_REPORTED_AMOUNT:
        raise InvalidPaymentReport(AMOUNT_TOO_LARGE)
    if method not in PaymentReport.Method.values:
        raise InvalidPaymentReport("Velg Vipps eller bank.")
    if not isinstance(payer_name, str) or len(payer_name.strip()) > 100:
        raise InvalidPaymentReport("Navnet på den som betalte kan ha høyst 100 tegn.")

    household = Household.objects.select_for_update().filter(pk=actor.household.pk).first()
    if household is None or household_answer(household) is None:
        raise NotAllowed()
    report = PaymentReport.objects.filter(household=household).first()
    if report is None:
        answer = sent_answer(household)
        total = household_total(answer, form_prices(site_settings()))
        if guest_balance(total, None) <= 0:
            raise NotAllowed()

    if report is None:
        report = PaymentReport(household=household)
    report.amount = amount
    report.method = method
    report.payer_name = payer_name.strip()
    report.reported_at = now or timezone.now()
    report.save()
    return report
