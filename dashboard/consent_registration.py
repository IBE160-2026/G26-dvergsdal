"""Couple-only selection and confirmation for consent received elsewhere (FR-31)."""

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
from wedding.models import Consent, Household, User
from wedding.services.consent_registration import register_consent
from wedding.services.exceptions import InvalidConsent, NotAllowed
from wedding.services.households import profile_version

_SIGNING_SALT = "dashboard.register-consent.v1"
CHANNEL_CHOICES = (
    ("", "Velg kanal"),
    *((value, label) for value, label in Consent.CHANNELS if value != Consent.WEBSITE),
)


class ConsentChannelForm(forms.Form):
    channel = forms.ChoiceField(label="Hvordan fikk du samtykket?", choices=CHANNEL_CHOICES)


@admin_required
@require_http_methods(["GET", "HEAD", "POST"])
def register_consent_view(request: HttpRequest, household_id: int, guest_id: int) -> HttpResponse:
    """Choose the channel, review the consequence, and record consent on POST."""
    if request.user.role != User.Role.COUPLE:
        raise PermissionDenied
    household = get_object_or_404(Household, pk=household_id)
    members = list(household.guests.all())
    guest = next((member for member in members if member.pk == guest_id), None)
    if guest is None:
        raise Http404

    confirmation = ""
    error = ""
    channel_form = ConsentChannelForm()
    if request.method == "POST":
        confirmation = request.POST.get("confirmation", "")
        if confirmation:
            try:
                payload = signing.loads(confirmation, salt=_SIGNING_SALT, max_age=60 * 60)
                if (payload["household_id"], payload["guest_id"]) != (household_id, guest_id):
                    raise ValueError
                submission = UUID(payload["submission"])
            except signing.BadSignature, KeyError, TypeError, ValueError:
                raise PermissionDenied from None
            try:
                event = register_consent(
                    AdminActor(request.user),
                    household_id=household_id,
                    guest_id=guest_id,
                    channel=payload["channel"],
                    expected_latest_id=payload["latest_id"],
                    version=payload["version"],
                    revision=payload["revision"],
                    submission=submission,
                )
            except NotAllowed:
                raise PermissionDenied from None
            except InvalidConsent as exc:
                error = exc.message
                channel_form = ConsentChannelForm(initial={"channel": payload.get("channel")})
                confirmation = ""
            else:
                request.session["consent_registered_notice"] = {
                    "household_id": household_id,
                    "guest_name": guest.name,
                    "channel": event.get_channel_display(),
                }
                return redirect("dashboard:household", household_id=household_id)
        else:
            channel_form = ConsentChannelForm(request.POST)
            if channel_form.is_valid():
                latest = guest.consents.order_by("-at", "-pk").first()
                confirmation = signing.dumps(
                    {
                        "household_id": household_id,
                        "guest_id": guest_id,
                        "channel": channel_form.cleaned_data["channel"],
                        "latest_id": latest.pk if latest else None,
                        "version": profile_version(household, members),
                        "revision": household.revision,
                        "submission": str(uuid4()),
                    },
                    salt=_SIGNING_SALT,
                )

    channel_labels = dict(CHANNEL_CHOICES)
    selected_channel = ""
    if confirmation:
        selected_channel = channel_labels.get(
            signing.loads(confirmation, salt=_SIGNING_SALT, max_age=60 * 60).get("channel", ""), ""
        )
    return render(
        request,
        "dashboard/consent_registration.html",
        {
            **frame(request, "guests"),
            "guest": guest,
            "channel_form": channel_form,
            "confirmation": confirmation,
            "selected_channel": selected_channel,
            "error": error,
            "cancellation_url": reverse("dashboard:household", args=[household_id])
            + f"#samtykke-{guest_id}",
        },
    )
