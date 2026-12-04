"""Story 5.2: durable payment facts, the couple flow and repeatable fixtures."""

import uuid

import pytest
from django.core import signing
from django.db.models import F

from dashboard import views
from tests.helpers import log_in_as, make_admin
from wedding.actors import SYSTEM
from wedding.models import Household, Payment, Settings, Submission, User
from wedding.rules.payments import REFUND_EXCEEDS_RECEIPTS
from wedding.services.exceptions import InvalidPayment, NotAllowed
from wedding.services.payments import register_payment, register_payment_once, void_payment
from wedding.services.settings import PRICE_FIELDS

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
    # The changed ledger is caught before the save, as a field error on the form.
    assert response.context["form"].errors["amount"] == [REFUND_EXCEEDS_RECEIPTS]
    assert response.context["form"]["amount"].value() == "2100"
    assert views.STALE_PAYMENT_INVALID_TEXT in response.content.decode()
    assert list(household.payments.values()) == before
    # DW-112: the form shown again keeps the preview's unused id.
    signed = _signed_submission(preview.context["confirmation"])
    assert str(response.context["form_submission"]) == signed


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


def _preview(client, path, kind, amount):
    response = client.post(path, {"action": "preview", "kind": kind, "amount": amount})
    assert response.status_code == 200
    return response


def test_a_replayed_confirmation_saves_nothing_and_gives_no_immediate_undo(seeded_with_answers):
    """5.2 acceptance review P1: Back and «Registrer betalingen» again after the notice."""
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Sigmund")
    path = f"/admin/husstand/{household.pk}/betaling/"
    confirmation = _preview(client, path, "received", "300").context["confirmation"]
    client.post(path, {"action": "confirm", "confirmation": confirmation})
    payment = Payment.objects.get(household=household, amount=300)
    first = client.get(path)
    assert next(r for r in first.context["history_rows"] if r["payment"] == payment)["immediate"]
    count = household.payments.count()

    replay = client.post(path, {"action": "confirm", "confirmation": confirmation})
    assert replay.status_code == 302
    page = client.get(replay["Location"])

    assert household.payments.count() == count
    assert page.context["payment"] is None
    row = next(r for r in page.context["history_rows"] if r["payment"] == payment)
    assert not row["immediate"]
    assert views.PAYMENT_REPLAYED_TEXT in page.content.decode()
    # The notice is shown once.
    assert views.PAYMENT_REPLAYED_TEXT not in client.get(path).content.decode()
    # «Angre» on the replayed row asks first, like any older row.
    undo = client.post(path, {"action": "undo-preview", "undo": row["undo"]})
    assert undo.status_code == 200
    assert "Bekreft angring" in undo.content.decode()
    payment.refresh_from_db()
    assert payment.voided_at is None


def test_the_replay_notice_belongs_to_its_household(seeded_with_answers):
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Sigmund")
    other = Household.objects.get(guests__name="Eva")
    path = f"/admin/husstand/{household.pk}/betaling/"
    confirmation = _preview(client, path, "received", "300").context["confirmation"]
    client.post(path, {"action": "confirm", "confirmation": confirmation})
    client.get(path)
    client.post(path, {"action": "confirm", "confirmation": confirmation})

    other_page = client.get(f"/admin/husstand/{other.pk}/betaling/")

    assert views.PAYMENT_REPLAYED_TEXT not in other_page.content.decode()
    assert views.PAYMENT_REPLAYED_TEXT in client.get(path).content.decode()


def test_a_replay_after_undo_says_the_payment_was_undone(seeded_with_answers):
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Sigmund")
    path = f"/admin/husstand/{household.pk}/betaling/"
    confirmation = _preview(client, path, "received", "300").context["confirmation"]
    client.post(path, {"action": "confirm", "confirmation": confirmation})
    page = client.get(path)
    immediate = next(r for r in page.context["history_rows"] if r["immediate"])
    client.post(path, {"action": "undo", "undo": immediate["undo"]})
    client.get(path)
    count = household.payments.count()

    replay = client.post(path, {"action": "confirm", "confirmation": confirmation})
    content = client.get(replay["Location"]).content.decode()

    assert household.payments.count() == count
    assert not household.payments.filter(amount=300, voided_at__isnull=True).exists()
    assert views.PAYMENT_VOIDED_REPLAY_TEXT in content
    assert views.PAYMENT_REPLAYED_TEXT not in content


