"""Guest info pages, RSVP form steps and error pages.

The invitation's status and receipt pages live in `guests/status_views.py`;
this module keeps the shared form mount, informational pages and guest error
handlers. `guests.urls` joins the two view modules without making either one
depend on the router.
"""

import logging

from django.http import (
    Http404,
    HttpRequest,
    HttpResponse,
    HttpResponseBadRequest,
    HttpResponseForbidden,
    HttpResponseRedirect,
    HttpResponseServerError,
)
from django.shortcuts import render
from django.template.loader import render_to_string
from django.urls import Resolver404, resolve, reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from wedding.actors import GuestActor
from wedding.links import resolve_code
from wedding.models import Settings
from wedding.rsvp.change import last_changed_text
from wedding.rsvp.draft import COOKIE_NAME, delete_draft
from wedding.rsvp.steps import KEY_BY_SLUG, FormMount
from wedding.rsvp.views import handle_step, render_after_csrf_failure, render_total
from wedding.rules.deadline import is_past_deadline
from wedding.selectors import (
    footer_contacts,
    form_prices,
    household_answer,
    household_members,
    programme_prices,
    site_settings,
)
from wedding.services.exceptions import DeadlinePassed

logger = logging.getLogger(__name__)

# DESIGN.md colour tokens, in the frontmatter's order, for the swatches.
COLOUR_TOKENS = (
    "page-green",
    "nav-green",
    "wood",
    "green-dark",
    "green-dark-hover",
    "seal",
    "panel-cream",
    "ink",
    "ink-muted",
    "cream-on-green",
    "field-surface",
    "field-border",
    "divider",
    "focus-on-panel",
    "focus-on-green",
    "error",
    "success",
    "warning",
    "scrim",
)


def style_sample(request: HttpRequest) -> HttpResponse:
    """UX-DR1, UX-DR2, UX-DR3, UX-DR15, UX-DR17, UX-DR53, UX-DR54: the design sample.

    A local-only page (Rikke's decision, 2026-11-18) where the couple and the
    examiner can see the design system and run the forced-colours, reduced-motion
    and font checks in docs/manual-test-plan.md (MT-2 to MT-4). It holds no
    personal data and reads nothing from the database. `guests/urls.py` only
    adds its URL when `APP_ENV` is `local`.
    """
    return render(request, "guests/style_sample.html", {"colour_tokens": COLOUR_TOKENS})


PRIVATE_INVITATION = "guests/private_invitation.html"


def private_invitation(request: HttpRequest) -> HttpResponse:
    """FR-5, UX-DR5: the bare address `/` shows only the private-invitation page G1.

    No names, phone numbers, date, place, seal, nav bar or footer. It reads
    nothing from the database, so it renders on an empty, migrated one.
    """
    return render(request, PRIVATE_INVITATION)


def _unknown_link(request: HttpRequest) -> HttpResponse:
    """FR-5: G1 with status 404 for a code that resolves to nobody.

    The visitor sees the same page as on `/`; the 404 tells crawlers and link
    scanners that the code is not a page. It is a normal response, so `DEBUG`
    never shows Django's technical 404 with the URL list.
    """
    return render(request, PRIVATE_INVITATION, status=404)


def _guest_context(
    actor: GuestActor,
    settings: Settings,
    current: str = "",
    answered: bool | None = None,
) -> dict[str, object]:
    """FR-6, FR-8, FR-41: what every guest page under a valid link needs.

    The code for the nav links, the open info page (`current`, empty on the
    front page), whether the household has answered (`answered`, Story 2.8,
    FR-24, AD-4: `household_answer`, one SELECT; the nav «Svar» then goes to
    `#status`; a caller that has read it already passes `answered`) and, from
    the settings row the view has read once, the footer contacts and the
    deadline.
    """
    return {
        "code": actor.guest.code,
        "current": current,
        "answered": household_answer(actor.household) is not None if answered is None else answered,
        "contacts": footer_contacts(settings),
        "deadline": settings.rsvp_deadline,
    }


# FR-8, FR-11: each info page's key (its URL name and current nav word) and
# template. The text lives in the templates (AD-17): Praktisk informasjon
# (FR-10) and Vår historie (UX-DR14) are filled in Story 1.6, Programmet
# (FR-9, UX-DR13) in Story 1.7.
INFO_PAGES = {
    "programme": "guests/programme.html",
    "practical": "guests/practical.html",
    "our_story": "guests/our_story.html",
}


