"""The conflict notice's text and the opened revision (Story 4.2; FR-38, AD-9, AD-18).

`conflict_notice` is read against the seeded Arild household, whose stored
answer Arild sent; `mine` is the stored answer with the draft's changes.
`opened_at` and `posted_revision` are pure and need no database.

Story 4.2 follow-up (DW-56): the five services other than a send that raise the
household's revision are run for real, and the notice must then not name a send.
"""

from dataclasses import replace
from unittest import mock
from uuid import uuid4
from zoneinfo import ZoneInfo

import pytest
from django.utils import timezone

from tests.helpers import make_admin
from wedding.actors import SYSTEM, AdminActor, GuestActor
from wedding.models import Consent, Guest, Household, HouseholdAnswer, User
from wedding.rsvp.change import opened_at, posted_revision
from wedding.rsvp.conflict import CLOSING, NOT_SENT, SAME, conflict_notice
from wedding.rsvp.draft import Draft
from wedding.rules.allergies import AllergyEntry
from wedding.rules.money import household_total
from wedding.selectors import form_prices, household_members, sent_answer
from wedding.services.answers import send_answer
from wedding.services.consent import CONSENT_TEXT_VERSION, withdraw_consent
from wedding.services.consent_registration import register_consent
from wedding.services.households import (
    NewGuest,
    create_household,
    profile_version,
    update_household,
)
from wedding.services.moves import move_guest
from wedding.services.payments import void_payment
from wedding.services.removals import remove_invitation

ARILD = "test-arild000000000000"
OSLO = ZoneInfo("Europe/Oslo")

pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("local_env")]


def _arild():
    guest = Guest.objects.get(code=ARILD)
    return GuestActor(guest=guest, household=guest.household), household_members(guest.household)


def _ids() -> dict[str, int]:
    return {guest.name: guest.pk for guest in Guest.objects.filter(household__guests__code=ARILD)}


def test_the_notice_names_who_sent_when_and_what_differs(seeded_with_answers):
    """FR-38, AD-9 (matrix «Differences listed»): sender, weekday, date and time in Oslo time,
    the golden line for Filippa's cabin and the closing sentence about consent."""
    actor, members = _arild()
    filippa = _ids()["Filippa"]
    mine = sent_answer(actor.household)
    mine = replace(mine, night=mine.night | {filippa: False})
    stored = HouseholdAnswer.objects.get(household=actor.household)
    local = stored.sent_at.astimezone(OSLO)
    notice = conflict_notice(actor, mine, members)
    assert notice.variant == "warning"
    assert notice.text.startswith(f"{NOT_SENT}Arild sendte et svar for husstanden ")
    assert notice.text.endswith(f"kl. {local:%H:%M} etter at du begynte.")
    assert notice.items == ["Filippa: du svarte overnatter ikke, Arild sendte hytte hele helgen"]
    assert notice.after == CLOSING
    assert "Samtykke til å lagre allergier må gis på nytt." in notice.after


def test_each_topic_is_worded_as_the_check_page_words_it(seeded_with_answers):
    """FR-38, UX-DR28: «kommer ikke», the day names (Thursday too, round five 2b), meal
    names and the topic only for allergies (never the note)."""
    actor, members = _arild()
    ids = _ids()
    mine = sent_answer(actor.household)
    mine = replace(
        mine,
        attendance=mine.attendance | {ids["Filippa"]: False},
        whole="pick",
        days={ids["Arild"]: ["thu", "fri", "sat", "sun"], ids["Marie"]: ["sat", "sun"]},
        meals=mine.meals | {ids["Arild"]: ["friday_dinner", "sunday_breakfast"]},
        allergies=mine.allergies | {ids["Arild"]: AllergyEntry(("gluten",), False, "hemmelig")},
    )
    items = conflict_notice(actor, mine, members).items
    assert "Marie: du svarte lørdag 27. mai og søndag 28. mai, Arild sendte hele helgen" in items
    assert "Filippa: du svarte kommer ikke, Arild sendte kommer" in items
    assert (
        "Arild: du svarte middag fredag og frokost søndag, "
        "Arild sendte middag fredag, frokost lørdag og frokost søndag"
    ) in items
    assert "Arild: du svarte torsdag til søndag, Arild sendte hele helgen" in items
    assert "Arild: du og Arild har ulike opplysninger om allergier og matbehov" in items
    assert "hemmelig" not in " ".join(items)


