import os
import joblib
from django.apps import AppConfig

# loaded once when the server starts, shared across all requests
ml_model = None
ml_vectorizer = None


class PredictorConfig(AppConfig):
    """Django app config that loads the ML model and vectorizer into memory at server boot."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "predictor"

    def ready(self):
        """Deserializes both .pkl files once and stores them in module-level variables for request reuse."""
        global ml_model, ml_vectorizer
        from django.conf import settings

        model_path = os.path.join(settings.ML_MODELS_DIR, "sentiment_model.pkl")
        vectorizer_path = os.path.join(settings.ML_MODELS_DIR, "tfidf_vectorizer.pkl")

        if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
            raise FileNotFoundError(
                f"ML model files not found in {settings.ML_MODELS_DIR}. "
                "Run train/train_model.py first."
            )

        ml_model = joblib.load(model_path)
        ml_vectorizer = joblib.load(vectorizer_path)
        print(f"[FeedbackPulse] ML model loaded from {settings.ML_MODELS_DIR}")