@never_cache
@require_safe
def info_page(request: HttpRequest, code: str, page: str) -> HttpResponse:
    """FR-3, FR-5, FR-6, FR-8, FR-9, FR-11: one of the three info pages (G3) under `/<code>/`.

    `page` is a key of `INFO_PAGES`, set by the route. Three SELECTs: the
    resolver, the settings row and the answer check for the nav (Story 2.8);
    nobody gets G1 with 404. The page's content is template text (AD-17):
    Praktisk informasjon (FR-10) and Vår historie (UX-DR14) since Story 1.6,
    Programmet (UX-DR13) since Story 1.7. The
    programme also gets the three meal prices from the same settings row
    (FR-32, AD-12), so «Godt å vite» never holds a price of its own. Only GET
    and HEAD, never cached (AD-15).
    """
    actor = resolve_code(code)
    if actor is None:
        return _unknown_link(request)
    settings = site_settings()
    context = _guest_context(actor, settings, current=page)
    if page == "programme":
        context["prices"] = programme_prices(settings)
    return render(request, INFO_PAGES[page], context)


# The RSVP form (Story 2.1, AD-7, AD-8, AD-11)
#
# The guest mount of the one form in wedding/rsvp/. The views resolve the code,
# read the settings, check the deadline and load the members, then hand the
# step to wedding.rsvp.views: three SELECTs per request while the form is open.
# After the deadline every step address shows the closed page instead.

RSVP_CLOSED = "guests/rsvp_closed.html"


def _guest_mount(code: str) -> FormMount:
    """AD-7, AD-8: the form under `/<code>/svar/`, its draft cookie scoped to `/<code>/`."""
    front = reverse("guests:front_page", args=[code])
    return FormMount(
        base_path=reverse("guests:rsvp", args=[code]), cookie_path=front, exit_url=f"{front}#svar"
    )


def _closed(request: HttpRequest, context: dict, mount: FormMount) -> HttpResponse:
    """FR-41, AD-11, FR-78 (Story 2.9): the closed page, which also deletes the draft."""
    response = render(request, RSVP_CLOSED, context)
    if COOKIE_NAME in request.COOKIES:
        delete_draft(response, mount)
    return response


def _locked_answer(request: HttpRequest, code: str, mount: FormMount) -> HttpResponse:
    """FR-42, AD-11: redirect to the stored answer and discard any local draft."""
    response = HttpResponseRedirect(reverse("guests:rsvp_sent", args=[code]))
    if request.method == "POST":
        response.status_code = 303
    if COOKIE_NAME in request.COOKIES:
        delete_draft(response, mount)
    return response


def _rsvp(request: HttpRequest, code: str, step: str | None) -> HttpResponse:
    """FR-5, FR-41, AD-6, AD-11: the checks every RSVP address shares, then the step.

    An unknown code gives G1 with 404 after the one resolver query; an unknown
    step slug (`step` None) gives «Vi finner ikke denne siden». After the
    deadline, GET and POST alike show the closed page and write nothing; so
    does a send `send_answer` refuses with `DeadlinePassed` (FR-41, Story 2.6a).
    After the deadline every RSVP address by an answered household goes to its
    read-only answer view (Story 4.3); an unanswered household sees the closed
    page. A POST that races with the deadline is sent there by the
    DeadlinePassed handler below.
    Before the deadline every address opens the form for it with the sent
    answer filled in (Story 4.1, FR-37, FR-38): `answered` goes to
    `handle_step` and the info notice «Sist endret av …» to the page context.
    The closed page deletes the draft cookie (AD-11, Story 2.9).
    """
    actor = resolve_code(code)
    if actor is None:
        return _unknown_link(request)
    if step is None:
        raise Http404
    settings = site_settings()
    answer = household_answer(actor.household)
    context = _guest_context(actor, settings, answered=answer is not None)
    context["privacy_step_url"] = reverse("guests:privacy", args=[actor.guest.code])
    context["exit_url"] = reverse("guests:front_page", args=[actor.guest.code])
    if step == "days":
        # Round five 2a: the days step's programme pop-up shows the meal prices.
        context["programme_prices"] = programme_prices(settings)
    past_deadline = is_past_deadline(settings.rsvp_deadline, timezone.now())
    mount = _guest_mount(actor.guest.code)
    if past_deadline:
        if answer is not None:
            return _locked_answer(request, code, mount)
        return _closed(request, context, mount)
    if answer is not None:
        context["last_changed"] = last_changed_text(answer)
    try:
        return handle_step(
            request,
            actor=actor,
            household=actor.household,
            mount=mount,
            members=household_members(actor.household),
            step=step,
            prices=form_prices(settings),
            page_context=context,
            answered=answer is not None,
        )
    except DeadlinePassed:
        if answer is not None:
            return _locked_answer(request, code, mount)
        return _closed(request, context, mount)


