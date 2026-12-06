"""Step routing, draft updates, CSRF recovery, and running totals for the RSVP form."""

from wedding.actors import GuestActor
from wedding.rsvp.steps import return_slug
from wedding.rsvp.views.common import (
    CHECK,
    CONSENT_TEXT_VERSION,
    DAY_GROUPS_ANCHOR,
    ERRORS_QUERY,
    KEY_BY_SLUG,
    PAID_STEPS,
    REOPENED_ON_CHANGE,
    RESTART,
    RESUME,
    SWITCH,
    TOTAL_TEMPLATE,
    Actor,
    AllergiesForm,
    DaysForm,
    Draft,
    FormMount,
    HikeForm,
    Household,
    HttpRequest,
    HttpResponse,
    HttpResponseRedirect,
    MealsForm,
    Members,
    OvernightForm,
    Prices,
    WhoIsComingForm,
    _answer,
    _back_url,
    _coming,
    _continue_url,
    _error_url,
    _gate_url,
    _hiking,
    _keep_from,
    _member_ids,
    _merged,
    _owner,
    _present,
    _render_step,
    _see_other,
    _settled,
    _steps,
    _total,
    allergy_fields,
    days_fields,
    delete_draft,
    first_unfinished,
    has_visit,
    hike_fields,
    mark_visit,
    meal_groups,
    meals_fields,
    next_step,
    opened_at,
    overnight_fields,
    posted_respondent,
    posted_revision,
    present_days,
    previous_step,
    read_draft,
    render,
    replace,
    seeded_draft,
    submitted,
    timezone,
    who_fields,
    write_draft,
)
from wedding.rsvp.views.draft_offer import _answer_offer, _render_offer
from wedding.rsvp.views.send import _render_check, _send, _submission
from wedding.rsvp.withdrawal import clear_withdrawn_allergies
from wedding.selectors import withdrawn_guest_ids_since


def _switch_respondent(request: HttpRequest, draft: Draft, members: Members) -> Draft:
    """FR-12, UX-DR18: the posted respondent replaces the current one when they are a member."""
    respondent = posted_respondent(request.POST, _member_ids(members))
    if respondent is not None:
        draft.resp = respondent
    return draft


def _switched(request: HttpRequest, draft: Draft, members: Members) -> Draft:
    """FR-12, UX-DR18: «Velg» in «Bytt» on step 1.

    The posted respondent replaces the current one when they are a member;
    every valid posted attendance is kept in the draft without validating the
    rest and without marking the step done, so nothing typed is lost.
    """
    draft = _switch_respondent(request, draft, members)
    posted = WhoIsComingForm(members, data=request.POST).posted_attendance()
    draft.att = draft.att | posted
    return draft


def _who_is_coming(
    request: HttpRequest,
    *,
    actor: Actor,
    household: Household,
    mount: FormMount,
    members: Members,
    draft: Draft | None,
    page_context: dict,
) -> tuple[HttpResponse, Draft | None]:
    """FR-12, FR-13, FR-14, FR-22: step 1. The response and the draft to write, if any."""
    respondent = draft.resp if draft is not None else _owner(actor, members)
    if request.method != "POST":
        checked = draft.att if draft is not None else {}
        fields, errors = who_fields(members, checked, ERRORS_QUERY in request.GET)
        response = _render_step(
            request,
            key="who",
            steps=_steps(draft, members),
            mount=mount,
            members=members,
            respondent=respondent,
            page_context=page_context,
            fields=fields,
            errors=errors,
        )
        return response, None
    if request.POST.get("action") == SWITCH:
        new = _switched(request, _merged(draft, actor, members, household), members)
        return HttpResponseRedirect(_keep_from(request, mount.url("who"))), new
    form = WhoIsComingForm(members, data=request.POST)
    if not form.is_valid():
        # FR-22, AD-7: POST-redirect-GET for errors too, so Back to the error
        # page never asks to resubmit. The valid choices and respondent are kept
        # in the draft, step 1 stays not done, and the GET shows the errors.
        new = _switched(request, _merged(draft, actor, members, household), members)
        return _see_other(_error_url(request, mount.url("who"))), new
    new = _switch_respondent(request, _merged(draft, actor, members, household), members)
    new.att = form.attendance()
    if "who" not in new.done:
        new.done.append("who")
    new = _settled(new, members, couple_form=page_context.get("couple_form", False))
    return HttpResponseRedirect(_continue_url(request, mount, members, new, "who")), new


