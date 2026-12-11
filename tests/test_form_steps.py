"""Which steps the RSVP form has, and the step registry (Stories 2.1, 2.2).

FR-14, UX-DR19, AD-7: `form_steps` for step 1 not completed, someone coming
and nobody coming, over every household shape in seed.toml; `step_position`,
`next_step` and `previous_step`; and the registry's slugs and names in
wedding/rsvp/steps.py, with the addresses a mount builds. Story 2.2: the
seeded days decide overnight stay and meals, a refused or unchosen set
counts as the whole weekend, `first_unfinished`, and the registry's questions
and days. Round five 2b: no hike step, Thursday never adds a step, and
Thursday 25 May is a day in the registry.
"""

import pytest

from tests.helpers import load_seed
from wedding.rsvp.steps import CHECK, CHECK_SLUG, DAYS, KEY_BY_SLUG, STEPS, FormMount
from wedding.rules.days import DAY_KEYS
from wedding.rules.form_steps import (
    STEP_KEYS,
    first_unfinished,
    form_steps,
    next_step,
    previous_step,
    step_position,
)

SEED = load_seed()
ALL = ("who", "days", "overnight", "meals", "allergies")


def test_step_keys_are_in_the_form_order():
    """FR-14: who, days, overnight, meals, allergies (the hike went in round five 2b)."""
    assert STEP_KEYS == ALL


@pytest.mark.parametrize(
    "household", SEED["households"], ids=[household["key"] for household in SEED["households"]]
)
def test_form_steps_over_every_seed_household(household):
    """FR-14, UX-DR19: before step 1 all five count; with the seeded answers, all five
    when anyone comes and only step 1 when nobody does; and every member alone
    coming or not coming."""
    size = len(household["guests"])
    attendance = [guest.get("coming") for guest in household["guests"]]
    assert form_steps(None) == ALL
    if None not in attendance:  # households that have not answered have no answers
        assert form_steps(attendance) == (ALL if any(attendance) else ("who",))
    assert form_steps([False] * size) == ("who",)
    for index in range(size):
        assert form_steps([position == index for position in range(size)]) == ALL


@pytest.mark.parametrize(
    ("steps", "key", "position", "after", "before"),
    [
        (ALL, "who", (1, 5), "days", None),
        (ALL, "days", (2, 5), "overnight", "who"),
        (ALL, "allergies", (5, 5), None, "meals"),
        (("who",), "who", (1, 1), None, None),
    ],
)
def test_position_next_and_previous(steps, key, position, after, before):
    """UX-DR19, AD-7: «Steg n av m», the next step (None is the check page) and the
    previous one (None is before step 1)."""
    assert step_position(steps, key) == position
    assert next_step(steps, key) == after
    assert previous_step(steps, key) == before


@pytest.mark.parametrize("key", ALL[1:])
def test_a_step_that_does_not_apply_goes_on_to_the_check_page(key):
    """AD-7: with nobody coming, every later step's next applicable address is the
    check page, and the step before it is step 1."""
    assert next_step(("who",), key) is None
    assert previous_step(("who",), key) == "who"


def test_step_position_needs_an_applicable_step():
    """UX-DR19: a step that does not apply has no position."""
    with pytest.raises(ValueError, match=r"tuple.index"):
        step_position(("who",), "days")


def test_registry_has_every_step_with_its_slug_and_name():
    """AD-7, UX-DR19: one registry entry per step key, with the Norwegian slugs and
    the names the progress line shows; the check page is `se-over`."""
    assert tuple(STEPS) == STEP_KEYS
    assert {key: (step.slug, step.name) for key, step in STEPS.items()} == {
        "who": ("", "Hvem kommer"),
        "days": ("dager", "Dager"),
        "overnight": ("overnatting", "Overnatting"),
        "meals": ("maltider", "Måltider"),
        "allergies": ("allergier", "Allergier og matbehov"),
    }
    # Stories 2.2 to 2.5: each step's question and fields; step 5 keeps its
    # name as the question.
    assert STEPS["who"].question == "Hvem kommer?"
    # Round five 2b: Rikke's question.
    assert STEPS["days"].question == "Hvilke dager skal dere være med?"
    # Round five 2a (Rikke, 2026-12-09): «Skal du/dere bo på Hardingasete?», «du»
    # for a household of one (UX-DR51); the steps other than 2 and 3 have one form only.
    assert STEPS["overnight"].question == "Skal dere bo på Hardingasete?"
    assert STEPS["overnight"].heading(to_one=True) == "Skal du bo på Hardingasete?"
    assert STEPS["overnight"].heading(to_one=False) == "Skal dere bo på Hardingasete?"
    # UX-DR51 (Rikke, 2026-12-11): step 2 has a «du» form too.
    assert STEPS["days"].heading(to_one=True) == "Hvilke dager skal du være med?"
    others = [step for key, step in STEPS.items() if key not in {"overnight", "days"}]
    assert all(step.heading(to_one=True) == step.question for step in others)
    assert STEPS["meals"].question == "Hvilke måltider skal vi bestille?"
    assert STEPS["allergies"].question == STEPS["allergies"].name
    assert {key: step.fields_template for key, step in STEPS.items()} == {
        "who": "rsvp/includes/who_fields.html",
        "days": "rsvp/includes/days_fields.html",
        "overnight": "rsvp/includes/overnight_fields.html",
        "meals": "rsvp/includes/meals_fields.html",
        "allergies": "rsvp/includes/allergy_fields.html",
    }
    assert CHECK_SLUG == "se-over"
    assert KEY_BY_SLUG == {
        "dager": "days",
        "overnatting": "overnight",
        "maltider": "meals",
        "allergier": "allergies",
        "se-over": CHECK,
    }


