from django.db import models


class PredictionRecord(models.Model):
    """Persists each sentiment prediction — text, label, confidence, and timestamp."""
    SENTIMENT_CHOICES = [
        ("positive", "Positive"),
        ("negative", "Negative"),
    ]

    text = models.TextField()
    sentiment = models.CharField(max_length=10, choices=SENTIMENT_CHOICES)
    confidence = models.FloatField(help_text="Model confidence as a percentage (0–100)")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.sentiment.upper()} {self.confidence:.1f}%] {self.text[:60]}"
