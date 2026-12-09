"""The RSVP form's step handling, shared by every mount (Stories 2.1 to 2.5).

AD-7: one server-rendered form, each step a plain POST validated by the
server, then POST-redirect-GET to the next applicable step. AD-8: between
steps the answers live only in the draft cookie (wedding/rsvp/draft.py); no
session, no messages, no hidden fields and no database row (AD-1). The mount's
own view (guests/views.py for guests) resolves the actor, reads the settings,
checks the deadline and loads the members, then calls `handle_step`.

Step 1 «Hvem kommer?» (FR-12, FR-13, FR-14, FR-22, Story 2.1) and step 2
«Er alle som kommer, med hele helgen?» (FR-14, FR-70, Story 2.2) are built
here. Step 2 is one address: after «Nei» it shows a day group per coming
person at `#velg-dager`. Step 3 «Skal du/dere bo på Hardingasete?» and
step 4 «Hvilke måltider skal vi bestille?» (FR-15, FR-16, FR-32, FR-33,
FR-70, FR-73, Story 2.3) show their prices first and the household total
from `household_total` (AD-12, NFR-2); `render_total` answers the running
total's `POST <base>/sum/?steg=<slug>` with the same fragment and writes
nothing. Step 5 «Allergier og matbehov» (FR-25 to FR-28, AD-18, UX-DR21,
Story 2.4) asks each coming person for allergies and a «Ja»/«Nei» to
storing them; it is done when nobody has a conflict, a missing confirmation
or a note that is too long, and it warns, without blocking, whose
information will not be saved. Nothing is stored before send. Step 6
«Hvem blir med på fjellturen fredag?» (FR-17, Story 2.5) asks «Ja», «Nei»
or «Kanskje» of each coming person present on Friday. The check page (FR-21,
FR-28, UX-DR23, Story 2.5) shows the answer from `check_parts`
(wedding/rsvp/summary.py) with an «Endre» link per part; a step opened with
`?fra=se-over` returns to the check page on «Fortsett» (`_continue_url`).
«Send svaret» (FR-74, AD-3, AD-9, Story 2.6a) posts `action=send` to the
check page, which calls `wedding.services.answers.send_answer`, deletes the
draft and redirects (303) to the sent page `<base>/sendt/`; that is the only
database write the form makes. Story 2.6b: the same send stores each
person's allergies only with their «Ja» and records each consent answer
(FR-26, FR-29, AD-18). Story 2.6c (AD-7, AD-9, AD-18, AD-20, NFR-1,
UX-DR52): the check page's form carries a one-time submission id
(`innsending`) and the total it showed (`sum`) as hidden fields; neither is an
answer. A repeated id lands on the sent page and writes nothing, also when
the draft is already gone. A send refused because the answer changed
meanwhile, the total changed or the consent text changed, or a send the
database fails, redirects (303) back to the check page with `?sending=<reason>`
and a focused notice; the draft is kept (after a changed answer or consent
text it loses its consent answers). Step 5 records the consent-text version
it showed (`cv`).
A later step opens only when every applicable step before it is done (`first_unfinished`).
Every draft write runs `normalise_answer` (FR-75), so a person who stops
coming loses their days, stay, meals and allergy answers, steps 2, 3 and 5
stay done only while their answers are complete, and a change in who is there on which days
reopens the steps after step 2.

Story 2.9 (FR-78, AD-8, UX-DR26): a guest who comes back in a new browser
session (no `rsvp_visit` cookie) with a usable draft gets the Draft offer
«Vil du fortsette der du slapp?» on any form address instead of the step.
«Ja, fortsett» (`action=resume`) goes to the first unfinished step, or the
check page; «Nei, begynn på nytt» (`action=restart`) deletes the draft and
goes to step 1. Both, and every POST to a step, set `rsvp_visit`, which
holds no answer. A draft whose household changed is cleaned by `read_draft`
and opens at step 1.
"""

# ruff: noqa: F401
import logging
import uuid
from dataclasses import replace
from datetime import datetime

from django.db import DatabaseError, IntegrityError
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.utils import dateformat, timezone

