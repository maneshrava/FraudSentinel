# FraudSentinel Frontend

React and TypeScript dashboard for the Credit Card Fraud Detection FastAPI backend.

## Start

From the project root:

```powershell
alembic upgrade head
python -m uvicorn src.fraud_detection.api.main:app --host 127.0.0.1 --port 8000
```

From this directory:

```powershell
npm run dev
```

The frontend runs at `http://127.0.0.1:3000`.

Set `VITE_API_BASE_URL` to a different backend origin when needed. Copy `.env.example` to `.env.local` for local overrides.

## Build

```powershell
npm run build
npm run lint
```
