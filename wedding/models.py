"""All models of the wedding website; this app owns the data (AD-1).

Story 1.1 added the custom `User`, so that it is `AUTH_USER_MODEL` from the very
first migration (AD-10). Story 1.2 adds households, guests and the single-row
settings. Story 1.3 marks the households and users the seed command creates as
test data (FR-72, AD-16). Story 3.1 adds a check constraint on `User.role` (AD-10).
Story 2.6a adds a household's sent answer,
`HouseholdAnswer` and one `PersonAnswer` per guest (FR-74, AD-4). Story 2.6b
adds each guest's `Allergy` and the append-only `Consent` events (FR-26, FR-29,
AD-18). Story 2.6c adds `Submission`, the one-time submission ids already
written (AD-20, NFR-1). Each later
table comes with the story that needs it.

Only `wedding/services/` writes these models (AD-3), and only facts are stored,
never derived values such as totals or a household's display name (AD-4).
"""

from django.contrib.auth.models import AbstractUser
from django.db import models

from wedding.rules.allergies import NOTE_MAX
from wedding.rules.attention import CHANGED, MISSING_ALLERGY, PAYMENT_MISMATCH
from wedding.rules.days import HIKE_ANSWERS, HIKE_LABELS
from wedding.rules.households import NOT_ANSWERED, PAYMENT_MESSAGE_MAX_LENGTH
from wedding.rules.money import REFUND_OWED

PHONE_MAX_LENGTH = 30


class User(AbstractUser):
    """An admin account for the couple or a helper (AD-10, FR-46, FR-47).

    Guests are never users: they come in only through their personal link (AD-6).
    A new account is a helper unless made a couple account, so a mistake gives
    the least privilege.
    """

    class Role(models.TextChoices):
        COUPLE = "couple", "Brudepar"
        HELPER = "helper", "Hjelper"

    role = models.CharField("rolle", max_length=10, choices=Role, default=Role.HELPER)
    # FR-72, AD-16: made by the seed command; only these are removed by the reset.
    is_test_data = models.BooleanField("testdata", default=False)

    class Meta(AbstractUser.Meta):
        # AD-10 (Story 3.1): the role is always couple or helper, also when a row is
        # written outside a form, so no account has a blank or unknown role.
        constraints = (
            models.CheckConstraint(
                condition=models.Q(role__in=["couple", "helper"]), name="user_role_valid"
            ),
        )


class Household(models.Model):
    """The people invited together, who answer together (FR-49, AD-4).

    No name is stored: «for Sigmund og bestemor» is derived from the guests' names
    by `wedding.rules.households.household_names` (Story 1.5). `revision` starts
    at 0 and goes up on every change to the household's answer or members, so
    two senders never overwrite silently (AD-9). `changed_at` is the couple's
    «Changed» marker (FR-39, AD-19, Story 4.1): when a sent answer's content
    last really changed, set only by `wedding.services.changes.mark_changed`.
    """

    revision = models.PositiveIntegerField("revisjon", default=0)
    changed_at = models.DateTimeField("endret", null=True, blank=True)
    payment_message_override = models.CharField(
        "justert betalingsmelding", max_length=PAYMENT_MESSAGE_MAX_LENGTH, blank=True, default=""
    )
    # FR-72, AD-16: made by the seed command; only these are removed by the reset.
    is_test_data = models.BooleanField("testdata", default=False)

    class Meta:
        ordering = ("id",)
        verbose_name = "husstand"
        verbose_name_plural = "husstander"

    def __str__(self):
        return f"Husstand {self.pk}"


class Guest(models.Model):
    """One invited person and their personal link code (FR-1, FR-2, FR-49, AD-6).

    The code is the guest's only login: 22 URL-safe characters from
    `wedding.links.new_code()`, unique (and so indexed) and with no personal data.
    """

    household = models.ForeignKey(
        Household, on_delete=models.CASCADE, related_name="guests", verbose_name="husstand"
    )
    name = models.CharField("navn", max_length=100)
    phone = models.CharField("telefon", max_length=PHONE_MAX_LENGTH, blank=True)
    email = models.EmailField("e-post", blank=True)
    # 22 is `wedding.links.CODE_LENGTH`; a test keeps the two equal.
    code = models.CharField("lenkekode", max_length=22, unique=True)

    class Meta:
        ordering = ("id",)
        verbose_name = "gjest"
        verbose_name_plural = "gjester"

    def __str__(self):
        return self.name


