#!/bin/sh
set -e

# Train ML model on first run if .pkl files are not present
if [ ! -f /app/models/sentiment_model.pkl ] || [ ! -f /app/models/tfidf_vectorizer.pkl ]; then
    echo "[FeedbackPulse] Training ML model (first run, this may take a minute)..."
    python train/train_model.py
fi

echo "[FeedbackPulse] Applying database migrations..."
python backend/manage.py migrate --noinput

echo "[FeedbackPulse] Starting server on 0.0.0.0:8000..."
exec python backend/manage.py runserver 0.0.0.0:8000
