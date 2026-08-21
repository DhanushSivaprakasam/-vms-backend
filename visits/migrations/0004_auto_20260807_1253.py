from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        (
            "visits",
            "0003_alter_visitrequest_expected_checkin_and_more",
        ),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.AddField(
                    model_name="visitapproval",
                    name="appointment",
                    field=models.ForeignKey(
                        to="visitors.appointment",
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="approvals",
                    ),
                ),
            ],
        ),
    ]