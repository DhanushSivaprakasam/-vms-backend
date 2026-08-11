from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("visits", "0005_remove_visitapproval_request"),
    ]

    operations = [

        # Add appointment_id column to PostgreSQL
        migrations.AddField(
            model_name="visitapproval",
            name="appointment",
            field=models.ForeignKey(
                to="visitors.appointment",
                on_delete=django.db.models.deletion.CASCADE,
                related_name="approvals",
                null=True,
                blank=True,
            ),
        ),
    ]