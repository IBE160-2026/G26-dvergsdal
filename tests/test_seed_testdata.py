"""The `seed_testdata` command, the reset service and the conflict check (Story 1.3).

Covers every row of the Story 1.3 I/O matrix: first run, second run, a taken code,
a taken username and a wrong `APP_ENV` (FR-68, FR-72, AD-14, AD-16). The
"Settings, helper" row is in `test_settings_service.py`. Story 2.6d adds the
answers, allergies and consents the seed sends, the totals against expected.toml,
a bad `consent_by`, a missing or unreadable seed.toml and the printed labels.
"""

import datetime
import uuid
from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.utils import timezone

from tests.helpers import SEED_FILE, load_expected, load_seed
from wedding import selectors
from wedding.actors import SYSTEM, AdminActor
from wedding.management.commands.seed_testdata import seed_answer
from wedding.models import (
    Allergy,
    Consent,
    Guest,
    Household,
    HouseholdAnswer,
    Payment,
    PersonAnswer,
    Settings,
    Submission,
    User,
)
from wedding.rules.allergies import AllergyEntry
from wedding.rules.answer import Answer
from wedding.rules.money import household_total
from wedding.selectors import form_prices
from wedding.services.answers import send_answer
from wedding.services.consent import CONSENT_TEXT_VERSION
from wedding.services.exceptions import NotAllowed
from wedding.services.households import NewGuest, create_household
from wedding.services.removals import CONSENT_KINDS
from wedding.services.testdata import reset_test_data

SEED = load_seed()
SEED_GUESTS = [guest for household in SEED["households"] for guest in household["guests"]]
SIGMUNDS_CODE = SEED_GUESTS[0]["code"]
EXPECTED = load_expected()
ANSWERED = [household for household in SEED["households"] if "answered_by" in household]
DAY_FIELDS = {"thu": "thursday", "fri": "friday", "sat": "saturday", "sun": "sunday"}
MEAL_FIELDS = ("friday_dinner", "saturday_breakfast", "sunday_breakfast")


def seed():
    """Run the command and return what it printed."""
    out = StringIO()
    call_command("seed_testdata", stdout=out)
    return out.getvalue()


def make_couple(username="rikke"):
    return AdminActor(User.objects.create_user(username=username, role=User.Role.COUPLE))


def snapshot():
    """Everything the command could write, to show that a refusal wrote nothing."""
    return (
        list(Household.objects.values_list("id", "is_test_data")),
        list(Guest.objects.values_list("id", "name", "code")),
        list(User.objects.values_list("id", "username", "is_test_data")),
        list(Settings.objects.values()),
        HouseholdAnswer.objects.count(),
        Submission.objects.count(),
        Consent.objects.count(),
        PersonAnswer.objects.count(),
        Allergy.objects.count(),
    )


# The examiner's machine: no APP_ENV set (NFR-8); `local_env` is in conftest.py.
pytestmark = pytest.mark.usefixtures("local_env")


# First run


@pytest.mark.django_db
def test_first_run_creates_the_seed_households_and_guests_as_test_data():
    """FR-68, AD-16: 7 households and 14 guests with the names, contacts and codes in seed.toml."""
    seed()

    assert Household.objects.count() == len(SEED["households"]) == 7
    assert not Household.objects.filter(is_test_data=False).exists()
    stored = [
        [(g.name, g.phone, g.email, g.code) for g in household.guests.all()]
        for household in Household.objects.prefetch_related("guests")
    ]
    planned = [
        [
            (g["name"], g.get("phone", ""), g.get("email", ""), g["code"])
            for g in household["guests"]
        ]
        for household in SEED["households"]
    ]
    assert stored == planned
    assert Guest.objects.count() == 14


@pytest.mark.django_db
def test_first_run_sets_the_settings_with_the_deadline_30_days_from_today():
    """FR-68, AD-16: fictional prices and contacts, and a deadline that keeps the form open."""
    seed()

    row = Settings.objects.get()
    planned = SEED["settings"]
    for name in [
        "contact_1_name",
        "contact_1_phone",
        "contact_2_name",
        "contact_2_phone",
        "price_cabin_weekend",
        "price_friday_dinner",
        "price_saturday_breakfast",
        "price_sunday_breakfast",
        "vipps_number",
        "account_number",
    ]:
        assert getattr(row, name) == planned[name], name
    assert row.rsvp_deadline == timezone.localdate() + datetime.timedelta(days=30)


