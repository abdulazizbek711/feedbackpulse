from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from unittest.mock import patch, MagicMock

from .models import PredictionRecord

TOKEN_URL = "/api/auth/token/"
REFRESH_URL = "/api/auth/token/refresh/"
PREDICT_URL = "/api/predict/"


def mock_ml(sentiment="positive", confidence=0.85):
    label = 1 if sentiment == "positive" else 0
    proba = [1 - confidence, confidence] if sentiment == "positive" else [confidence, 1 - confidence]
    ml_model = MagicMock()
    ml_model.predict.return_value = [label]
    ml_model.predict_proba.return_value = [proba]
    ml_vectorizer = MagicMock()
    ml_vectorizer.transform.return_value = MagicMock()
    return ml_model, ml_vectorizer


class JWTAuthTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpass123")

    def test_obtain_token_valid_credentials(self):
        response = self.client.post(TOKEN_URL, {"username": "testuser", "password": "testpass123"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_obtain_token_invalid_credentials(self):
        response = self.client.post(TOKEN_URL, {"username": "testuser", "password": "wrongpassword"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_token(self):
        response = self.client.post(TOKEN_URL, {"username": "testuser", "password": "testpass123"}, format="json")
        refresh = response.data["refresh"]
        response = self.client.post(REFRESH_URL, {"refresh": refresh}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)


class PredictViewTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpass123")
        response = self.client.post(TOKEN_URL, {"username": "testuser", "password": "testpass123"}, format="json")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")

    def test_unauthenticated_request_is_rejected(self):
        self.client.credentials()
        response = self.client.post(PREDICT_URL, {"text": "great movie"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_empty_text_is_rejected(self):
        response = self.client.post(PREDICT_URL, {"text": ""}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_missing_text_field_is_rejected(self):
        response = self.client.post(PREDICT_URL, {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch("predictor.views.ml_store")
    def test_positive_prediction(self, mock_store):
        mock_store.ml_model, mock_store.ml_vectorizer = mock_ml("positive", 0.85)
        response = self.client.post(PREDICT_URL, {"text": "This movie was absolutely fantastic!"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["sentiment"], "positive")
        self.assertEqual(response.data["confidence"], 85.0)
        self.assertIn("id", response.data)
        self.assertIn("created_at", response.data)

    @patch("predictor.views.ml_store")
    def test_negative_prediction(self, mock_store):
        mock_store.ml_model, mock_store.ml_vectorizer = mock_ml("negative", 0.78)
        response = self.client.post(PREDICT_URL, {"text": "Terrible experience, very disappointed."}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["sentiment"], "negative")
        self.assertEqual(response.data["confidence"], 78.0)

    @patch("predictor.views.ml_store")
    def test_prediction_is_saved_to_database(self, mock_store):
        mock_store.ml_model, mock_store.ml_vectorizer = mock_ml("positive", 0.90)
        self.client.post(PREDICT_URL, {"text": "Absolutely loved it!"}, format="json")
        self.assertEqual(PredictionRecord.objects.count(), 1)
        record = PredictionRecord.objects.first()
        self.assertEqual(record.sentiment, "positive")
        self.assertEqual(record.text, "Absolutely loved it!")

    @patch("predictor.views.ml_store")
    def test_response_structure(self, mock_store):
        mock_store.ml_model, mock_store.ml_vectorizer = mock_ml("positive", 0.91)
        response = self.client.post(PREDICT_URL, {"text": "Great product!"}, format="json")
        self.assertIn("id", response.data)
        self.assertIn("text", response.data)
        self.assertIn("sentiment", response.data)
        self.assertIn("confidence", response.data)
        self.assertIn("created_at", response.data)
