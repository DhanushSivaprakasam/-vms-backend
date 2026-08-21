import django.db.models.deletion
from django.db import migrations, models


def backfill_organization(apps, schema_editor):
    """
    Populate the new `organization` FK on Notification, NotificationTemplate
    and NotificationPreference from the related user's organization, so the
    field can be made NOT NULL in the next step without dropping data.
    """
    Notification = apps.get_model("notifications", "Notification")
    NotificationPreference = apps.get_model("notifications", "NotificationPreference")

    for notification in Notification.objects.select_related("user").all():
        if notification.user_id and notification.organization_id is None:
            notification.organization_id = notification.user.org_id_id
            notification.save(update_fields=["organization"])

    for preference in NotificationPreference.objects.select_related("user").all():
        if preference.user_id and preference.organization_id is None:
            preference.organization_id = preference.user.org_id_id
            preference.save(update_fields=["organization"])

    # NotificationTemplate has no user FK to backfill from. Any existing
    # templates are assigned to the first organization found; in practice
    # this table is expected to be empty in every environment that hasn't
    # already been patched by hand.
    NotificationTemplate = apps.get_model("notifications", "NotificationTemplate")
    Organization = apps.get_model("organization", "Organization")
    default_org = Organization.objects.order_by("org_id").first()
    if default_org:
        NotificationTemplate.objects.filter(organization__isnull=True).update(
            organization_id=default_org.pk
        )


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("organization", "0001_initial"),
        ("notifications", "0001_initial"),
    ]

    operations = [
        # --- Step 1: add nullable FK columns -------------------------------
        migrations.AddField(
            model_name="notification",
            name="organization",
            field=models.ForeignKey(
                to="organization.organization",
                on_delete=django.db.models.deletion.CASCADE,
                related_name="notifications",
                null=True,
            ),
        ),
        migrations.AddField(
            model_name="notificationtemplate",
            name="organization",
            field=models.ForeignKey(
                to="organization.organization",
                on_delete=django.db.models.deletion.CASCADE,
                related_name="notification_templates",
                null=True,
            ),
        ),
        migrations.AddField(
            model_name="notificationpreference",
            name="organization",
            field=models.ForeignKey(
                to="organization.organization",
                on_delete=django.db.models.deletion.CASCADE,
                related_name="notification_preferences",
                null=True,
            ),
        ),

        # --- Step 2: backfill from existing user relationships -------------
        migrations.RunPython(backfill_organization, noop_reverse),

        # --- Step 3: enforce NOT NULL now that data is backfilled -----------
        migrations.AlterField(
            model_name="notification",
            name="organization",
            field=models.ForeignKey(
                to="organization.organization",
                on_delete=django.db.models.deletion.CASCADE,
                related_name="notifications",
            ),
        ),
        migrations.AlterField(
            model_name="notificationtemplate",
            name="organization",
            field=models.ForeignKey(
                to="organization.organization",
                on_delete=django.db.models.deletion.CASCADE,
                related_name="notification_templates",
            ),
        ),
        migrations.AlterField(
            model_name="notificationpreference",
            name="organization",
            field=models.ForeignKey(
                to="organization.organization",
                on_delete=django.db.models.deletion.CASCADE,
                related_name="notification_preferences",
            ),
        ),

        # --- Step 4: template uniqueness is per-organization, not global ---
        migrations.AlterField(
            model_name="notificationtemplate",
            name="template_name",
            field=models.CharField(max_length=100),
        ),
        migrations.AlterUniqueTogether(
            name="notificationtemplate",
            unique_together={("organization", "template_name")},
        ),

        # --- Step 5: align NotificationLog.status column length with model -
        migrations.AlterField(
            model_name="notificationlog",
            name="status",
            field=models.CharField(
                max_length=20,
                choices=[
                    ("SENT", "Sent"),
                    ("FAILED", "Failed"),
                    ("PENDING", "Pending"),
                ],
                default="PENDING",
            ),
        ),
    ]
