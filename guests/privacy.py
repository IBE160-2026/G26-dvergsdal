"""Public privacy information and the same information inside an invitation (Story 7.1)."""

from urllib.parse import urlencode
from uuid import UUID, uuid4

from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from guests.views import _guest_context, _unknown_link
from wedding.links import resolve_code
from wedding.rsvp.steps import CHECK_SLUG, STEPS
from wedding.rsvp.summary import FROM_QUERY
from wedding.selectors import site_settings, withdrawable_guests
from wedding.services.consent import withdraw_consent
from wedding.services.exceptions import NotAllowed, ServiceError

PRIVACY_TEMPLATE = "guests/privacy_page.html"


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def privacy_page(request: HttpRequest, code: str | None = None) -> HttpResponse:
    """Show general information without resolving or fetching a household on the public path."""
    if code is None:
        if request.method == "POST":
            raise PermissionDenied
        return render(
            request,
            PRIVACY_TEMPLATE,
            {"back_url": reverse("guests:private_invitation"), "back_label": "Tilbake"},
        )

    actor = resolve_code(code)
    if actor is None:
        return _unknown_link(request)
    context = _guest_context(actor, site_settings(), current="privacy")
    if request.method == "POST":
        try:
            event = withdraw_consent(
                actor,
                household=actor.household,
                guest_id=int(request.POST.get("guest", "")),
                submission=UUID(request.POST.get("submission", "")),
            )
        except ValueError, NotAllowed:
            raise PermissionDenied from None
        except ServiceError as error:
            context["withdrawal_error"] = error.message
        else:
            context["withdrawal_success"] = (
                f"Allergiopplysningene til {event.guest.name} er slettet."
            )
    context["withdrawable"] = withdrawable_guests(actor.household)
    context["withdrawal_submission"] = uuid4()
    canonical_code = actor.guest.code
    allergies = STEPS["allergies"].slug
    if request.GET.get("steg") == allergies:
        back_url = reverse("guests:rsvp_step", args=[canonical_code, allergies])
        if request.GET.get(FROM_QUERY) == CHECK_SLUG:
            back_url += f"?{urlencode({FROM_QUERY: CHECK_SLUG})}"
        back_label = "Tilbake til allergier og matbehov"
    else:
        back_url = reverse("guests:front_page", args=[canonical_code])
        back_label = "Tilbake til invitasjonen"
    return render(
        request, PRIVACY_TEMPLATE, context | {"back_url": back_url, "back_label": back_label}
    )
