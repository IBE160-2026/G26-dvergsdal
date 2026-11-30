"""Pure price-impact calculation for answered household totals (FR-65)."""

from collections.abc import Iterable, Mapping

from wedding.rules.answer import Answer
from wedding.rules.money import household_total


def changed_total_count(
    answers: Iterable[Answer], current_prices: Mapping[str, int], proposed_prices: Mapping[str, int]
) -> int:
    """Count answers whose household total changes under the proposed prices."""
    return sum(
        household_total(answer, current_prices) != household_total(answer, proposed_prices)
        for answer in answers
    )
