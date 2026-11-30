"""FR-56, AD-10, AD-19: one durable mark per follow-up reason and subject."""

from datetime import timedelta
from io import StringIO

import pytest
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.utils import timezone

from tests.helpers import make_admin
from wedding.models import AttentionMark, Guest, Household, User
from wedding.rules.attention import CHANGED, MISSING_ALLERGY, NOT_ANSWERED, AttentionItem
from wedding.services.attention import mark_attention, unmark_attention
from wedding.services.exceptions import InvalidAttentionMark, NotAllowed

pytestmark = pytest.mark.django_db


def test_new_event_replaces_the_mark_and_stale_undo_keeps_the_new_mark():
    couple = make_admin(User.Role.COUPLE)
    household = Household.objects.create()
    first = AttentionItem(CHANGED, household.pk, timezone.now() - timedelta(days=1))
    first_stamp = mark_attention(couple, first)
    assert mark_attention(couple, first) == first_stamp

    later = AttentionItem(CHANGED, household.pk, first_stamp + timedelta(seconds=1))
    second_stamp = mark_attention(couple, later)
    assert second_stamp > first_stamp
    assert mark_attention(couple, first) == second_stamp
    assert not unmark_attention(couple, CHANGED, household.pk, handled_at=first_stamp)
    assert AttentionMark.objects.get().handled_at == second_stamp
    assert unmark_attention(couple, CHANGED, household.pk, handled_at=second_stamp)
    assert not AttentionMark.objects.exists()


def test_mark_has_the_right_subject_and_both_actions_require_the_couple():
    household = Household.objects.create()
    guest = Guest.objects.create(household=household, name="Ola", code="1234567890123456789012")
    item = AttentionItem(MISSING_ALLERGY, guest.pk, timezone.now())
    couple = make_admin(User.Role.COUPLE)
    helper = make_admin(User.Role.HELPER, "helper")

    with pytest.raises(NotAllowed):
        mark_attention(helper, item)
    stamp = mark_attention(couple, item)
    mark = AttentionMark.objects.get()
    assert mark.key == item.key
    assert mark.guest == guest
    assert mark.household is None
    with pytest.raises(NotAllowed):
        unmark_attention(helper, MISSING_ALLERGY, guest.pk, handled_at=stamp)
    assert AttentionMark.objects.filter(pk=mark.pk).exists()

    with pytest.raises(InvalidAttentionMark):
        mark_attention(couple, AttentionItem(MISSING_ALLERGY, guest.pk + 1, None))


def test_database_rejects_the_wrong_subject_and_a_duplicate_mark():
    household = Household.objects.create()
    with pytest.raises(IntegrityError), transaction.atomic():
        AttentionMark.objects.create(
            kind=MISSING_ALLERGY, household=household, handled_at=timezone.now()
        )
    couple = make_admin(User.Role.COUPLE)
    stamp = mark_attention(couple, AttentionItem(NOT_ANSWERED, household.pk, None))
    with pytest.raises(IntegrityError), transaction.atomic():
        AttentionMark.objects.create(kind=NOT_ANSWERED, household=household, handled_at=stamp)


def test_seed_replaces_only_marks_for_seed_households(seeded_with_answers):
    couple = make_admin(User.Role.COUPLE)
    seed_household = Household.objects.get(guests__name="Mona")
    real = Household.objects.create()
    mark_attention(couple, AttentionItem(NOT_ANSWERED, seed_household.pk, None))
    mark_attention(couple, AttentionItem(NOT_ANSWERED, real.pk, None))

    call_command("seed_testdata", stdout=StringIO())

    assert AttentionMark.objects.get().household == real
