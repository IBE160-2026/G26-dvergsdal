"""Build per-step field context for the shared RSVP form (Stories 2.1 to 2.5)."""

from wedding.rsvp.draft import Draft
from wedding.rsvp.forms import (
    ATTENDANCE_CHOICES,
    FREE_NOTE,
    GROUPS_FIELD,
    GROUPS_SHOWN,
    NO,
    WHOLE_CHOICES,
    WHOLE_CHOICES_TO_ONE,
    WHOLE_FIELD,
    YES,
    AllergiesForm,
    DaysForm,
    MealsForm,
    OvernightForm,
    WhoIsComingForm,
    allergy_field,
    allergy_none_field,
    attendance_field,
    confirm_field,
    consent_field,
    days_field,
    meals_field,
    note_field,
    overnight_field,
    pay_note,
)
from wedding.rsvp.steps import DAYS
from wedding.rules.allergies import (
    CONFIRM,
    CONFLICT,
    EMPTY,
    NOTE_MAX,
    allergy_problems,
    not_saved,
)
from wedding.rules.days import (
    DAY_CHOICES,
    PICK,
    can_stay_overnight,
    day_error,
    offered_meals,
)
from wedding.rules.money import CABIN

Members = list[tuple[int, str]]
Prices = dict[str, int]
DAY_GROUPS_ANCHOR = "velg-dager"


def _allergy_problems(draft: Draft, guest_id: int, *, couple_form: bool = False) -> tuple[str, ...]:
    """FR-25, FR-27: the draft's validation problems for one member."""
    return allergy_problems(
        draft.alg.get(guest_id, EMPTY),
        draft.cons.get(guest_id),
        guest_id in draft.conf or couple_form,
        guest_id == draft.resp,
    )


def who_fields(
    members: Members, checked: dict[int, bool], show_errors: bool
) -> tuple[dict[str, object], list[dict[str, str]]]:
    """FR-13, FR-22: step 1's groups and error-summary links."""
    rows, errors = [], []
    for guest_id, name in members:
        field = attendance_field(guest_id)
        coming = checked.get(guest_id)
        error = WhoIsComingForm.error_text(name) if show_errors and coming is None else ""
        rows.append(
            {
                "name": name,
                "field": field,
                "value": "" if coming is None else (YES if coming else NO),
                "error": error,
            }
        )
        if error:
            errors.append({"target": f"{field}_{YES}", "text": WhoIsComingForm.summary_text(name)})
    return {"rows": rows, "choices": ATTENDANCE_CHOICES}, errors


def days_fields(
    coming: Members,
    *,
    whole: str | None,
    days: dict[int, list[str]],
    show_groups: bool,
    show_errors: bool,
    to_one: bool = False,
) -> tuple[dict[str, object], list[dict[str, str]]]:
    """FR-14, FR-22, FR-70: step 2's three choices, day groups and errors.

    `to_one` (UX-DR51) gives the «du» form for a household of one.

    Round five 2b: the day groups are always on the page, so rsvp-days.js can show
    them at once on the third choice; `show_groups` says whether the server shows
    them (the template hides and disables them otherwise, so nothing in them is sent).
    """
    whole_error = DaysForm.WHOLE_ERROR if show_errors and whole is None else ""
    summary = DaysForm.WHOLE_SUMMARY_TO_ONE if to_one else DaysForm.WHOLE_SUMMARY
    errors = [{"target": f"{WHOLE_FIELD}_{DAY_CHOICES[0]}", "text": summary}] if whole_error else []
    groups = []
    for guest_id, name in coming:
        field = days_field(guest_id)
        chosen = days.get(guest_id, []) if show_groups else []
        problem = day_error(chosen) if show_errors and show_groups and whole == PICK else None
        error = DaysForm.day_error_text(name, problem) if problem else ""
        boxes = [
            {
                "id": f"{field}_{day.key}",
                "value": day.key,
                "label": day.label,
                "checked": day.key in chosen,
            }
            for day in DAYS.values()
        ]
        groups.append({"name": name, "field": field, "error": error, "boxes": boxes})
        if error:
            errors.append({"target": boxes[0]["id"], "text": DaysForm.day_summary_text(name)})
    fields = {
        "whole_field": WHOLE_FIELD,
        "whole_value": whole or "",
        "whole_choices": WHOLE_CHOICES_TO_ONE if to_one else WHOLE_CHOICES,
        "groups_heading": "Velg dagene" if to_one else "Velg dagene for hver person",
        "pick_value": PICK,
        "whole_error": whole_error,
        "groups_anchor": DAY_GROUPS_ANCHOR,
        "show_groups": show_groups,
        "groups_field": GROUPS_FIELD,
        "groups_shown": GROUPS_SHOWN,
        "groups": groups,
    }
    return fields, errors


