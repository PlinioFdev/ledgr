import uuid
from django.db import models
from django.conf import settings
from apps.tenants.models import Organization


class ReconciliationSession(models.Model):

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        PROCESSING = "PROCESSING", "Processing"
        REVIEW = "REVIEW", "Review"
        PENDING_APPROVAL = "PENDING_APPROVAL", "Pending Approval"
        CLOSED = "CLOSED", "Closed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="sessions"
    )
    name = models.CharField(max_length=200)
    period_start = models.DateField()
    period_end = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT
    )
    closed_at = models.DateTimeField(null=True, blank=True)
    closed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="closed_sessions"
    )
    report_key = models.CharField(max_length=500, null=True, blank=True)
    report_hash = models.CharField(max_length=64, null=True, blank=True)
    intelligence_score = models.IntegerField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="created_sessions"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reconciliation_session"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.organization}) — {self.status}"


class MatchResult(models.Model):

    class Status(models.TextChoices):
        AUTO_MATCHED = "AUTO_MATCHED", "Auto Matched"
        MANUALLY_MATCHED = "MANUALLY_MATCHED", "Manually Matched"
        REJECTED = "REJECTED", "Rejected"
        EXCEPTION = "EXCEPTION", "Exception"

    class Matcher(models.TextChoices):
        EXACT = "EXACT", "Exact"
        FUZZY = "FUZZY", "Fuzzy"
        RULE = "RULE", "Rule"
        ML = "ML", "ML"
        MANUAL = "MANUAL", "Manual"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(
        ReconciliationSession,
        on_delete=models.CASCADE,
        related_name="match_results"
    )
    bank_tx = models.OneToOneField(
        "transactions.Transaction",
        on_delete=models.PROTECT,
        related_name="bank_match"
    )
    book_tx = models.OneToOneField(
        "transactions.Transaction",
        on_delete=models.PROTECT,
        related_name="book_match"
    )
    status = models.CharField(max_length=20, choices=Status.choices)
    confidence = models.DecimalField(max_digits=5, decimal_places=2)
    score_detail = models.JSONField(default=dict)
    matched_by = models.CharField(max_length=10, choices=Matcher.choices)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_matches"
    )
    review_note = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reconciliation_match_result"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Match {self.id} — {self.status} ({self.confidence}%)"
