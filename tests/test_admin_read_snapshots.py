"""Keep each administrative list consistent with concurrent household removal."""

import pytest
from django.db import connection
from django.urls import reverse

from tests.helpers import log_in_as

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    ("name", "args"),
    [
        ("home", []),
        ("guests", []),
        ("payments", []),
        ("allergies", []),
        ("count", ["kommer-personer"]),
        ("attention-handled", []),
    ],
)
def test_reading_a_list_uses_one_snapshot_for_the_roster(name, args, seeded_with_answers):
    """Separate SELECTs for facts and names must observe the same roster."""
    client = log_in_as("testpar")
    snapshots = []
    test_transaction = connection.atomic_blocks[-1]

    def record_guest_reads(execute, sql, params, many, context):
        if sql.lstrip().upper().startswith("SELECT") and '"wedding_guest"' in sql:
            blocks = context["connection"].atomic_blocks
            snapshots.append(blocks[-1])
        return execute(sql, params, many, context)

    with connection.execute_wrapper(record_guest_reads):
        response = client.get(reverse(f"dashboard:{name}", args=args))

    assert response.status_code == 200
    assert len(snapshots) >= 2
    assert snapshots[0] is not test_transaction
    assert all(snapshot is snapshots[0] for snapshot in snapshots)
