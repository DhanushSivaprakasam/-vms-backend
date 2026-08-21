from django.db import migrations

DEFAULT_TEMPLATES = [
    {
        "template_name": "Visitor Created",
        "subject": "New visitor: {{ visitor_name }}",
        "content": (
            "{{ visitor_name }} has registered to see you"
            "{% if appointment_date %} on {{ appointment_date }}{% endif %}. "
            "Please review the request."
        ),
    },
    {
        "template_name": "Visitor Approved",
        "subject": "Visitor approved: {{ visitor_name }}",
        "content": "You approved {{ visitor_name }}'s visit.",
    },
    {
        "template_name": "Visitor Rejected",
        "subject": "Visitor rejected: {{ visitor_name }}",
        "content": "You rejected {{ visitor_name }}'s visit.",
    },
    {
        "template_name": "Visitor Checked In",
        "subject": "{{ visitor_name }} has checked in",
        "content": "{{ visitor_name }} has arrived and checked in at reception.",
    },
    {
        "template_name": "Visitor Checked Out",
        "subject": "{{ visitor_name }} has checked out",
        "content": "{{ visitor_name }} has checked out.",
    },
]


def seed_templates(apps, schema_editor):
    Organization = apps.get_model("organization", "Organization")
    NotificationTemplate = apps.get_model("notifications", "NotificationTemplate")

    for organization in Organization.objects.all():
        for template in DEFAULT_TEMPLATES:
            NotificationTemplate.objects.get_or_create(
                organization=organization,
                template_name=template["template_name"],
                defaults={
                    "subject": template["subject"],
                    "content": template["content"],
                },
            )


def remove_templates(apps, schema_editor):
    NotificationTemplate = apps.get_model("notifications", "NotificationTemplate")
    NotificationTemplate.objects.filter(
        template_name__in=[t["template_name"] for t in DEFAULT_TEMPLATES]
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("notifications", "0002_sync_organization_fields"),
    ]

    operations = [
        migrations.RunPython(seed_templates, remove_templates),
    ]