class DeactivatedGuestLink(models.Model):
    """A retired guest link that must never be issued again (Story 8.2, FR-53)."""

    code = models.CharField("deaktivert lenkekode", max_length=22, unique=True)
    guest = models.ForeignKey(
        Guest,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="deactivated_links",
        verbose_name="gjest",
    )
    deactivated_at = models.DateTimeField("deaktivert tidspunkt")

    class Meta:
        ordering = ("deactivated_at", "pk")
        verbose_name = "deaktivert gjestelenke"
        verbose_name_plural = "deaktiverte gjestelenker"

    def __str__(self):
        return f"Deaktivert lenke {self.pk}"


class Settings(models.Model):
    """The one row of settings: contacts, prices, deadline and payment details.

    FR-6 (contact numbers on every guest page), FR-32 (prices in whole kroner,
    AD-12), FR-41 (the deadline as a date, AD-11) and FR-64 (Vipps and account
    number). A data migration creates the row; guest views read it with `.get()`
    and never create it (FR-3). The check constraint refuses a second row.
    """

    contact_1_name = models.CharField("kontaktperson 1", max_length=100)
    contact_1_phone = models.CharField(
        "telefon kontaktperson 1", max_length=PHONE_MAX_LENGTH, blank=True
    )
    contact_2_name = models.CharField("kontaktperson 2", max_length=100)
    contact_2_phone = models.CharField(
        "telefon kontaktperson 2", max_length=PHONE_MAX_LENGTH, blank=True
    )
    price_cabin_weekend = models.PositiveIntegerField("pris for hytte hele helgen (kr)")
    price_friday_dinner = models.PositiveIntegerField("pris for middag fredag (kr)")
    price_saturday_breakfast = models.PositiveIntegerField("pris for frokost lørdag (kr)")
    price_sunday_breakfast = models.PositiveIntegerField("pris for frokost søndag (kr)")
    prices_changed_at = models.DateTimeField("prisene endret", null=True, blank=True)
    rsvp_deadline = models.DateField("svarfrist")
    vipps_number = models.CharField("Vipps-nummer", max_length=20, blank=True)
    account_number = models.CharField("kontonummer", max_length=20, blank=True)

    class Meta:
        constraints = (
            models.CheckConstraint(condition=models.Q(pk=1), name="wedding_settings_single_row"),
        )
        verbose_name = "innstillinger"
        verbose_name_plural = "innstillinger"

    def __str__(self):
        return "Innstillinger"


class HouseholdAnswer(models.Model):
    """A household's sent answer: who sent it and when (Story 2.6a, FR-74, AD-4, AD-9).

    Written only by `wedding.services.answers.send_answer`. `sent_by_name`
    keeps the public author label as text, so it stays if an account or guest
    is removed. `sent_by_user` records a couple-authored override; guest sends
    use `sent_by`. Nothing derived is stored: no total and no status.

    Story 4.2 follow-up (DW-56, AD-9): `revision` is the household revision this
    send produced. While it is still the household's revision, the last change
    was this send, so a conflict notice may name its sender. Null for an answer
    sent before the field existed (no backfill: a guess could blame the wrong send).
    """

    household = models.OneToOneField(
        Household, on_delete=models.CASCADE, related_name="answer", verbose_name="husstand"
    )
    sent_by = models.ForeignKey(
        Guest,
        on_delete=models.SET_NULL,
        null=True,
        related_name="+",
        verbose_name="sendt av",
    )
    sent_by_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
        verbose_name="sendt av bruker",
    )
    sent_by_name = models.CharField("sendt av (navn)", max_length=100)
    sent_at = models.DateTimeField("sendt")
    revision = models.PositiveIntegerField("revisjon", null=True, blank=True)

    class Meta:
        verbose_name = "svar fra husstand"
        verbose_name_plural = "svar fra husstander"

    def __str__(self):
        return f"Svar fra husstand {self.household_id}"


