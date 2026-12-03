"""Removing the test data the seed command made, so it can run again (FR-72, AD-4, AD-16).

Only rows marked `is_test_data` are removed: households, with everything in
them (also a guest added to one later), and admin users. Households and users
the seed did not make are never removed. Story 2.6d: the test households'
answer `Submission` rows go first, since `Submission.object_id` is a plain id
that does not cascade (AD-4, AD-20). Story 6.5 follow-up (DW-58): the reset
follows the removal rule, so the answer and consent ids of test households go
through `forget_data_submissions`, and no answer or consent id is left
pointing at a deleted row.
"""

import uuid

from django.db import transaction
from django.db.models import Q

from wedding.actors import Actor, SystemActor
from wedding.models import Consent, Household, HouseholdAnswer, Payment, Submission, User
from wedding.services.exceptions import NotAllowed
from wedding.services.payments import void_payment
from wedding.services.removals import CONSENT_KINDS, forget_data_submissions


def reset_test_data(actor: Actor) -> None:
    """FR-72, AD-3, AD-4, AD-16: delete every test household, its guests and every test user.

    Only the system actor may reset. Story 5.2 adds seeded payments; AD-4 forbids
    deleting a household with payments, so that story makes this service void the
    test households' payments first. Story 2.6d (AD-20): the `Submission` rows
    that point at a test household's answer are deleted first, and so are answer
    `Submission`s whose answer no longer exists (left by seeds run before 2.6d);
    real answers keep theirs. DW-58: consent ids are handled the same way. The
    sweep of ids that point at nothing reaches real households too; that is
    safe, since such an id can reach no row. The ids that guard a real
    household against a stale form are never touched.
    """
    with transaction.atomic():
        if not isinstance(actor, SystemActor):
            raise NotAllowed()
        forget_data_submissions(
            answer_ids=HouseholdAnswer.objects.filter(household__is_test_data=True).values("pk"),
            consent_ids=Consent.objects.filter(guest__household__is_test_data=True).values("pk"),
        )
        # Ids left pointing at nothing by seeds and removals before the rule above.
        Submission.objects.filter(kind=Submission.ANSWER).exclude(
            object_id__in=HouseholdAnswer.objects.values("pk")
        ).delete()
        Submission.objects.filter(kind__in=CONSENT_KINDS).exclude(
            object_id__in=Consent.objects.values("pk")
        ).delete()
        # Fixture payments are facts too: model an undo before removing the
        # disposable fixture rows.  The associated one-time ids go with the
        # fixture data, never with a real household.
        test_payments = list(
            Payment.objects.filter(
                Q(household__is_test_data=True) | Q(removed_household_is_test_data=True)
            ).order_by("-registered_at", "-pk")
        )
        # Refunds go first: a refund can always be undone, and once none is
        # active no receipt still funds one. Newest first alone could meet an
        # older refund backed by a newer receipt after a corrected ledger.
        active = [payment for payment in test_payments if payment.voided_at is None]
        for payment in sorted(active, key=lambda row: row.kind != Payment.Kind.REFUNDED):
            void_payment(actor, payment_id=payment.pk, submission=uuid.uuid4())
        payment_ids = [payment.pk for payment in test_payments]
        Submission.objects.filter(
            kind__in=(Submission.PAYMENT, Submission.PAYMENT_VOID), object_id__in=payment_ids
        ).delete()
        Submission.objects.filter(
            kind=Submission.PAYMENT_MESSAGE,
            object_id__in=Household.objects.filter(is_test_data=True).values("pk"),
        ).delete()
        Payment.objects.filter(pk__in=payment_ids).delete()
        Household.objects.filter(is_test_data=True).delete()
        User.objects.filter(is_test_data=True).delete()