@pytest.mark.django_db
def test_first_run_creates_a_test_couple_and_a_test_helper():
    """FR-47, FR-68: `testpar` and `testhjelper`, with the password from seed.toml."""
    seed()

    users = {user.username: user for user in User.objects.all()}
    assert set(users) == {"testpar", "testhjelper"}
    assert users["testpar"].role == User.Role.COUPLE
    assert users["testhjelper"].role == User.Role.HELPER
    for user in users.values():
        assert user.is_test_data
        assert user.check_password("bryllup-test-2028")


@pytest.mark.django_db
def test_first_run_prints_a_test_link_per_guest_and_both_logins():
    """FR-68: the examiner can copy each guest's link and the logins from the output."""
    printed = seed()

    for guest in SEED_GUESTS:
        line = next(line for line in printed.splitlines() if f"/{guest['code']}/" in line)
        assert guest["name"] in line
        assert f"http://127.0.0.1:8000/{guest['code']}/" in line
    assert "testpar / bryllup-test-2028" in printed
    assert "testhjelper / bryllup-test-2028" in printed


# Second run


@pytest.mark.django_db
def test_a_second_run_gives_the_same_result_and_leaves_the_couples_household_alone():
    """FR-72, AD-16: the old test data is replaced; data the seed did not make is kept."""
    first = seed()
    couple = make_couple()
    kept = create_household(couple, [NewGuest("Kari"), NewGuest("Ola")])
    kept_guests = list(kept.guests.values_list("id", "name", "code"))

    second = seed()

    assert second == first
    assert Household.objects.filter(is_test_data=True).count() == 7
    assert Guest.objects.filter(household__is_test_data=True).count() == 14
    assert list(Household.objects.filter(is_test_data=False)) == [kept]
    assert list(kept.guests.values_list("id", "name", "code")) == kept_guests
    assert set(User.objects.values_list("username", flat=True)) == {
        "rikke",
        "testpar",
        "testhjelper",
    }
    assert User.objects.get(username="rikke").is_test_data is False


@pytest.mark.django_db
def test_seeded_payments_match_the_fixture_and_are_replaced_without_touching_real_rows():
    """Story 5.2: fixture facts are loaded through services and reset only replaces fixtures."""
    seed()
    seeded = {
        (payment.household.guests.first().name, payment.kind, payment.amount)
        for payment in Payment.objects.all()
    }
    assert seeded == {
        ("Sigmund", "received", 4720),
        ("Arild", "received", 4000),
        ("Eva", "received", 2300),
        ("Eva", "refunded", 200),
    }
    real = create_household(make_couple(), [NewGuest("Kari")])
    from wedding.services.payments import register_payment

    kept = register_payment(
        make_couple("registrar"),
        household_id=real.pk,
        kind="received",
        amount=500,
        submission=uuid.uuid4(),
    )
    seed()
    kept.refresh_from_db()
    assert kept.voided_at is None
    assert Payment.objects.filter(household__is_test_data=True).count() == 4


@pytest.mark.django_db
def test_a_reseed_succeeds_after_a_fixture_receipt_was_replaced_under_its_refund():
    """5.2 acceptance review P2: an older active refund backed by a newer receipt.

    Voiding newest first would undo the newer receipt while the refund is still
    active, which `void_payment` refuses, and the reset would stop.
    """
    from wedding.actors import SYSTEM
    from wedding.services.payments import register_payment, void_payment

    seed()
    eva = Payment.objects.get(household__guests__name="Eva", kind="received").household
    original = eva.payments.get(kind="received")
    register_payment(
        SYSTEM, household_id=eva.pk, kind="received", amount=2300, submission=uuid.uuid4()
    )
    void_payment(SYSTEM, payment_id=original.pk, submission=uuid.uuid4())
    # The state that stopped the old newest-first reset: an older active refund
    # covered only by a newer active receipt.
    refund, receipt = eva.payments.filter(voided_at__isnull=True).order_by("registered_at", "pk")
    assert (refund.kind, receipt.kind) == ("refunded", "received")

    seed()

    seeded = {
        (payment.household.guests.first().name, payment.kind, payment.amount)
        for payment in Payment.objects.all()
    }
    assert ("Eva", "refunded", 200) in seeded
    assert Payment.objects.count() == 4


