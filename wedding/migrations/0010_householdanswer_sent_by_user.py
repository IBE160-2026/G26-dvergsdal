import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("wedding", "0009_household_changed_at"),
    ]

    operations = [
        migrations.AddField(
            model_name="householdanswer",
            name="sent_by_user",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="+",
                to="wedding.user",
                verbose_name="sendt av bruker",
            ),
        ),
    ]