class PersonAnswer(models.Model):
    """One guest's sent answer (Story 2.6a, FR-13 to FR-17, FR-74, AD-4).

    The normalised answer as facts: coming, the days, the cabin, the paid
    meals and the Friday hike (blank when not asked). Someone not coming has
    every other field False or blank.
    """

    guest = models.OneToOneField(
        Guest, on_delete=models.CASCADE, related_name="answer", verbose_name="gjest"
    )
    coming = models.BooleanField("kommer")
    friday = models.BooleanField("fredag", default=False)
    saturday = models.BooleanField("lørdag", default=False)
    sunday = models.BooleanField("søndag", default=False)
    cabin = models.BooleanField("overnatting i hytte", default=False)
    friday_dinner = models.BooleanField("middag fredag", default=False)
    saturday_breakfast = models.BooleanField("frokost lørdag", default=False)
    sunday_breakfast = models.BooleanField("frokost søndag", default=False)
    hike = models.CharField(
        "fjelltur fredag",
        max_length=5,
        blank=True,
        choices=[(key, HIKE_LABELS[key]) for key in HIKE_ANSWERS],
    )

    class Meta:
        ordering = ("guest_id",)
        verbose_name = "svar fra gjest"
        verbose_name_plural = "svar fra gjester"

    def __str__(self):
        return f"Svar fra gjest {self.guest_id}"


class Allergy(models.Model):
    """A guest's current allergy data, kept only with their «Ja» to consent.

    Story 2.6b, FR-25, FR-26, FR-29, AD-4, AD-18. One boolean per
    `ALLERGY_KEYS` category, «Ingen allergier eller matbehov» (`none`) and the
    note. Written only by `wedding.services.answers.send_answer`; deleted on
    «Nei» or when the guest stops coming. Nothing derived is stored.
    """

    guest = models.OneToOneField(
        Guest, on_delete=models.CASCADE, related_name="allergy", verbose_name="gjest"
    )
    gluten = models.BooleanField("gluten", default=False)
    lactose = models.BooleanField("laktose", default=False)
    nuts = models.BooleanField("nøtter", default=False)
    shellfish = models.BooleanField("skalldyr", default=False)
    vegetarian = models.BooleanField("vegetar", default=False)
    vegan = models.BooleanField("vegan", default=False)
    other = models.BooleanField("annet", default=False)
    none = models.BooleanField("ingen allergier eller matbehov", default=False)
    note = models.CharField("merknad", max_length=NOTE_MAX, blank=True)

    class Meta:
        ordering = ("guest_id",)
        verbose_name = "allergi"
        verbose_name_plural = "allergier"

    def __str__(self):
        return f"Allergi for gjest {self.guest_id}"


