"""Sending, check-page rendering, and conflict feedback for the shared RSVP form."""

from wedding.rsvp.views.common import (
    CHECK,
    CHECK_TEMPLATE,
    NOT_SENT,
    SEND_CHANGED,
    SEND_CONSENT,
    SEND_FAILED,
    SEND_TOTAL,
    SENDING_QUERY,
    SUBMISSION_FIELD,
    TOTAL_FIELD,
    TRY_AGAIN,
    Actor,
    AdminActor,
    Answer,
    ConsentTextChanged,
    DatabaseError,
    Draft,
    FormMount,
    GuestActor,
    Household,
    HttpRequest,
    HttpResponse,
    IntegrityError,
    Members,
    NotAllowed,
    Notice,
    Prices,
    RevisionConflict,
    TotalChanged,
    _answer,
    _see_other,
    _total,
    check_parts,
    conflict_notice,
    delete_draft,
    logger,
    render,
    replace,
    send_answer,
    sent_answer,
    submitted,
    timezone,
    uuid,
)
from wedding.rsvp.withdrawal import clear_withdrawn_allergies


def _phones(contacts: list[dict[str, str]]) -> str:
    """UX-DR52, FR-6 (Story 2.6c): « Går det fortsatt ikke, ring …» with the
    couple's phones, or nothing without contacts."""
    calls = [f"{contact['name']} på {contact['phone']}" for contact in contacts]
    if not calls:
        return ""
    return f" Går det fortsatt ikke, ring {' eller '.join(calls)}."


def _sending_notice(
    request: HttpRequest,
    actor: Actor,
    contacts: list,
    mine: Answer,
    members: Members,
    household: Household | None = None,
) -> Notice:
    """UX-DR52, AD-7, AD-9, AD-18, FR-38 (Stories 2.6c, 4.2): the notice for `?sending=<reason>`.

    Empty for no or an unknown reason; `SEND_CHANGED` also lists what differs (`conflict_notice`).
    """
    reason = request.GET.get(SENDING_QUERY)
    if reason == SEND_FAILED:
        return Notice(
            NOT_SENT + "noe gikk galt da det skulle lagres." + TRY_AGAIN + _phones(contacts)
        )
    if reason == SEND_CHANGED:
        return conflict_notice(actor, mine, members, household)
    if reason == SEND_TOTAL:
        return Notice(
            NOT_SENT + "summen har endret seg. Se over den nye summen og send svaret på nytt."
        )
    if reason == SEND_CONSENT:
        return Notice(
            NOT_SENT + "teksten om lagring av allergier er endret etter at du svarte. Les den nye "
            "teksten under «Allergier og matbehov» og svar på nytt før du sender."
        )
    return Notice("")


def _submission(request: HttpRequest) -> uuid.UUID | None:
    """AD-20 (Story 2.6c): the posted one-time submission id, or None when it is not a UUID."""
    try:
        return uuid.UUID(request.POST.get(SUBMISSION_FIELD, ""))
    except ValueError:
        return None


def _shown_total(request: HttpRequest) -> int | None:
    """AD-7 (Story 2.6c): the posted total the check page showed, or None unless whole kroner."""
    value = request.POST.get(TOTAL_FIELD, "")
    return int(value) if value.isascii() and value.isdigit() else None


def _log_failed(household: Household, error: Exception) -> None:
    """NFR-3, UX-DR52 (Story 2.6c): a failed send, with the household id and the class only."""
    logger.error(
        "Sending the answer failed (%s) for household %s", type(error).__name__, household.pk
    )