def _days_switched(request: HttpRequest, draft: Draft, members: Members) -> Draft:
    """FR-12, FR-14, UX-DR18: «Velg» in «Bytt» on step 2.

    Keeps the posted respondent, the posted «Ja»/«Nei» and, when the day
    groups were on the page, the valid posted days, without validating them.
    """
    draft = _switch_respondent(request, draft, members)
    form = DaysForm(_coming(draft, members), data=request.POST)
    groups_shown = form.groups_shown()
    posted_whole = form.posted_whole()
    if posted_whole is not None:
        draft.whole = posted_whole
    if groups_shown:
        draft.days = form.posted_days()
    return draft


def _which_days(
    request: HttpRequest,
    *,
    mount: FormMount,
    members: Members,
    draft: Draft,
    steps: tuple[str, ...],
    page_context: dict,
) -> tuple[HttpResponse, Draft | None]:
    """FR-14, FR-22, FR-70, UX-DR16, UX-DR19: step 2. The response and the draft to write.

    GET shows the question, the three days and «Ja»/«Nei», and the day groups
    once «Nei» is saved. «Ja» completes the step. «Nei» without day groups on
    the page (no `day_groups` marker, even when autosave already saved «Nei»)
    saves «Nei» and reveals them at `#velg-dager` (not an error).
    «Nei» with days completes the step when every coming person's set is
    allowed; otherwise the posted days are saved and `?feil=1` shows the
    errors, computed from the draft (PRG, as on step 1).
    """
    url = mount.url("days")
    coming = _coming(draft, members)
    if request.method != "POST":
        fields, errors = days_fields(
            coming,
            whole=draft.whole,
            days=draft.days,
            show_groups=draft.whole is False,
            show_errors=ERRORS_QUERY in request.GET,
        )
        response = _render_step(
            request,
            key="days",
            steps=steps,
            mount=mount,
            members=members,
            respondent=draft.resp,
            page_context=page_context,
            fields=fields,
            errors=errors,
        )
        return response, None
    if request.POST.get("action") == SWITCH:
        return HttpResponseRedirect(_keep_from(request, url)), _days_switched(
            request, draft, members
        )
    form = DaysForm(coming, data=request.POST)
    whole = form.posted_whole()
    new = _switch_respondent(request, draft, members)
    if whole is None:
        return _see_other(_error_url(request, url)), new
    if whole is False and not form.groups_shown():
        new.whole, new.days = False, {}
        return HttpResponseRedirect(_keep_from(request, f"{url}#{DAY_GROUPS_ANCHOR}")), new
    new.whole = whole
    new.days = {} if whole else form.posted_days()
    if "days" not in new.done:
        new.done.append("days")
    new = _settled(new, members, couple_form=page_context.get("couple_form", False))
    if "days" not in new.done:
        return _see_other(_error_url(request, url)), new
    return HttpResponseRedirect(_continue_url(request, mount, members, new, "days")), new


def _with_posted(request: HttpRequest, draft: Draft, members: Members, step: str) -> Draft:
    """FR-15 to FR-17: a copy of `draft` with paid or hike choices merged in.

    Nothing is validated: on step 3 each coming member's posted «Ja» or «Nei»
    replaces theirs (a «Ja» their days do not allow is removed when the draft
    is normalised, FR-70); on step 4 each member shown a meal group gets
    exactly the offered meals that were ticked; on step 6 each member present
    on Friday gets their posted hike answer. The running total and the CSRF
    re-render can use the copy without changing the draft itself.
    """
    coming = _coming(draft, members)
    if step == "hike":
        posted = HikeForm(_hiking(draft, members), data=request.POST).posted_hike()
        return replace(draft, done=list(draft.done), hike=draft.hike | posted)
    if step == "overnight":
        posted = OvernightForm(coming, data=request.POST).posted_night()
        return replace(draft, done=list(draft.done), night=draft.night | posted)
    shown = meal_groups(coming, present_days(_answer(draft, members)))
    posted = MealsForm(shown, data=request.POST).posted_meals()
    kept = {guest_id: meals for guest_id, meals in draft.meals.items() if guest_id not in posted}
    chosen = {guest_id: meals for guest_id, meals in posted.items() if meals}
    return replace(draft, done=list(draft.done), meals=kept | chosen)


