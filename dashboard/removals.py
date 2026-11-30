"""Typed tier-3 confirmation for deleting a household or guest (FR-49, UX-DR50)."""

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
from wedding.models import Household, User
from wedding.rules.households import household_names
from wedding.services.exceptions import NotAllowed, ServiceError
from wedding.services.households import profile_version
from wedding.services.removals import remove_invitation

_SIGNING_SALT = "dashboard.remove-guest.v1"
_WORD_ERROR = "Skriv FJERN for å bekrefte."


class RemovalForm(forms.Form):
    word = forms.CharField(
        label=_WORD_ERROR,
        error_messages={"required": _WORD_ERROR},
        widget=forms.TextInput(
            attrs={
                "class": "settings-form__input",
                "autocapitalize": "off",
                "autocorrect": "off",
                "spellcheck": "false",
                "autocomplete": "off",
            }
        ),
    )

    def clean_word(self) -> str:
        word = self.cleaned_data["word"]
        if word.casefold() != "fjern":
            raise forms.ValidationError(_WORD_ERROR)
        return word


@admin_required
@require_http_methods(["GET", "HEAD", "POST"])
def remove_invitation_view(
    request: HttpRequest, household_id: int, guest_id: int | None = None
) -> HttpResponse:
    """The signed target is reviewed on GET and confirmed only on a CSRF-protected POST."""
    if request.user.role != User.Role.COUPLE:
        raise PermissionDenied
    confirmation = ""
    form = RemovalForm(request.POST if request.method == "POST" else None)
    if request.method == "POST":
        confirmation = request.POST.get("confirmation", "")
        try:
            payload = signing.loads(confirmation, salt=_SIGNING_SALT, max_age=60 * 60)
            if (payload["household_id"], payload["guest_id"]) != (household_id, guest_id):
                raise ValueError
            submission = UUID(payload["submission"])
        except signing.BadSignature, KeyError, TypeError, ValueError:
            raise PermissionDenied from None
        if form.is_valid():
            try:
                remove_invitation(
                    AdminActor(request.user),
                    household_id=household_id,
                    guest_id=guest_id,
                    version=payload["version"],
                    revision=payload["revision"],
                    submission=submission,
                )
            except NotAllowed:
                raise PermissionDenied from None
            except ServiceError as error:
                form.add_error(None, error.message)
            else:
                request.session["removal_notice"] = (
                    "Husstanden er fjernet." if guest_id is None else "Personen er fjernet."
                )
                return redirect("dashboard:guests")

    household = get_object_or_404(Household, pk=household_id)
    members = list(household.guests.all())
    if guest_id is None:
        name = household_names([guest.name for guest in members])
        cancel = reverse("dashboard:household", args=[household_id]) + "#fjern-husstanden"
    else:
        guest = next((guest for guest in members if guest.pk == guest_id), None)
        if guest is None:
            raise Http404
        name = guest.name
        cancel = (
            reverse("dashboard:household-edit", args=[household_id]) + f"#fjern-gjest-{guest_id}"
        )
    if not confirmation:
        confirmation = signing.dumps(
            {
                "household_id": household_id,
                "guest_id": guest_id,
                "version": profile_version(household, members),
                "revision": household.revision,
                "submission": str(uuid4()),
            },
            salt=_SIGNING_SALT,
        )
    return render(
        request,
        "dashboard/household_removal.html",
        {
            **frame(request, "guests"),
            "name": name,
            "whole_household": guest_id is None,
            "cancellation_url": cancel,
            "confirmation": confirmation,
            "form": form,
        },
    )
