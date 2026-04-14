from dataclasses import dataclass, field
from decimal import Decimal
from typing import Optional
from apps.transactions.models import Transaction


@dataclass
class MatchScore:
    total: Decimal = Decimal("0")
    breakdown: dict = field(default_factory=dict)
    matcher: str = ""
    explanation: list = field(default_factory=list)

    def add(self, key: str, points: Decimal, reason: str):
        self.total += points
        self.breakdown[key] = float(points)
        self.explanation.append(f"{reason} +{points}pts")


class BaseMatcher:
    name: str = "base"
    weight: Decimal = Decimal("1.0")

    def score(self, bank_tx: Transaction, book_tx: Transaction) -> MatchScore:
        raise NotImplementedError

    def can_auto_approve(self, score: MatchScore, threshold: Decimal) -> bool:
        return score.total >= threshold
