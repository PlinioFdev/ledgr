from rest_framework import serializers
from .models import UploadedFile


class UploadedFileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UploadedFile
        fields = [
            "id", "side", "original_name", "file_hash",
            "row_count", "status", "column_map",
            "parse_errors", "created_at"
        ]
        read_only_fields = ["id", "file_hash", "row_count", "status", "parse_errors", "created_at"]


class FileUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
    side = serializers.ChoiceField(choices=["BANK", "BOOK"])
    column_map = serializers.JSONField(default=dict)
