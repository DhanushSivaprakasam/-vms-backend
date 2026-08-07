from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        (
            "visits",
            "0004_auto_20260807_1253",
        ),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.RemoveField(
                    model_name="visitapproval",
                    name="request",
                ),
            ],
        ),
    ]