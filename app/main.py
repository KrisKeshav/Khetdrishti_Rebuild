from fastapi import FastAPI, HTTPException, Query

from app.data_sources.weather import get_weather
from app.fetch import DataUnavailable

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

    except DataUnavailable:
        raise HTTPException(
            status_code = 503,
            detail = "Weather data is currently unavailable.",
        )