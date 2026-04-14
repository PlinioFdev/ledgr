from rest_framework import serializers
from .models import ReconciliationSession, MatchResult
from apps.transactions.serializers import TransactionSerializer


class ReconciliationSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReconciliationSession
        fields = [
            "id", "name", "period_start", "period_end",
            "status", "intelligence_score", "created_at", "updated_at"
        ]
        read_only_fields = ["id", "status", "intelligence_score", "created_at", "updated_at"]


class ReconciliationSessionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReconciliationSession
        fields = ["name", "period_start", "period_end"]

    def validate(self, data):
        if data["period_start"] > data["period_end"]:
            raise serializers.ValidationError("period_start must be before period_end.")
        return data


class MatchResultSerializer(serializers.ModelSerializer):
    bank_tx = TransactionSerializer(read_only=True)
    book_tx = TransactionSerializer(read_only=True)

    class Meta:
        model = MatchResult
        fields = [
            "id", "status", "confidence", "score_detail",
            "matched_by", "bank_tx", "book_tx",
            "review_note", "created_at"
        ]
        read_only_fields = ["id", "confidence", "score_detail", "matched_by", "created_at"]