def test_mount_builds_every_address():
    """AD-7: step 1 at the base address, the others under it, the check page at
    `se-over/`; None is the check page too."""
    mount = FormMount(base_path="/abc/svar/", cookie_path="/abc/", exit_url="/abc/#svar")
    assert mount.url("who") == "/abc/svar/"
    assert mount.url("days") == "/abc/svar/dager/"
    assert mount.url("allergies") == "/abc/svar/allergier/"
    assert mount.url(CHECK) == "/abc/svar/se-over/"
    assert mount.url(None) == "/abc/svar/se-over/"


# Story 2.2: the days decide overnight stay and meals (FR-15, FR-16, FR-70)

EXPECTED_WITH_DAYS = {
    "sigmund": ALL,
    "arild": ALL,  # Filippa sat+sun, the others all three
    "synne": ("who", "days", "allergies"),  # Saturday only
    "tor": ("who",),
    "eva": ALL,
    "jonas": ("who", "days", "overnight", "meals", "allergies"),  # no Sunday
}


@pytest.mark.parametrize(
    "household",
    [household for household in SEED["households"] if "answered_by" in household],
    ids=lambda household: household["key"],
)
def test_form_steps_with_the_seeded_days(household):
    """FR-14, FR-70, UX-DR19: each answered seed household with its seeded
    days gives its steps."""
    attendance = [guest["coming"] for guest in household["guests"]]
    days = [guest.get("days") for guest in household["guests"]]
    assert form_steps(attendance, days) == EXPECTED_WITH_DAYS[household["key"]]


@pytest.mark.parametrize(
    ("days", "expected"),
    [
        ([["sat"]], ("who", "days", "allergies")),
        ([["fri"]], ("who", "days", "meals", "allergies")),
        ([["thu"]], ("who", "days", "allergies")),  # Thursday opens no stay or meal
        ([["thu", "sat"]], ("who", "days", "allergies")),
        ([["thu", "fri", "sat", "sun"]], ALL),
        ([["sun"]], ("who", "days", "meals", "allergies")),
        ([["sat", "sun"]], ("who", "days", "overnight", "meals", "allergies")),
        ([["fri", "sun"]], ALL),  # refused: counts as the whole weekend
        ([[]], ALL),  # nothing chosen: the whole weekend
        ([None], ALL),
        (None, ALL),
    ],
)
def test_one_person_s_days(days, expected):
    """FR-14, FR-70, UX-DR19: an unchosen or refused set counts as the whole weekend."""
    assert form_steps([True], days) == expected


def test_only_coming_members_count():
    """FR-14: a member who is not coming brings no step, whatever their days."""
    assert form_steps([True, False], [["sat"], ["fri", "sat"]]) == ("who", "days", "allergies")
    assert form_steps([False, False], [["fri"], ["fri"]]) == ("who",)


@pytest.mark.parametrize(
    ("done", "before", "expected"),
    [
        ((), "days", "who"),
        (("who",), "days", None),
        (("who",), "overnight", "days"),
        (("who",), None, "days"),
        (("who", "days"), "allergies", "overnight"),
        (("who", "days", "overnight", "meals"), "allergies", None),
        (("who", "days", "overnight", "meals"), None, "allergies"),
        (ALL, None, None),
    ],
)
def test_first_unfinished(done, before, expected):
    """AD-7: the first applicable step before `before` (None: the check page) not done."""
    assert first_unfinished(ALL, done, before) == expected


def test_first_unfinished_skips_steps_that_do_not_apply():
    """AD-7: only applicable steps count; Saturday only has no overnight or meals."""
    steps = ("who", "days", "allergies")
    assert first_unfinished(steps, ("who", "days"), None) == "allergies"
    assert first_unfinished(steps, ("who", "days", "allergies"), None) is None


def test_registry_has_each_day_with_its_date():
    """FR-14, FR-70: one entry per day key, with weekday, date and label."""
    assert tuple(DAYS) == DAY_KEYS
    assert [day.label for day in DAYS.values()] == [
        "Torsdag 25. mai",
        "Fredag 26. mai",
        "Lørdag 27. mai",
        "Søndag 28. mai",
    ]