def test_no_differences_says_so(seeded_with_answers):
    """FR-38 (matrix «Identical content»): the same sentence, no list, and still who sent."""
    actor, members = _arild()
    notice = conflict_notice(actor, sent_answer(actor.household), members)
    assert notice.items == []
    assert notice.text.endswith(f"etter at du begynte. {SAME}")
    assert "Arild sendte et svar for husstanden" in notice.text


def test_the_couple_sees_the_latest_sender_and_differences(seeded_with_answers):
    """FR-38, FR-63: the couple sees the same revision details without an account username."""
    guest_actor, members = _arild()
    couple = AdminActor(user=User(username="rikke", role=User.Role.COUPLE))
    mine = sent_answer(guest_actor.household)
    notice = conflict_notice(couple, mine, members, guest_actor.household)
    assert notice.text.startswith(f"{NOT_SENT}Arild sendte et svar for husstanden ")
    assert notice.text.endswith(SAME)
    assert notice.items == []
    assert notice.after == CLOSING
    assert "rikke" not in notice.text.lower()


def test_no_stored_answer_gives_the_generic_sentence(seeded):
    """FR-38: a household with no stored answer (the seed fixture removed it)."""
    actor, members = _arild()
    notice = conflict_notice(actor, sent_answer(actor.household), members)
    assert notice.text.endswith("svaret for husstanden er endret etter at du begynte.")
    assert notice.items == []


def _draft(**overrides) -> Draft:
    draft = Draft(started="2026-11-27T10:00:00+00:00", rev=5, resp=1, cons={1: True}, conf=[2])
    return replace(draft, **({"cv": "v1"} | overrides))


@pytest.mark.parametrize(
    ("posted", "revision"),
    [
        (2, 2),
        (0, 0),
        (None, 5),
        (5, 5),
        (9, 5),
    ],
)
def test_opened_at_moves_a_seed_only_for_an_older_whole_revision(posted, revision):
    """FR-38, AD-9 (matrix «Forged or missing field»): a posted revision below the current
    one is taken; missing, equal or higher values change nothing."""
    assert opened_at(_draft(), posted, 5).rev == revision


def test_a_taken_revision_clears_consent_confirmations_and_version():
    """AD-18: no «Ja» across a revision change, also on a stale seeded draft."""
    moved = opened_at(_draft(), 2, 5)
    assert (moved.cons, moved.conf, moved.cv) == ({}, [], None)
    assert (opened_at(_draft(), 9, 5).cons, opened_at(_draft(), 9, 5).conf) == ({1: True}, [2])


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("3", 3),
        ("0", 0),
        ("", None),
        ("abc", None),
        ("-1", None),
        ("1.5", None),
        ("٣", None),
        ("1" * 5000, None),
        ("1" * 10, None),
        ("1" * 9, 111111111),
    ],
)
def test_posted_revision_reads_only_whole_numbers(value, expected):
    """FR-38 (matrix «Forged or missing field»): only whole ASCII numbers are taken."""
    assert posted_revision({"revisjon": value}) == expected
    assert posted_revision({}) is None


def test_a_guest_who_is_not_a_member_is_called_en_gjest(seeded_with_answers):
    """FR-38: a difference for a guest id the household no longer lists never starts with «: »."""
    actor, members = _arild()
    mine = sent_answer(actor.household)
    mine = replace(mine, night=mine.night | {_ids()["Filippa"]: False})
    others = [member for member in members if member[1] != "Filippa"]
    notice = conflict_notice(actor, mine, others)
    assert notice.items == ["en gjest: du svarte overnatter ikke, Arild sendte hytte hele helgen"]


