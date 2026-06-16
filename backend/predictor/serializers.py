from rest_framework import serializers
from .models import PredictionRecord


class PredictInputSerializer(serializers.Serializer):
    """Validates the incoming request body — requires a non-empty text field."""

    text = serializers.CharField(min_length=1)


class PredictionSerializer(serializers.ModelSerializer):
    """Serializes a PredictionRecord for the API response."""
    class Meta:
        model = PredictionRecord
        fields = ["id", "text", "sentiment", "confidence", "created_at"]
        read_only_fields = ["id", "sentiment", "confidence", "created_at"]