def _posted_allergies(
    request: HttpRequest,
    draft: Draft,
    members: Members,
    household: Household,
    *,
    keep_long: bool = False,
) -> Draft:
    """Merge the posted people except where consent was withdrawn after this form opened.

    Browser tabs share a cookie. A more recent cookie cannot establish that an older
    open form recorded fresh consent. Keep safe existing entries for those people.
    Without a valid form revision, accept only fields for people without a withdrawal.
    """
    revision = posted_revision(request.POST)
    if revision is None or revision > household.revision:
        revision = -1
    ignored = (
        withdrawn_guest_ids_since(household, revision) if revision < household.revision else set()
    )
    editable = [member for member in _coming(draft, members) if member[0] not in ignored]
    form = AllergiesForm(editable, data=request.POST)
    posted = posted_respondent(request.POST, _member_ids(members))
    respondent = draft.resp if posted is None else posted
    ids = {guest_id for guest_id, _ in editable}
    alg = {guest_id: entry for guest_id, entry in draft.alg.items() if guest_id not in ids}
    cons = {guest_id: given for guest_id, given in draft.cons.items() if guest_id not in ids}
    conf = [guest_id for guest_id in draft.conf if guest_id not in ids]
    return replace(
        draft,
        done=list(draft.done),
        alg=alg | form.posted_entries(None if keep_long else draft.alg),
        cons=cons | form.posted_consent(),
        conf=conf + form.posted_confirmed(respondent),
        long=[guest_id for guest_id in draft.long if guest_id in ignored] + form.long_notes(),
    )


def _paid_step(
    request: HttpRequest,
    *,
    step: str,
    mount: FormMount,
    members: Members,
    draft: Draft,
    steps: tuple[str, ...],
    prices: Prices,
    page_context: dict,
) -> tuple[HttpResponse, Draft | None]:
    """FR-15, FR-16, FR-22, FR-32, FR-33, FR-70, FR-73: step 3 or 4. The response and the draft.

    GET shows the prices before any choice, a group per coming member (on
    step 4 only those offered a meal) and the household total. «Fortsett»
    saves the valid posted choices; step 3 is done when every coming member
    has «Ja» or «Nei» and no «Ja» was refused, otherwise `?feil=1` shows the
    errors, computed from the draft (PRG). Step 4 has no error: no meal is a
    fine answer. «Velg» keeps the posted choices without marking the step done.
    """
    url = mount.url(step)
    if request.method != "POST":
        coming = _coming(draft, members)
        present = present_days(_answer(draft, members))
        if step == "overnight":
            fields, errors = overnight_fields(
                coming,
                present=present,
                night=draft.night,
                prices=prices,
                show_errors=ERRORS_QUERY in request.GET,
            )
        else:
            fields = meals_fields(coming, present=present, meals=draft.meals, prices=prices)
            errors = []
        response = _render_step(
            request,
            key=step,
            steps=steps,
            mount=mount,
            members=members,
            respondent=draft.resp,
            page_context=page_context,
            fields=fields,
            errors=errors,
            total=_total(draft, members, prices),
        )
        return response, None
    new = _switch_respondent(request, _with_posted(request, draft, members, step), members)
    if request.POST.get("action") == SWITCH:
        return HttpResponseRedirect(_keep_from(request, url)), new
    if step not in new.done:
        new.done.append(step)
    new = _settled(new, members, couple_form=page_context.get("couple_form", False))
    if step not in new.done:
        return _see_other(_error_url(request, url)), new
    return HttpResponseRedirect(_continue_url(request, mount, members, new, step)), new