def test_register_payment_once_tells_a_new_row_from_a_repeat():
    from wedding.services.households import NewGuest, create_household

    couple = make_admin(User.Role.COUPLE)
    household = create_household(SYSTEM, [NewGuest("Kari")])
    submission = uuid.uuid4()
    values = {"household_id": household.pk, "kind": "received", "amount": 250}
    first, created = register_payment_once(couple, submission=submission, **values)
    again, created_again = register_payment_once(couple, submission=submission, **values)

    assert created is True
    assert (again, created_again) == (first, False)


def test_a_preview_whose_numbers_changed_is_shown_again_with_a_warning(seeded_with_answers):
    """5.2 acceptance review P2: another receipt arrives between «Se over» and confirm."""
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Sigmund")
    path = f"/admin/husstand/{household.pk}/betaling/"
    preview = _preview(client, path, "received", "300")
    confirmation = preview.context["confirmation"]
    register_payment(
        SYSTEM,
        household_id=household.pk,
        kind=Payment.Kind.RECEIVED,
        amount=100,
        submission=uuid.uuid4(),
    )
    before = list(household.payments.values())

    response = client.post(path, {"action": "confirm", "confirmation": confirmation})

    assert response.status_code == 200
    assert list(household.payments.values()) == before
    assert views.STALE_PAYMENT_TEXT in response.content.decode()
    content = response.content.decode()
    assert "Obs:" in content
    assert "autofocus" in content
    fresh = response.context["confirmation"]
    assert fresh != confirmation
    old, new = (signing.loads(t, salt=views.PAYMENT_SIGNING_SALT) for t in (confirmation, fresh))
    # Same payment and the same one-time id, so a late first post makes this a replay.
    assert {k: new[k] for k in ("kind", "amount", "submission")} == {
        k: old[k] for k in ("kind", "amount", "submission")
    }
    assert response.context["projected"].net == preview.context["projected"].net + 100
    saved = client.post(path, {"action": "confirm", "confirmation": fresh})
    assert saved.status_code == 302
    assert household.payments.count() == len(before) + 1


def test_a_change_that_keeps_the_shown_numbers_does_not_ask_again(seeded_with_answers):
    """Only the consequence the page showed counts: a receipt and an equal refund cancel out."""
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Sigmund")
    path = f"/admin/husstand/{household.pk}/betaling/"
    confirmation = _preview(client, path, "received", "300").context["confirmation"]
    for kind in (Payment.Kind.RECEIVED, Payment.Kind.REFUNDED):
        register_payment(
            SYSTEM, household_id=household.pk, kind=kind, amount=50, submission=uuid.uuid4()
        )

    response = client.post(path, {"action": "confirm", "confirmation": confirmation})

    assert response.status_code == 302
    assert household.payments.filter(amount=300).exists()


def test_a_confirmation_from_before_this_check_is_shown_again(seeded_with_answers):
    """A signed preview without `shown` (made before the deploy) asks once more."""
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Sigmund")
    path = f"/admin/husstand/{household.pk}/betaling/"
    old = signing.dumps(
        {
            "household_id": household.pk,
            "kind": "received",
            "amount": 300,
            "submission": str(uuid.uuid4()),
        },
        salt=views.PAYMENT_SIGNING_SALT,
    )

    response = client.post(path, {"action": "confirm", "confirmation": old})

    assert response.status_code == 200
    assert views.STALE_PAYMENT_TEXT in response.content.decode()
    assert not household.payments.filter(amount=300).exists()


