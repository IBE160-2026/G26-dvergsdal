"""Story 8.1: moving a guest retains person data and clears their old answer."""

import re
from uuid import uuid4

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from tests.helpers import log_in_as, make_admin, page_text
from wedding.models import (
    Allergy,
    Consent,
    Guest,
    Household,
    HouseholdAnswer,
    PersonAnswer,
    Submission,
    User,
)
from wedding.rules.households import MAX_HOUSEHOLD_SIZE, household_names, move_name_problem
from wedding.services.exceptions import InvalidHousehold, InvalidPaymentMessage, NotAllowed
from wedding.services.households import NewGuest, create_household, profile_version
from wedding.services.moves import move_guest

pytestmark = pytest.mark.django_db


def _move_args(source, target, guest, submission=None):
    source_members = list(source.guests.all())
    target_members = list(target.guests.all())
    return {
        "source_household_id": source.pk,
        "target_household_id": target.pk,
        "guest_id": guest.pk,
        "source_version": profile_version(source, source_members),
        "target_version": profile_version(target, target_members),
        "source_revision": source.revision,
        "target_revision": target.revision,
        "submission": submission or uuid4(),
    }


def test_move_keeps_guest_owned_and_household_owned_data_and_replays_once():
    couple = make_admin(User.Role.COUPLE)
    source = create_household(couple, [NewGuest("Ada"), NewGuest("Bjørn")])
    target = create_household(couple, [NewGuest("Cora")])
    guest = source.guests.get(name="Ada")
    target_guest = target.guests.get()
    for person in (guest, target_guest):
        PersonAnswer.objects.create(guest=person, coming=True)
    Allergy.objects.create(guest=guest, nuts=True, note="Spor")
    Consent.objects.create(
        guest=guest,
        event=Consent.GIVEN,
        at=timezone.now(),
        given_by=guest,
        given_by_name=guest.name,
        text_version="v1",
    )
    source_answer = HouseholdAnswer.objects.create(
        household=source, sent_by=guest, sent_by_name=guest.name, sent_at=timezone.now()
    )
    target_answer = HouseholdAnswer.objects.create(
        household=target,
        sent_by=target_guest,
        sent_by_name=target_guest.name,
        sent_at=timezone.now(),
    )
    args = _move_args(source, target, guest)
    original_code = guest.code
    move_guest(couple, **args)
    move_guest(couple, **args)

    guest.refresh_from_db()
    source.refresh_from_db()
    target.refresh_from_db()
    assert guest.household_id == target.pk
    assert guest.code == original_code
    assert not PersonAnswer.objects.filter(guest=guest).exists()
    assert PersonAnswer.objects.filter(guest=target_guest).exists()
    assert Allergy.objects.get(guest=guest).note == "Spor"
    assert Consent.objects.filter(guest=guest, event=Consent.GIVEN).exists()
    assert source_answer.pk == source.answer.pk
    assert source.answer.sent_by_id == guest.pk
    assert target_answer.pk == target.answer.pk
    assert source.revision == args["source_revision"] + 1
    assert target.revision == args["target_revision"] + 1
    assert (
        Submission.objects.filter(key=args["submission"], kind=Submission.GUEST_MOVED).count() == 1
    )


def test_invalid_moves_and_helper_leave_households_unchanged():
    couple = make_admin(User.Role.COUPLE)
    source = create_household(couple, [NewGuest("Alma")])
    target = create_household(couple, [NewGuest("Birk")])
    guest = source.guests.get()
    args = _move_args(source, target, guest)
    with pytest.raises(InvalidHousehold, match="kan ikke stå tom"):
        move_guest(couple, **args)
    with pytest.raises(InvalidHousehold, match="annen husstand"):
        move_guest(couple, **(args | {"target_household_id": source.pk}))
    with pytest.raises(NotAllowed):
        move_guest(make_admin(User.Role.HELPER, username="helper-service-test"), **args)
    assert guest.household_id == source.pk
    assert source.revision == target.revision == 0
    assert not Submission.objects.filter(key=args["submission"]).exists()


