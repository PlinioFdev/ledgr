import pytest
from decimal import Decimal
from datetime import date
from apps.matching.matchers.exact import ExactMatcher
from apps.matching.matchers.fuzzy import FuzzyMatcher
from apps.matching.pipeline import MatchingPipeline
from apps.matching.base import MatchScore


class TestExactMatcher:

    def test_exact_amount_and_date(self, sample_bank_tx, sample_book_tx):
        matcher = ExactMatcher()
        score = matcher.score(sample_bank_tx, sample_book_tx)
        assert score.breakdown.get("exact_amount") == 50
        assert score.breakdown.get("exact_date") == 30
        assert score.total == 80

    def test_near_amount_within_tolerance(self, sample_bank_tx, sample_book_tx):
        sample_book_tx.amount = Decimal("1500.03")
        matcher = ExactMatcher(amount_tolerance=Decimal("0.05"))
        score = matcher.score(sample_bank_tx, sample_book_tx)
        assert "near_amount" in score.breakdown

    def test_amount_outside_tolerance_scores_zero(self, sample_bank_tx, sample_book_tx):
        sample_book_tx.amount = Decimal("9999.00")
        matcher = ExactMatcher(amount_tolerance=Decimal("0.05"))
        score = matcher.score(sample_bank_tx, sample_book_tx)
        assert "exact_amount" not in score.breakdown
        assert "near_amount" not in score.breakdown

    def test_near_date_within_tolerance(self, sample_bank_tx, sample_book_tx):
        sample_book_tx.date = date(2025, 4, 3)
        matcher = ExactMatcher(date_tolerance_days=3)
        score = matcher.score(sample_bank_tx, sample_book_tx)
        assert "near_date" in score.breakdown

    def test_date_outside_tolerance_scores_zero(self, sample_bank_tx, sample_book_tx):
        sample_book_tx.date = date(2025, 4, 10)
        matcher = ExactMatcher(date_tolerance_days=3)
        score = matcher.score(sample_bank_tx, sample_book_tx)
        assert "exact_date" not in score.breakdown
        assert "near_date" not in score.breakdown


class TestFuzzyMatcher:

    def test_high_similarity_scores(self, sample_bank_tx, sample_book_tx):
        matcher = FuzzyMatcher()
        score = matcher.score(sample_bank_tx, sample_book_tx)
        assert score.breakdown.get("description_similarity", 0) > 0
        assert score.breakdown.get("raw_similarity", 0) > 60

    def test_low_similarity_scores_zero(self, sample_bank_tx, sample_book_tx):
        sample_book_tx.description = "Completely Different Text XYZ"
        sample_book_tx.description_normalized = "completely different text xyz"
        matcher = FuzzyMatcher(min_similarity=90.0)
        score = matcher.score(sample_bank_tx, sample_book_tx)
        assert score.breakdown.get("description_similarity", 0) == 0

    def test_exact_description_match(self, sample_bank_tx, sample_book_tx):
        sample_book_tx.description = sample_bank_tx.description
        sample_book_tx.description_normalized = sample_bank_tx.description.lower()
        matcher = FuzzyMatcher()
        score = matcher.score(sample_bank_tx, sample_book_tx)
        assert score.breakdown.get("raw_similarity") == 100.0


class TestMatchingPipeline:

    def test_pipeline_finds_best_match(self, sample_bank_tx, sample_book_tx):
        pipeline = MatchingPipeline()
        result = pipeline.find_best_match(sample_bank_tx, [sample_book_tx])
        assert result is not None
        matched_tx, score = result
        assert matched_tx.id == sample_book_tx.id
        assert score.total > 0

    def test_pipeline_returns_none_for_no_match(self, sample_bank_tx, sample_book_tx):
        sample_book_tx.amount = Decimal("9999.00")
        sample_book_tx.description = "Totally unrelated entry"
        sample_book_tx.description_normalized = "totally unrelated entry"
        pipeline = MatchingPipeline()
        result = pipeline.find_best_match(sample_bank_tx, [sample_book_tx])
        assert result is None

    def test_pipeline_run_matches_pairs(self, sample_bank_tx, sample_book_tx):
        pipeline = MatchingPipeline()
        results = pipeline.run([sample_bank_tx], [sample_book_tx])
        assert len(results) == 1
        assert results[0]["bank_tx"].id == sample_bank_tx.id
        assert results[0]["book_tx"].id == sample_book_tx.id

    def test_auto_approve_above_threshold(self, sample_bank_tx, sample_book_tx):
        pipeline = MatchingPipeline(auto_approve_threshold=Decimal("70"))
        results = pipeline.run([sample_bank_tx], [sample_book_tx])
        assert results[0]["auto_approved"] is True

    def test_unmatched_when_no_candidates(self, sample_bank_tx):
        pipeline = MatchingPipeline()
        results = pipeline.run([sample_bank_tx], [])
        assert results[0]["book_tx"] is None
        assert results[0]["auto_approved"] is False
