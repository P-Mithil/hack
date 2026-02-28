"""Travel advisory API service (travel-advisory.info)."""

import time

import httpx

from utils.logger import log_api_call, log_partial_failure

ADVISORY_URL = "https://www.travel-advisory.info/api"


async def fetch_advisory(cca2: str) -> float | None:
    """
    Fetch travel advisory risk level (0-5) for country.
    Returns risk level or None on failure. On failure, caller should use default 2 + warning.
    """
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.get(ADVISORY_URL, params={"countrycode": cca2.upper()})
            r.raise_for_status()
            data = r.json()
            duration_ms = (time.perf_counter() - start) * 1000
            log_api_call("travel_advisory", duration_ms, success=True)
            # Parse response: data.{cca2}.advisory or similar
            api_data = data.get("data", {})
            country_data = api_data.get(cca2.upper(), {})
            if isinstance(country_data, dict):
                # Some APIs return { "score": 2.5 } or { "advisory": { "score": 2.5 } }
                score = country_data.get("score")
                if score is not None:
                    return float(score)
                adv = country_data.get("advisory", {})
                if isinstance(adv, dict):
                    score = adv.get("score")
                    if score is not None:
                        return float(score)
            return None
    except Exception as e:
        duration_ms = (time.perf_counter() - start) * 1000
        log_api_call("travel_advisory", duration_ms, success=False)
        log_partial_failure("advisory", cca2, str(e))
        return None
