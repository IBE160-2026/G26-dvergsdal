"""Pretest polish, part 3: tier-2 confirmations open as dialogs and keep focus where it belongs.

The dialog itself is `static/js/admin-confirm-dialog.js`, checked in Edge (MT-131); these
tests pin the server HTML it relies on, which is also the page without JavaScript.
"""

import re
import uuid

import pytest
from django.contrib.staticfiles import finders
from django.urls import reverse

from tests.helpers import log_in_as, page_text
from wedding.actors import SYSTEM
from wedding.models import Guest, Household, Payment
from wedding.services.payments import register_payment
from wedding.templatetags.money import kroner

pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("local_env")]

SCRIPT = '<script src="/static/js/admin-confirm-dialog.js" defer></script>'


def _cancel(html):
    """The «Avbryt» link of a confirmation panel: (href, its attributes)."""
    match = re.search(r"<a([^>]*data-confirm-cancel[^>]*)>\s*Avbryt", html)
    assert match, "no «Avbryt» marked for the dialog"
    return re.search(r'href="([^"]+)"', match[1])[1], match[1]


def _payment_path(household):
    return reverse("dashboard:household-payment", args=[household.pk])


@pytest.fixture
def couple(seeded_with_answers):
    return log_in_as("testpar")


@pytest.fixture
def sigmund():
    return Household.objects.get(guests__name="Sigmund")


def test_the_script_is_served():
    assert finders.find("js/admin-confirm-dialog.js") is not None


def test_payment_confirmation_is_a_dialog_panel_with_cancel_back_to_se_over(couple, sigmund):
    path = _payment_path(sigmund)
    page = couple.get(path).content.decode()
    assert '<button id="se-over" type="submit" name="action" value="preview">' in page
    assert SCRIPT not in page

    html = couple.post(
        path, {"action": "preview", "kind": "received", "amount": "300"}
    ).content.decode()

    assert SCRIPT in html
    assert re.search(
        r'<section class="admin-panel settings-confirm"\s+data-confirm-dialog\s+'
        r'aria-labelledby="payment-confirm-title"\s+aria-describedby="payment-confirm-description">',
        html,
    )
    href, attributes = _cancel(html)
    assert href == f"{path}?avbrutt=1#se-over"
    assert "autofocus" in attributes
    assert html.count("autofocus") == 1


def test_a_stale_payment_confirmation_focuses_the_warning_not_cancel(couple, sigmund):
    path = _payment_path(sigmund)
    preview = couple.post(path, {"action": "preview", "kind": "received", "amount": "300"})
    register_payment(
        SYSTEM,
        household_id=sigmund.pk,
        kind=Payment.Kind.RECEIVED,
        amount=100,
        submission=uuid.uuid4(),
    )

    html = couple.post(
        path, {"action": "confirm", "confirmation": preview.context["confirmation"]}
    ).content.decode()

    assert re.search(r'class="notice notice--warning"\s+tabindex="-1" autofocus', html)
    assert "autofocus" not in _cancel(html)[1]
    assert html.count("autofocus") == 1


def test_older_undo_confirmation_shows_the_status_after_and_cancels_back_to_its_row(
    couple, sigmund
):
    path = _payment_path(sigmund)
    page = couple.get(path)
    older = page.context["history_rows"][0]
    payment = older["payment"]
    assert f'id="angre-{payment.pk}"' in page.content.decode()

    preview = couple.post(path, {"action": "undo-preview", "undo": older["undo"]})
    html = preview.content.decode()

    assert SCRIPT in html
    assert "data-confirm-dialog" in html
    href, attributes = _cancel(html)
    assert href == f"{path}?avbrutt=1#angre-{payment.pk}"
    assert "autofocus" in attributes
    assert html.count("autofocus") == 1
    projected = preview.context["projected"]
    position = page.context["position"]
    assert projected.net == position.net - payment.amount
    assert f"Da er {kroner(projected.net)} av {kroner(projected.total)} mottatt." in html
    assert preview.context["projected_label"] in page_text(html)


def test_every_payment_result_opens_with_its_notice_focused(couple, sigmund):
    path = _payment_path(sigmund)
    preview = couple.post(path, {"action": "preview", "kind": "received", "amount": "300"})
    confirmation = preview.context["confirmation"]

    saved = couple.post(path, {"action": "confirm", "confirmation": confirmation}, follow=True)
    html = saved.content.decode()
    assert re.search(r'class="notice notice--success"\s+tabindex="-1" autofocus', html)
    assert f"Registrert: mottatt {kroner(300)}." in html
    assert html.count("autofocus") == 1

    replay = couple.post(path, {"action": "confirm", "confirmation": confirmation}, follow=True)
    html = replay.content.decode()
    assert re.search(r'class="notice notice--info"\s+tabindex="-1" autofocus', html)
    assert html.count("autofocus") == 1

    page = couple.get(path)
    older = page.context["history_rows"][0]
    confirm = couple.post(path, {"action": "undo-preview", "undo": older["undo"]})
    undone = couple.post(
        path, {"action": "undo", "undo": confirm.context["confirmation"]}, follow=True
    )
    html = undone.content.decode()
    assert re.search(r'class="notice notice--success"\s+tabindex="-1" autofocus', html)
    assert "Betalingen er angret." in page_text(html)
    assert html.count("autofocus") == 1


def test_move_confirmation_is_a_dialog_panel_but_the_choice_step_is_not(couple):
    guest = Guest.objects.get(name="Mona")
    target = Household.objects.exclude(pk=guest.household_id).first()
    path = reverse("dashboard:guest-move", args=[guest.household_id, guest.pk])

    choice = couple.get(path).content.decode()
    assert SCRIPT not in choice
    assert "data-confirm-dialog" not in choice

    html = couple.post(path, {"target_id": str(target.pk)}).content.decode()
    assert SCRIPT in html
    assert re.search(
        r'data-confirm-dialog\s+aria-describedby="move-description"\s+aria-labelledby="move-title"',
        html,
    )
    assert '<p id="move-description">' in html
    href, attributes = _cancel(html)
    assert href.endswith(f"#flytt-{guest.pk}")
    assert "autofocus" in attributes
