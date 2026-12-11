"""Which days a guest comes, and what those days open up (Story 2.2).

FR-14, FR-70: a person comes on one or more of the wedding weekend's three
days, and the days must follow each other: Friday and Sunday without Saturday
is refused. Round five 2b (Rikke, 2026-12-09, «Torsdag fritt»): Thursday 25 May
can be ticked with any days, also alone; the rules for Friday to Sunday ignore
it, and «hele helgen» (`WHOLE_WEEKEND`) is still Friday to Sunday, so the
cabin, the meals and the overnight rule never look at Thursday. The keys are
the ones seed.toml uses; the names and dates the form shows live in the step
registry (wedding/rsvp/steps.py, `DAYS`).

FR-16, FR-70: overnight stay needs two or more days in a row, since a cabin is
booked for the nights between them. FR-15, FR-73: the paid meals a person can
be offered follow from their days: Friday dinner on Friday, Saturday breakfast
only after a night from Friday to Saturday, and Sunday breakfast on Sunday.
The meal keys match `programme_prices` (wedding/selectors.py) and seed.toml;
Story 2.3 builds the questions on them, in the order of `MEAL_KEYS`.

The days question has three answers (`DAY_CHOICES`, round five 2b): everyone
Friday to Sunday (`WEEKEND`), everyone Thursday to Sunday (`EARLY`), or days
chosen per person (`PICK`). The Friday hike (FR-17) was removed in round five
2b: it is now in the programme's «komme tidligere» sheet.
"""

from collections.abc import Iterable

THURSDAY = "thu"
# FR-14: the weekend's days, Friday to Sunday; «hele helgen» is these three.
WEEKEND_KEYS = ("fri", "sat", "sun")
# FR-14, round five 2b: every day a person can tick, in the order the form shows them.
DAY_KEYS = (THURSDAY, *WEEKEND_KEYS)
WHOLE_WEEKEND = frozenset(WEEKEND_KEYS)
# Round five 2b: Thursday to Sunday, what «… og vi ønsker å komme tidligere» gives everyone.
THURSDAY_TO_SUNDAY = frozenset(DAY_KEYS)

# Round five 2b: the three answers to «Hvilke dager skal dere være med?», in form order.
WEEKEND = "weekend"
EARLY = "early"
PICK = "pick"
DAY_CHOICES = (WEEKEND, EARLY, PICK)
# FR-15, FR-73: the paid meals, in the order `offered_meals` returns them.
MEAL_KEYS = ("friday_dinner", "saturday_breakfast", "sunday_breakfast")

# FR-14, FR-70: what `day_error` returns for a set that is not allowed.
NO_DAY = "none"
GAP = "gap"


def _day_set(days: Iterable[str]) -> frozenset[str]:
    """FR-14: `days` as a set; a key that is not a day raises ValueError."""
    chosen = frozenset(days)
    unknown = chosen - THURSDAY_TO_SUNDAY
    if unknown:
        raise ValueError(f"Unknown day keys: {sorted(unknown)}")
    return chosen


def day_error(days: Iterable[str]) -> str | None:
    """FR-14, FR-70: None for an allowed set of days, else what is wrong with it.

    Allowed are one day, Friday and Saturday, Saturday and Sunday, and all
    three, each with or without Thursday, and Thursday alone. An empty set
    gives `"none"`, and Friday and Sunday without Saturday `"gap"`. A key
    that is not in `DAY_KEYS` raises ValueError.
    """
    chosen = _day_set(days)
    if not chosen:
        return NO_DAY
    if {"fri", "sun"} <= chosen and "sat" not in chosen:
        return GAP
    return None


def weekend_days(days: Iterable[str]) -> frozenset[str]:
    """Round five 2b: the Friday-to-Sunday days of `days`, Thursday left out."""
    return _day_set(days) & WHOLE_WEEKEND


def can_stay_overnight(days: Iterable[str]) -> bool:
    """FR-16, FR-70: True for an allowed set with two or more weekend days in a row.

    Thursday does not count: its lodging is not booked in the form (round five 2b).
    """
    chosen = _day_set(days)
    return day_error(chosen) is None and len(chosen & WHOLE_WEEKEND) >= 2


def offered_meals(days: Iterable[str]) -> tuple[str, ...]:
    """FR-15, FR-73: the paid meals a person with these days can be offered, in order.

    `friday_dinner` when Friday is in the set, `saturday_breakfast` when both
    Friday and Saturday are (the night between them), and `sunday_breakfast`
    when Sunday is. Saturday's lunch and dinner are not asked.
    """
    chosen = _day_set(days)
    meals = []
    if "fri" in chosen:
        meals.append("friday_dinner")
    if {"fri", "sat"} <= chosen:
        meals.append("saturday_breakfast")
    if "sun" in chosen:
        meals.append("sunday_breakfast")
    return tuple(meals)


def whole_choice(days: Iterable[Iterable[str]]) -> str:
    """Round five 2b: the days answer that gives every coming person their `days`.

    `WEEKEND` when everyone has Friday to Sunday, `EARLY` when everyone has
    Thursday to Sunday, otherwise `PICK`. `days` holds one set per coming person.
    """
    sets = {frozenset(chosen) for chosen in days}
    if sets == {WHOLE_WEEKEND}:
        return WEEKEND
    if sets == {THURSDAY_TO_SUNDAY}:
        return EARLY
    return PICK
