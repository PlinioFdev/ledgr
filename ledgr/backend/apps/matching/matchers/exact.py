from decimal import Decimal
from datetime import timedelta
from apps.transactions.models import Transaction
from apps.matching.base import BaseMatcher, MatchScore


class ExactMatcher(BaseMatcher):
    name = "EXACT"

    def __init__(self, date_tolerance_days: int = 0, amount_tolerance: Decimal = Decimal("0")):
        self.date_tolerance_days = date_tolerance_days
        self.amount_tolerance = amount_tolerance

    def score(self, bank_tx: Transaction, book_tx: Transaction) -> MatchScore:
        s = MatchScore(matcher=self.name)

        # Amount
        amount_diff = abs(bank_tx.amount - book_tx.amount)
        if amount_diff == 0:
            s.add("exact_amount", Decimal("50"), "Exact amount match")
        elif amount_diff <= self.amount_tolerance:
            s.add("near_amount", Decimal("35"), f"Amount within tolerance (diff={amount_diff})")

        # Date
        date_diff = abs((bank_tx.date - book_tx.date).days)
        if date_diff == 0:
            s.add("exact_date", Decimal("30"), "Exact date match")
        elif date_diff <= self.date_tolerance_days:
            points = Decimal("30") - Decimal(str(date_diff * 3))
            s.add("near_date", max(points, Decimal("5")), f"Date within {date_diff} day(s)")

        return s