def overnight_fields(
    coming: Members,
    *,
    present: dict,
    night: dict[int, bool],
    prices: Prices,
    show_errors: bool,
    to_one: bool = False,
) -> tuple[dict[str, object], list[dict[str, str]]]:
    """FR-16, FR-22, FR-32, FR-70: step 3's groups, price, and errors.

    `to_one` (UX-DR51) gives the «du» form of the notes for a household of one.
    """
    groups, errors = [], []
    for guest_id, name in coming:
        field = overnight_field(guest_id)
        stays = night.get(guest_id)
        error = ""
        if show_errors and stays is None:
            days = present[guest_id]
            if can_stay_overnight(days):
                error = OvernightForm.error_text(name)
            else:
                error = OvernightForm.blocked_text(name, sorted(days))
        groups.append(
            {
                "name": name,
                "field": field,
                "value": "" if stays is None else (YES if stays else NO),
                "error": error,
            }
        )
        if error:
            errors.append({"target": f"{field}_{YES}", "text": OvernightForm.summary_text(name)})
    fields = {
        "lead": OvernightForm.lead(prices[CABIN]),
        "price_label": OvernightForm.PRICE_LABEL,
        "price_unit": OvernightForm.PRICE_UNIT,
        "cabin_price": prices[CABIN],
        "choices": OvernightForm.choices(prices[CABIN]),
        "elsewhere_text": (
            OvernightForm.ELSEWHERE_TEXT_TO_ONE if to_one else OvernightForm.ELSEWHERE_TEXT
        ),
        "thursday_text": (
            (OvernightForm.THURSDAY_TEXT_TO_ONE if to_one else OvernightForm.THURSDAY_TEXT)
            if any("thu" in present[guest_id] for guest_id, _ in coming)
            else ""
        ),
        # FR-32: Rikke struck only the paying sentence; a free room still says so.
        "free_note": "" if prices[CABIN] else FREE_NOTE,
        "groups": groups,
    }
    return fields, errors


def meal_groups(coming: Members, present: dict) -> list[tuple[int, str, tuple[str, ...]]]:
    """FR-15, FR-73: members and the meal keys offered to each."""
    shown = []
    for guest_id, name in coming:
        if offered := offered_meals(present[guest_id]):
            shown.append((guest_id, name, offered))
    return shown


def meals_fields(
    coming: Members, *, present: dict, meals: dict[int, list[str]], prices: Prices
) -> dict[str, object]:
    """FR-15, FR-32, FR-73: step 4's note, hint and meal groups."""
    groups = []
    offered_prices = []
    for guest_id, name, offered in meal_groups(coming, present):
        offered_prices += [prices[meal] for meal in offered]
        field = meals_field(guest_id)
        chosen = meals.get(guest_id, [])
        boxes = [
            {
                "id": f"{field}_{meal}",
                "value": meal,
                "label": MealsForm.meal_label(meal, prices[meal]),
                "checked": meal in chosen,
            }
            for meal in offered
        ]
        groups.append({"name": name, "field": field, "boxes": boxes})
    return {"pay_note": pay_note(offered_prices), "hint": MealsForm.HINT, "groups": groups}


def allergy_fields(
    coming: Members,
    *,
    respondent: int,
    draft: Draft,
    show_errors: bool,
    couple_form: bool = False,
    to_one: bool = False,
) -> tuple[dict[str, object], list[dict[str, str]]]:
    """FR-22, FR-25 to FR-28, UX-DR21: step 5's groups, warning and errors.

    `to_one` (UX-DR51) gives the warning's «du» form for a household of one."""
    groups, errors = [], []
    for guest_id, name in coming:
        entry = draft.alg.get(guest_id, EMPTY)
        consent = draft.cons.get(guest_id)
        problems = (
            _allergy_problems(draft, guest_id, couple_form=couple_form) if show_errors else ()
        )
        none_id = allergy_none_field(guest_id)
        note_id = note_field(guest_id)
        confirm_id = confirm_field(guest_id)
        conflict = AllergiesForm.conflict_text(name) if CONFLICT in problems else ""
        long = AllergiesForm.long_text(name) if show_errors and guest_id in draft.long else ""
        confirm = AllergiesForm.confirm_text(name) if CONFIRM in problems else ""
        if conflict:
            errors.append({"target": none_id, "text": AllergiesForm.conflict_summary(name)})
        if long:
            errors.append({"target": note_id, "text": AllergiesForm.long_summary(name)})
        if confirm:
            errors.append({"target": confirm_id, "text": AllergiesForm.confirm_summary(name)})
        field = allergy_field(guest_id)
        groups.append(
            {
                "name": name,
                "none_field": none_id,
                "none": entry.none,
                "field": field,
                "boxes": [
                    {
                        "id": f"{field}_{key}",
                        "value": key,
                        "label": label,
                        "checked": key in entry.cats,
                    }
                    for key, label in AllergiesForm.categories()
                ],
                "note_field": note_id,
                "note": entry.note,
                "note_label": AllergiesForm.note_label(name),
                "consent_field": consent_field(guest_id),
                "consent_legend": AllergiesForm.consent_legend(name),
                "consent_value": "" if consent is None else (YES if consent else NO),
                "consent_readonly": couple_form,
                "can_edit_allergies": not couple_form or consent is True,
                "consent_text": "Ja, lagring er gitt."
                if consent is True
                else "Nei, lagring er ikke gitt."
                if consent is False
                else "Samtykke er ikke registrert.",
                "confirm_field": confirm_id if guest_id != respondent else "",
                "confirm_label": AllergiesForm.confirm_label(name),
                "confirmed": guest_id in draft.conf,
                "conflict": conflict,
                "long": long,
                "confirm_error": confirm,
            }
        )
    unsaved = set(not_saved([guest_id for guest_id, _ in coming], draft.alg, draft.cons))
    warning_names = [name for guest_id, name in coming if guest_id in unsaved]
    fields = {
        "lead": AllergiesForm.LEAD,
        "warning": AllergiesForm.warning_text(warning_names, to_one=to_one)
        if warning_names and not couple_form
        else "",
        "none_label": AllergiesForm.NONE_LABEL,
        "or_line": AllergiesForm.OR_LINE,
        "note_hint": AllergiesForm.NOTE_HINT,
        "note_max": NOTE_MAX,
        "consent_choices": AllergiesForm.CONSENT_CHOICES,
        "groups": groups,
    }
    return fields, errors
