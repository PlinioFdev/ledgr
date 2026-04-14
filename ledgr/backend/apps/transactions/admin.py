from django.contrib import admin
from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("side", "amount", "currency", "date", "description", "status", "organization")
    list_filter = ("side", "status", "currency")
    search_fields = ("description", "external_id")
    ordering = ("-date",)
