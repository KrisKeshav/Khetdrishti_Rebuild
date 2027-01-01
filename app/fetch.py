import logging, threading, time, httpx
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

# In-memory cache
_cache = {}
_cache_lock = threading.Lock()

class DataUnavailable(Exception):
    """Raised when neither live data nor cached data is available."""
    pass

def fetch_json(
        url: str,
        params: dict | None = None,
        ttl: int = 3600,
        retries: int = 2,
        timeout: float = 15.0,
        validate = None,
) -> tuple[dict, dict]:
    # 1. Create a unique for this request
    key = (url, tuple(sorted((params or {}).items())))

    now = time.time()

    with _cache_lock:
        cached = _cache.get(key)

    # 2. Return fresh cached data
    if cached and now - cached["timestamp"] < ttl:
        return cached["data"], {
            "mode": "cache",
            "fetched_at": cached["fetched_at"],
        }

    last_error = "Unknown error"

    # 3. Try the external API
    for attempt in range(retries+1):
        try:
            response = httpx.get(
                url, 
                params=params,
                timeout=timeout,
                headers={"User-Agent": "KhetDrishti-Rebuild/1.0"},
            )

            response.raise_for_status()
            data=response.json()

            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object")

            if validate:
                validate(data)

            fetched_at = datetime.now(timezone.utc).isoformat()

            # 4. Save successful response
            with _cache_lock:
                _cache[key] = {
                    "data": data,
                    "timestamp": time.time(),
                    "fetched_at": fetched_at,
                }

            return data, {
                "mode": "live",
                "fetched_at": fetched_at,
            }

        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            last_error = f"HTTP {status}"

            # Retry only temporary HTTP failures
            if status != 429 and status < 500:
                break

        except (httpx.TransportError, ValueError, KeyError, TypeError) as exc:
            last_error = str(exc)

        if attempt < retries:
            time.sleep(0.5*(2**attempt))

    # 5. Return labelled stale data if available
    if cached:
        age_seconds = time.time() - cached["timestamp"]

        return cached["data"], {
            "mode": "stale",
            "fetched_at": cached["fetched_at"],
            "age_seconds": round(age_seconds),
            "warning": "Live request failed. Showing older data.",
        }

    # 6. No data available
    raise DataUnavailable(f"Data unavailable after request failure: {last_error}")