def _allergies_step(
    request: HttpRequest,
    *,
    household: Household,
    mount: FormMount,
    members: Members,
    draft: Draft,
    steps: tuple[str, ...],
    page_context: dict,
) -> tuple[HttpResponse, Draft | None]:
    """FR-22, FR-25 to FR-28, AD-8, UX-DR21: step 5. The response and the draft.

    GET shows the consent text, a group per coming person and, when someone
    has information but no «Ja», the FR-28 warning; with `?feil=1` the
    errors, computed from the draft. «Fortsett» saves everything posted
    (a note that is too long is not kept) and is done when nobody has a
    problem; otherwise PRG to `?feil=1`. Missing consent never blocks.
    «Velg» keeps the posted values without validating them.
    """
    url = mount.url("allergies")
    if request.method != "POST":
        fields, errors = allergy_fields(
            _coming(draft, members),
            respondent=draft.resp,
            draft=draft,
            show_errors=ERRORS_QUERY in request.GET,
            couple_form=page_context.get("couple_form", False),
        )
        response = _render_step(
            request,
            key="allergies",
            steps=steps,
            mount=mount,
            members=members,
            respondent=draft.resp,
            page_context=page_context,
            fields=fields,
            errors=errors,
        )
        return response, None
    new = _switch_respondent(
        request, _posted_allergies(request, draft, members, household), members
    )
    # AD-18 (Story 2.6c): the consent text this step showed, checked at send.
    new.cv = CONSENT_TEXT_VERSION
    if request.POST.get("action") == SWITCH:
        return HttpResponseRedirect(_keep_from(request, url)), new
    if "allergies" not in new.done:
        new.done.append("allergies")
    new = _settled(new, members, couple_form=page_context.get("couple_form", False))
    if "allergies" not in new.done:
        return _see_other(_error_url(request, url)), new
    return HttpResponseRedirect(_continue_url(request, mount, members, new, "allergies")), new


def _hike_step(
    request: HttpRequest,
    *,
    mount: FormMount,
    members: Members,
    draft: Draft,
    steps: tuple[str, ...],
    page_context: dict,
) -> tuple[HttpResponse, Draft | None]:
    """FR-17, FR-22: step 6. The response and the draft.

    GET shows a «Ja»/«Nei»/«Kanskje» group per coming member present on
    Friday, nothing checked until chosen; with `?feil=1` the errors, computed
    from the draft. «Fortsett» saves the valid posted answers and is done when
    everyone asked has one; otherwise PRG to `?feil=1`. «Velg» keeps the
    posted answers without validating them.
    """
    url = mount.url("hike")
    if request.method != "POST":
        fields, errors = hike_fields(
            _hiking(draft, members), hike=draft.hike, show_errors=ERRORS_QUERY in request.GET
        )
        response = _render_step(
            request,
            key="hike",
            steps=steps,
            mount=mount,
            members=members,
            respondent=draft.resp,
            page_context=page_context,
            fields=fields,
            errors=errors,
        )
        return response, None
    new = _switch_respondent(request, _with_posted(request, draft, members, "hike"), members)
    if request.POST.get("action") == SWITCH:
        return HttpResponseRedirect(_keep_from(request, url)), new
    if "hike" not in new.done:
        new.done.append("hike")
    new = _settled(new, members, couple_form=page_context.get("couple_form", False))
    if "hike" not in new.done:
        return _see_other(_error_url(request, url)), new
    return HttpResponseRedirect(_continue_url(request, mount, members, new, "hike")), new


