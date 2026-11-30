"""Create the unmanaged Django DatabaseCache table for rate limits."""

from django.core.management import call_command
from django.db import migrations


def create_rate_limit_cache(apps, schema_editor):
    call_command(
        "createcachetable",
        "wedding_rate_limits",
        database=schema_editor.connection.alias,
        verbosity=0,
    )


class Migration(migrations.Migration):
    dependencies = [("wedding", "0017_preserve_voided_payments_on_removal")]

    # Older application code ignores this cache. Leaving it in place also
    # makes reversing and reapplying the migration safe.
    operations = [migrations.RunPython(create_rate_limit_cache, migrations.RunPython.noop)]
