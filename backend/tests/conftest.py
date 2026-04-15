import pytest
from decimal import Decimal
from datetime import date


@pytest.fixture
def sample_bank_tx(db):
    from apps.authentication.models import User
    from apps.tenants.models import Organization
    from apps.transactions.models import Transaction

    user = User.objects.create_user(email="test@ledgr.io", password="pass", full_name="Test")
    org = Organization.objects.create(name="Test Org", slug="test-org")

    return Transaction.objects.create(
        organization=org,
        side=Transaction.Side.BANK,
        amount=Decimal("1500.00"),
        date=date(2025, 4, 1),
        description="Pagamento Fornecedor Silva",
        currency="BRL",
    )


@pytest.fixture
def sample_book_tx(db, sample_bank_tx):
    from apps.transactions.models import Transaction

    return Transaction.objects.create(
        organization=sample_bank_tx.organization,
        side=Transaction.Side.BOOK,
        amount=Decimal("1500.00"),
        date=date(2025, 4, 1),
        description="Pgto Forn Silva",
        currency="BRL",
    )