@pytest.mark.django_db
def test_a_reseed_keeps_real_removal_ids_and_leaves_no_dangling_answer_or_consent_id():
    """DW-58, AD-20: the reset follows the removal rule and never touches real guard ids."""
    from wedding.services.households import profile_version
    from wedding.services.removals import remove_invitation

    seed()
    couple = make_couple()
    created = uuid.uuid4()
    real = create_household(couple, [NewGuest("Kari")], submission=created)
    removed = uuid.uuid4()
    remove_invitation(
        couple,
        household_id=real.pk,
        guest_id=None,
        version=profile_version(real, list(real.guests.all())),
        revision=real.revision,
        submission=removed,
    )
    seed()
    seed()

    assert Submission.objects.filter(key__in=[created, removed]).count() == 2
    assert not Submission.objects.filter(kind=Submission.ANSWER).exclude(
        object_id__in=HouseholdAnswer.objects.values("pk")
    )
    assert not Submission.objects.filter(kind__in=CONSENT_KINDS).exclude(
        object_id__in=Consent.objects.values("pk")
    )
    # Synne's withdrawal in seed.toml, sent again by each seed: one id, not three.
    assert Submission.objects.filter(kind=Submission.CONSENT_WITHDRAWN).count() == 1


@pytest.mark.django_db
def test_a_seed_removes_orphan_consent_submissions_but_keeps_real_ones():
    """DW-58, AD-20: consent ids that point at no consent are swept, also a real
    household's, since they can reach nothing; a real live consent id stays."""
    from wedding.services.consent_registration import register_consent
    from wedding.services.households import profile_version

    seed()
    couple = make_couple()
    kept = create_household(couple, [NewGuest("Kari")])
    (kari,) = kept.guests.all()
    real = uuid.uuid4()
    register_consent(
        couple,
        household_id=kept.pk,
        guest_id=kari.pk,
        channel=Consent.PHONE,
        expected_latest_id=None,
        version=profile_version(kept, [kari]),
        revision=kept.revision,
        submission=real,
    )
    orphans = [
        Submission.objects.create(
            key=uuid.uuid4(), kind=kind, object_id=999_999, created_at=timezone.now()
        ).pk
        for kind in CONSENT_KINDS
    ]

    seed()

    assert not Submission.objects.filter(pk__in=orphans).exists()
    assert Submission.objects.filter(key=real, kind=Submission.CONSENT_REGISTERED).exists()


# Conflicts with data the seed did not make


@pytest.mark.django_db
def test_a_seed_code_held_by_a_real_guest_stops_the_command_and_writes_nothing():
    """FR-72, AD-16: matrix row "Code taken": a CommandError names the code."""
    household = create_household(make_couple(), [NewGuest("Kari")])
    household.guests.update(code=SIGMUNDS_CODE)  # as if a real guest had this code
    before = snapshot()

    with pytest.raises(CommandError) as refused:
        seed()

    assert SIGMUNDS_CODE in str(refused.value)
    assert "Ingenting ble endret." in str(refused.value)
    assert snapshot() == before


@pytest.mark.django_db
def test_a_seed_username_held_by_a_real_user_stops_the_command_and_writes_nothing():
    """FR-72, AD-16: matrix row "Username taken": a CommandError names the user."""
    User.objects.create_user(username="testpar", role=User.Role.COUPLE)
    before = snapshot()

    with pytest.raises(CommandError) as refused:
        seed()

    assert "«testpar»" in str(refused.value)
    assert "testhjelper" not in str(refused.value)
    assert snapshot() == before