class Consent(models.Model):
    """One consent event for a guest's allergy data (Story 2.6b, FR-26, FR-29, AD-18).

    Append-only: given, refused or withdrawn (Story 7.2), when, through which
    channel, by whom (the respondent guest or a user for the couple's override
    and phone registration) and `CONSENT_TEXT_VERSION`.
    """

    GIVEN = "given"
    REFUSED = "refused"
    WITHDRAWN = "withdrawn"
    EVENTS = ((GIVEN, "gitt"), (REFUSED, "nektet"), (WITHDRAWN, "trukket tilbake"))
    WEBSITE = "website"
    PHONE = "phone"
    SMS = "sms"
    EMAIL = "email"
    IN_PERSON = "in_person"
    OTHER = "other"
    CHANNELS = (
        (WEBSITE, "Nettside"),
        (PHONE, "Telefon"),
        (SMS, "SMS"),
        (EMAIL, "E-post"),
        (IN_PERSON, "Personlig"),
        (OTHER, "Annet"),
    )

    guest = models.ForeignKey(
        Guest, on_delete=models.CASCADE, related_name="consents", verbose_name="gjest"
    )
    event = models.CharField("hendelse", max_length=10, choices=EVENTS)
    channel = models.CharField("kanal", max_length=12, choices=CHANNELS, default=WEBSITE)
    at = models.DateTimeField("tidspunkt")
    given_by = models.ForeignKey(
        Guest,
        on_delete=models.SET_NULL,
        null=True,
        related_name="+",
        verbose_name="svart av gjest",
    )
    given_by_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="+",
        verbose_name="svart av bruker",
    )
    given_by_name = models.CharField("svart av (navn)", max_length=100)
    text_version = models.CharField("versjon av samtykketeksten", max_length=20)
    # Story 7.2: verify whether an existing draft predates this particular withdrawal.
    withdrawn_revision = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        ordering = ("at", "pk")
        verbose_name = "samtykke"
        verbose_name_plural = "samtykker"

    def __str__(self):
        return f"Samtykke {self.pk}"


class Submission(models.Model):
    """A one-time submission id that has been written (Story 2.6c, AD-20, NFR-1).

    Every write form carries a fresh id; the service records it in the same
    transaction as the write, with what was written (`kind`, `object_id`). A
    second POST with the same id finds it and writes nothing, so a double tap
    or a resubmit never doubles an answer. A refused send records none.
    """

    ANSWER = "answer"
    SETTINGS = "settings"
    PAYMENT = "payment"
    PAYMENT_VOID = "payment_void"
    PAYMENT_MESSAGE = "payment_message"
    HOUSEHOLD_CREATED = "household_created"
    HOUSEHOLD_EDITED = "household_edited"
    HOUSEHOLD_EXPANDED = "household_expanded"
    HOUSEHOLD_REMOVED = "household_removed"
    GUEST_REMOVED = "guest_removed"
    GUEST_MOVED = "guest_moved"
    GUEST_LINK_ROTATED = "guest_link_rotated"
    CONSENT_REGISTERED = "consent_registered"
    CONSENT_WITHDRAWN = "consent_withdrawn"
    KINDS = (
        (ANSWER, "svar"),
        (SETTINGS, "innstillinger"),
        (PAYMENT, "betaling"),
        (PAYMENT_VOID, "angret betaling"),
        (PAYMENT_MESSAGE, "betalingsmelding"),
        (HOUSEHOLD_CREATED, "ny husstand"),
        (HOUSEHOLD_EDITED, "redigert husstand"),
        (HOUSEHOLD_EXPANDED, "ny person i husstand"),
        (HOUSEHOLD_REMOVED, "fjernet husstand"),
        (GUEST_REMOVED, "fjernet gjest"),
        (GUEST_MOVED, "flyttet gjest"),
        (GUEST_LINK_ROTATED, "ny gjestelenke"),
        (CONSENT_REGISTERED, "registrert samtykke"),
        (CONSENT_WITHDRAWN, "trukket samtykke"),
    )

    key = models.UUIDField("innsendings-id", unique=True)
    kind = models.CharField("type", max_length=20, choices=KINDS)
    object_id = models.PositiveBigIntegerField("id for det som ble lagret")
    source_household_id = models.PositiveBigIntegerField(null=True, blank=True)
    target_household_id = models.PositiveBigIntegerField(null=True, blank=True)
    created_at = models.DateTimeField("tidspunkt")

    class Meta:
        ordering = ("created_at", "pk")
        verbose_name = "innsending"
        verbose_name_plural = "innsendinger"

    def __str__(self):
        return f"Innsending {self.pk}"


