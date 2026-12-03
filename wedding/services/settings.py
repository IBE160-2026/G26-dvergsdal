"""Changing the one row of settings: contacts, prices, deadline and payment details.

FR-64: the couple changes them (the admin page comes in Story 4.5), and the seed
command sets the fictional ones with the system actor (Story 1.3). Helpers cannot
(AD-10). Prices are whole kroner (AD-12) and the deadline is a date (AD-11).
"""

import datetime
from dataclasses import asdict, dataclass
from uuid import UUID

from django.db import IntegrityError, transaction
from django.utils import timezone

from wedding.actors import Actor, SystemActor
from wedding.models import Settings, Submission
from wedding.rules.contacts import tel_number
from wedding.services.exceptions import InvalidSettings, NotAllowed
from wedding.services.permissions import require_couple
from wedding.templatetags.money import kroner

TEXT_FIELDS = {
    "contact_1_name": "Navnet på kontaktperson 1",
    "contact_1_phone": "Telefonnummeret til kontaktperson 1",
    "contact_2_name": "Navnet på kontaktperson 2",
    "contact_2_phone": "Telefonnummeret til kontaktperson 2",
    "vipps_number": "Vipps-nummeret",
    "account_number": "Kontonummeret",
}
REQUIRED_TEXT_FIELDS = ("contact_1_name", "contact_2_name")
# DW-22: a phone the footer cannot dial (`tel_number` gives "") would vanish from every page.
PHONE_FIELDS = ("contact_1_phone", "contact_2_phone")
# Story 4.5 review P2: far above any real price, so every household total stays well
# inside the database integer and the payment bound (`MAX_REGISTERED_AMOUNT`).
MAX_PRICE = 100_000
PRICE_FIELDS = {
    "price_cabin_weekend": "Prisen for hytte",
    "price_friday_dinner": "Prisen for middag fredag",
    "price_saturday_breakfast": "Prisen for frokost lørdag",
    "price_sunday_breakfast": "Prisen for frokost søndag",
}


@dataclass(frozen=True)
class SettingsValues:
    """Every value of the settings row, all replaced together (FR-64)."""

    contact_1_name: str
    contact_1_phone: str
    contact_2_name: str
    contact_2_phone: str
    price_cabin_weekend: int
    price_friday_dinner: int
    price_saturday_breakfast: int
    price_sunday_breakfast: int
    rsvp_deadline: datetime.date
    vipps_number: str
    account_number: str


def update_settings(
    actor: Actor, values: SettingsValues, *, submission: UUID | None = None
) -> Settings:
    """FR-64, AD-3, AD-10, AD-11, AD-12: replace every value of the settings row.

    Only the system actor or a couple account may change settings. Texts are
    stored without edge spaces. A refusal raises `NotAllowed` or `InvalidSettings`
    with nothing written.
    """
    try:
        with transaction.atomic():
            if not isinstance(actor, SystemActor):
                require_couple(actor)
                if submission is None:
                    raise NotAllowed()
            if submission is not None:
                previous = Submission.objects.filter(key=submission).first()
                if previous is not None:
                    if previous.kind != Submission.SETTINGS or previous.object_id != 1:
                        raise NotAllowed()
                    return Settings.objects.get(pk=1)
            cleaned = _validated(values)
            settings_row = Settings.objects.get()
            now = timezone.now()
            if any(getattr(settings_row, name) != cleaned[name] for name in PRICE_FIELDS):
                cleaned["prices_changed_at"] = now
            for name, value in cleaned.items():
                setattr(settings_row, name, value)
            settings_row.save(update_fields=list(cleaned))
            if submission is not None:
                Submission.objects.create(
                    key=submission,
                    kind=Submission.SETTINGS,
                    object_id=settings_row.pk,
                    created_at=now,
                )
    except IntegrityError as error:
        # A concurrent replay can pass the initial lookup before the other
        # request commits its unique key. Its transaction, including the
        # settings update, rolls back; return the winner's saved row.
        if submission is None:
            raise
        previous = Submission.objects.filter(key=submission).first()
        if previous is None:
            raise
        if previous.kind != Submission.SETTINGS or previous.object_id != 1:
            raise NotAllowed() from error
        return Settings.objects.get(pk=1)
    return settings_row


def _validated(values: SettingsValues) -> dict:
    """FR-64, AD-11, AD-12: the values with texts trimmed, or `InvalidSettings`.

    `save()` runs no validators and SQLite ignores `max_length`, so lengths and
    prices are checked here.
    """
    cleaned = asdict(values)
    for name, label in TEXT_FIELDS.items():
        text = cleaned[name].strip()
        max_length = Settings._meta.get_field(name).max_length
        if name in REQUIRED_TEXT_FIELDS and not text:
            raise InvalidSettings(f"{label} kan ikke være tomt.")
        if len(text) > max_length:
            raise InvalidSettings(f"{label} kan ha høyst {max_length} tegn.")
        if name in PHONE_FIELDS and text and not tel_number(text):
            raise InvalidSettings(f"{label} må være et nummer som kan ringes.")
        cleaned[name] = text
    for name, label in PRICE_FIELDS.items():
        price = cleaned[name]
        # bool is a subclass of int, but True is not a price.
        if type(price) is not int:
            raise InvalidSettings(f"{label} må være et helt antall kroner.")
        if price < 0:
            raise InvalidSettings(f"{label} kan ikke være negativ.")
        if price > MAX_PRICE:
            raise InvalidSettings(f"{label} kan være høyst {kroner(MAX_PRICE)}.")
    deadline = cleaned["rsvp_deadline"]
    # datetime is a subclass of date, but the deadline is a date only (AD-11).
    if type(deadline) is not datetime.date:
        raise InvalidSettings("Svarfristen må være en dato.")
    return cleaned
