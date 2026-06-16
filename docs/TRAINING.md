# Model Training

## Pipeline

Training is a one-time step before running the server. The output is two `.pkl` files that the server loads at boot.

```
Dataset (text + labels)
        ↓
TfidfVectorizer.fit_transform()   learns vocabulary from training data
        ↓
LogisticRegression.fit()          learns positive vs negative patterns
        ↓
joblib.dump()                     saves both objects to models/
        ↓
Server boots → AppConfig.ready() loads both .pkl files into memory
        ↓
Every API request uses the in-memory model — no disk I/O
```

---

## Running training

From the project root:

```bash
python train/train_model.py
```

Actual output from our run:

```
Downloading UCI Sentiment dataset...
Loaded 3000 samples (1500 positive, 1500 negative)
Train: 2400 | Test: 600
Fitting TF-IDF vectorizer...
Training Logistic Regression...

F1 Score: 0.8233

Classification Report:
              precision    recall  f1-score   support
    negative       0.81      0.86      0.83       300
    positive       0.85      0.80      0.82       300
    accuracy                           0.83       600

Saved model and vectorizer to: .../models
```

The F1 score is measured on 600 held-out test samples the model never saw during training. These are the real numbers from this dataset with these parameters.

---

## Training with a different dataset

Only `download_dataset()` in `train/train_model.py` needs to change. The vectorizer, model, evaluation, and saving logic stay exactly the same.

### Data format

A CSV file with two columns. Labels must be `1` (positive) or `0` (negative).

```
text,label
"This product is amazing!",1
"Terrible quality, broke after one day.",0
"Highly recommend it.",1
"Complete waste of money.",0
```

Save it inside the project, for example at `data/my_dataset.csv`.

### Change the loader

Replace the entire `download_dataset()` function in `train/train_model.py` with:

```python
import csv

def download_dataset():
    path = os.path.join(os.path.dirname(__file__), "..", "data", "my_dataset.csv")
    print(f"Loading {path}...")
    texts, labels = [], []
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["text"].strip():
                texts.append(row["text"].strip())
                labels.append(int(row["label"]))
    print(f"Loaded {len(texts)} samples ({labels.count(1)} positive, {labels.count(0)} negative)")
    return texts, labels
```

Leave everything else in the file as is.

### Retrain

```bash
# Windows
del models\sentiment_model.pkl
del models\tfidf_vectorizer.pkl

# macOS / Linux
rm models/sentiment_model.pkl models/tfidf_vectorizer.pkl
```

```bash
python train/train_model.py
```

After training, restart the server so it picks up the new files:

```bash
# Stop with Ctrl+C, then:
python manage.py runserver
```

---

## What affects F1

- **Dataset size** — we trained on 2,400 samples and got F1 0.82. More labeled examples give the model more to learn from.
- **Class balance** — our dataset was exactly 50/50. If one class has significantly more examples, the model tends to favor it.
- **Data quality** — mislabeled examples hurt training. A smaller clean dataset outperforms a larger noisy one.
- **Text clarity** — clear positive/negative language is easier to classify than sarcastic or mixed-sentiment text.

Run `train_model.py` with your data and look at the classification report. If precision and recall are very different between the two classes, check your label balance.

---

## Publicly available datasets

| Dataset | Samples | Source |
|---|---|---|
| UCI Sentiment (default) | 3,000 | `archive.ics.uci.edu/static/public/331/sentiment+labelled+sentences.zip` |
| Stanford IMDb | 25,000 | `ai.stanford.edu/~amaas/data/sentiment/aclImdb_v1.tar.gz` |
| Yelp Reviews | 560,000 | Hugging Face — `yelp_review_full` |
| Amazon Polarity | 3.6M | Hugging Face — `amazon_polarity` |