def test_a_price_change_after_the_preview_shows_the_new_total(seeded_with_answers):
    """The warning promises «Betalingene eller svarene»: a new total counts too."""
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Sigmund")
    path = f"/admin/husstand/{household.pk}/betaling/"
    preview = _preview(client, path, "received", "300")
    Settings.objects.update(**{name: F(name) + 100 for name in PRICE_FIELDS})

    response = client.post(
        path, {"action": "confirm", "confirmation": preview.context["confirmation"]}
    )

    assert response.status_code == 200
    assert views.STALE_PAYMENT_TEXT in response.content.decode()
    assert response.context["projected"].total > preview.context["projected"].total
    assert not household.payments.filter(amount=300).exists()


def test_a_stale_page_confirmed_twice_saves_one_payment(seeded_with_answers):
    """The page shown again keeps the one-time id, so a second post is a replay."""
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Sigmund")
    path = f"/admin/husstand/{household.pk}/betaling/"
    confirmation = _preview(client, path, "received", "300").context["confirmation"]
    register_payment(
        SYSTEM, household_id=household.pk, kind="received", amount=100, submission=uuid.uuid4()
    )
    fresh = client.post(path, {"action": "confirm", "confirmation": confirmation}).context[
        "confirmation"
    ]

    client.post(path, {"action": "confirm", "confirmation": fresh})
    client.get(path)
    again = client.post(path, {"action": "confirm", "confirmation": fresh})
    stale_again = client.post(path, {"action": "confirm", "confirmation": confirmation})

    assert again.status_code == 302
    assert stale_again.status_code == 302
    assert household.payments.filter(amount=300).count() == 1


def _signed_submission(confirmation):
    return signing.loads(confirmation, salt=views.PAYMENT_SIGNING_SALT)["submission"]


def _form_post(client, path, submission, kind="received", amount="300"):
    data = {"action": "preview", "kind": kind, "amount": amount, "submission": submission}
    return client.post(path, data)


def test_back_and_send_again_after_a_payment_is_a_replay(seeded_with_answers):
    """DW-112: Edge's «send again» re-posts the form with the id it was shown with."""
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Sigmund")
    path = f"/admin/husstand/{household.pk}/betaling/"
    form_id = client.get(path).context["form_submission"]
    preview = _form_post(client, path, str(form_id))
    confirmation = preview.context["confirmation"]
    assert _signed_submission(confirmation) == str(form_id)
    before = household.payments.count()
    client.post(path, {"action": "confirm", "confirmation": confirmation})
    client.get(path)
    count = household.payments.count()
    assert count == before + 1

    again = _form_post(client, path, str(form_id))

    assert again.status_code == 302
    page = client.get(again["Location"])
    assert household.payments.count() == count
    assert views.PAYMENT_REPLAYED_TEXT in page.content.decode()
    assert page.context["form_submission"] != form_id


def test_the_form_is_shown_with_a_new_id_each_time(seeded_with_answers):
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Sigmund")
    path = f"/admin/husstand/{household.pk}/betaling/"
    first, second = client.get(path), client.get(path)
    assert first.context["form_submission"] != second.context["form_submission"]
    html = first.content.decode()
    assert (
        f'<input type="hidden" name="submission" value="{first.context["form_submission"]}">'
        in html
    )


def test_a_changed_form_with_a_used_id_gets_a_new_payment(seeded_with_answers):
    """A restored form with another amount, or another household's id, is a new payment."""
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Sigmund")
    other = Household.objects.get(guests__name="Eva")
    path = f"/admin/husstand/{household.pk}/betaling/"
    other_path = f"/admin/husstand/{other.pk}/betaling/"
    form_id = str(client.get(path).context["form_submission"])
    confirmation = _form_post(client, path, form_id).context["confirmation"]
    client.post(path, {"action": "confirm", "confirmation": confirmation})
    client.get(path)

    for target, amount in ((path, "400"), (other_path, "300")):
        preview = _form_post(client, target, form_id, amount=amount)
        assert preview.status_code == 200
        fresh = preview.context["confirmation"]
        assert _signed_submission(fresh) != form_id
        client.post(target, {"action": "confirm", "confirmation": fresh})
        client.get(target)

    assert household.payments.filter(amount=400, voided_at__isnull=True).count() == 1
    assert other.payments.filter(amount=300, voided_at__isnull=True).count() == 1