from wedding.actors import Actor, AdminActor, GuestActor
from wedding.models import Household
from wedding.rsvp.change import opened_at, posted_revision, seeded_draft
from wedding.rsvp.conflict import NOT_SENT, Notice, conflict_notice
from wedding.rsvp.draft import (
    Draft,
    delete_draft,
    has_visit,
    mark_visit,
    read_draft,
    write_draft,
)
from wedding.rsvp.field_context import (
    _allergy_problems,
    allergy_fields,
    days_fields,
    hike_fields,
    meal_groups,
    meals_fields,
    overnight_fields,
    who_fields,
)
from wedding.rsvp.forms import (
    AllergiesForm,
    DaysForm,
    HikeForm,
    MealsForm,
    OvernightForm,
    WhoIsComingForm,
    posted_respondent,
)
from wedding.rsvp.steps import CHECK, CHECK_SLUG, KEY_BY_SLUG, STEPS, FormMount
from wedding.rsvp.summary import FROM_QUERY, check_parts
from wedding.rules.answer import Answer, normalise_answer, present_days
from wedding.rules.days import (
    day_error,
    joins_hike,
)
from wedding.rules.form_steps import (
    first_unfinished,
    form_steps,
    next_step,
    previous_step,
    step_position,
)
from wedding.rules.households import speaks_to_one
from wedding.rules.money import household_total
from wedding.selectors import sent_answer, submitted
from wedding.services.answers import send_answer
from wedding.services.consent import CONSENT_TEXT_VERSION
from wedding.services.exceptions import (
    ConsentTextChanged,
    NotAllowed,
    RevisionConflict,
    TotalChanged,
)

STEP_TEMPLATE = "rsvp/step.html"
# UX-DR18: the forward button's label; round five 2a (Rikke, 2026-12-09): on the
# last step before the check page it says where it goes.
CONTINUE = "Fortsett"
CONTINUE_TO_CHECK = "Se over svarene"
# Round five 2a: the steps with a pop-up (rsvp/includes/info-dialogs.html): the
# programme, Praktisk's Hardingasete part and the privacy text.
INFO_DIALOG_STEPS = frozenset({"days", "overnight", "allergies"})
OFFER_TEMPLATE = "rsvp/draft_offer.html"
# FR-78, UX-DR26 (Story 2.9): the Draft offer's two answers.
RESUME = "resume"
RESTART = "restart"
CHECK_TEMPLATE = "rsvp/check.html"
TOTAL_TEMPLATE = "rsvp/includes/total.html"
SWITCH = "switch"
# FR-22: the query that asks a step to show its errors after an invalid «Fortsett».
ERRORS_QUERY = "feil"
# AD-7, Story 2.2: where step 2's day groups start, after «Nei».
DAY_GROUPS_ANCHOR = "velg-dager"
# FR-75, AD-7 (Story 2.3): the steps whose questions follow from who is there
# on which days, so a change in that sends the guest through them again.
REOPENED_ON_CHANGE = ("overnight", "meals", "allergies", "hike")
# FR-33, AD-7: the steps with prices, which show the running total.
PAID_STEPS = ("overnight", "meals")
Members = list[tuple[int, str]]
Prices = dict[str, int]
# AD-20, AD-7 (Story 2.6c): the check page form's hidden one-time submission
# id and the total it showed.
SUBMISSION_FIELD = "innsending"
TOTAL_FIELD = "sum"
# UX-DR52 (Story 2.6c): the query that brings a refused or failed send back
# to the check page, and its reasons.
SENDING_QUERY = "sending"
SEND_FAILED = "feilet"
SEND_CHANGED = "endret"
SEND_TOTAL = "sum"
SEND_CONSENT = "samtykke"
TRY_AGAIN = " Ingenting er tapt: alt du fylte ut, står her fortsatt. Prøv igjen med «Send svaret»."

logger = logging.getLogger(__name__)


def _member_ids(members: Members) -> set[int]:
    """AD-8: the household's guest ids, the only ids a draft or a POST may name."""
    return {guest_id for guest_id, _ in members}


def _owner(actor: Actor, members: Members) -> int:
    """FR-12: the default respondent, the link's owner (the first member without one)."""
    if isinstance(actor, GuestActor):
        return actor.guest.id
    return members[0][0]


def _attendance(draft: Draft, members: Members) -> dict[int, bool]:
    """FR-13: each member's «Kommer»; a member the draft does not know (added after
    step 1) counts as coming, as everyone does before step 1."""
    return {guest_id: draft.att.get(guest_id, True) for guest_id, _ in members}


def _coming(draft: Draft, members: Members) -> Members:
    """FR-14: the coming members as (id, name), in household order."""
    attendance = _attendance(draft, members)
    return [(guest_id, name) for guest_id, name in members if attendance[guest_id]]


def _steps(draft: Draft | None, members: Members) -> tuple[str, ...]:
    """UX-DR19, FR-17: the applicable steps; all of them until step 1 is completed.

    After «Nei» on step 2 each member counts with their chosen days; an
    unchosen or refused set, or no «Nei», counts as the whole weekend.
    """
    if draft is None or "who" not in draft.done:
        return form_steps(None)
    attendance = _attendance(draft, members)
    days = [draft.days.get(guest_id) for guest_id, _ in members] if draft.whole is False else None
    return form_steps([attendance[guest_id] for guest_id, _ in members], days)


