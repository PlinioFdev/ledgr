from django.contrib import admin
from .models import ReconciliationSession, MatchResult


@admin.register(ReconciliationSession)
class ReconciliationSessionAdmin(admin.ModelAdmin):
    list_display = ("name", "organization", "status", "period_start", "period_end", "created_at")
    list_filter = ("status",)
    search_fields = ("name", "organization__name")


@admin.register(MatchResult)
class MatchResultAdmin(admin.ModelAdmin):
    list_display = ("id", "session", "status", "confidence", "matched_by", "created_at")
    list_filter = ("status", "matched_by")