def _later_step(
    request: HttpRequest,
    *,
    actor: Actor,
    household: Household,
    step: str,
    mount: FormMount,
    members: Members,
    draft: Draft | None,
    prices: Prices,
    page_context: dict,
) -> tuple[HttpResponse, Draft | None]:
    """AD-7, UX-DR19: steps 2 to 6 or the check page.

    Before step 1 is completed it sends the guest to step 1, a step that does
    not apply to the answers sends them on to the next one that does, and a
    step with an applicable step before it not done sends them to that one.
    A POST with `action=send` to the check page sends the answer through
    `send_answer` (FR-74, AD-3, Story 2.6a), deletes the draft and redirects
    (303) to the sent page; a member missing from the draft's attendance
    sends the guest to step 1 instead (303), before the gate. `DeadlinePassed` is left to the
    mount's view (FR-41). Any other POST to the check page redirects (303)
    back to it and writes nothing. Story 2.6c (AD-20, NFR-1): a send whose
    submission id was already written for this household lands on the sent
    page before any other gate, so a late second tap after the draft was
    deleted still shows the receipt; `_send` maps the refusals.
    """
    sending = step == CHECK and request.method == "POST" and request.POST.get("action") == "send"
    if sending:
        submission = _submission(request)
        if submission is not None and submitted(household, submission):
            response = _see_other(mount.sent_url())
            delete_draft(response, mount)
            return response, None
    if draft is None or "who" not in draft.done:
        # AD-8, Story 4.1: a send with no draft goes to step 1 as a 303, writing nothing.
        return (_see_other if sending else HttpResponseRedirect)(mount.url("who")), None
    if sending and any(guest_id not in draft.att for guest_id, _ in members):
        # FR-13, AD-9: a member added after step 1 has no «Kommer»; ask it first.
        return _see_other(mount.url("who")), None
    # FR-75, AD-7: the stored `done` is not trusted on its own; a member added
    # after step 2 has no days, so step 2 is not done for the gate.
    draft = _settled(draft, members, couple_form=page_context.get("couple_form", False))
    steps = _steps(draft, members)
    if step != CHECK and step not in steps:
        return HttpResponseRedirect(_gate_url(request, mount, next_step(steps, step))), None
    unfinished = first_unfinished(steps, draft.done, None if step == CHECK else step)
    if unfinished is not None:
        return HttpResponseRedirect(_gate_url(request, mount, unfinished)), None
    if step == "days":
        return _which_days(
            request,
            mount=mount,
            members=members,
            draft=draft,
            steps=steps,
            page_context=page_context,
        )
    if step in PAID_STEPS:
        return _paid_step(
            request,
            step=step,
            mount=mount,
            members=members,
            draft=draft,
            steps=steps,
            prices=prices,
            page_context=page_context,
        )
    if step == "allergies":
        return _allergies_step(
            request,
            household=household,
            mount=mount,
            members=members,
            draft=draft,
            steps=steps,
            page_context=page_context,
        )
    if step == "hike":
        return _hike_step(
            request,
            mount=mount,
            members=members,
            draft=draft,
            steps=steps,
            page_context=page_context,
        )
    if request.method == "POST":
        if request.POST.get("action") != "send":
            return _see_other(mount.url(CHECK)), None
        return _send(
            request, actor=actor, household=household, mount=mount, members=members, draft=draft
        )
    response = _render_check(
        request,
        actor=actor,
        steps=steps,
        mount=mount,
        members=members,
        draft=draft,
        prices=prices,
        page_context=page_context,
        household=household,
    )
    return response, None


