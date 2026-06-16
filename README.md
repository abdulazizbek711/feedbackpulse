# FeedbackPulse — Smart Sentiment REST API

Real-time text sentiment analysis service. Send any text, get back `positive` or `negative` with a confidence score. Every result is stored for analytics and audit.

**Docs:** [System Design](docs/SYSTEM.md) · [API Reference](docs/API.md) · [Model Training](docs/TRAINING.md)

---

## Setup

### 1. Clone and create virtual environment

```bash
git clone git@github.com:abdulazizbek711/feedbackpulse.git
cd feedbackpulse
python -m venv venv
```

```bash
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
```

Fill in `.env`:
```
SECRET_KEY=your-secret-key-here
DEBUG=True
```

Generate a key:
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 4. Train the model

```bash
python train/train_model.py
```

### 5. Set up the database

```bash
cd backend
python manage.py migrate
python manage.py createsuperuser
```

### 6. Run

```bash
python manage.py runserver
```

| URL | Description |
|---|---|
| `http://127.0.0.1:8000/api/docs/` | Swagger UI |
| `http://127.0.0.1:8000/admin/` | Admin panel |
| `http://127.0.0.1:8000/api/predict/` | Prediction endpoint |

---

## Docker

Requires [Docker Desktop](https://www.docker.com/products/docker-desktop/) (works on Windows, macOS, Linux).

### 1. Configure environment

```bash
cp .env.example .env
```

Fill in `.env` with your `SECRET_KEY`. No other changes needed for Docker.

### 2. Build and start

```bash
docker compose up --build
```

On first run the container downloads the dataset and trains the ML model automatically — this takes about a minute. Subsequent starts skip training and boot immediately.

### 3. Create a superuser (first time only)

In a second terminal while the container is running:

```bash
docker compose exec api python backend/manage.py createsuperuser
```

### Stop

```bash
docker compose down
```

The database and trained models are stored in the project directory and persist between container restarts.

| URL | Description |
|---|---|
| `http://localhost:8000/api/docs/` | Swagger UI |
| `http://localhost:8000/admin/` | Admin panel |
| `http://localhost:8000/api/predict/` | Prediction endpoint |