def test_wrong_guest_and_missing_target_are_refused_without_writes():
    couple = make_admin(User.Role.COUPLE)
    source = create_household(couple, [NewGuest("Ada"), NewGuest("Bo")])
    target = create_household(couple, [NewGuest("Cora")])
    guest = source.guests.get(name="Ada")
    target_guest = target.guests.get()
    args = _move_args(source, target, guest)
    with pytest.raises(InvalidHousehold, match="tilhører ikke"):
        move_guest(couple, **(args | {"guest_id": target_guest.pk}))
    with pytest.raises(InvalidHousehold, match="finnes ikke lenger"):
        move_guest(couple, **(args | {"target_household_id": 999999}))
    assert guest.household_id == source.pk
    assert source.revision == target.revision == 0
    assert not Submission.objects.filter(key=args["submission"]).exists()


def test_target_capacity_and_stale_profiles_are_refused():
    couple = make_admin(User.Role.COUPLE)
    source = create_household(couple, [NewGuest("Ada"), NewGuest("Bo")])
    target = create_household(couple, [NewGuest(f"Target {i}") for i in range(8)])
    guest = source.guests.get(name="Ada")
    args = _move_args(source, target, guest)
    with pytest.raises(InvalidHousehold, match="høyst 8"):
        move_guest(couple, **args)
    target.guests.first().delete()
    first = target.guests.first()
    first.name = "Changed"
    first.save()
    with pytest.raises(InvalidHousehold, match="Mål-husstanden har endret seg"):
        move_guest(couple, **args)
    assert guest.household_id == source.pk
    assert not Submission.objects.filter(key=args["submission"]).exists()


def test_effective_payment_message_collision_refuses_move():
    couple = make_admin(User.Role.COUPLE)
    source = create_household(couple, [NewGuest("Ada"), NewGuest("Bo")])
    target = create_household(couple, [NewGuest("Cora")])
    create_household(couple, [NewGuest("Bo")])
    guest = source.guests.get(name="Ada")
    args = _move_args(source, target, guest)
    with pytest.raises(InvalidPaymentMessage, match="brukes allerede av Bo"):
        move_guest(couple, **args)
    assert guest.household_id == source.pk
    assert not Submission.objects.filter(key=args["submission"]).exists()


def test_equal_resulting_source_and_target_messages_are_refused():
    couple = make_admin(User.Role.COUPLE)
    source = create_household(couple, [NewGuest("Ada"), NewGuest("Bo")])
    target = create_household(couple, [NewGuest("Cora")])
    source.payment_message_override = "Delt melding"
    target.payment_message_override = "Delt melding"
    source.save(update_fields=["payment_message_override"])
    target.save(update_fields=["payment_message_override"])
    guest = source.guests.get(name="Ada")
    args = _move_args(source, target, guest)
    with pytest.raises(InvalidPaymentMessage, match="blir lik for begge husstandene"):
        move_guest(couple, **args)
    assert guest.household_id == source.pk
    assert not Submission.objects.filter(key=args["submission"]).exists()


def test_move_confirmation_requires_couple_and_redirects_to_destination(seeded_with_answers):
    couple = log_in_as("testpar")
    helper = log_in_as("testhjelper")
    guest = Guest.objects.get(name="Mona")
    source_id = guest.household_id
    target = Household.objects.exclude(pk=source_id).first()
    path = reverse("dashboard:guest-move", args=[source_id, guest.pk])
    assert helper.get(path).status_code == 403
    page = couple.get(path)
    assert page.status_code == 200
    reviewed = couple.post(path, {"target_id": str(target.pk)})
    assert reviewed.status_code == 200
    assert not reviewed.context["form"].errors, reviewed.context["form"].errors
    assert reviewed.context["confirmation"]
    assert "Personens svar på oppmøte nullstilles" in page_text(reviewed.content.decode())
    target_name = household_names(list(target.guests.values_list("name", flat=True)))
    assert f"til {target_name}?" in page_text(reviewed.content.decode())
    assert "Bekreft flytting" in reviewed.content.decode()
    confirmation = reviewed.context["confirmation"]
    response = couple.post(path, {"confirmation": confirmation}, follow=True)
    assert response.redirect_chain[0][0] == reverse("dashboard:household", args=[target.pk])
    assert f"{guest.name} er flyttet til husstanden." in response.content.decode()
    guest.refresh_from_db()
    assert guest.household_id == target.pk
    assert "Flytt Mona" not in couple.get(path).content.decode()


