# Round five 2b (Rikke, 2026-12-09): Thursday 25 May is a day of its own, and the
# Friday hike left the form. Rikke confirmed there are no real answers yet.

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("wedding", "0025_householdanswer_revision"),
    ]

    operations = [
        migrations.AddField(
            model_name="personanswer",
            name="thursday",
            field=models.BooleanField(default=False, verbose_name="torsdag"),
        ),
        migrations.RemoveField(
            model_name="personanswer",
            name="hike",
        ),
    ]
