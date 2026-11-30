"""Couple-only confirmation for replacing one guest's invitation link (FR-53)."""

from uuid import UUID, uuid4

from django.core import signing
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from dashboard.access import admin_required
from dashboard.navigation import frame
from wedding.actors import AdminActor
from wedding.models import Household, User
from wedding.services.exceptions import InvalidHousehold, NotAllowed
from wedding.services.households import profile_version
from wedding.services.link_rotation import rotate_guest_link

_SIGNING_SALT = "dashboard.rotate-guest-link.v1"


@admin_required
@require_http_methods(["GET", "HEAD", "POST"])
def rotate_guest_link_view(request: HttpRequest, household_id: int, guest_id: int) -> HttpResponse:
    """Review the affected person on GET; rotate only on a signed, CSRF-protected POST."""
    if request.user.role != User.Role.COUPLE:
        raise PermissionDenied

    household = get_object_or_404(Household, pk=household_id)
    members = list(household.guests.all())
    guest = next((member for member in members if member.pk == guest_id), None)
    if guest is None:
        raise Http404

    confirmation = ""
    error = ""
    if request.method == "POST":
        confirmation = request.POST.get("confirmation", "")
        try:
            payload = signing.loads(confirmation, salt=_SIGNING_SALT, max_age=60 * 60)
            if (payload["household_id"], payload["guest_id"]) != (household_id, guest_id):
                raise ValueError
            submission = UUID(payload["submission"])
        except signing.BadSignature, KeyError, TypeError, ValueError:
            raise PermissionDenied from None
        try:
            rotate_guest_link(
                AdminActor(request.user),
                household_id=household_id,
                guest_id=guest_id,
                expected_code=payload["code"],
                version=payload["version"],
                revision=payload["revision"],
                submission=submission,
            )
        except NotAllowed:
            raise PermissionDenied from None
        except InvalidHousehold as exc:
            error = exc.message
        else:
            request.session["link_rotated_notice"] = {
                "household_id": household_id,
                "name": guest.name,
            }
            return redirect("dashboard:household", household_id=household_id)

    if not confirmation:
        confirmation = signing.dumps(
            {
                "household_id": household_id,
                "guest_id": guest_id,
                "code": guest.code,
                "version": profile_version(household, members),
                "revision": household.revision,
                "submission": str(uuid4()),
            },
            salt=_SIGNING_SALT,
        )
    return render(
        request,
        "dashboard/guest_link_rotation.html",
        {
            **frame(request, "guests"),
            "name": guest.name,
            "confirmation": confirmation,
            "error": error,
            "cancellation_url": reverse("dashboard:household", args=[household_id])
            + f"#lenke-{guest_id}",
        },
    )
