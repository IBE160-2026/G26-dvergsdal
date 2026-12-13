"""Add and edit household rosters through the couple's admin pages (Story 6.4)."""

from uuid import UUID, uuid4

from django import forms
from django.core import signing
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from dashboard.access import admin_required
from dashboard.navigation import frame
from wedding.actors import AdminActor
from wedding.models import PHONE_MAX_LENGTH, Household, User
from wedding.rules.households import (
    MAX_HOUSEHOLD_SIZE,
    household_names,
    payment_message,
    same_name_as_earlier,
)
from wedding.services.exceptions import NotAllowed, ServiceError
from wedding.services.households import (
    EMAIL_MAX_LENGTH,
    NAME_MAX_LENGTH,
    STALE_PROFILE,
    NewGuest,
    create_household,
    profile_version,
    update_household,
)
from wedding.services.payment_messages import ensure_unique_payment_message

FORM_SALT = "dashboard.household.form.v1"
CONFIRM_SALT = "dashboard.household.confirm.v1"
MAX_AGE = 60 * 60
FIELDS = (("name", "Navn"), ("phone", "Telefon"), ("email", "E-post"))
SAME_NAME = (
    "Navnet er likt navnet til person {number}. "
    "Skriv noe som skiller dem, for eksempel etternavnet."
)


