"""Price impacts count changed household totals through the shared rule (FR-65)."""

from wedding.rules.answer import Answer
from wedding.rules.price_changes import changed_total_count, total_changes


def test_changed_total_count_counts_households_once_and_ignores_unchanged_answers():
    answers = [
        Answer(
            attendance={1: True, 2: True},
            whole="weekend",
            night={1: True, 2: True},
            meals={1: ["friday_dinner"], 2: ["friday_dinner"]},
        ),
        Answer(attendance={3: False}, whole=None),
    ]
    current = {
        "cabin_weekend": 1500,
        "friday_dinner": 340,
        "saturday_breakfast": 260,
        "sunday_breakfast": 260,
    }
    proposed = current | {"cabin_weekend": 2000, "friday_dinner": 500}

    assert changed_total_count(answers, current, proposed) == 1


def test_changed_total_count_is_zero_when_changed_price_is_not_used():
    answer = Answer(attendance={1: True}, whole="weekend", night={1: False}, meals={1: []})
    current = {
        "cabin_weekend": 1500,
        "friday_dinner": 340,
        "saturday_breakfast": 260,
        "sunday_breakfast": 260,
    }

    assert changed_total_count([answer], current, current | {"cabin_weekend": 2000}) == 0


def test_total_changes_gives_each_answer_its_total_before_and_after_in_order():
    staying = Answer(attendance={1: True}, whole="weekend", night={1: True}, meals={1: []})
    not_coming = Answer(attendance={2: False}, whole=None)
    current = {
        "cabin_weekend": 1500,
        "friday_dinner": 340,
        "saturday_breakfast": 260,
        "sunday_breakfast": 260,
    }

    changes = total_changes([staying, not_coming], current, current | {"cabin_weekend": 2000})

    assert changes == [(1500, 2000), (0, 0)]
