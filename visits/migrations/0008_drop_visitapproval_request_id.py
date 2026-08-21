from django.db import migrations


class Migration(migrations.Migration):
    """
    0005_remove_visitapproval_request only removed the `request` field
    from Django's model *state* (SeparateDatabaseAndState with an empty
    database_operations list) — it never actually dropped the
    request_id column from the database table. On a brand-new database
    that column still gets created (NOT NULL) by 0001_initial, and since
    the model no longer has this field, nothing ever sets it, causing:

        NotNullViolation: null value in column "request_id" of
        relation "visit_approvals" violates not-null constraint

    This migration performs the actual database-level drop that 0005
    skipped. No model state change is needed here since the model
    already doesn't have the field.
    """

    dependencies = [
        ("visits", "0007_alter_visitapproval_appointment"),
    ]

    operations = [
        migrations.RunSQL(
            sql="ALTER TABLE visit_approvals DROP COLUMN IF EXISTS request_id;",
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]
