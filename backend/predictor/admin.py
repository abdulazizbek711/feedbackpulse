from django.contrib import admin
from .models import PredictionRecord


@admin.register(PredictionRecord)
class PredictionRecordAdmin(admin.ModelAdmin):
    """Admin view for PredictionRecord — read-only list with sentiment filter and truncated text preview."""

    list_display = ("id", "sentiment", "confidence", "text_preview", "created_at")
    list_filter = ("sentiment",)
    readonly_fields = ("text", "sentiment", "confidence", "created_at")

    def text_preview(self, obj):
        """Returns a truncated version of the input text for the admin list column."""
        return obj.text[:60] + "..." if len(obj.text) > 60 else obj.text
    text_preview.short_description = "Text"
