from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema

from predictor import apps as ml_store
from .models import PredictionRecord
from .serializers import PredictInputSerializer, PredictionSerializer

LABEL_MAP = {0: "negative", 1: "positive"}


@extend_schema(
    request=PredictInputSerializer,
    responses={201: PredictionSerializer},
    description="Analyze the sentiment of the provided text. Returns prediction label and confidence score.",
)
class PredictView(APIView):
    """Handles POST /api/predict/ — runs ML inference and saves the result to the database."""

    def post(self, request):
        """Validates input, runs TF-IDF + LogReg inference, persists the result, and returns 201."""
        input_serializer = PredictInputSerializer(data=request.data)
        if not input_serializer.is_valid():
            return Response(input_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        text = input_serializer.validated_data["text"].strip()

        vec = ml_store.ml_vectorizer.transform([text])
        label_index = ml_store.ml_model.predict(vec)[0]
        proba = ml_store.ml_model.predict_proba(vec)[0]
        confidence = round(float(proba[label_index]) * 100, 2)
        sentiment = LABEL_MAP[label_index]

        record = PredictionRecord.objects.create(
            text=text,
            sentiment=sentiment,
            confidence=confidence,
        )

        serializer = PredictionSerializer(record)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