def test_move_confirmation_post_is_csrf_protected(seeded_with_answers):
    guest = Guest.objects.get(name="Mona")
    target = Household.objects.exclude(pk=guest.household_id).first()
    client = Client(enforce_csrf_checks=True)
    client.force_login(User.objects.get(username="testpar"))
    path = reverse("dashboard:guest-move", args=[guest.household_id, guest.pk])
    review = client.get(path)
    assert review.status_code == 200
    token = client.cookies["csrftoken"].value
    selection = client.post(path, {"target_id": str(target.pk), "csrfmiddlewaretoken": token})
    assert selection.status_code == 200
    confirmation = selection.context["confirmation"]
    assert client.post(path, {"confirmation": confirmation}).status_code == 403
    saved = client.post(
        path,
        {"confirmation": confirmation, "csrfmiddlewaretoken": token},
    )
    assert saved.status_code == 302


def _confirm_move(client, guest, target):
    """Choose the target; return the move path and the confirmation page response."""
    path = reverse("dashboard:guest-move", args=[guest.household_id, guest.pk])
    reviewed = client.post(path, {"target_id": str(target.pk)})
    assert reviewed.status_code == 200
    return path, reviewed


def test_repeated_confirmation_shows_the_completed_move_without_moving_again(
    seeded_with_answers,
):
    couple = log_in_as("testpar")
    guest = Guest.objects.get(name="Mona")
    source_id = guest.household_id
    target = Household.objects.exclude(pk=source_id).first()
    path, reviewed = _confirm_move(couple, guest, target)
    confirmation = reviewed.context["confirmation"]
    assert couple.post(path, {"confirmation": confirmation}).status_code == 302
    revisions = dict(Household.objects.values_list("pk", "revision"))

    replay = couple.post(path, {"confirmation": confirmation}, follow=True)

    assert replay.redirect_chain[0][0] == reverse("dashboard:household", args=[target.pk])
    text = page_text(replay.content.decode())
    assert "Mona var allerede flyttet til denne husstanden, så ingenting ble endret." in text
    assert re.search(
        r'class="notice notice--info"\s+role="status"\s+tabindex="-1" autofocus',
        replay.content.decode(),
    )
    assert dict(Household.objects.values_list("pk", "revision")) == revisions
    assert Submission.objects.filter(kind=Submission.GUEST_MOVED).count() == 1
    guest.refresh_from_db()
    assert guest.household_id == target.pk


def test_replay_is_refused_once_the_guest_has_moved_on(seeded_with_answers):
    couple = log_in_as("testpar")
    guest = Guest.objects.get(name="Mona")
    source_id = guest.household_id
    target, other = Household.objects.exclude(pk=source_id)[:2]
    path, reviewed = _confirm_move(couple, guest, target)
    confirmation = reviewed.context["confirmation"]
    assert couple.post(path, {"confirmation": confirmation}).status_code == 302
    guest.refresh_from_db()
    _, onward = _confirm_move(couple, guest, other)
    assert (
        couple.post(
            reverse("dashboard:guest-move", args=[target.pk, guest.pk]),
            {"confirmation": onward.context["confirmation"]},
        ).status_code
        == 302
    )
    revisions = dict(Household.objects.values_list("pk", "revision"))

    assert couple.post(path, {"confirmation": confirmation}).status_code == 403
    assert dict(Household.objects.values_list("pk", "revision")) == revisions
    guest.refresh_from_db()
    assert guest.household_id == other.pk


@pytest.mark.parametrize(
    "changed",
    [
        {"source_household_id": 999999},
        {"target_household_id": 999999},
        {"guest_id": "other"},
        {"kind": Submission.HOUSEHOLD_EDITED},
    ],
)
def test_service_replay_must_match_the_recorded_move(changed):
    couple = make_admin(User.Role.COUPLE)
    source = create_household(couple, [NewGuest("Ada"), NewGuest("Bo")])
    target = create_household(couple, [NewGuest("Cora")])
    guest = source.guests.get(name="Ada")
    args = _move_args(source, target, guest)
    assert move_guest(couple, **args) is True
    assert move_guest(couple, **args) is False
    if "kind" in changed:
        Submission.objects.filter(key=args["submission"]).update(kind=changed["kind"])
        changed = {}
    elif changed.get("guest_id") == "other":
        changed = {"guest_id": source.guests.get(name="Bo").pk}
    with pytest.raises(NotAllowed):
        move_guest(couple, **(args | changed))
    guest.refresh_from_db()
    assert guest.household_id == target.pk


