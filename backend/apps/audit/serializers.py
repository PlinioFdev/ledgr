from rest_framework import serializers
from .models import AuditEvent


class AuditEventSerializer(serializers.ModelSerializer):
    actor_email = serializers.EmailField(source="actor.email", read_only=True, default=None)

    class Meta:
        model = AuditEvent
        fields = [
            "id", "event_type", "entity_type", "entity_id",
            "actor_email", "actor_ip", "payload",
            "prev_hash", "this_hash", "occurred_at"
        ]
        read_only_fields = fields
