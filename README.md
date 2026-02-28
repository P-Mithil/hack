# Global Relocation & Travel Decision Intelligence Engine

A production-ready full-stack system that analyzes multiple countries concurrently and ranks them by travel risk, healthcare infrastructure, and environmental stability.

## Setup

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your OPENWEATHER_API_KEY
```

### Redis

Ensure Redis is running locally or update `REDIS_URL` in `.env`.

### Frontend

```bash
cd frontend
npm install
```

## Run

```bash
# Terminal 1 - Backend
cd backend && uvicorn main:app --reload

# Terminal 2 - Frontend
cd frontend && npm run dev
```

## API

- `POST /api/analyze` - Analyze countries with body: `{ "countries": ["India", "Germany"], "riskTolerance": "Low", "duration": "Long-term" }`