GENERIC = f"{NOT_SENT}husstanden er endret etter at du begynte."


def _version(household: Household) -> str:
    return profile_version(household, list(household.guests.all()))


def _withdrawal(household: Household) -> None:
    """FR-30: Arild withdraws his stored consent."""
    withdraw_consent(SYSTEM, household=household, guest_id=_ids()["Arild"], submission=uuid4())


def _registration(household: Household) -> None:
    """FR-30, Story 7.2: the couple registers Marie's consent given by phone."""
    register_consent(
        make_admin(User.Role.COUPLE),
        household_id=household.pk,
        guest_id=_ids()["Marie"],
        channel=Consent.PHONE,
        expected_latest_id=None,
        version=_version(household),
        revision=household.revision,
        submission=uuid4(),
    )


def _added_guest(household: Household) -> None:
    """FR-49: the couple adds a guest to the household."""
    members = list(household.guests.all())
    update_household(
        make_admin(User.Role.COUPLE),
        household_id=household.pk,
        guests=[
            *(NewGuest(member.name, member.phone, member.email) for member in members),
            NewGuest("Ny gjest"),
        ],
        version=profile_version(household, members),
        submission=uuid4(),
    )


def _move(household: Household, *, into: bool) -> None:
    """FR-50: a guest moves out of the household, or into it from another one."""
    couple = make_admin(User.Role.COUPLE)
    other = create_household(couple, [NewGuest("Xenia"), NewGuest("Yngve")])
    source, target = (other, household) if into else (household, other)
    guest = other.guests.get(name="Yngve") if into else household.guests.get(name="Leone")
    move_guest(
        couple,
        source_household_id=source.pk,
        target_household_id=target.pk,
        guest_id=guest.pk,
        source_version=_version(source),
        target_version=_version(target),
        source_revision=source.revision,
        target_revision=target.revision,
        submission=uuid4(),
    )


def _removal(household: Household) -> None:
    """FR-49: the couple removes Leone (the household's payment is voided first)."""
    couple = make_admin(User.Role.COUPLE)
    for payment in household.payments.filter(voided_at__isnull=True):
        void_payment(couple, payment_id=payment.pk, submission=uuid4())
    remove_invitation(
        couple,
        household_id=household.pk,
        guest_id=household.guests.get(name="Leone").pk,
        version=_version(household),
        revision=household.revision,
        submission=uuid4(),
    )


@pytest.mark.parametrize(
    "change",
    [
        _withdrawal,
        _registration,
        _added_guest,
        lambda household: _move(household, into=False),
        lambda household: _move(household, into=True),
        _removal,
    ],
    ids=["withdrawal", "registration", "added-guest", "move-out", "move-in", "removal"],
)
def test_a_change_that_is_not_a_send_is_never_blamed_on_the_sender(seeded_with_answers, change):
    """FR-38, AD-9, DW-56 (matrix «Non-send after open», «Send, then non-send»): Arild's send
    was the last change, then a real non-send service raises the revision; the notice says the
    household changed, names no sender, and still lists the differences."""
    actor, members = _arild()
    stored = HouseholdAnswer.objects.get(household=actor.household)
    assert stored.revision == actor.household.revision
    change(Household.objects.get(pk=actor.household.pk))
    assert Household.objects.get(pk=actor.household.pk).revision > stored.revision
    mine = sent_answer(actor.household)
    mine = replace(mine, night=mine.night | {_ids()["Filippa"]: False})
    notice = conflict_notice(actor, mine, members)
    assert notice.text == GENERIC
    assert "sendte et svar" not in notice.text
    assert notice.items == [
        "Filippa: du svarte overnatter ikke, svaret som er lagret, sier hytte hele helgen"
    ]
    assert notice.after == CLOSING


