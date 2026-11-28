"""The couple's mount of the one shared RSVP form (Story 4.4, AD-7, AD-10)."""

from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import Resolver404, resolve, reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods

from dashboard.access import admin_required, is_admin
from wedding.actors import AdminActor
from wedding.models import Household, User
from wedding.rsvp.change import last_changed_text
from wedding.rsvp.steps import KEY_BY_SLUG, FormMount
from wedding.rsvp.views import handle_step, render_after_csrf_failure, render_total
from wedding.selectors import (
    footer_contacts,
    form_prices,
    household_answer,
    household_members,
    site_settings,
)


def _form(request: HttpRequest, household_id: int, step: str) -> HttpResponse:
    """FR-63, AD-7, AD-10: mount the shared form for one household."""
    household = get_object_or_404(Household, pk=household_id)
    if request.user.role != User.Role.COUPLE:
        raise PermissionDenied
    members = household_members(household)
    if not members:
        raise PermissionDenied
    settings = site_settings()
    sent = household_answer(household)
    guests_url = reverse("dashboard:guests")
    household_anchor = f"#husstand-{household.pk}"
    mount = FormMount(
        base_path=reverse("admin_rsvp:start", args=[household.pk]),
        cookie_path=f"/admin/husstand/{household.pk}/",
        exit_url=f"{guests_url}{household_anchor}",
        sent_path=f"{guests_url}?svar=lagret{household_anchor}",
    )
    context = {
        "couple_form": True,
        "household": household,
        "deadline": settings.rsvp_deadline,
        "contacts": footer_contacts(settings),
        "last_changed": last_changed_text(sent) if sent else "",
    }
    return handle_step(
        request,
        actor=AdminActor(request.user),
        household=household,
        mount=mount,
        members=members,
        step=step,
        prices=form_prices(settings),
        page_context=context,
        answered=sent is not None,
    )


@admin_required
@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "HEAD", "POST"])
def start(request: HttpRequest, household_id: int) -> HttpResponse:
    """FR-63: step 1 at `/admin/husstand/<id>/svar/`."""
    return _form(request, household_id, "who")


@admin_required
@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "HEAD", "POST"])
def step(request: HttpRequest, household_id: int, slug: str) -> HttpResponse:
    """AD-7: a later step or the check page of the couple's form."""
    key = KEY_BY_SLUG.get(slug)
    if key is None:
        raise Http404
    return _form(request, household_id, key)


@admin_required
@never_cache
@sensitive_post_parameters()
@require_http_methods(["POST"])
def total(request: HttpRequest, household_id: int) -> HttpResponse:
    """FR-33: the running total for the couple's mount, without a write."""
    household = get_object_or_404(Household, pk=household_id)
    if request.user.role != User.Role.COUPLE:
        raise PermissionDenied
    settings = site_settings()
    members = household_members(household)
    if not members:
        return HttpResponse(status=204)
    return render_total(
        request,
        actor=AdminActor(request.user),
        members=members,
        slug=request.GET.get("steg", ""),
        prices=form_prices(settings),
    )


def after_csrf_failure(request: HttpRequest) -> HttpResponse | None:
    """UX-DR52: re-render a failed couple-form POST with its posted choices."""
    if request.method != "POST":
        return None
    try:
        match = resolve(request.path_info)
    except Resolver404:
        return None
    if match.namespace != "admin_rsvp" or match.url_name not in {"start", "step"}:
        return None
    if not is_admin(request.user) or request.user.role != User.Role.COUPLE:
        return None
    step = KEY_BY_SLUG.get(match.kwargs["slug"]) if "slug" in match.kwargs else "who"
    if step is None:
        return None
    household = get_object_or_404(Household, pk=match.kwargs["household_id"])
    members = household_members(household)
    if not members:
        return None
    settings = site_settings()
    guests_url = reverse("dashboard:guests")
    anchor = f"#husstand-{household.pk}"
    mount = FormMount(
        base_path=reverse("admin_rsvp:start", args=[household.pk]),
        cookie_path=f"/admin/husstand/{household.pk}/",
        exit_url=f"{guests_url}{anchor}",
        sent_path=f"{guests_url}?svar=lagret{anchor}",
    )
    sent = household_answer(household)
    context = {
        "couple_form": True,
        "household": household,
        "deadline": settings.rsvp_deadline,
        "contacts": footer_contacts(settings),
        "last_changed": last_changed_text(sent) if sent else "",
    }
    return render_after_csrf_failure(
        request,
        actor=AdminActor(request.user),
        mount=mount,
        members=members,
        step=step,
        prices=form_prices(settings),
        page_context=context,
    )