def test_a_second_post_that_waited_on_the_locks_is_a_replay(monkeypatch):
    """The double-click race: the first post records the move while the second waits."""
    couple = make_admin(User.Role.COUPLE)
    source = create_household(couple, [NewGuest("Ada"), NewGuest("Bo")])
    target = create_household(couple, [NewGuest("Cora")])
    guest = source.guests.get(name="Ada")
    args = _move_args(source, target, guest)
    real_lock = Household.objects.select_for_update

    def first_post_wins_while_waiting(*lock_args, **lock_kwargs):
        monkeypatch.setattr(Household.objects, "select_for_update", real_lock)
        assert move_guest(couple, **args) is True
        return real_lock(*lock_args, **lock_kwargs)

    monkeypatch.setattr(Household.objects, "select_for_update", first_post_wins_while_waiting)
    assert move_guest(couple, **args) is False
    source.refresh_from_db()
    target.refresh_from_db()
    assert source.revision == target.revision == 1
    assert Submission.objects.filter(kind=Submission.GUEST_MOVED).count() == 1


def test_a_guest_outside_the_source_needs_a_valid_confirmation(seeded_with_answers):
    couple = log_in_as("testpar")
    guest = Guest.objects.get(name="Mona")
    other = Household.objects.exclude(pk=guest.household_id).first()
    path = reverse("dashboard:guest-move", args=[other.pk, guest.pk])
    assert couple.get(path).status_code == 404
    assert couple.post(path, {"target_id": str(guest.household_id)}).status_code == 404
    assert couple.post(path, {"confirmation": "forged"}).status_code == 403
    assert (
        couple.post(
            reverse("dashboard:guest-move", args=[other.pk, 999999]), {"confirmation": "forged"}
        ).status_code
        == 403
    )


def test_an_unused_confirmation_for_a_guest_who_left_cannot_be_confirmed(seeded_with_answers):
    couple = log_in_as("testpar")
    guest = Guest.objects.get(name="Mona")
    source_id = guest.household_id
    target, other = Household.objects.exclude(pk=source_id)[:2]
    path, stale = _confirm_move(couple, guest, other)
    _, reviewed = _confirm_move(couple, guest, target)
    assert couple.post(path, {"confirmation": reviewed.context["confirmation"]}).status_code == 302

    page = couple.post(path, {"confirmation": stale.context["confirmation"]})

    assert page.status_code == 200
    html = page.content.decode()
    assert "Husstanden har endret seg" in page_text(html)
    assert "Personens svar på oppmøte nullstilles" not in page_text(html)
    assert "Bekreft flytting</button>" not in html
    assert f"#flytt-{guest.pk}" not in html
    guest.refresh_from_db()
    assert guest.household_id == target.pk


def test_move_confirmation_focuses_the_safe_action_and_cancels_back_to_the_link(
    seeded_with_answers,
):
    couple = log_in_as("testpar")
    guest = Guest.objects.get(name="Mona")
    source_id = guest.household_id
    target = Household.objects.exclude(pk=source_id).first()
    _, reviewed = _confirm_move(couple, guest, target)
    html = reviewed.content.decode()
    cancel = reverse("dashboard:household", args=[source_id]) + f"#flytt-{guest.pk}"
    assert re.search(rf'<a[^>]*href="{re.escape(cancel)}"[^>]*autofocus[^>]*>\s*Avbryt', html)
    household = couple.get(reverse("dashboard:household", args=[source_id])).content.decode()
    assert f'id="flytt-{guest.pk}"' in household

    # A stale confirmation comes back with the error focused instead.
    Guest.objects.filter(household_id=target.pk).update(name="Endret navn")
    path = reverse("dashboard:guest-move", args=[source_id, guest.pk])
    stale = couple.post(path, {"confirmation": reviewed.context["confirmation"]})
    stale_html = stale.content.decode()
    assert stale.status_code == 200
    assert re.search(r'class="notice notice--error"\s+tabindex="-1" autofocus', stale_html)
    assert "Feil: Mål-husstanden har endret seg" in page_text(stale_html)
    assert stale_html.count("autofocus") == 1
    assert html.count("autofocus") == 1