def test_an_undone_payment_sent_again_says_it_was_undone(seeded_with_answers):
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Sigmund")
    path = f"/admin/husstand/{household.pk}/betaling/"
    form_id = str(client.get(path).context["form_submission"])
    confirmation = _form_post(client, path, form_id).context["confirmation"]
    client.post(path, {"action": "confirm", "confirmation": confirmation})
    immediate = next(r for r in client.get(path).context["history_rows"] if r["immediate"])
    client.post(path, {"action": "undo", "undo": immediate["undo"]})
    client.get(path)

    again = _form_post(client, path, form_id)

    assert again.status_code == 302
    assert views.PAYMENT_VOIDED_REPLAY_TEXT in client.get(again["Location"]).content.decode()
    assert not household.payments.filter(amount=300, voided_at__isnull=True).exists()


@pytest.mark.parametrize("posted", [None, "", "ikke-en-id"])
def test_a_missing_or_broken_form_id_still_previews_and_an_invalid_form_keeps_its_id(
    seeded_with_answers, posted
):
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Sigmund")
    path = f"/admin/husstand/{household.pk}/betaling/"
    if posted is None:
        preview = _preview(client, path, "received", "300")
    else:
        preview = _form_post(client, path, posted)
    assert preview.status_code == 200
    assert uuid.UUID(_signed_submission(preview.context["confirmation"]))

    form_id = str(uuid.uuid4())
    invalid = _form_post(client, path, form_id, amount="abc")
    assert invalid.status_code == 200
    assert str(invalid.context["form_submission"]) == form_id


def test_resending_a_refund_of_the_whole_balance_is_a_replay(seeded_with_answers):
    """DW-112 review: the replay check runs before the refund limit the refund lowered."""
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Arild")
    path = f"/admin/husstand/{household.pk}/betaling/"
    page = client.get(path)
    balance = page.context["position"].net
    assert balance > 0
    form_id = str(page.context["form_submission"])
    preview = _form_post(client, path, form_id, kind="refunded", amount=str(balance))
    client.post(path, {"action": "confirm", "confirmation": preview.context["confirmation"]})
    client.get(path)
    count = household.payments.count()

    again = _form_post(client, path, form_id, kind="refunded", amount=str(balance))

    assert again.status_code == 302
    assert views.PAYMENT_REPLAYED_TEXT in client.get(again["Location"]).content.decode()
    assert household.payments.count() == count


def test_two_previews_from_one_form_both_count(seeded_with_answers):
    """DW-112 review: the other preview of a shared id is shown again, not called a replay."""
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Sigmund")
    path = f"/admin/husstand/{household.pk}/betaling/"
    form_id = str(client.get(path).context["form_submission"])
    first = _form_post(client, path, form_id, amount="500").context["confirmation"]
    second = _form_post(client, path, form_id, amount="700").context["confirmation"]
    client.post(path, {"action": "confirm", "confirmation": second})
    client.get(path)

    again = client.post(path, {"action": "confirm", "confirmation": first})

    assert again.status_code == 200
    assert views.STALE_PAYMENT_TEXT in again.content.decode()
    fresh = again.context["confirmation"]
    assert _signed_submission(fresh) not in (form_id, _signed_submission(first))
    client.post(path, {"action": "confirm", "confirmation": fresh})
    for amount in (500, 700):
        assert household.payments.filter(amount=amount, voided_at__isnull=True).count() == 1


def test_a_used_id_sent_as_another_kind_gets_a_new_preview(seeded_with_answers):
    client = log_in_as("testpar")
    household = Household.objects.get(guests__name="Arild")
    path = f"/admin/husstand/{household.pk}/betaling/"
    form_id = str(client.get(path).context["form_submission"])
    confirmation = _form_post(client, path, form_id).context["confirmation"]
    client.post(path, {"action": "confirm", "confirmation": confirmation})
    client.get(path)

    refund = _form_post(client, path, form_id, kind="refunded")

    assert refund.status_code == 200
    assert _signed_submission(refund.context["confirmation"]) != form_id