@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "HEAD", "POST"])
def rsvp(request: HttpRequest, code: str) -> HttpResponse:
    """FR-12, FR-13, FR-14, FR-22, AD-7, AD-8: step 1 of the RSVP form, «Hvem kommer?»."""
    return _rsvp(request, code, "who")


@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "HEAD", "POST"])
def rsvp_step(request: HttpRequest, code: str, slug: str) -> HttpResponse:
    """AD-7: a later step or the check page of the RSVP form, by its slug."""
    return _rsvp(request, code, KEY_BY_SLUG.get(slug))


@never_cache
@sensitive_post_parameters()
@require_POST
def rsvp_total(request: HttpRequest, code: str) -> HttpResponse:
    """FR-33, AD-7, AD-12 (Story 2.3): the running total of step 3 or 4, `?steg=<slug>`.

    The script on the paid steps posts the step's form here on every change
    and swaps in the returned fragment. Three SELECTs: the resolver, the
    settings row and the members. An unknown code gives G1 with 404; after the
    deadline, and whenever `render_total` has no total to give, it is 204 with
    no body. It never sets a cookie and writes nothing.
    """
    actor = resolve_code(code)
    if actor is None:
        return _unknown_link(request)
    settings = site_settings()
    if is_past_deadline(settings.rsvp_deadline, timezone.now()):
        return HttpResponse(status=204)
    return render_total(
        request,
        actor=actor,
        members=household_members(actor.household),
        slug=request.GET.get("steg", ""),
        prices=form_prices(settings),
    )


# Error pages (Story 1.8, FR-5, FR-6, AD-15)
#
# config/urls.py sets handler404, handler500 and handler400 to these views, and
# CSRF_FAILURE_VIEW in config/settings.py points to csrf_failure, so a 400,
# 404, 500 or failed CSRF check never shows one of Django's own pages. No guest
# view raises PermissionDenied; if one ever does, `forbidden` is the impersonal
# page (Story 3.1). config/error_handlers.py picks these or the couple's
# own pages in dashboard/errors.py by path. Under a valid link (the first path
# segment resolves) an error page shows the back button to the invitation and
# the footer band with the couple's phones; otherwise it shows nothing personal.

PAGE_NOT_FOUND = "guests/errors/not_found.html"
SERVER_ERROR = "guests/errors/server_error.html"
BAD_REQUEST = "guests/errors/bad_request.html"
CSRF_FAILURE = "guests/errors/csrf_failure.html"
FORBIDDEN = "guests/errors/forbidden.html"


def _reachable(request: HttpRequest) -> dict[str, object]:
    """FR-5, FR-6, AD-15: the code and the couple's contacts when the path starts with a valid link.

    The first segment of the path goes through the one resolver (AD-6): no query
    when it is not in the code format, one when it is, and one more for the
    settings row when it resolves. `{}` when it resolves to nobody.
    """
    segment = request.path_info.lstrip("/").split("/", 1)[0]
    # The error page must never fail itself (FR-5): any error in the lookup, such
    # as a broken database, gives the impersonal page. It is logged once here,
    # since on a 404 or a CSRF failure nothing else would log it; the LOGGING
    # handlers mask the link code (AD-15).
    try:
        actor = resolve_code(segment)
        if actor is None:
            return {}
        return {"code": actor.guest.code, "contacts": footer_contacts(site_settings())}
    except Exception as error:
        # On a 404 the error is raised while Django handles its Resolver404, whose
        # text holds the path without a leading slash, which the mask cannot
        # find; it says nothing about the lookup, so it is left out of the log.
        error.__suppress_context__ = True
        logger.warning("Error page lookup failed for %s", request.path_info, exc_info=True)
        return {}