def test_an_answer_without_a_stored_revision_gets_the_generic_sentence(seeded_with_answers):
    """AD-9, DW-56 (matrix «Old answer»): an answer sent before the field existed is not
    guessed at, even when nothing else changed since."""
    actor, members = _arild()
    HouseholdAnswer.objects.filter(household=actor.household).update(revision=None)
    notice = conflict_notice(actor, sent_answer(actor.household), members)
    assert notice.text == f"{GENERIC} {SAME}"


def test_a_stale_household_object_is_re_read(seeded_with_answers):
    """AD-9, DW-56: the couple's `household` may be an old copy; the revision is read again."""
    actor, members = _arild()
    stale = Household.objects.get(pk=actor.household.pk)
    _withdrawal(Household.objects.get(pk=actor.household.pk))
    couple = AdminActor(user=User(username="rikke", role=User.Role.COUPLE))
    notice = conflict_notice(couple, sent_answer(stale), members, stale)
    assert notice.text.startswith(GENERIC)


def test_without_a_named_sender_no_line_names_one(seeded_with_answers):
    """FR-38, DW-56: after a non-send change the allergy line and a value line compare with
    the stored answer and name nobody."""
    actor, members = _arild()
    ids = _ids()
    _withdrawal(Household.objects.get(pk=actor.household.pk))
    mine = sent_answer(actor.household)
    mine = replace(
        mine,
        whole="pick",
        days={guest: ["fri", "sat", "sun"] for guest, coming in mine.attendance.items() if coming}
        | {ids["Arild"]: ["thu", "fri", "sat", "sun"]},
        allergies=mine.allergies | {ids["Marie"]: AllergyEntry(("gluten",), False, "")},
    )
    items = conflict_notice(actor, mine, members).items
    assert "Arild: du svarte torsdag til søndag, svaret som er lagret, sier hele helgen" in items
    assert "Marie: allergier og matbehov er ikke de samme som i svaret som er lagret" in items
    assert not any("sendte" in item or "du og" in item for item in items)


def test_a_removed_household_gives_the_generic_sentence(seeded_with_answers):
    """AD-9, DW-56: the household is gone when its revision is read again (here a copy whose
    row does not exist); the notice falls back to the generic sentence, no error."""
    actor, members = _arild()
    answer = sent_answer(actor.household)
    stored = HouseholdAnswer.objects.get(household=actor.household)
    gone = Household(pk=Household.objects.order_by("-pk").first().pk + 1)
    couple = AdminActor(user=User(username="rikke", role=User.Role.COUPLE))
    with (
        mock.patch("wedding.rsvp.conflict.household_answer", return_value=stored),
        mock.patch("wedding.rsvp.conflict.sent_answer", return_value=answer),
    ):
        notice = conflict_notice(couple, answer, members, gone)
    assert notice.text == f"{GENERIC} {SAME}"


def test_a_send_after_a_non_send_change_names_the_sender_again(seeded_with_answers):
    """AD-9, DW-56: Arild's answer, a withdrawal, then Marie sends through `send_answer`:
    the stored revision is the household's again, so the notice names Marie."""
    actor, members = _arild()
    household = Household.objects.get(pk=actor.household.pk)
    _withdrawal(household)
    household.refresh_from_db()
    answer = sent_answer(household)
    send_answer(
        SYSTEM,
        household=household,
        respondent=_ids()["Marie"],
        answer=answer,
        now=timezone.now(),
        submission=uuid4(),
        revision=household.revision,
        shown_total=household_total(answer, form_prices()),
        consent_version=CONSENT_TEXT_VERSION,
    )
    household.refresh_from_db()
    stored = HouseholdAnswer.objects.get(household=household)
    assert stored.revision == household.revision
    notice = conflict_notice(actor, answer, members)
    assert notice.text.startswith(f"{NOT_SENT}Marie sendte et svar for husstanden ")
