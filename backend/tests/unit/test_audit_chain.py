import pytest
from apps.audit.service import emit, verify_chain
from apps.tenants.models import Organization
from apps.authentication.models import User


@pytest.fixture
def org(db):
    return Organization.objects.create(name="Audit Test Org", slug="audit-test")


class TestAuditHashChain:

    def test_first_event_uses_genesis_hash(self, org):
        event = emit(
            organization=org,
            event_type="TEST_EVENT",
            entity_type="Test",
            entity_id="00000000-0000-0000-0000-000000000001",
            payload={"test": True},
        )
        assert event.prev_hash == "0" * 64
        assert len(event.this_hash) == 64

    def test_second_event_chains_to_first(self, org):
        e1 = emit(org, "EVENT_1", "Test", "00000000-0000-0000-0000-000000000001", {})
        e2 = emit(org, "EVENT_2", "Test", "00000000-0000-0000-0000-000000000002", {})
        assert e2.prev_hash == e1.this_hash

    def test_chain_verification_passes(self, org):
        emit(org, "EVENT_1", "Test", "00000000-0000-0000-0000-000000000001", {"a": 1})
        emit(org, "EVENT_2", "Test", "00000000-0000-0000-0000-000000000002", {"b": 2})
        emit(org, "EVENT_3", "Test", "00000000-0000-0000-0000-000000000003", {"c": 3})
        result = verify_chain(org)
        assert result["valid"] is True
        assert result["total_events"] == 3
        assert result["broken_at"] is None

    def test_empty_chain_is_valid(self, org):
        result = verify_chain(org)
        assert result["valid"] is True
        assert result["total_events"] == 0

    def test_db_trigger_prevents_tampering(self, org):
        from django.db import connection
        event = emit(org, "IMMUTABLE", "Test", "00000000-0000-0000-0000-000000000001", {})
        with pytest.raises(Exception):
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE audit_event SET event_type = 'TAMPERED' WHERE id = %s",
                    [str(event.id)]
                )