def handle_step(
    request: HttpRequest,
    *,
    actor: Actor,
    household: Household,
    mount: FormMount,
    members: Members,
    step: str,
    prices: Prices,
    page_context: dict[str, object],
    answered: bool = False,
) -> HttpResponse:
    """AD-7, AD-8, FR-75: GET or POST one step (a key of `STEPS`, or `CHECK`) of the form.

    Reads the draft cookie, answers the step, and writes the draft on
    «Fortsett» (valid or not), «Velg» and the Story 7.3 exits below, always
    normalised. When the write
    changes who is there on which days (`present_days`), by step 1, step 2 or
    «Velg», the steps after step 2 are no longer done, so the guest goes
    through the questions that now ask more. `prices` are `form_prices` of the
    settings. A broken draft is deleted and the form starts empty. The
    database is written only by «Send svaret» on the check page, through
    `send_answer` (Story 2.6a).

    Story 7.3: on a guest mount, «Tilbake», «Gå uten å sende», autosave and
    «Personvern» (`action=privacy`, from any step or the check page) save the
    step unvalidated; «Personvern» then goes (303) to the privacy page with
    `steg` (and `fra`), so its back link returns here. The check page saves nothing.

    Story 4.1 (FR-37, AD-8): an `answered` household without a cookie draft
    works on `seeded_draft` (in memory, never offered or written by a GET); a
    send needs a real cookie draft. Story 4.2 follow-up (DW-87): every step
    with a draft, seeded or from the cookie, renders `revisjon` = `draft.rev`.
    """
    draft, broken, changed = read_draft(request, _member_ids(members), _owner(actor, members))
    page_context = page_context | {"has_pending_draft": bool(draft and draft.att)}
    if draft is not None and draft.rev < household.revision:
        draft = clear_withdrawn_allergies(draft, household)
    if request.method == "POST" and request.POST.get("action") in (RESUME, RESTART):
        response = _answer_offer(
            request,
            mount=mount,
            members=members,
            draft=draft,
            couple_form=page_context.get("couple_form", False),
        )
        if broken:
            delete_draft(response, mount)
        return response
    if draft is not None and request.method in ("GET", "HEAD") and not has_visit(request):
        return _render_offer(
            request, draft=draft, page_context=page_context | {"household_changed": changed}
        )
    sending = request.method == "POST" and request.POST.get("action") == "send"
    if draft is None and answered and not (sending and step == CHECK):
        seed = seeded_draft(
            household,
            members,
            _owner(actor, members),
            timezone.now(),
            preserve_consent=page_context.get("couple_form", False),
        )
        draft = opened_at(seed, posted_revision(request.POST), seed.rev)
        if page_context.get("couple_form"):
            # Consent is read-only: a stale opening still shows its current stored state.
            draft = replace(draft, cons=dict(seed.cons), conf=[])
        draft = _settled(draft, members, couple_form=page_context.get("couple_form", False))
    if draft is not None:
        # FR-38, DW-87: every step with a draft carries the revision it was opened at,
        # so a POST that has lost the cookie starts there and not at the newest revision.
        page_context = page_context | {"opened_revision": draft.rev}
    before = _present(draft, members)
    arguments = {"mount": mount, "members": members, "draft": draft, "page_context": page_context}
    exit_url = page_context.get("exit_url")
    action = request.POST.get("action") if request.method == "POST" else None
    autosave = action == "autosave" and step in ("who", "days", "overnight", "meals", "hike")
    if action == "autosave" and (not exit_url or not autosave):
        return HttpResponse(status=400)
    # Story 7.3: «Personvern» (the consent block or the footer) keeps the step unvalidated.
    privacy_url = page_context.get("privacy_step_url") if action == "privacy" else None
    if exit_url and (action in ("back", "leave") or autosave or privacy_url):
        target = exit_url
        if privacy_url:
            target = _keep_from(request, privacy_url, query=f"steg={return_slug(step)}")
        elif action == "back":
            steps = _steps(draft, members) if draft is not None else ("who",)
            if step in steps:
                target = _back_url(request, mount, previous_step(steps, step))
        response = HttpResponse(status=204) if autosave else _see_other(target)
        if step == "who":
            original = _merged(draft, actor, members, household)
            new = _switched(request, replace(original), members)
        elif draft is not None and step == "days":
            original = draft
            new = _days_switched(request, replace(draft), members)
        elif draft is not None and step in ("overnight", "meals", "hike"):
            original = draft
            new = _switch_respondent(request, _with_posted(request, draft, members, step), members)
        elif draft is not None and step == "allergies":
            original = draft
            new = _switch_respondent(
                request, _posted_allergies(request, draft, members, household), members
            )
            new.cv = CONSENT_TEXT_VERSION
        else:
            original = new = None
        if new == original:
            new = None
    elif step == "who":
        response, new = _who_is_coming(request, actor=actor, household=household, **arguments)
    else:
        response, new = _later_step(
            request, actor=actor, household=household, step=step, prices=prices, **arguments
        )
    if new is not None:
        new = _settled(new, members, couple_form=page_context.get("couple_form", False))
        if _present(new, members) != before:
            new.done = [key for key in new.done if key not in REOPENED_ON_CHANGE]
        write_draft(response, new, mount)
    elif broken:
        delete_draft(response, mount)
    if request.method == "POST":
        mark_visit(response, mount)
    return response