@never_cache
def page_not_found(request: HttpRequest, exception: Exception) -> HttpResponse:
    """FR-5, FR-6, AD-15: handler404, for every address that is not a page.

    Without a valid code it is G1 with 404, the same page as `/`, so an unknown
    address tells nothing. Under a valid link it is «Vi finner ikke denne siden»
    with the back button and the phones. The host is already checked by then, so
    it renders with the request.
    """
    context = _reachable(request)
    if not context:
        return _unknown_link(request)
    return render(request, PAGE_NOT_FOUND, context, status=404)


def _rsvp_after_csrf_failure(request: HttpRequest) -> HttpResponse | None:
    """UX-DR52, AD-7: an RSVP step posted without a valid token, shown again; else None.

    Only for a POST to `guests:rsvp` or `guests:rsvp_step` (a known step) whose
    code resolves. While the form is open, the step is re-rendered with what
    was posted, a focused notice and status 403; no draft is written. After the
    deadline it is the closed page, as on every step address (AD-11).
    """
    if request.method != "POST":
        return None
    try:
        match = resolve(request.path_info)
    except Resolver404:
        return None
    if match.namespace != "guests" or match.url_name not in ("rsvp", "rsvp_step"):
        return None
    step = KEY_BY_SLUG.get(match.kwargs["slug"]) if "slug" in match.kwargs else "who"
    actor = resolve_code(match.kwargs["code"])
    if actor is None or step is None:
        return None
    settings = site_settings()
    if is_past_deadline(settings.rsvp_deadline, timezone.now()):
        # AD-11: after the deadline every step address shows the closed page.
        return render(request, RSVP_CLOSED, _guest_context(actor, settings))
    page_context = _guest_context(actor, settings)
    if step == "days":
        # Round five 2a: the programme pop-up's meal prices, as in `_rsvp`.
        page_context["programme_prices"] = programme_prices(settings)
    return render_after_csrf_failure(
        request,
        actor=actor,
        mount=_guest_mount(actor.guest.code),
        members=household_members(actor.household),
        step=step,
        prices=form_prices(settings),
        page_context=page_context,
    )


@never_cache
def csrf_failure(request: HttpRequest, reason: str = "") -> HttpResponse:
    """FR-5, FR-6, AD-15, UX-DR52: CSRF_FAILURE_VIEW, a form sent without a valid CSRF token.

    A step of the RSVP form is shown again with what the guest chose and a
    notice to try again (Story 2.1). Anything else gets «Skjemaet ble ikke
    sendt» with status 403; under a valid link with the back button and the
    phones. The host is already checked, so it renders with the request.
    `reason` is Django's technical cause and is never shown.
    """
    # The friendly page must never fail itself (FR-5): any error in the step's
    # re-render falls back to the generic page. It is logged once; the LOGGING
    # handlers mask the link code (AD-15).
    try:
        response = _rsvp_after_csrf_failure(request)
    except Exception:
        logger.warning("RSVP re-render after a CSRF failure failed", exc_info=True)
        response = None
    if response is not None:
        return response
    return render(request, CSRF_FAILURE, _reachable(request), status=403)


@never_cache
def server_error(request: HttpRequest) -> HttpResponse:
    """FR-5, FR-6, AD-15: handler500, «Noe gikk galt hos oss».

    Rendered without the request, because a 500 can come from a middleware before
    the host is checked: the link preview then leaves out og:image and nothing
    calls `request.get_host`. Under a valid link it has the back button and the
    phones; if the lookup fails as well, the impersonal page.
    """
    return HttpResponseServerError(render_to_string(SERVER_ERROR, _reachable(request)))


@never_cache
def forbidden(request: HttpRequest, exception: Exception) -> HttpResponse:
    """UX-DR36, FR-5: handler403 outside `/admin/`, for a `PermissionDenied`.

    Always impersonal and rendered without a request, like the 400: nothing
    here has looked up a code, so nothing personal can show.
    """
    return HttpResponseForbidden(render_to_string(FORBIDDEN))


@never_cache
def bad_request(request: HttpRequest, exception: Exception) -> HttpResponse:
    """FR-5, AD-15: handler400, for a request Django cannot trust, such as a bad `Host`.

    Always impersonal: the request itself is untrusted, so the code is never
    looked up, and the page is rendered without the request, because
    `request.get_host` would raise the same `DisallowedHost` again.
    """
    return HttpResponseBadRequest(render_to_string(BAD_REQUEST))