def _send(
    request: HttpRequest,
    *,
    actor: Actor,
    household: Household,
    mount: FormMount,
    members: Members,
    draft: Draft,
) -> tuple[HttpResponse, Draft | None]:
    """FR-74, AD-7, AD-9, AD-18, AD-20, NFR-1, UX-DR52 (Stories 2.6a, 2.6c): «Send svaret».

    Without a valid submission id or total, back to the check page (303),
    nothing written. Sent, or a repeat of a send: 303 to the sent page and
    the draft deleted. `TotalChanged`: back with `?sending=sum`, the draft
    unchanged. `RevisionConflict`: the draft moves to the current revision
    and loses its consent answers and confirmations (AD-18, no «Ja» across a
    revision change), back with `?sending=endret`. `ConsentTextChanged`: the
    consent answers, confirmations and seen version are cleared, back with
    `?sending=samtykke`. A database failure is logged with its class name
    only, back with `?sending=feilet`, the draft untouched; an
    `IntegrityError` after the same id was written by a racing request is a
    repeat. `NotAllowed` (another household's id) goes back to the check page. `DeadlinePassed`
    is left to the mount's view (FR-41).
    """
    check_url = mount.url(CHECK)
    submission = _submission(request)
    shown_total = _shown_total(request)
    if submission is None or shown_total is None:
        return _see_other(check_url), None
    try:
        send_answer(
            actor,
            household=household,
            respondent=draft.resp,
            answer=_answer(draft, members),
            now=timezone.now(),
            submission=submission,
            revision=draft.rev,
            shown_total=shown_total,
            consent_version=draft.cv,
        )
    except NotAllowed:
        # AD-3, AD-20: a submission id written for another household.
        return _see_other(check_url), None
    except TotalChanged:
        return _see_other(f"{check_url}?{SENDING_QUERY}={SEND_TOTAL}"), None
    except RevisionConflict as conflict:
        draft = clear_withdrawn_allergies(draft, household)
        if isinstance(actor, AdminActor):
            new = replace(
                draft,
                rev=conflict.revision,
                cons=dict(sent_answer(household).consent),
            )
        else:
            new = replace(draft, rev=conflict.revision, cons={}, conf=[], cv=None)
        return _see_other(f"{check_url}?{SENDING_QUERY}={SEND_CHANGED}"), new
    except ConsentTextChanged:
        new = replace(draft, cons={}, conf=[], cv=None)
        return _see_other(f"{check_url}?{SENDING_QUERY}={SEND_CONSENT}"), new
    except IntegrityError as error:
        # AD-20, NFR-1: the same id raced and the other request wrote it.
        if isinstance(actor, GuestActor) and submitted(actor.household, submission):
            response = _see_other(mount.sent_url())
            delete_draft(response, mount)
            return response, None
        _log_failed(household, error)
        return _see_other(f"{check_url}?{SENDING_QUERY}={SEND_FAILED}"), None
    except DatabaseError as error:
        _log_failed(household, error)
        return _see_other(f"{check_url}?{SENDING_QUERY}={SEND_FAILED}"), None
    response = _see_other(mount.sent_url())
    delete_draft(response, mount)
    return response, None


def _render_check(
    request: HttpRequest,
    *,
    actor: Actor,
    steps: tuple[str, ...],
    mount: FormMount,
    members: Members,
    draft: Draft,
    prices: Prices,
    page_context: dict,
    household: Household | None = None,
    csrf_failed: bool = False,
    status: int = 200,
) -> HttpResponse:
    """FR-21, FR-28, FR-33, UX-DR23: the check page.

    One block per applicable step from `check_parts`, the household total
    from `household_total` (AD-12), «Send svaret» and «Tilbake» to the last
    applicable step. `csrf_failed` (UX-DR52, Story 2.6a) adds the focused
    error notice, with `status` 403. Story 2.6c (AD-7, AD-20, UX-DR52): a
    fresh submission id per render and the rendered total as hidden fields,
    the focused notice for `?sending=<reason>`, and the hidden notice the
    script shows when the connection breaks.
    """
    contacts = page_context.get("contacts") or []
    mine = _answer(draft, members)
    context = page_context | {
        "parts": check_parts(
            mine,
            members=members,
            respondent=draft.resp,
            steps=steps,
            mount=mount,
        ),
        "total": _total(draft, members, prices),
        "back_url": mount.url(steps[-1]),
        "csrf_failed": csrf_failed,
        "submission": uuid.uuid4(),
        "sending_notice": _sending_notice(
            request, actor, contacts, mine, members, household or page_context.get("household")
        ),
        "send_failed_text": NOT_SENT + "forbindelsen ble brutt." + TRY_AGAIN + _phones(contacts),
    }
    return render(request, CHECK_TEMPLATE, context, status=status)
