# System Design

## What this is

A REST API that takes any text input and returns whether the sentiment is positive or negative, along with a confidence score. Every prediction is stored in a database. The service is secured with JWT authentication.

---

## Technology Choices

**scikit-learn — TF-IDF + Logistic Regression**

TF-IDF converts raw text into numerical vectors by scoring words based on how often they appear in a document versus across all documents. Words like "the" appear everywhere and score low. Words like "terrible" appear in specific contexts and score high. Logistic Regression then learns which word patterns separate positive from negative text.

This combination is the industry baseline for binary text classification — fast to train, no GPU required, produces calibrated probability scores, and is fully explainable. Used in spam filters, support ticket routing, and review moderation at scale.

**Django + Django REST Framework**

Django handles the database, ORM, admin panel, and routing out of the box. DRF adds serialization, API views, and authentication on top. The ORM means if you swap SQLite for PostgreSQL in production, not a single line of application code changes.

**JWT via djangorestframework-simplejwt**

JSON Web Tokens are stateless — the token itself contains the user identity and expiry time, signed with the server's secret key. No database lookup happens on every request, just a cryptographic verification. Tokens expire automatically (1 hour for access, 7 days for refresh), which limits damage if a token is ever stolen.

**drf-spectacular**

Auto-generates an OpenAPI schema from your existing views and serializers, then serves a Swagger UI at `/api/docs/`. No manual documentation to maintain — the docs stay in sync with the code automatically.

**python-dotenv**

Loads environment variables from a `.env` file into `os.environ` at startup. Keeps secrets like `SECRET_KEY` out of source code.

---

## How the system is structured

```
feedbackpulse/
├── train/
│   └── train_model.py       # standalone training script
├── models/
│   ├── sentiment_model.pkl  # trained LogisticRegression
│   └── tfidf_vectorizer.pkl # fitted TfidfVectorizer
├── backend/
│   ├── core/
│   │   ├── settings.py      # all config, reads from .env
│   │   └── urls.py          # top-level routing
│   └── predictor/
│       ├── apps.py          # loads ML model into memory at server boot
│       ├── models.py        # PredictionRecord database model
│       ├── serializers.py   # input validation + response shaping
│       ├── views.py         # POST /api/predict/ logic
│       ├── urls.py          # API route definitions
│       ├── admin.py         # admin panel config
│       └── tests.py         # unit tests
├── .env                     # secrets, never committed
├── .env.example             # template for .env
└── requirements.txt
```

---

## Request lifecycle

When a client sends `POST /api/predict/` with some text:

1. JWT middleware reads the `Authorization` header, decodes the token, verifies the signature and expiry. If invalid — 401 returned immediately.
2. `PredictInputSerializer` validates the request body. If `text` is missing or empty — 400 returned.
3. `ml_vectorizer.transform([text])` converts the text to a TF-IDF vector using the vocabulary learned during training.
4. `ml_model.predict(vec)` returns the predicted label. `ml_model.predict_proba(vec)` returns the probability for each class.
5. `PredictionRecord.objects.create(...)` saves the result to the database.
6. `PredictionSerializer` shapes the response and returns HTTP 201.

The model and vectorizer are loaded into memory once when the server starts (`AppConfig.ready()`). Every request reuses those in-memory objects — no disk I/O per request.

---

## Authentication flow

```
1. POST /api/auth/token/ with username + password
   → returns access token (1h) + refresh token (7d)

2. Every request:
   Authorization: Bearer <access_token>
   → JWT validated cryptographically, no DB query

3. When access token expires:
   POST /api/auth/token/refresh/ with refresh token
   → returns new access token, no re-login needed
```

Nothing is stored in the database during this process. The token itself carries the user ID and expiry time. Django validates everything using `SECRET_KEY`.

---

## Database

SQLite for local development. One table: `predictor_predictionrecord`.

| Column | Type | Description |
|---|---|---|
| id | Integer | Auto-incremented primary key |
| text | Text | Raw input from the user |
| sentiment | Varchar | `positive` or `negative` |
| confidence | Float | Model confidence 0–100 |
| created_at | DateTime | Auto-set on creation |

Storing every prediction serves three purposes: audit trail, sentiment trend analytics over time, and future retraining data.
