# Trains a binary sentiment classifier on real user reviews (IMDb, Amazon, Yelp)
# and saves the model + vectorizer as .pkl files so the API can load them at boot.
# Run this once before starting the server.

import os
import io
import zipfile
import urllib.request
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, classification_report

DATASET_URL = (
    "https://archive.ics.uci.edu/static/public/331/"
    "sentiment+labelled+sentences.zip"
)
MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "models")


def download_dataset():
    """Downloads the UCI Sentiment zip and parses all three review files into text/label lists."""
    print("Downloading UCI Sentiment dataset...")
    with urllib.request.urlopen(DATASET_URL, timeout=30) as response:
        raw = response.read()
    zf = zipfile.ZipFile(io.BytesIO(raw))

    texts, labels = [], []
    # three separate review files in the zip, we use all of them
    target_files = [
        "sentiment labelled sentences/imdb_labelled.txt",
        "sentiment labelled sentences/amazon_cells_labelled.txt",
        "sentiment labelled sentences/yelp_labelled.txt",
    ]
    for name in target_files:
        with zf.open(name) as f:
            for line in f.read().decode("utf-8").splitlines():
                line = line.strip()
                if not line:
                    continue
                parts = line.rsplit("\t", 1)
                if len(parts) == 2:
                    texts.append(parts[0].strip())
                    labels.append(int(parts[1].strip()))

    print(f"Loaded {len(texts)} samples ({labels.count(1)} positive, {labels.count(0)} negative)")
    return texts, labels


def train():
    """Full training pipeline: load data, vectorize, fit model, evaluate, and save .pkl files."""
    texts, labels = download_dataset()

    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )
    print(f"Train: {len(X_train)} | Test: {len(X_test)}")

    print("Fitting TF-IDF vectorizer...")
    vectorizer = TfidfVectorizer(max_features=10_000, ngram_range=(1, 2))
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    print("Training Logistic Regression...")
    model = LogisticRegression(max_iter=1000, C=1.0, solver="lbfgs")
    model.fit(X_train_vec, y_train)

    y_pred = model.predict(X_test_vec)
    f1 = f1_score(y_test, y_pred)
    print(f"\nF1 Score: {f1:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=["negative", "positive"]))

    os.makedirs(MODELS_DIR, exist_ok=True)
    joblib.dump(model, os.path.join(MODELS_DIR, "sentiment_model.pkl"))
    joblib.dump(vectorizer, os.path.join(MODELS_DIR, "tfidf_vectorizer.pkl"))
    print(f"\nSaved model and vectorizer to: {os.path.abspath(MODELS_DIR)}")


if __name__ == "__main__":
    train()
