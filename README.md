# Global Relocation & Travel Decision Intelligence Engine

A production-ready full-stack system that analyzes multiple countries concurrently and ranks them by travel risk, healthcare infrastructure, and environmental stability.

## Setup

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
copy .env.example .env    # Windows
# Edit .env with your OPENWEATHER_API_KEY
```

### Redis

Ensure Redis is running locally or update `REDIS_URL` in `.env`. Default: `redis://localhost:6379`.

### Frontend

```bash
cd frontend
npm install
```

## Run

```bash
# Terminal 1 - Backend (from project root)
.\run_backend.ps1
# Or: cd backend && uvicorn main:app --reload --port 8000

# Terminal 2 - Frontend
cd frontend && npm run dev
```

The frontend proxies `/api` to `http://localhost:8000`.

## API

- `POST /api/analyze` - Analyze countries

Request body:
```json
{
  "countries": ["India", "Germany", "Canada"],
  "riskTolerance": "Low",
  "duration": "Long-term"
}
```
