import structlog
from core.crypto import compute_chain_hash
from .models import AuditEvent
from apps.tenants.models import Organization

logger = structlog.get_logger()


def emit(
    organization: Organization,
    event_type: str,
    entity_type: str,
    entity_id,
    payload: dict,
    actor=None,
    actor_ip: str = None,
) -> AuditEvent:
    last = (
        AuditEvent.objects.filter(organization=organization)
        .order_by("-occurred_at")
        .first()
    )
    prev_hash = last.this_hash if last else "0" * 64

    this_hash = compute_chain_hash(prev_hash, {
        "event_type": event_type,
        "entity_type": entity_type,
        "entity_id": str(entity_id),
        "payload": payload,
    })

    event = AuditEvent.objects.create(
        organization=organization,
        actor=actor,
        actor_ip=actor_ip,
        event_type=event_type,
        entity_type=entity_type,
        entity_id=entity_id,
        payload=payload,
        prev_hash=prev_hash,
        this_hash=this_hash,
    )

    logger.info("audit_event_emitted", event_type=event_type, entity_id=str(entity_id))
    return event


def verify_chain(organization: Organization) -> dict:
    events = AuditEvent.objects.filter(organization=organization).order_by("occurred_at")
    broken_at = None

    for i, event in enumerate(events):
        if i == 0:
            expected_prev = "0" * 64
        else:
            expected_prev = events[i - 1].this_hash

        if event.prev_hash != expected_prev:
            broken_at = str(event.id)
            break

        expected_hash = compute_chain_hash(event.prev_hash, {
            "event_type": event.event_type,
            "entity_type": event.entity_type,
            "entity_id": str(event.entity_id),
            "payload": event.payload,
        })
        if event.this_hash != expected_hash:
            broken_at = str(event.id)
            break

    return {
        "valid": broken_at is None,
        "total_events": events.count(),
        "broken_at": broken_at,
    }
