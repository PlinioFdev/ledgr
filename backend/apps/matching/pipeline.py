from decimal import Decimal
from typing import Optional
from apps.transactions.models import Transaction
from apps.matching.base import BaseMatcher, MatchScore
from apps.matching.matchers.exact import ExactMatcher
from apps.matching.matchers.fuzzy import FuzzyMatcher


DEFAULT_AUTO_APPROVE_THRESHOLD = Decimal("70")


class MatchingPipeline:
    def __init__(
        self,
        matchers: Optional[list[BaseMatcher]] = None,
        auto_approve_threshold: Decimal = DEFAULT_AUTO_APPROVE_THRESHOLD,
    ):
        self.matchers = matchers or self._default_matchers()
        self.auto_approve_threshold = auto_approve_threshold

    def _default_matchers(self) -> list[BaseMatcher]:
        return [
            ExactMatcher(date_tolerance_days=3, amount_tolerance=Decimal("0.05")),
            FuzzyMatcher(min_similarity=60.0),
        ]

    def score_pair(self, bank_tx: Transaction, book_tx: Transaction) -> MatchScore:
        combined = MatchScore(matcher="PIPELINE")
        for matcher in self.matchers:
            result = matcher.score(bank_tx, book_tx)
            combined.total += result.total
            combined.breakdown.update(result.breakdown)
            combined.explanation.extend(result.explanation)
            if result.total > 0:
                combined.matcher = result.matcher
        return combined

    def find_best_match(
        self, bank_tx: Transaction, candidates: list[Transaction]
    ) -> Optional[tuple[Transaction, MatchScore]]:
        best_tx = None
        best_score = None

        for candidate in candidates:
            score = self.score_pair(bank_tx, candidate)
            if score.total > 0:
                if best_score is None or score.total > best_score.total:
                    best_tx = candidate
                    best_score = score

        if best_tx is None or best_score.total < Decimal("40"):
            return None
        return best_tx, best_score

    def run(
        self, bank_transactions: list[Transaction], book_transactions: list[Transaction]
    ) -> list[dict]:
        results = []
        unmatched_book = list(book_transactions)

        for bank_tx in bank_transactions:
            match = self.find_best_match(bank_tx, unmatched_book)
            if match:
                book_tx, score = match
                auto = score.total >= self.auto_approve_threshold
                results.append({
                    "bank_tx": bank_tx,
                    "book_tx": book_tx,
                    "score": score,
                    "auto_approved": auto,
                })
                unmatched_book.remove(book_tx)
            else:
                results.append({
                    "bank_tx": bank_tx,
                    "book_tx": None,
                    "score": None,
                    "auto_approved": False,
                })

        return results
