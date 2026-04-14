import uuid
from django.db import models
from apps.tenants.models import Organization


class Transaction(models.Model):

    class Side(models.TextChoices):
        BANK = "BANK", "Bank"
        BOOK = "BOOK", "Book"

    class Status(models.TextChoices):
        UNMATCHED = "UNMATCHED", "Unmatched"
        PENDING_REVIEW = "PENDING_REVIEW", "Pending Review"
        MATCHED = "MATCHED", "Matched"
        EXCEPTION = "EXCEPTION", "Exception"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="transactions"
    )
    session = models.ForeignKey(
        "reconciliation.ReconciliationSession",
        on_delete=models.CASCADE,
        related_name="transactions",
        null=True, blank=True
    )
    side = models.CharField(max_length=10, choices=Side.choices)
    external_id = models.CharField(max_length=200, null=True, blank=True)
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    currency = models.CharField(max_length=3, default="BRL")
    date = models.DateField()
    description = models.TextField()
    description_normalized = models.TextField(blank=True)
    category = models.CharField(max_length=100, null=True, blank=True)
    raw_data = models.JSONField(default=dict)
    source_file = models.CharField(max_length=500, null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.UNMATCHED
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "transactions_transaction"
        indexes = [
            models.Index(fields=["organization", "side"]),
            models.Index(fields=["date", "amount"]),
            models.Index(fields=["status"]),
        ]

    def save(self, *args, **kwargs):
        self.description_normalized = self.description.lower().strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.side} | {self.amount} | {self.date} | {self.description[:50]}"