@pytest.mark.django_db
def test_a_conflict_after_an_earlier_run_keeps_the_earlier_test_data():
    """FR-72: a refusal on a later run does not reset either, since nothing is written."""
    seed()
    Household.objects.filter(is_test_data=True).update(is_test_data=False)  # now "real" data
    before = snapshot()

    with pytest.raises(CommandError) as refused:
        seed()

    assert SIGMUNDS_CODE in str(refused.value)
    assert snapshot() == before


@pytest.mark.django_db
def test_a_value_a_service_refuses_undoes_the_reset_too(monkeypatch, tmp_path):
    """FR-72, AD-3: a refusal after the reset has run rolls everything back, reset included."""
    seed()
    before = snapshot()
    broken = tmp_path / "seed.toml"
    broken.write_text(
        SEED_FILE.read_text(encoding="utf-8").replace(
            "price_cabin_weekend = 1500", "price_cabin_weekend = -1"
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr("wedding.management.commands.seed_testdata.SEED_PATH", broken)

    with pytest.raises(CommandError) as refused:
        seed()

    assert "Prisen for hytte kan ikke være negativ." in str(refused.value)
    assert "Ingenting ble endret." in str(refused.value)
    assert snapshot() == before


# APP_ENV


@pytest.mark.django_db
@pytest.mark.parametrize("app_env", ["production", "prod", "Local", "local "])
def test_any_app_env_but_local_is_refused_and_nothing_is_written(monkeypatch, app_env):
    """FR-72, AD-14: matrix row "Wrong env": an allow list, so a misspelling never passes."""
    monkeypatch.setenv("APP_ENV", app_env)
    before = snapshot()

    with pytest.raises(CommandError) as refused:
        seed()

    message = str(refused.value)
    assert f"APP_ENV er «{app_env}»" in message
    assert "«local»" in message
    assert snapshot() == before


@pytest.mark.django_db
@pytest.mark.parametrize("app_env", ["local", ""])
def test_app_env_local_or_empty_is_allowed(monkeypatch, app_env):
    """AD-14, NFR-8: `local`, and empty as unset, are the examiner's machine."""
    monkeypatch.setenv("APP_ENV", app_env)

    seed()

    assert Household.objects.count() == 7


@pytest.mark.django_db
def test_production_settings_are_refused_even_without_app_env_in_the_environment(settings):
    """AD-14: the command also checks the loaded settings, not only the variable."""
    settings.APP_ENV = "production"

    with pytest.raises(CommandError) as refused:
        seed()

    assert "APP_ENV er «production»" in str(refused.value)
    assert Household.objects.count() == 0


# The reset service


@pytest.mark.django_db
def test_reset_removes_only_test_households_guests_and_users():
    """FR-72, AD-4, AD-16: rows the couple made are never touched."""
    create_household(SYSTEM, [NewGuest("Sigmund"), NewGuest("bestemor")])
    couple = make_couple()
    kept = create_household(couple, [NewGuest("Kari")])
    User.objects.create_user(username="testpar", is_test_data=True)

    reset_test_data(SYSTEM)

    assert list(Household.objects.all()) == [kept]
    assert list(Guest.objects.values_list("name", flat=True)) == ["Kari"]
    assert list(User.objects.all()) == [couple.user]


@pytest.mark.django_db
@pytest.mark.parametrize("role", [User.Role.COUPLE, User.Role.HELPER])
def test_only_the_system_actor_may_reset(role):
    """AD-3, AD-16: admins cannot remove test data; only the seed command does."""
    create_household(SYSTEM, [NewGuest("Sigmund")])
    actor = AdminActor(User.objects.create_user(username="rikke", role=role))

    with pytest.raises(NotAllowed):
        reset_test_data(actor)

    assert Household.objects.count() == 1


# The conflict check


@pytest.mark.django_db
def test_conflicts_name_only_codes_and_usernames_used_by_real_data():
    """FR-72, AD-16: test rows are not conflicts, since the reset replaces them."""
    create_household(SYSTEM, [NewGuest("Sigmund", code="test-sigmund0000000000")])
    real = create_household(make_couple(), [NewGuest("Kari")])
    real.guests.update(code="test-bestemor000000000")
    User.objects.create_user(username="testhjelper", is_test_data=True)

    conflicts = selectors.seed_conflicts(
        ["test-sigmund0000000000", "test-bestemor000000000", "test-eva00000000000000"],
        ["testpar", "testhjelper", "rikke"],
    )

    assert conflicts == ["lenkekoden «test-bestemor000000000»", "brukernavnet «rikke»"]


# Story 2.6d: answers, allergies and consents


def household_of(seed_household):
    return Household.objects.get(guests__code=seed_household["guests"][0]["code"])


@pytest.mark.django_db
def test_first_run_sends_an_answer_for_every_household_but_mona():
    """FR-68, AD-3, AD-16, AD-20: matrix row "First run"; Mona's household stays at 0."""
    seed()

    assert HouseholdAnswer.objects.count() == 6
    assert Submission.objects.filter(kind=Submission.ANSWER).count() == 6
    mona = Guest.objects.get(name="Mona").household
    for household in Household.objects.all():
        revisions = {mona.pk: 0, Guest.objects.get(name="Synne").household_id: 2}
        assert household.revision == revisions.get(household.pk, 1)
    assert not PersonAnswer.objects.filter(guest__household=mona).exists()
    assert PersonAnswer.objects.count() == 12


@pytest.mark.django_db
def test_each_guests_stored_answer_matches_seed_toml():
    """FR-13 to FR-16, FR-68, FR-74: coming, days (Thursday too), cabin, meals and the sender."""
    seed()

    for planned_household in ANSWERED:
        sender = next(
            g for g in planned_household["guests"] if g["key"] == planned_household["answered_by"]
        )
        assert household_of(planned_household).answer.sent_by_name == sender["name"]
        for planned in planned_household["guests"]:
            row = PersonAnswer.objects.get(guest__code=planned["code"])
            key = planned["key"]
            assert row.coming == planned["coming"], key
            for day, name in DAY_FIELDS.items():
                assert getattr(row, name) == (day in planned.get("days", [])), key
            assert row.cabin == planned.get("overnight", False), key
            for meal in MEAL_FIELDS:
                assert getattr(row, meal) == (meal in planned.get("meals", [])), key


@pytest.mark.django_db
def test_allergies_are_stored_only_for_guests_who_said_yes():
    """FR-25, FR-26, FR-68, AD-18: matrix row "Allergies"."""
    seed()

    stored = {a.guest.name: a for a in Allergy.objects.select_related("guest")}
    assert set(stored) == {"Sigmund", "bestemor", "Arild", "Eva", "Jonas"}
    for name in ("Sigmund", "Arild", "Jonas"):
        assert stored[name].none, name
    assert stored["bestemor"].gluten
    assert stored["Eva"].shellfish
    assert stored["Eva"].other
    assert stored["Eva"].note == "Tåler ikke koriander."


@pytest.mark.django_db
def test_consents_are_given_or_refused_by_the_respondent():
    """FR-26, FR-27, FR-29, FR-68, AD-18: matrix row "Consents"."""
    seed()

    events = {
        c.guest.name: c
        for c in Consent.objects.select_related("guest", "given_by").exclude(guest__name="Synne")
    }
    given = {"Sigmund", "bestemor", "Arild", "Eva", "Jonas"}
    assert set(events) == given | {"Filippa", "Ida"}
    for name in given:
        assert events[name].event == Consent.GIVEN, name
    assert events["Filippa"].event == events["Ida"].event == Consent.REFUSED
    assert events["bestemor"].given_by.name == "Sigmund"
    assert events["Filippa"].given_by.name == "Arild"
    assert events["Ida"].given_by.name == "Jonas"
    assert {c.text_version for c in events.values()} == {CONSENT_TEXT_VERSION}
    synne = Guest.objects.select_related("household").get(name="Synne")
    given_event, withdrawn = synne.consents.order_by("at", "pk")
    assert given_event.event == Consent.GIVEN
    assert withdrawn.event == Consent.WITHDRAWN
    assert withdrawn.given_by == synne
    assert withdrawn.text_version == CONSENT_TEXT_VERSION
    assert synne.household.revision == withdrawn.withdrawn_revision
    assert synne.household.changed_at == withdrawn.at


@pytest.mark.django_db
def test_each_answered_households_total_equals_expected_toml():
    """FR-33, FR-69, AD-12: matrix row "Totals", worked out from the stored answers."""
    seed()
    prices = form_prices()

    for planned_household in ANSWERED:
        rows = PersonAnswer.objects.filter(guest__household=household_of(planned_household))
        stored = Answer(
            attendance={row.guest_id: row.coming for row in rows},
            whole="pick",
            days={
                row.guest_id: tuple(day for day, name in DAY_FIELDS.items() if getattr(row, name))
                for row in rows
            },
            night={row.guest_id: row.cabin for row in rows if row.coming},
            meals={
                row.guest_id: tuple(meal for meal in MEAL_FIELDS if getattr(row, meal))
                for row in rows
            },
        )
        key = planned_household["key"]
        assert household_total(stored, prices) == EXPECTED["households"][key]["total"], key


@pytest.mark.django_db
def test_a_second_run_keeps_a_real_answer_and_its_submission():
    """FR-72, AD-4, AD-20: matrix row "Second run"; only the test submissions are replaced."""
    first = seed()
    kept = create_household(make_couple(), [NewGuest("Kari"), NewGuest("Ola")])
    kari, ola = kept.guests.all()
    real = send_answer(
        SYSTEM,
        household=kept,
        respondent=kari.pk,
        answer=Answer(attendance={kari.pk: False, ola.pk: False}, whole=None),
        now=timezone.now(),
        submission=uuid.uuid4(),
        revision=0,
        shown_total=0,
        consent_version=None,
    )
    real_submission = Submission.objects.get(object_id=real.pk)

    second = seed()

    assert second == first
    assert HouseholdAnswer.objects.get(household=kept) == real
    assert Submission.objects.get(pk=real_submission.pk).object_id == real.pk
    test_submissions = Submission.objects.filter(kind=Submission.ANSWER).exclude(
        pk=real_submission.pk
    )
    assert test_submissions.count() == 6
    for submission in test_submissions:
        assert HouseholdAnswer.objects.filter(
            pk=submission.object_id, household__is_test_data=True
        ).exists()


@pytest.mark.django_db
def test_print_labels_the_roles_and_says_the_settings_were_replaced():
    """FR-47, FR-68, AD-16: the role labels and the settings line in the printout."""
    lines = seed().splitlines()

    assert "Innstillingene er erstattet med testverdiene fra seed.toml." in lines
    assert any("testpar /" in line and "(brudeparet)" in line for line in lines)
    assert any("testhjelper /" in line and "(hjelper)" in line for line in lines)


@pytest.mark.django_db
def test_a_consent_by_other_than_the_respondent_stops_the_command(monkeypatch, tmp_path):
    """FR-29, AD-16: matrix row "Bad consent_by": the guest key is named, nothing written."""
    broken = tmp_path / "seed.toml"
    broken.write_text(
        SEED_FILE.read_text(encoding="utf-8").replace(
            'allergy_categories = ["gluten"]\nconsent = "yes"\nconsent_by = "sigmund"',
            'allergy_categories = ["gluten"]\nconsent = "yes"\nconsent_by = "arild"',
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr("wedding.management.commands.seed_testdata.SEED_PATH", broken)
    before = snapshot()

    with pytest.raises(CommandError) as refused:
        seed()

    assert "«bestemor»" in str(refused.value)
    assert snapshot() == before


@pytest.mark.django_db
@pytest.mark.parametrize("content", [None, "not = toml ="])
def test_a_missing_or_unreadable_seed_toml_stops_the_command(monkeypatch, tmp_path, content):
    """AD-16: matrix row "Missing / invalid seed.toml": nothing is written."""
    path = tmp_path / "seed.toml"
    if content is not None:
        path.write_text(content, encoding="utf-8")
    monkeypatch.setattr("wedding.management.commands.seed_testdata.SEED_PATH", path)
    before = snapshot()

    with pytest.raises(CommandError) as refused:
        seed()

    assert str(refused.value).startswith("Fant ikke eller kunne ikke lese")
    assert snapshot() == before


# The mapping from a seed household to an Answer


def test_seed_answer_is_the_whole_weekend_when_everyone_coming_comes_all_days():
    """FR-14, FR-68, AD-2: `whole` «weekend» and no days; a guest not coming is left out."""
    planned = {
        "answered_by": "a",
        "guests": [
            {
                "key": "a",
                "coming": True,
                "days": ["fri", "sat", "sun"],
                "overnight": True,
                "meals": [],
                "no_allergies": True,
                "consent": "yes",
                "consent_by": "a",
            },
            {"key": "b", "coming": False},
        ],
    }

    respondent, answer = seed_answer(planned, {"a": 1, "b": 2})

    assert respondent == 1
    assert answer.whole == "weekend"
    assert answer.days == {}
    assert answer.attendance == {1: True, 2: False}
    assert answer.allergies == {1: AllergyEntry(none=True)}
    assert answer.consent == {1: True}
    assert answer.confirmed == frozenset()


def test_seed_answer_sets_days_and_confirms_a_consent_given_for_someone_else():
    """FR-14, FR-27, FR-68, AD-2: `whole` «pick» with days for all; no consent is no entry."""
    planned = {
        "answered_by": "a",
        "guests": [
            {
                "key": "a",
                "coming": True,
                "days": ["fri", "sat", "sun"],
                "overnight": False,
                "meals": ["friday_dinner"],
            },
            {
                "key": "b",
                "coming": True,
                "days": ["sat"],
                "overnight": False,
                "meals": [],
                "allergy_categories": ["nuts"],
                "allergy_note": "x",
                "consent": "yes",
                "consent_by": "a",
            },
            {
                "key": "c",
                "coming": True,
                "days": ["sat", "sun"],
                "overnight": True,
                "meals": [],
                "consent": "no",
            },
        ],
    }

    _, answer = seed_answer(planned, {"a": 1, "b": 2, "c": 3})

    assert answer.whole == "pick"
    assert answer.days == {1: ("fri", "sat", "sun"), 2: ("sat",), 3: ("sat", "sun")}
    assert answer.consent == {2: True, 3: False}
    assert answer.confirmed == frozenset({2})
    assert answer.allergies[2] == AllergyEntry(cats=("nuts",), note="x")


def test_seed_answer_is_early_when_everyone_coming_comes_thursday_to_sunday():
    """Round five 2b: Thursday to Sunday for everyone coming is the second answer, «early»."""
    days = ["thu", "fri", "sat", "sun"]
    planned = {
        "answered_by": "a",
        "guests": [
            {"key": "a", "coming": True, "days": days, "overnight": True, "meals": []},
            {"key": "b", "coming": True, "days": days, "overnight": False, "meals": []},
        ],
    }

    _, answer = seed_answer(planned, {"a": 1, "b": 2})

    assert (answer.whole, answer.days) == ("early", {})


@pytest.mark.django_db
def test_a_seed_removes_orphan_answer_submissions_but_keeps_real_ones():
    """AD-4, AD-20: an answer `Submission` whose answer is gone (from a seed before 2.6d)
    is removed; one pointing at a real household's answer stays."""
    seed()
    kept = create_household(make_couple(), [NewGuest("Kari")])
    (kari,) = kept.guests.all()
    real = send_answer(
        SYSTEM,
        household=kept,
        respondent=kari.pk,
        answer=Answer(attendance={kari.pk: False}, whole=None),
        now=timezone.now(),
        submission=uuid.uuid4(),
        revision=0,
        shown_total=0,
        consent_version=None,
    )
    orphan = Submission.objects.create(
        key=uuid.uuid4(), kind=Submission.ANSWER, object_id=999_999, created_at=timezone.now()
    )

    seed()

    assert not Submission.objects.filter(pk=orphan.pk).exists()
    assert Submission.objects.filter(object_id=real.pk).exists()
    assert Submission.objects.filter(kind=Submission.ANSWER).count() == 7