class PaymentReport(models.Model):
    """A household's current guest-reported payment fact (Story 5.1, AD-4)."""

    class Method(models.TextChoices):
        VIPPS = "vipps", "Vipps"
        BANK = "bank", "Bank"

    household = models.OneToOneField(
        Household,
        on_delete=models.CASCADE,
        related_name="payment_report",
        verbose_name="husstand",
    )
    amount = models.PositiveIntegerField("meldt beløp (kr)")
    method = models.CharField("betalingsmåte", max_length=10, choices=Method)
    payer_name = models.CharField("betalt av", max_length=100, blank=True)
    reported_at = models.DateTimeField("meldt")

    class Meta:
        constraints = (
            models.CheckConstraint(
                condition=models.Q(amount__gt=0), name="payment_report_amount_positive"
            ),
        )
        verbose_name = "betalingsrapport"
        verbose_name_plural = "betalingsrapporter"

    def __str__(self):
        return f"Betalingsrapport for husstand {self.household_id}"


class Payment(models.Model):
    """A received or refunded amount, retained when later voided (Story 5.2)."""

    class Kind(models.TextChoices):
        RECEIVED = "received", "mottatt"
        REFUNDED = "refunded", "tilbakebetalt"

    household = models.ForeignKey(
        Household, on_delete=models.PROTECT, related_name="payments", null=True
    )
    # Story 6.5: an explicitly removed invitation leaves only its numeric ID on voided rows.
    removed_household_id = models.PositiveBigIntegerField(null=True)
    removed_household_is_test_data = models.BooleanField(default=False)
    kind = models.CharField(max_length=10, choices=Kind)
    amount = models.PositiveIntegerField()
    # A normal row always names the couple account that registered it.  The
    # system actor is allowed only while loading disposable fixture data, where
    # there is deliberately no human registrar.
    registered_by = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="+", null=True, blank=True
    )
    registered_at = models.DateTimeField()
    voided_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = (
            models.CheckConstraint(
                condition=models.Q(amount__gt=0), name="payment_amount_positive"
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(
                        household__isnull=False,
                        removed_household_id__isnull=True,
                        removed_household_is_test_data=False,
                    )
                    | models.Q(
                        household__isnull=True,
                        removed_household_id__isnull=False,
                        voided_at__isnull=False,
                    )
                ),
                name="payment_household_or_voided_history",
            ),
        )

    def __str__(self):
        return f"{self.get_kind_display()} {self.amount} kr"


class AttentionMark(models.Model):
    """FR-56, AD-19: when the couple handled one reason for a guest or household."""

    class Kind(models.TextChoices):
        PAYMENT_MISMATCH = PAYMENT_MISMATCH, "betalingen stemmer ikke"
        REFUND_OWED = REFUND_OWED, "skal ha penger tilbake"
        NOT_ANSWERED = NOT_ANSWERED, "har ikke svart ennå"
        MISSING_ALLERGY = MISSING_ALLERGY, "mangler allergiopplysninger"
        CHANGED = CHANGED, "endret svar"

    kind = models.CharField("årsak", max_length=20, choices=Kind)
    guest = models.ForeignKey(
        Guest, on_delete=models.CASCADE, related_name="+", null=True, blank=True
    )
    household = models.ForeignKey(
        Household, on_delete=models.CASCADE, related_name="+", null=True, blank=True
    )
    handled_at = models.DateTimeField("håndtert")

    class Meta:
        constraints = (
            models.CheckConstraint(
                condition=(
                    models.Q(kind=MISSING_ALLERGY, guest__isnull=False, household__isnull=True)
                    | models.Q(
                        kind__in=(PAYMENT_MISMATCH, REFUND_OWED, NOT_ANSWERED, CHANGED),
                        guest__isnull=True,
                        household__isnull=False,
                    )
                ),
                name="attention_mark_matching_subject",
            ),
            models.UniqueConstraint(fields=("kind", "guest"), name="attention_mark_guest_unique"),
            models.UniqueConstraint(
                fields=("kind", "household"), name="attention_mark_household_unique"
            ),
        )

    def __str__(self):
        return f"{self.get_kind_display()} ({self.subject_id})"

    @property
    def subject_id(self) -> int:
        return self.guest_id if self.kind == self.Kind.MISSING_ALLERGY else self.household_id

    @property
    def key(self) -> tuple[str, int]:
        return self.kind, self.subject_id
