"""Helpers read shared planning data while each admin write service refuses them (Story 6.1)."""

import re
from dataclasses import fields
from uuid import uuid4

import pytest
from django.urls import reverse
from django.utils import timezone

from tests.helpers import log_in_as, main_html, page_text
from wedding.actors import AdminActor
from wedding.models import Guest, Payment, Settings, User
from wedding.rules.answer import Answer
from wedding.services.answers import send_answer
from wedding.services.exceptions import NotAllowed
from wedding.services.households import NewGuest, create_household
from wedding.services.payment_messages import save_payment_message
from wedding.services.payments import register_payment, void_payment
from wedding.services.settings import SettingsValues, update_settings

pytestmark = pytest.mark.django_db


@pytest.fixture
def answer_household(seeded_with_answers):
    return Guest.objects.get(name="Sigmund").household


@pytest.mark.parametrize(
    ("route", "kwargs", "content"),
    [
        ("home", {}, "Svart: 6 av 7 husstander"),
        ("count", {"slug": "kommer-husstander"}, "Sigmund"),
        ("guests", {}, "Sigmund"),
        ("allergies", {}, "Gluten"),
        ("settings", {}, "1 500 kr"),
        ("payments", {}, "Sigmund"),
        ("household-payment", {"household_id": None}, "4 720 kr"),
    ],
)
def test_admin_pages_expose_values_to_helpers_without_write_controls_or_guest_codes(
    answer_household, route, kwargs, content
):
    kwargs = {"household_id": answer_household.pk} if "household_id" in kwargs else kwargs
    response = log_in_as("testhjelper").get(reverse(f"dashboard:{route}", kwargs=kwargs))

    assert response.status_code == 200
    html = response.content.decode()
    main = main_html(html)
    assert (
        html.index("</nav>")
        < html.index("Du kan se alt, men ikke endre noe.")
        < html.index("<main")
    )
    assert content in page_text(main)
    if route in {"settings", "household-payment"}:
        assert re.search(r"<(?:input|textarea|select|button)\b", main) is None
    assert not re.search(r'<form\b[^>]*\bmethod="post"', main)
    assert "Kopier lenke" not in html
    assert all(code not in html for code in Guest.objects.values_list("code", flat=True))


@pytest.fixture
def admin_writes(answer_household):
    """Supply complete inputs to each public service that the couple can call."""
    settings = Settings.objects.get()
    members = answer_household.guests.values_list("pk", flat=True)
    payment = Payment.objects.filter(household=answer_household, voided_at__isnull=True).first()
    return {
        "send_answer": (
            send_answer,
            {
                "household": answer_household,
                "respondent": answer_household.guests.first().pk,
                "answer": Answer(dict.fromkeys(members, False), whole=None),
                "now": timezone.now(),
                "submission": uuid4(),
                "revision": answer_household.revision,
                "shown_total": 0,
                "consent_version": None,
            },
        ),
        "create_household": (create_household, {"guests": [NewGuest("Ellen Testperson")]}),
        "update_settings": (
            update_settings,
            {
                "values": SettingsValues(
                    **{
                        field.name: getattr(settings, field.name)
                        for field in fields(SettingsValues)
                    }
                ),
                "submission": uuid4(),
            },
        ),
        "register_payment": (
            register_payment,
            {
                "household_id": answer_household.pk,
                "kind": Payment.Kind.RECEIVED,
                "amount": 100,
                "submission": uuid4(),
            },
        ),
        "void_payment": (void_payment, {"payment_id": payment.pk, "submission": uuid4()}),
        "save_payment_message": (
            save_payment_message,
            {
                "household_id": answer_household.pk,
                "override": "Bryllup med ny melding",
                "submission": uuid4(),
            },
        ),
    }


@pytest.mark.parametrize(
    "name",
    [
        "send_answer",
        "create_household",
        "update_settings",
        "register_payment",
        "void_payment",
        "save_payment_message",
    ],
)
def test_every_couple_service_refuses_a_helper_actor(admin_writes, name):
    helper = AdminActor(User.objects.get(username="testhjelper"))
    service, kwargs = admin_writes[name]

    with pytest.raises(NotAllowed):
        service(helper, **kwargs)
