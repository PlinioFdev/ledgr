import uuid
from django.db import models
from apps.tenants.models import Organization
from apps.reconciliation.models import ReconciliationSession


class UploadedFile(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PROCESSING = "PROCESSING", "Processing"
        DONE = "DONE", "Done"
        FAILED = "FAILED", "Failed"

    class Side(models.TextChoices):
        BANK = "BANK", "Bank"
        BOOK = "BOOK", "Book"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    session = models.ForeignKey(ReconciliationSession, on_delete=models.CASCADE, related_name="uploaded_files")
    side = models.CharField(max_length=10, choices=Side.choices)
    original_name = models.CharField(max_length=255)
    file = models.FileField(upload_to="uploads/%Y/%m/")
    file_hash = models.CharField(max_length=64, null=True, blank=True)
    row_count = models.IntegerField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    column_map = models.JSONField(default=dict)
    parse_errors = models.JSONField(default=list)
    uploaded_by = models.ForeignKey(
        "authentication.User", null=True, on_delete=models.SET_NULL
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ingestion_uploaded_file"

    def __str__(self):
        return f"{self.original_name} ({self.side}) — {self.status}"
