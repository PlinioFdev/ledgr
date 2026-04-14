from decimal import Decimal
from rapidfuzz import fuzz
from apps.transactions.models import Transaction
from apps.matching.base import BaseMatcher, MatchScore


class FuzzyMatcher(BaseMatcher):
    name = "FUZZY"

    def __init__(self, min_similarity: float = 60.0):
        self.min_similarity = min_similarity

    def score(self, bank_tx: Transaction, book_tx: Transaction) -> MatchScore:
        s = MatchScore(matcher=self.name)

        bank_desc = bank_tx.description_normalized or bank_tx.description.lower().strip()
        book_desc = book_tx.description_normalized or book_tx.description.lower().strip()

        ratio = fuzz.token_sort_ratio(bank_desc, book_desc)

        if ratio >= 90:
            s.add("description_similarity", Decimal("20"), f"Very high description similarity ({ratio}%)")
        elif ratio >= 75:
            s.add("description_similarity", Decimal("13"), f"High description similarity ({ratio}%)")
        elif ratio >= self.min_similarity:
            s.add("description_similarity", Decimal("6"), f"Moderate description similarity ({ratio}%)")

        s.breakdown["raw_similarity"] = ratio
        return s
