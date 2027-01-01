from fastapi import FastAPI, HTTPException, Query
import httpx, traceback

from app.data_sources.weather import get_weather

app=FastAPI(
    title="KhetDrishti",
    description="Plot-level agricultural advisory backend",
    version="1.0.0",
)

SUPPORTED_CROPS=["wheat", "rice", "maize", "soyabean", "onion", "tomato"]

@app.get("/")
def home():
    return {
        "message": "Welcome to KhetDrishti",
        "status": "running",
    }

@app.get("/api/crops")
def list_crops():
    return {
        "crops": SUPPORTED_CROPS,
        "count": len(SUPPORTED_CROPS),
    }

@app.get("/api/health")
def health():
    return {
        "status": "healthy",
    }

@app.get("/api/weather")
def weather(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
):
    try:
        return get_weather(latitude, longitude)

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Weather provider timed out.",
        )

    except httpx.HTTPError:
        raise HTTPException(
            status_code=503,
            detail="Weather data is currently unavailable.",
        )

    except (ValueError, KeyError, IndexError, TypeError) as exc:
        traceback.print_exc()
        raise HTTPException(
            status_code=502,
            detail="Weather provider returned an invalid response.",
        ) from exc