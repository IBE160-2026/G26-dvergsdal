"""Resume and restart handling for an interrupted RSVP draft."""

from wedding.rsvp.views.common import (
    OFFER_TEMPLATE,
    RESUME,
    Draft,
    FormMount,
    HttpRequest,
    HttpResponse,
    Members,
    _see_other,
    _settled,
    _steps,
    dateformat,
    datetime,
    delete_draft,
    first_unfinished,
    mark_visit,
    render,
    timezone,
    write_draft,
)


def _start_line(draft: Draft) -> str:
    """FR-78, UX-DR26 (Story 2.9): when the draft was started, in Oslo time, without the year."""
    local = timezone.localtime(datetime.fromisoformat(draft.started))
    return (
        f"Du begynte på svaret {dateformat.format(local, 'l j. F')} kl. "
        f"{dateformat.format(local, 'H:i')}. "
        "Det du har fylt ut, er tatt vare på på denne telefonen."
    )


def _render_offer(
    request: HttpRequest, *, draft: Draft, page_context: dict[str, object]
) -> HttpResponse:
    """FR-78, AD-8, UX-DR26 (Story 2.9): the Draft offer, in place of the requested step.

    Shown on a GET or HEAD of any form address when a usable draft exists and
    the guest has no `rsvp_visit` cookie (a new browser session). Writes
    nothing: the draft is written only on a POST (AD-8).
    """
    context = page_context | {"start_line": _start_line(draft)}
    return render(request, OFFER_TEMPLATE, context)


def _answer_offer(
    request: HttpRequest,
    *,
    mount: FormMount,
    members: Members,
    draft: Draft | None,
    couple_form: bool = False,
) -> HttpResponse:
    """FR-78, AD-8, UX-DR26 (Story 2.9): «Ja, fortsett» or «Nei, begynn på nytt».

    «Ja» (`action=resume`) writes the (cleaned) draft and goes (303) to the
    first unfinished applicable step, the check page when all are done; a
    changed household has no step done, so that is step 1. «Nei»
    (`action=restart`) deletes the draft and goes to step 1, which starts
    empty. Without a usable draft both go to step 1. Both set `rsvp_visit`,
    so the offer does not come back in this visit. `?fra` is ignored.
    """
    if draft is None:
        response = _see_other(mount.base_path)
    elif request.POST.get("action") == RESUME:
        draft = _settled(draft, members, couple_form=couple_form)
        response = _see_other(mount.url(first_unfinished(_steps(draft, members), draft.done, None)))
        write_draft(response, draft, mount)
    else:
        response = _see_other(mount.base_path)
        delete_draft(response, mount)
    mark_visit(response, mount)
    return response
