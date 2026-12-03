"""Signed tier-2 confirmation for moving a guest between households."""

from uuid import UUID, uuid4

from django import forms
from django.core import signing
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from dashboard.access import admin_required
from dashboard.navigation import frame
from wedding.actors import AdminActor
from wedding.models import Guest, Household, User
from wedding.rules.households import household_names
from wedding.services.exceptions import NotAllowed, ServiceError
from wedding.services.households import profile_version
from wedding.services.moves import move_guest

_SIGNING_SALT = "dashboard.move-guest.v1"


class MoveChoiceForm(forms.Form):
    target_id = forms.TypedChoiceField(label="Flytt til", coerce=int)

    def __init__(self, *args, households, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["target_id"].choices = [
            (household.pk, household_names([g.name for g in household.guests.all()]))
            for household in households
        ]


@admin_required
@require_http_methods(["GET", "HEAD", "POST"])
def move_guest_view(request: HttpRequest, household_id: int, guest_id: int) -> HttpResponse:
    if request.user.role != User.Role.COUPLE:
        raise PermissionDenied
    source = get_object_or_404(Household, pk=household_id)
    source_members = list(source.guests.all())
    confirmation = request.POST.get("confirmation", "") if request.method == "POST" else ""
    guest = next((member for member in source_members if member.pk == guest_id), None)
    if guest is None:
        # After a move the guest has left the source; a repeated confirmation
        # still reaches the service, which answers it as a replay or refuses it.
        if not confirmation:
            raise Http404
        guest = get_object_or_404(Guest, pk=guest_id)

    targets = list(Household.objects.exclude(pk=source.pk).prefetch_related("guests"))
    target_name = ""
    confirm_error = ""
    form = MoveChoiceForm(
        request.POST if request.method == "POST" and not confirmation else None,
        households=targets,
    )
    if request.method == "POST" and confirmation:
        try:
            payload = signing.loads(confirmation, salt=_SIGNING_SALT, max_age=60 * 60)
            if (payload["source_id"], payload["guest_id"]) != (household_id, guest_id):
                raise ValueError
            submission = UUID(payload["submission"])
            target_name = payload["target_name"]
        except signing.BadSignature, KeyError, TypeError, ValueError:
            raise PermissionDenied from None
        try:
            moved = move_guest(
                AdminActor(request.user),
                source_household_id=household_id,
                target_household_id=payload["target_id"],
                guest_id=guest_id,
                source_version=payload["source_version"],
                target_version=payload["target_version"],
                source_revision=payload["source_revision"],
                target_revision=payload["target_revision"],
                submission=submission,
            )
        except NotAllowed:
            raise PermissionDenied from None
        except ServiceError as error:
            # The choice form is unbound in this step, so the refusal has its own slot.
            confirm_error = error.message
        else:
            request.session["move_notice"] = {
                "household_id": payload["target_id"],
                "text": (
                    f"{guest.name} er flyttet til husstanden."
                    if moved
                    else f"{guest.name} var allerede flyttet til denne husstanden, "
                    "så ingenting ble endret."
                ),
                "variant": "success" if moved else "info",
            }
            return redirect("dashboard:household", household_id=payload["target_id"])

    elif request.method == "POST" and form.is_valid():
        target_id = form.cleaned_data["target_id"]
        target = next((item for item in targets if item.pk == target_id), None)
        if target is None:
            form.add_error("target_id", "Velg en gyldig mål-husstand.")
        else:
            target_members = list(target.guests.all())
            confirmation = signing.dumps(
                {
                    "source_id": source.pk,
                    "guest_id": guest.pk,
                    "target_id": target.pk,
                    "source_revision": source.revision,
                    "target_revision": target.revision,
                    "source_version": profile_version(source, source_members),
                    "target_version": profile_version(target, target_members),
                    "target_name": household_names([member.name for member in target_members]),
                    "submission": str(uuid4()),
                },
                salt=_SIGNING_SALT,
            )
            target_name = household_names([member.name for member in target_members])

    return render(
        request,
        "dashboard/household_move.html",
        {
            **frame(request, "guests"),
            "guest": guest,
            "source": source,
            "targets": targets,
            "form": form,
            "confirmation": confirmation,
            "confirm_error": confirm_error,
            "source_name": household_names([member.name for member in source_members]),
            "target_name": target_name,
            "cancel_url": reverse("dashboard:household", args=[source.pk]) + f"#flytt-{guest.pk}",
        },
    )
