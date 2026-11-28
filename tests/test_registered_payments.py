"""Story 5.2: durable payment facts, the couple flow and repeatable fixtures."""

import uuid

import pytest

from tests.helpers import log_in_as, make_admin
from wedding.actors import SYSTEM
from wedding.models import Household, Payment, Submission, User
from wedding.services.exceptions import InvalidPayment, NotAllowed
from wedding.services.payments import register_payment, void_payment

pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("local_env")]


def test_only_the_couple_or_system_can_register_and_refunds_cannot_exceed_receipts():
    couple = make_admin(User.Role.COUPLE)
    helper = make_admin(User.Role.HELPER, "helper")
    from wedding.services.households import NewGuest, create_household

    household = create_household(SYSTEM, [NewGuest("Kari")])
    with pytest.raises(NotAllowed):
        register_payment(
            helper,
            household_id=household.pk,
            kind="received",
            amount=100,
            submission=uuid.uuid4(),
        )
    received = register_payment(
        couple,
        household_id=household.pk,
        kind="received",
        amount=100,
        submission=uuid.uuid4(),
    )
    assert received.registered_by == couple.user
    with pytest.raises(InvalidPayment, match="Refusjonen"):
        register_payment(
            couple,
            household_id=household.pk,
            kind="refunded",
            amount=101,
            submission=uuid.uuid4(),
        )
    refund = register_payment(
        SYSTEM,
        household_id=household.pk,
        kind="refunded",
        amount=100,
        submission=uuid.uuid4(),
    )
    assert refund.registered_by is None
    with pytest.raises(InvalidPayment, match="refusjon"):
        void_payment(couple, payment_id=received.pk, submission=uuid.uuid4())


def test_a_repeated_submission_returns_the_same_row_and_undo_voids_instead_of_deleting():
    couple = make_admin(User.Role.COUPLE)
    from wedding.services.households import NewGuest, create_household

    household = create_household(SYSTEM, [NewGuest("Kari")])
    submission = uuid.uuid4()
    first = register_payment(
        couple,
        household_id=household.pk,
        kind="received",
        amount=250,
        submission=submission,
    )
    assert (
        register_payment(
            couple,
            household_id=household.pk,
            kind="received",
            amount=250,
            submission=submission,
        )
        == first
    )
    undo = uuid.uuid4()
    void_payment(couple, payment_id=first.pk, submission=undo)
    first.refresh_from_db()
    assert first.voided_at is not None
    assert Payment.objects.filter(pk=first.pk).exists()
    assert void_payment(couple, payment_id=first.pk, submission=undo) == first
    assert Submission.objects.filter(key=submission, kind=Submission.PAYMENT).count() == 1
    assert Submission.objects.filter(key=undo, kind=Submission.PAYMENT_VOID).count() == 1


def test_couple_confirms_and_undoes_a_payment_in_the_small_household_flow(seeded_with_answers):
    client = log_in_as("testpar")

    household = Household.objects.get(guests__name="Sigmund")
    path = f"/admin/husstand/{household.pk}/betaling/"
    preview = client.post(path, {"action": "preview", "kind": "received", "amount": "300 kr"})
    assert preview.status_code == 200
    assert "Bekreft betaling" in preview.content.decode()
    confirmation = preview.context["confirmation"]
    saved = client.post(path, {"action": "confirm", "confirmation": confirmation})
    assert saved.status_code == 302
    payment = Payment.objects.get(household=household, amount=300, voided_at__isnull=True)
    page = client.get(saved["Location"])
    immediate = next(row for row in page.context["history_rows"] if row["payment"] == payment)
    undone = client.post(path, {"action": "undo", "undo": immediate["undo"]})
    assert undone.status_code == 302
    payment.refresh_from_db()
    assert payment.voided_at is not None


def test_an_older_payment_needs_undo_confirmation_and_helpers_cannot_post(seeded_with_answers):
    couple = log_in_as("testpar")
    helper = log_in_as("testhjelper")

    household = Household.objects.get(guests__name="Sigmund")
    path = f"/admin/husstand/{household.pk}/betaling/"
    helper_post = helper.post(path, {"action": "preview", "kind": "received", "amount": "300"})
    assert helper_post.status_code == 403
    page = couple.get(path)
    older = page.context["history_rows"][0]
    preview = couple.post(path, {"action": "undo-preview", "undo": older["undo"]})
    assert preview.status_code == 200
    assert "Bekreft angring" in preview.content.decode()
    payment = older["payment"]
    payment.refresh_from_db()
    assert payment.voided_at is None
    saved = couple.post(path, {"action": "undo", "undo": preview.context["confirmation"]})
    assert saved.status_code == 302
    payment.refresh_from_db()
    assert payment.voided_at is not None


def test_oversized_refund_explains_the_rejection_and_keeps_the_amount(seeded_with_answers):
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Eva")
    path = f"/admin/husstand/{household.pk}/betaling/"
    before = list(household.payments.values())
    response = client.post(path, {"action": "preview", "kind": "refunded", "amount": "2101"})

    assert response.status_code == 200
    assert "Refusjonen kan ikke være større enn mottatt beløp." in response.content.decode()
    assert response.context["form"]["amount"].value() == "2101"
    assert "confirmation" not in response.context
    assert list(household.payments.values()) == before


def test_refund_is_revalidated_if_the_ledger_changes_after_preview(seeded_with_answers):
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Eva")
    path = f"/admin/husstand/{household.pk}/betaling/"
    preview = client.post(path, {"action": "preview", "kind": "refunded", "amount": "2100"})
    register_payment(
        SYSTEM,
        household_id=household.pk,
        kind=Payment.Kind.REFUNDED,
        amount=1,
        submission=uuid.uuid4(),
    )
    before = list(household.payments.values())
    response = client.post(
        path, {"action": "confirm", "confirmation": preview.context["confirmation"]}
    )

    assert response.status_code == 200
    assert "Refusjonen kan ikke være større enn mottatt beløp." in response.content.decode()
    assert response.context["form"]["amount"].value() == 2100
    assert list(household.payments.values()) == before


def test_amount_that_does_not_fit_in_the_database_is_refused(seeded_with_answers):
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Eva")
    path = f"/admin/husstand/{household.pk}/betaling/"
    amount = 10**29
    response = client.post(path, {"action": "preview", "kind": "received", "amount": amount})
    assert "Beløpet er for stort." in response.content.decode()
    assert "confirmation" not in response.context
    with pytest.raises(InvalidPayment, match="for stort"):
        register_payment(
            SYSTEM,
            household_id=household.pk,
            kind=Payment.Kind.RECEIVED,
            amount=amount,
            submission=uuid.uuid4(),
        )


def test_undo_refusal_is_explained_and_keeps_the_receipt(seeded_with_answers):
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Eva")
    path = f"/admin/husstand/{household.pk}/betaling/"
    receipt = household.payments.get(kind=Payment.Kind.RECEIVED)
    page = client.get(path + f"?registrert={receipt.pk}")
    row = next(row for row in page.context["history_rows"] if row["payment"] == receipt)
    assert not row["immediate"]
    assert client.get(path + "?registrert=ugyldig").status_code == 200
    preview = client.post(path, {"action": "undo-preview", "undo": row["undo"]})
    response = client.post(path, {"action": "undo", "undo": preview.context["confirmation"]})

    assert response.status_code == 200
    assert "en refusjon fortsatt må dekkes" in response.content.decode()
    receipt.refresh_from_db()
    assert receipt.voided_at is None
