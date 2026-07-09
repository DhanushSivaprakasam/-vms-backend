from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("visitors", "0002_remove_appointment_created_by"),
    ]

    operations = [
        migrations.AddField(
            model_name="appointment",
            name="remarks",
            field=models.TextField(blank=True, null=True),
        ),
    ]