def _answer(draft: Draft, members: Members) -> Answer:
    """AD-2: the draft's answer as the rules take it, with every member's attendance."""
    return Answer(
        _attendance(draft, members),
        draft.whole,
        draft.days,
        draft.night,
        draft.meals,
        draft.alg,
        draft.cons,
        frozenset(draft.conf),
        draft.hike,
    )


def _present(draft: Draft | None, members: Members) -> dict | None:
    """FR-75, UX-DR19: who is there on which days, or None before step 1 is completed."""
    if draft is None or "who" not in draft.done:
        return None
    return present_days(_answer(draft, members))


def _total(draft: Draft, members: Members, prices: Prices) -> int:
    """FR-33, AD-12, NFR-2: the household total of the draft, from `household_total`."""
    return household_total(_answer(draft, members), prices)


def _days_complete(draft: Draft, members: Members) -> bool:
    """FR-14, FR-70: step 2 is answered: «Ja», or «Nei» with an allowed set for everyone coming."""
    if draft.whole is None:
        return False
    return draft.whole or all(
        day_error(draft.days.get(guest_id, ())) is None for guest_id, _ in _coming(draft, members)
    )


def _hiking(draft: Draft, members: Members) -> Members:
    """FR-17: the coming members present on Friday as (id, name), in household order."""
    present = present_days(_answer(draft, members))
    return [
        (guest_id, name)
        for guest_id, name in members
        if guest_id in present and joins_hike(present[guest_id])
    ]


def _settled(draft: Draft, members: Members, *, couple_form: bool = False) -> Draft:
    """FR-75, AD-8: the draft as written: normalised, steps 2, 3 and 5 done only when complete.

    Runs on every draft write, so days, stays and meals never outlive their
    person's «Kommer» or the days that allowed them, a new comer or a removed
    day sends the guest back to step 2, and step 3 stays done only while
    every coming member has answered «Ja» or «Nei». Step 5 stays done only
    while no coming member has an allergy problem or a note that was too long
    (Story 2.4), so a guest «Bytt» that leaves a confirmation missing reopens
    it. The couple has no respondent confirmation and skips that guest-only
    check.
    Step 6 stays done only while every member present on Friday has a hike
    answer (Story 2.5, FR-17).
    """
    answer = normalise_answer(_answer(draft, members))
    draft.whole, draft.days = answer.whole, dict(answer.days)
    draft.night, draft.meals = dict(answer.night), dict(answer.meals)
    draft.alg, draft.cons = dict(answer.allergies), dict(answer.consent)
    draft.conf = [guest_id for guest_id in draft.conf if guest_id in answer.confirmed]
    draft.hike = dict(answer.hike)
    if "days" in draft.done and not _days_complete(draft, members):
        draft.done.remove("days")
    coming = _coming(draft, members)
    if "overnight" in draft.done and any(guest_id not in draft.night for guest_id, _ in coming):
        draft.done.remove("overnight")
    coming_ids = {guest_id for guest_id, _ in coming}
    draft.long = [guest_id for guest_id in draft.long if guest_id in coming_ids]
    if "allergies" in draft.done and (
        draft.long
        or any(
            _allergy_problems(draft, guest_id, couple_form=couple_form) for guest_id in coming_ids
        )
    ):
        draft.done.remove("allergies")
    hiking = _hiking(draft, members)
    if "hike" in draft.done and any(guest_id not in draft.hike for guest_id, _ in hiking):
        draft.done.remove("hike")
    return draft


def _merged(draft: Draft | None, actor: Actor, members: Members, household: Household) -> Draft:
    """AD-8: the existing draft, or a new one started now at the household's revision."""
    if draft is not None:
        return draft
    revision = household.revision
    return Draft.new(revision=revision, respondent=_owner(actor, members), now=timezone.now())


def _from_check(request: HttpRequest) -> bool:
    """UX-DR23, AD-7: whether the step was opened from the check page's «Endre» link."""
    return request.GET.get(FROM_QUERY) == CHECK_SLUG


def _keep_from(request: HttpRequest, url: str, query: str = "") -> str:
    """UX-DR23: `url` with `query` and, when the step came from the check page, `fra`.

    A `#fragment` in `url` stays last.
    """
    path, hash_mark, fragment = url.partition("#")
    back = f"{FROM_QUERY}={CHECK_SLUG}" if _from_check(request) else ""
    if parts := [part for part in (query, back) if part]:
        path = f"{path}?{'&'.join(parts)}"
    return f"{path}{hash_mark}{fragment}"


