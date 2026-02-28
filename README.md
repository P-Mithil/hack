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
# Optional: Edit .env for REDIS_URL (default: redis://localhost:6379)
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

## AQI Handling

The backend integrates the **Open-Meteo Air Quality API** for real-time AQI (US AQI 0–500) data used in Environmental Stability and Travel Risk scoring. No API key required.

**Graceful degradation when unavailable**

- If the Air Pollution API fails (permissions, rate limit, network), AQI is set to `None` and the warning `"AQI data unavailable"` is returned in the response.
- No static fallback values (e.g. 0 or 50) are used.

**Weight redistribution logic**

- When AQI is missing, the Environmental Stability Score excludes the AQI component (40% weight).
- The remaining weights (temp 20%, wind 20%, humidity 20%) are redistributed proportionally.
- Example: with temp, wind, and humidity only, each contributes one-third to the final score.
- This avoids artificial penalties or boosts and keeps scores comparable across countries.

**Transparency in warnings**

- The response `warnings` array includes `"AQI data unavailable"` when AQI fetch fails.
- The reasoning text includes: *"Environmental score calculated without AQI due to API limitations"* so users understand AQI was not used.
- Travel Risk score skips the AQI penalty when AQI is unavailable; it is based only on temperature and advisory.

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
