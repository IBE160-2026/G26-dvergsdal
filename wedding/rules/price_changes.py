"""Pure price-impact calculation for answered household totals (FR-65)."""

from collections.abc import Iterable, Mapping

from wedding.rules.answer import Answer
from wedding.rules.money import household_total


def total_changes(
    answers: Iterable[Answer], current_prices: Mapping[str, int], proposed_prices: Mapping[str, int]
) -> list[tuple[int, int]]:
    """Each answer's household total under the current and the proposed prices, in order."""
    return [
        (household_total(answer, current_prices), household_total(answer, proposed_prices))
        for answer in answers
    ]


def changed_total_count(
    answers: Iterable[Answer], current_prices: Mapping[str, int], proposed_prices: Mapping[str, int]
) -> int:
    """Count answers whose household total changes under the proposed prices."""
    return sum(old != new for old, new in total_changes(answers, current_prices, proposed_prices))
