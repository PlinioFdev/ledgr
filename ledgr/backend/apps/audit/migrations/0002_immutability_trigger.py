from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("audit", "0001_initial"),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
            CREATE OR REPLACE FUNCTION prevent_audit_modification()
            RETURNS TRIGGER AS $$
            BEGIN
                RAISE EXCEPTION
                    'AuditEvent records are immutable. Operation % denied.',
                    TG_OP
                    USING ERRCODE = 'restrict_violation';
                RETURN NULL;
            END;
            $$ LANGUAGE plpgsql;

            CREATE TRIGGER audit_event_immutable
            BEFORE UPDATE OR DELETE ON audit_event
            FOR EACH ROW EXECUTE FUNCTION prevent_audit_modification();
            """,
            reverse_sql="""
            DROP TRIGGER IF EXISTS audit_event_immutable ON audit_event;
            DROP FUNCTION IF EXISTS prevent_audit_modification();
            """,
        )
    ]
