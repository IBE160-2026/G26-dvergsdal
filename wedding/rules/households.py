"""Households: how many people one may have, and how the invitation names it.

FR-49, AD-8: a household has at least one person and at most 8. The upper limit
keeps a full RSVP draft inside the 4 KB cookie (AD-8); Rikke confirmed that no
household on the guest list is larger.

FR-7, AD-4, UX-DR51 (Story 1.5): no household name is stored. «for Sigmund og
bestemor» is derived from the guests' names, and the invitation says «deg» to
one invited person and «dere» to more; the words themselves live in the
templates.

FR-71, AD-4: the default payment message «Bryllup Sigmund og bestemor» is
derived from the same names. Story 5.5 allows the couple to override it.

FR-74 (Story 2.6a): a person's and a household's answer state, from the
stored facts. The states are derived, never stored (AD-4).

DW-33 (Story 6.4 follow-up): the RSVP form names each person by their name, so
two people in one household must not have the same name.
"""

from collections.abc import Iterable, Sequence
from unicodedata import normalize

MIN_HOUSEHOLD_SIZE = 1
MAX_HOUSEHOLD_SIZE = 8
# Fits the default even when all eight people use the full 100-character name.
PAYMENT_MESSAGE_MAX_LENGTH = 850
# Invisible in a name: soft hyphen, zero-width space, non-joiner and joiner,
# left-to-right and right-to-left marks, word joiner and the byte-order mark.
_INVISIBLE = dict.fromkeys(map(ord, "\u00ad\u200b\u200c\u200d\u200e\u200f\u2060\ufeff"))


def household_size_problem(count: int) -> str | None:
    """FR-49, AD-8: a Norwegian message when `count` people is not a valid household, else None."""
    if count < MIN_HOUSEHOLD_SIZE:
        return "En husstand må ha minst én person."
    if count > MAX_HOUSEHOLD_SIZE:
        return f"En husstand kan ha høyst {MAX_HOUSEHOLD_SIZE} personer."
    return None


def same_name_as_earlier(names: Sequence[str]) -> dict[int, int]:
    """DW-33: each name equal to an earlier one, as {index: index of the first}.

    Names that read the same count as equal: case, extra or unusual spaces,
    invisible characters and composed or decomposed letters are ignored
    («ola  Hansen» is «Ola Hansen»). `lower`, not `casefold`, so «Strauß» and
    «Strauss», which look different, may both be invited.
    """
    first: dict[str, int] = {}
    repeats: dict[int, int] = {}
    for index, name in enumerate(names):
        visible = normalize("NFKC", name).translate(_INVISIBLE)
        key = " ".join(visible.split()).lower()
        if not key:
            continue
        if key in first:
            repeats[index] = first[key]
        else:
            first[key] = index
    return repeats


def move_name_problem(target_names: Sequence[str], name: str) -> str | None:
    """DW-111: a Norwegian refusal when `name` reads the same as someone in the target.

    Only the moved person counts: two equal names already in the target (from
    before DW-33) are the household form's to show, not a reason to block a move.
    """
    earlier = same_name_as_earlier([*target_names, name]).get(len(target_names))
    if earlier is None:
        return None
    return (
        f"Mål-husstanden har allerede en person som heter «{target_names[earlier]}». "
        "Gi en av dem et navn som skiller dem, for eksempel med etternavnet, "
        "før du flytter personen."
    )


def household_names(names: Sequence[str]) -> str:
    """FR-7, AD-4: the household as the hero's «for …» line names it, in the order given.

    «Synne», «Sigmund og bestemor», «Arild, Marie, Filippa og Leone»; `""` for
    no names.
    """
    if len(names) < 2:
        return "".join(names)
    return f"{', '.join(names[:-1])} og {names[-1]}"


def payment_message(names: Sequence[str], override: str = "") -> str:
    """FR-71, AD-2, AD-4: the message the household writes with its payment.

    Use the couple's adjustment when present. Otherwise derive «Bryllup »
    and the household names, for example «Bryllup Sigmund og bestemor».
    """
    return override or f"Bryllup {household_names(names)}"


def speaks_to_one(household_size: int) -> bool:
    """UX-DR51: True when the invitation says «deg» (one invited person), False for «dere»."""
    return household_size == 1


# FR-74: the three answer states of a person or a household.
COMING = "coming"
NOT_COMING = "not_coming"
NOT_ANSWERED = "not_answered"


def person_state(coming: bool | None) -> str:
    """FR-74, AD-2: a person's state from their «Kommer» (None: no answer sent)."""
    if coming is None:
        return NOT_ANSWERED
    return COMING if coming else NOT_COMING


def household_state(answered: bool, coming: Iterable[bool]) -> str:
    """FR-74, AD-2: a household's state: not answered until it has sent an answer,
    then coming when anyone in it is coming, else not coming."""
    if not answered:
        return NOT_ANSWERED
    return COMING if any(coming) else NOT_COMING
