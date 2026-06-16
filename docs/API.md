# API Reference

Base URL: `http://127.0.0.1:8000`

Interactive docs: `http://127.0.0.1:8000/api/docs/`

---

## Authentication

All endpoints except token generation require a Bearer token in the `Authorization` header.

### Obtain tokens

```
POST /api/auth/token/
```

```json
{
  "username": "admin",
  "password": "yourpassword"
}
```

Response:
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

The `access` token is valid for **1 hour**. The `refresh` token is valid for **7 days**.

### Refresh access token

```
POST /api/auth/token/refresh/
```

```json
{
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

Response:
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

---

## Endpoints

### POST /api/predict/

Analyzes the sentiment of the provided text.

**Headers**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request body**
```json
{
  "text": "Your text here"
}
```

**Response — 201 Created**
```json
{
  "id": 1,
  "text": "Your text here",
  "sentiment": "positive",
  "confidence": 69.55,
  "created_at": "2026-06-16T10:05:00.000000Z"
}
```

`sentiment` is either `"positive"` or `"negative"`.
`confidence` is the model's certainty as a percentage (0–100).

**Response — 400 Bad Request**
```json
{
  "text": ["This field is required."]
}
```

**Response — 401 Unauthorized**
```json
{
  "detail": "Authentication credentials were not provided."
}
```

---

## Test Cases

### 1 — Get access token

```bash
curl -X POST http://127.0.0.1:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d "{\"username\": \"admin\", \"password\": \"admin1234\"}"
```

Expected: `200 OK` with `access` and `refresh` tokens.

---

### 2 — Positive sentiment prediction

```bash
curl -X POST http://127.0.0.1:8000/api/predict/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d "{\"text\": \"This movie was absolutely fantastic! I loved every second of it.\"}"
```

Expected:
```json
{
  "id": 1,
  "text": "This movie was absolutely fantastic! I loved every second of it.",
  "sentiment": "positive",
  "confidence": 69.55,
  "created_at": "2026-06-16T10:05:00.000000Z"
}
```

---

### 3 — Negative sentiment prediction

```bash
curl -X POST http://127.0.0.1:8000/api/predict/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d "{\"text\": \"Terrible experience. The product broke after one day and customer service was useless.\"}"
```

Expected:
```json
{
  "id": 2,
  "text": "Terrible experience. The product broke after one day and customer service was useless.",
  "sentiment": "negative",
  "confidence": 72.65,
  "created_at": "2026-06-16T10:05:30.000000Z"
}
```

---

### 4 — Request without token

```bash
curl -X POST http://127.0.0.1:8000/api/predict/ \
  -H "Content-Type: application/json" \
  -d "{\"text\": \"great movie\"}"
```

Expected: `401 Unauthorized`
```json
{
  "detail": "Authentication credentials were not provided."
}
```

---

### 5 — Empty text field

```bash
curl -X POST http://127.0.0.1:8000/api/predict/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d "{}"
```

Expected: `400 Bad Request`
```json
{
  "text": ["This field is required."]
}
```

---

### 6 — Refresh expired access token

```bash
curl -X POST http://127.0.0.1:8000/api/auth/token/refresh/ \
  -H "Content-Type: application/json" \
  -d "{\"refresh\": \"<refresh_token>\"}"
```

Expected: `200 OK` with a new `access` token.

---

## Testing in Swagger

1. Open `http://127.0.0.1:8000/api/docs/`
2. Execute `POST /api/auth/token/` with your credentials and copy the `access` value
3. Click **Authorize** at the top right, paste the token, click **Authorize**
4. Execute `POST /api/predict/` with any text — the token is sent automatically

---

## Admin Panel

`http://127.0.0.1:8000/admin/`

Log in with the superuser credentials. The Prediction Records section shows all stored predictions — filterable by sentiment, with text preview, confidence score, and timestamp. All fields are read-only.
