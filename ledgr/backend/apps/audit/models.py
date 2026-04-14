import uuid
from django.db import models
from django.conf import settings
from apps.tenants.models import Organization


class AuditEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="audit_events"
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="audit_events"
    )
    actor_ip = models.GenericIPAddressField(null=True, blank=True)
    event_type = models.CharField(max_length=100)
    entity_type = models.CharField(max_length=50)
    entity_id = models.UUIDField()
    payload = models.JSONField(default=dict)
    prev_hash = models.CharField(max_length=64, default="0" * 64)
    this_hash = models.CharField(max_length=64)
    occurred_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "audit_event"
        ordering = ["occurred_at"]
        indexes = [
            models.Index(fields=["organization", "entity_id"]),
            models.Index(fields=["occurred_at"]),
        ]

    def __str__(self):
        return f"{self.event_type} | {self.entity_type}:{self.entity_id} | {self.occurred_at}"