def _gate_url(request: HttpRequest, mount: FormMount, key: str | None) -> str:
    """AD-7, UX-DR23: a gate redirect to step `key`, keeping `fra`; the check page never gets it."""
    url = mount.url(key)
    return url if key is None else _keep_from(request, url)


def _error_url(request: HttpRequest, url: str) -> str:
    """FR-22, UX-DR23: a step's error address `?feil=1`, keeping `fra`."""
    return _keep_from(request, url, f"{ERRORS_QUERY}=1")


def _continue_url(
    request: HttpRequest, mount: FormMount, members: Members, draft: Draft, step: str
) -> str:
    """AD-7, UX-DR23: where a valid «Fortsett» on `step` goes.

    The next applicable step; from the check page (`?fra=se-over`), the first
    unfinished step, or the check page when every step is done. A change that
    reopens later steps (`REOPENED_ON_CHANGE`, cleared after this) is caught
    by the check page's own gate.
    """
    steps = _steps(draft, members)
    if _from_check(request):
        return mount.url(first_unfinished(steps, draft.done, None))
    return mount.url(next_step(steps, step))


def _see_other(url: str) -> HttpResponse:
    """FR-22, AD-7: 303 See Other to a step's error page, so its GET never resubmits."""
    response = HttpResponseRedirect(url)
    response.status_code = 303
    return response


def _back_url(request: HttpRequest, mount: FormMount, previous: str | None) -> str:
    """UX-DR18, UX-DR23: «Tilbake»: the check page when opened from it, else the step before."""
    if _from_check(request):
        return mount.url(CHECK)
    return mount.exit_url if previous is None else mount.url(previous)


def _render_step(
    request: HttpRequest,
    *,
    key: str,
    steps: tuple[str, ...],
    mount: FormMount,
    members: Members,
    respondent: int,
    page_context: dict[str, object],
    fields: dict[str, object] | None = None,
    errors: list[dict[str, str]] | None = None,
    total: int | None = None,
    csrf_failed: bool = False,
    status: int = 200,
) -> HttpResponse:
    """FR-12, FR-14, FR-22, FR-33, UX-DR16, UX-DR18, UX-DR19: one step's page.

    The question from the registry as the `h1` (in the «du» form for a
    household of one where the step has one, UX-DR51), the progress line, the
    respondent line and «Tilbake». `fields` is the step's own context
    (`who_fields`, `days_fields`, `overnight_fields`, `meals_fields`,
    `allergy_fields`, `hike_fields`), shown through the registry's
    `fields_template`; with fields, the page also has «Fortsett», which reads
    «Se over svarene» on the last step before the check page (`continue_label`,
    round five 2a). `errors`
    are the error summary's links. `total`, on the paid steps, is the
    household total from `household_total`, shown with the running total's
    address.
    """
    number, count = step_position(steps, key)
    step = STEPS[key]
    previous = previous_step(steps, key)
    info_dialog = _has_info_dialog(key, fields, page_context)
    context = (
        page_context
        | (fields or {})
        | {
            "key": key,
            "has_fields": fields is not None,
            "fields_template": step.fields_template if fields is not None else "",
            "total": total,
            "total_url": mount.total_url(key) if total is not None else "",
            "heading": step.heading(speaks_to_one(len(members))),
            # Never on step 1: ticking «Kommer» there leads on to the days.
            "continue_label": CONTINUE_TO_CHECK
            if key != "who" and next_step(steps, key) is None
            else CONTINUE,
            "info_dialog": info_dialog,
            "progress": f"Steg {number} av {count}: {step.name}",
            "respondent_id": respondent,
            "respondent_name": "Rikke og Valdemar"
            if page_context.get("couple_form")
            else dict(members)[respondent],
            "show_respondent_switch": not page_context.get("couple_form", False),
            "members": [{"id": guest_id, "name": name} for guest_id, name in members],
            "back_url": _back_url(request, mount, previous),
            "back_to_invitation": previous is None and not _from_check(request),
            "errors": errors or [],
            "csrf_failed": csrf_failed,
        }
    )
    return render(request, STEP_TEMPLATE, context, status=status)


def _has_info_dialog(key: str, fields: dict | None, page_context: dict) -> bool:
    """Round five 2a: whether the step gets its pop-up (rsvp/includes/info-dialogs.html).

    Only on the guest mount (`code`: the pop-ups' fallback links need it) and only
    when the step's button is rendered: the privacy button needs `privacy_step_url`,
    which the CSRF-failure page has not got.
    """
    if fields is None or "code" not in page_context or key not in INFO_DIALOG_STEPS:
        return False
    return key != "allergies" or bool(page_context.get("privacy_step_url"))