class PersonForm(forms.Form):
    name = forms.CharField(
        label="Navn",
        max_length=NAME_MAX_LENGTH,
        error_messages={"required": "Skriv inn navnet."},
        widget=forms.TextInput(attrs={"aria-required": "true"}),
    )
    phone = forms.CharField(
        label="Telefon (valgfritt)",
        required=False,
        max_length=PHONE_MAX_LENGTH,
        widget=forms.TextInput(attrs={"inputmode": "tel"}),
    )
    email = forms.EmailField(
        label="E-post (valgfritt)",
        required=False,
        max_length=EMAIL_MAX_LENGTH,
        error_messages={"invalid": "Skriv inn en gyldig e-postadresse."},
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "settings-form__input"

    def full_clean(self):
        super().full_clean()
        for name in self.errors:
            self.fields[name].widget.attrs["aria-describedby"] = f"id_{self.prefix}-{name}-error"


class PersonFormSet(forms.BaseFormSet):
    # The couple's own words instead of Django's «Vennligst send inn minst 1
    # skjema» (found in the site review, 2026-12-13).
    default_error_messages = forms.BaseFormSet.default_error_messages | {
        "too_few_forms": "Legg til minst én person.",
        "too_many_forms": f"En husstand kan ha høyst {MAX_HOUSEHOLD_SIZE} personer.",
    }

    def _construct_form(self, i, **kwargs):
        return super()._construct_form(i, **(kwargs | {"empty_permitted": False}))

    def clean(self):
        super().clean()
        initial_count = len(self.initial or [])
        if self.initial_form_count() != initial_count or self.total_form_count() < initial_count:
            raise forms.ValidationError("Personene i husstanden må bli med i skjemaet.")
        # DW-33: the guest's form names each person, so two equal names read the same.
        names = [form.cleaned_data.get("name", "") for form in self.forms]
        for index, earlier in same_name_as_earlier(names).items():
            form = self.forms[index]
            form.add_error("name", SAME_NAME.format(number=earlier + 1))
            form.fields["name"].widget.attrs["aria-describedby"] = f"id_{form.prefix}-name-error"


PeopleFormSet = forms.formset_factory(
    PersonForm,
    formset=PersonFormSet,
    extra=0,
    min_num=1,
    max_num=MAX_HOUSEHOLD_SIZE,
    absolute_max=MAX_HOUSEHOLD_SIZE,
    validate_min=True,
    validate_max=True,
)


def _read_signed(token: str, *, salt: str, household_id: int | None) -> dict:
    try:
        payload = signing.loads(token, salt=salt, max_age=MAX_AGE)
        if payload["household"] != household_id:
            raise ValueError
        UUID(payload["submission"])
    except signing.BadSignature, KeyError, ValueError, TypeError, AttributeError:
        raise PermissionDenied from None
    return payload


def _with_extra_person(data):
    try:
        count = int(data.get("form-TOTAL_FORMS", ""))
    except ValueError:
        return data, False
    if not 1 <= count < MAX_HOUSEHOLD_SIZE:
        return data, False
    data = data.copy()
    data["form-TOTAL_FORMS"] = str(count + 1)
    return data, True


def _edit_form(request, household, formset, state, *, show_errors=False, error=""):
    return render(
        request,
        "dashboard/household_edit.html",
        frame(request, "guests")
        | {
            "household": household,
            "formset": formset,
            "state": state,
            "show_errors": show_errors,
            "error": error,
            "is_stale": error == STALE_PROFILE,
            "can_add_person": formset.total_form_count() < MAX_HOUSEHOLD_SIZE,
            "max_people": MAX_HOUSEHOLD_SIZE,
        },
    )


def _form_values(people, initial_count):
    return {"form-TOTAL_FORMS": len(people), "form-INITIAL_FORMS": initial_count} | {
        f"form-{index}-{field}": person[field]
        for index, person in enumerate(people)
        for field, _ in FIELDS
    }


def _save_or_return(request, household, initial):
    payload = _read_signed(
        request.POST.get("confirmation", ""), salt=CONFIRM_SALT, household_id=household.pk
    )
    if request.POST.get("action") == "confirm":
        try:
            update_household(
                AdminActor(request.user),
                household_id=household.pk,
                guests=[NewGuest(**person) for person in payload["people"]],
                version=payload["version"],
                submission=UUID(payload["submission"]),
            )
        except NotAllowed:
            raise PermissionDenied from None
        except ServiceError as problem:
            error = problem.message
        else:
            request.session["household_saved"] = household.pk
            return redirect("dashboard:household", household_id=household.pk)
    else:
        error = ""
    formset = PeopleFormSet(_form_values(payload["people"], len(initial)), initial=initial)
    return _edit_form(request, household, formset, payload["state"], error=error)


def _preview(request, household, initial, formset, state, payload):
    people = formset.cleaned_data
    names = [person["name"] for person in people]
    old_message = payment_message(
        [person["name"] for person in initial], household.payment_message_override
    )
    new_message = payment_message(names, household.payment_message_override)
    try:
        ensure_unique_payment_message(new_message, household_id=household.pk)
    except ServiceError as problem:
        return _edit_form(request, household, formset, state, error=problem.message)

    changes = [
        (f"{old['name']} · {label}", old[field], new[field])
        for old, new in zip(initial, people, strict=False)
        for field, label in FIELDS
        if old[field] != new[field]
    ]
    confirmation = signing.dumps(
        payload | {"people": people, "state": state, "submission": str(uuid4())}, salt=CONFIRM_SALT
    )
    return render(
        request,
        "dashboard/household_confirm.html",
        frame(request, "guests")
        | {
            "names": household_names([person["name"] for person in initial]),
            "confirmation": confirmation,
            "changes": changes,
            "new_people": people[len(initial) :],
            "old_message": old_message,
            "new_message": new_message,
        },
    )


@admin_required
@require_http_methods(["GET", "POST"])
def add_household(request: HttpRequest) -> HttpResponse:
    return _household_editor(request)


@admin_required
@require_http_methods(["GET", "POST"])
def edit_household(request: HttpRequest, household_id: int) -> HttpResponse:
    return _household_editor(request, household_id)


def _household_editor(request, household_id=None):
    if request.user.role != User.Role.COUPLE:
        raise PermissionDenied
    household = get_object_or_404(Household, pk=household_id) if household_id is not None else None
    members = list(household.guests.defer("code")) if household else []
    initial = [
        {"guest_id": member.pk, **{field: getattr(member, field) for field, _ in FIELDS}}
        for member in members
    ]
    version = profile_version(household, members) if household else None
    if request.method == "GET":
        state = signing.dumps(
            {"household": household_id, "version": version, "submission": str(uuid4())},
            salt=FORM_SALT,
        )
        return _edit_form(request, household, PeopleFormSet(initial=initial), state)

    action = request.POST.get("action")
    if household and action in {"confirm", "back"}:
        return _save_or_return(request, household, initial)
    state = request.POST.get("state", "")
    payload = _read_signed(state, salt=FORM_SALT, household_id=household_id)
    if payload["version"] != version:
        return _edit_form(
            request,
            household,
            PeopleFormSet(request.POST, initial=initial),
            state,
            error=STALE_PROFILE,
        )
    if action == "add-person":
        data, added = _with_extra_person(request.POST)
        formset = PeopleFormSet(data, initial=initial)
        if added:
            formset.forms[-1].fields["name"].widget.attrs["autofocus"] = True
        return _edit_form(request, household, formset, state)

    formset = PeopleFormSet(request.POST, initial=initial)
    if not formset.is_valid():
        return _edit_form(request, household, formset, state, show_errors=True)
    if household:
        return _preview(request, household, initial, formset, state, payload)

    try:
        created = create_household(
            AdminActor(request.user),
            [NewGuest(**person) for person in formset.cleaned_data],
            submission=UUID(payload["submission"]),
        )
    except NotAllowed:
        raise PermissionDenied from None
    except ServiceError as problem:
        return _edit_form(request, household, formset, state, error=problem.message)
    request.session["household_saved"] = created.pk
    return redirect("dashboard:household", household_id=created.pk)