@pytest.mark.parametrize(
    ("target_names", "name", "named"),
    [
        ([], "Ola", None),
        (["Kari"], "Ola", None),
        (["Ola", "Kari"], "ola", "Ola"),
        (["Kari", "O­la"], " OLA ", "O­la"),
        (["Cora", "cora"], "CORA", "Cora"),
        (["Kari"], "", None),
    ],
)
def test_move_name_problem_names_the_person_already_in_the_target(target_names, name, named):
    """DW-111: the DW-33 rule for the moved person; the message quotes the target's spelling."""
    problem = move_name_problem(target_names, name)
    if named is None:
        assert problem is None
    else:
        assert problem.startswith(f"Mål-husstanden har allerede en person som heter «{named}».")


@pytest.mark.parametrize("moved_name", ["ola", " OLA ", "O​la"])
def test_move_refuses_a_name_that_reads_the_same_in_the_target(moved_name):
    """DW-111: refused before any write; renaming one of them lets the move through."""
    couple = make_admin(User.Role.COUPLE)
    source = create_household(couple, [NewGuest(moved_name), NewGuest("Bo")])
    target = create_household(couple, [NewGuest("Ola"), NewGuest("Kari")])
    guest = source.guests.get(name=moved_name.strip())
    PersonAnswer.objects.create(guest=guest, coming=True)
    args = _move_args(source, target, guest)
    with pytest.raises(InvalidHousehold, match="har allerede en person som heter «Ola»"):
        move_guest(couple, **args)
    for household, revision in ((source, source.revision), (target, target.revision)):
        household.refresh_from_db()
        assert household.revision == revision
    guest.refresh_from_db()
    assert guest.household_id == source.pk
    assert PersonAnswer.objects.filter(guest=guest).exists()
    assert not Submission.objects.filter(key=args["submission"]).exists()

    target.guests.filter(name="Ola").update(name="Ola Hansen")
    target.refresh_from_db()
    assert move_guest(couple, **_move_args(source, target, guest)) is True


def test_move_ignores_equal_names_already_in_the_target():
    """Only the moved person counts; an older repeat in the target is not a reason to refuse."""
    couple = make_admin(User.Role.COUPLE)
    source = create_household(couple, [NewGuest("Ada"), NewGuest("Bo")])
    target = create_household(couple, [NewGuest("Cora"), NewGuest("Dag")])
    target.guests.filter(name="Dag").update(name="cora")
    guest = source.guests.get(name="Ada")
    assert move_guest(couple, **_move_args(source, target, guest)) is True
    guest.refresh_from_db()
    assert guest.household_id == target.pk


def _choose_target(client, guest, target):
    path = reverse("dashboard:guest-move", args=[guest.household_id, guest.pk])
    return client.post(path, {"target_id": str(target.pk)})


def test_move_page_refuses_a_same_name_target_before_the_confirmation(seeded_with_answers):
    """DW-111: the error sits on «Flytt til», tied to the list, which gets focus."""
    couple = log_in_as("testpar")
    guest = Guest.objects.get(name="Mona")
    target = Household.objects.get(guests__name="Sigmund")
    Guest.objects.create(household=target, name="mona", code="test-mona-kopi0000000")
    page = _choose_target(couple, guest, target)
    assert page.status_code == 200
    assert not page.context["confirmation"]
    [error] = page.context["form"].errors["target_id"]
    assert error.startswith("Mål-husstanden har allerede en person som heter «mona».")
    html = page.content.decode()
    assert '<p id="id_target_id-error">' in html
    select = re.search(r"<select[^>]*>", html).group()
    for attribute in ('aria-invalid="true"', 'aria-describedby="id_target_id-error"', "autofocus"):
        assert attribute in select


def test_move_page_names_a_full_target_before_a_same_name(seeded_with_answers):
    """The choice step refuses in the service's order: a full target first."""
    couple = log_in_as("testpar")
    guest = Guest.objects.get(name="Mona")
    target = Household.objects.get(guests__name="Sigmund")
    free = MAX_HOUSEHOLD_SIZE - target.guests.count()
    for number, name in enumerate(["mona"] + [f"Fyll {n}" for n in range(1, free)]):
        Guest.objects.create(household=target, name=name, code=f"test-full{number:013d}")
    page = _choose_target(couple, guest, target)
    assert page.context["form"].errors["target_id"] == [
        f"Mål-husstanden kan ha høyst {MAX_HOUSEHOLD_SIZE} personer."
    ]