def render_after_csrf_failure(
    request: HttpRequest,
    *,
    actor: Actor,
    mount: FormMount,
    members: Members,
    step: str,
    prices: Prices,
    page_context: dict[str, object],
) -> HttpResponse | None:
    """UX-DR52: a step POSTed without a valid CSRF token, shown again with status 403.

    The posted valid choices stay checked, with no field errors, and a focused
    error notice at the top says what happened and to try again; the page has
    a fresh token. On step 2 the posted «Ja»/«Nei» and days are kept, and the
    day groups show when «Nei» is posted or saved. On steps 3 and 4 the posted
    choices are merged into the saved ones, and the total is that of the
    merged answer (FR-33). On step 5 the posted ticks, notes, consent and
    confirmations are shown, the confirmation following the posted
    respondent. On step 6 the posted hike answers are shown. The check page
    (Story 2.6a), when every applicable step is done, is shown again with
    the same notice. No draft is written, and a broken one is deleted.
    None when the step is not one the guest could have posted from (the
    caller then shows the generic page).
    """
    draft, broken, _ = read_draft(request, _member_ids(members), _owner(actor, members))
    posted = posted_respondent(request.POST, _member_ids(members))
    steps = _steps(draft, members)
    if draft is not None:
        # FR-38, DW-87: a cookie draft's revision, as on every step rendered from it.
        page_context = page_context | {"opened_revision": draft.rev}
    elif (opened := posted_revision(request.POST)) is not None:
        # FR-38: a seeded form keeps the revision it was opened at when it is shown again.
        page_context = page_context | {"opened_revision": opened}
    fields = None
    total = None
    if step == "who":
        saved = draft.att if draft is not None else {}
        checked = saved | WhoIsComingForm(members, data=request.POST).posted_attendance()
        fields, _ = who_fields(members, checked, show_errors=False)
    elif step == CHECK:
        if draft is None or "who" not in draft.done:
            return None
        draft = _settled(draft, members, couple_form=page_context.get("couple_form", False))
        steps = _steps(draft, members)
        if first_unfinished(steps, draft.done, None) is not None:
            return None
        return _render_check(
            request,
            actor=actor,
            steps=steps,
            mount=mount,
            members=members,
            draft=draft,
            prices=prices,
            page_context=page_context,
            household=page_context.get("household"),
            csrf_failed=True,
            status=403,
        )
    elif (
        draft is not None
        and "who" in draft.done
        and step in steps
        and first_unfinished(steps, draft.done, step) is None
    ):
        if step == "days":
            form = DaysForm(_coming(draft, members), data=request.POST)
            posted_whole = form.posted_whole()
            fields, _ = days_fields(
                _coming(draft, members),
                whole=draft.whole if posted_whole is None else posted_whole,
                days=form.posted_days(),
                show_groups=posted_whole is False or draft.whole is False,
                show_errors=False,
            )
        elif step in PAID_STEPS:
            merged = _with_posted(request, draft, members, step)
            coming = _coming(merged, members)
            present = present_days(_answer(merged, members))
            if step == "overnight":
                fields, _ = overnight_fields(
                    coming, present=present, night=merged.night, prices=prices, show_errors=False
                )
            else:
                fields = meals_fields(coming, present=present, meals=merged.meals, prices=prices)
            total = _total(merged, members, prices)
        elif step == "allergies":
            household = (
                actor.household if isinstance(actor, GuestActor) else page_context.get("household")
            )
            if household is None:
                return None
            draft = clear_withdrawn_allergies(draft, household)
            merged = _posted_allergies(request, draft, members, household, keep_long=True)
            fields, _ = allergy_fields(
                _coming(merged, members),
                respondent=draft.resp if posted is None else posted,
                draft=merged,
                show_errors=False,
            )
        elif step == "hike":
            merged = _with_posted(request, draft, members, step)
            fields, _ = hike_fields(_hiking(merged, members), hike=merged.hike, show_errors=False)
    else:
        return None
    if posted is not None:
        respondent = posted
    else:
        respondent = draft.resp if draft is not None else _owner(actor, members)
    response = _render_step(
        request,
        key=step,
        steps=steps,
        mount=mount,
        members=members,
        respondent=respondent,
        page_context=page_context,
        fields=fields,
        total=total,
        csrf_failed=True,
        status=403,
    )
    if broken:
        delete_draft(response, mount)
    return response


def render_total(
    request: HttpRequest, *, actor: Actor, members: Members, slug: str, prices: Prices
) -> HttpResponse:
    """AD-7, FR-33, NFR-2: the running total for `POST <base>/sum/?steg=<slug>`.

    The posted choices of step 3 (`overnatting`) or step 4 (`maltider`) are
    merged into a copy of the draft, and the response is the total fragment
    (rsvp/includes/total.html, the same the step shows) with that answer's
    `household_total`. 204 with no body for any other `slug`, and without a
    usable draft (none, broken, or step 1 not completed). It never sets or
    deletes a cookie and writes nothing, so the draft changes only on
    «Fortsett» or «Velg». The mount's view checks the code and the deadline.
    """
    step = KEY_BY_SLUG.get(slug)
    draft = read_draft(request, _member_ids(members), _owner(actor, members)).draft
    if step not in PAID_STEPS or draft is None or "who" not in draft.done:
        return HttpResponse(status=204)
    merged = _with_posted(request, draft, members, step)
    return render(request, TOTAL_TEMPLATE, {"total": _total(merged, members, prices)})
