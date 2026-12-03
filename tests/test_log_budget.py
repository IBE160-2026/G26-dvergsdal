"""Story 6.6 follow-up: repeated WARNING and ERROR lines are capped per call site."""

import io
import logging

import pytest
from django.urls import reverse

from config.logging_filters import LogBudget, MaskLinkCodes


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


def _record(msg, *args, name="dashboard.login", level=logging.WARNING, line=36, **extra):
    record = logging.LogRecord(name, level, "dashboard/login_limits.py", line, msg, args, None)
    record.__dict__.update(extra)
    return record


def _refused(i):
    return _record(
        "Admin login %s: user=%s address=%s%s",
        "refused",
        f"user{i:08x}",
        f"addr{i:08x}",
        " retry_after=900",
    )


def test_a_flood_is_cut_after_twenty_lines_and_the_next_window_counts_the_drops():
    clock = Clock()
    budget = LogBudget(clock=clock)
    records = [_refused(i) for i in range(25)]
    assert [budget.filter(record) for record in records] == [True] * 21 + [False] * 4
    assert "dropped" not in records[19].getMessage()
    assert (
        records[20]
        .getMessage()
        .endswith(" (limit reached: similar lines are dropped for the rest of this minute)")
    )

    clock.now += 60
    record = _refused(99)
    assert budget.filter(record)
    assert record.getMessage().endswith(
        " retry_after=900 (4 similar lines were dropped before this one)"
    )
    assert "user00000063" in record.getMessage()

    after = _refused(100)
    assert budget.filter(after)
    assert "dropped" not in after.getMessage()


@pytest.mark.parametrize(
    "other",
    [
        {"name": "wedding.rate_limits"},
        {"level": logging.ERROR},
        {"line": 99},
        {"status_code": 429},
        {"budget_key": "failed"},
    ],
    ids=["logger", "level", "line", "status", "budget_key"],
)
def test_each_source_has_its_own_budget(other):
    budget = LogBudget(per_window=1, clock=Clock())
    assert budget.filter(_record("first", status_code=404, budget_key="refused"))
    assert budget.filter(_record("limit", status_code=404, budget_key="refused"))
    assert not budget.filter(_record("dropped", status_code=404, budget_key="refused"))
    keys = {"status_code": 404, "budget_key": "refused"} | other
    assert budget.filter(_record("elsewhere", **keys))


def test_masked_and_formatted_messages_still_share_their_call_sites_budget():
    """Django's console handler masks (and so formats) `django.*` records before
    the `errors` handler sees them; 404s for different paths share one budget."""
    budget = LogBudget(per_window=2, clock=Clock())
    mask = MaskLinkCodes()
    results = []
    for path in ("/a/", "/b/x/", "/c/y/z/", "/d/"):
        record = _record("%s: %s", "Not Found", path, name="django.request", line=253)
        mask.filter(record)
        results.append(budget.filter(record))
    assert results == [True, True, True, False]


def test_a_message_that_cannot_be_formatted_still_passes_without_the_note():
    budget = LogBudget(per_window=0, clock=Clock())
    record = _record("%s %s", "only one")
    assert budget.filter(record)
    assert record.msg == "%s %s"


def test_the_errors_handler_masks_first_then_applies_the_budget():
    (handler,) = [h for h in logging.getLogger().handlers if h.filters]
    assert [type(f) for f in handler.filters] == [MaskLinkCodes, LogBudget]
    assert handler.level == logging.WARNING


@pytest.mark.django_db
def test_through_the_configured_logging_a_refusal_flood_is_capped(client, seeded_with_answers):
    """End to end: 5 failed and 25 refused logins through the real `errors`
    handler give 5 failed lines, 20 refused lines and the limit note, and the
    same for Django's 429 lines."""
    (handler,) = [h for h in logging.getLogger().handlers if h.filters]
    (budget,) = [f for f in handler.filters if isinstance(f, LogBudget)]
    stream = io.StringIO()
    old_stream = handler.setStream(stream)
    budget._budgets.clear()
    try:
        for _ in range(30):
            client.post(
                reverse("dashboard:login"),
                {"username": "testpar", "password": "incorrect"},
                REMOTE_ADDR="192.0.2.55",
            )
    finally:
        handler.setStream(old_stream)
        budget._budgets.clear()
    lines = stream.getvalue().splitlines()
    assert sum("Admin login failed" in line for line in lines) == 5
    refused = [line for line in lines if "Admin login refused" in line]
    assert len(refused) == 21
    assert refused[-1].endswith(
        "(limit reached: similar lines are dropped for the rest of this minute)"
    )
    too_many = [line for line in lines if line.startswith("Too Many Requests")]
    assert len(too_many) == 21
