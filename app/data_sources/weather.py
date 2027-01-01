import httpx
from app.fetch import fetch_json, DataUnavailable
from app.data_sources.met_norway import get_met_weather

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

def validate_weather(data: dict):
    daily = data.get("daily")

    required = [
        "time",
        "temperature_2m_max",
        "temperature_2m_min",
        "precipitation_sum",
        "et0_fao_evapotranspiration",
    ]

    if not isinstance(daily, dict):
        raise ValueError("Missing daily weather data")

    if any(not isinstance(daily.get(k), list) for k in required):
        raise ValueError("Missing weather variables")

    n = len(daily["time"])

    if not n or any(len(daily[k]) != n for k in required):
        raise ValueError("Invalid daily weather lenghts")

def get_open_meteo_weather(latitude: float, longitude: float) -> dict:
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": (
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_sum,"
            "et0_fao_evapotranspiration"
        ),
        "timezone": "Asia/Kolkata",
        "forecast_days": 7,
    }

    data, provenance = fetch_json(
        OPEN_METEO_URL,
        params=params,
        ttl=3600,
        retries=2,
        timeout=15.0,
        validate=validate_weather,
    )

    daily = data["daily"]
    forecast = []

    for i, day in enumerate(daily["time"]):
        forecast.append({
            "date": day,
            "max_temperature_c": daily["temperature_2m_max"][i],
            "min_temperature_c": daily["temperature_2m_min"][i],
            "rainfall_mm": daily["precipitation_sum"][i],
            "et0_mm": daily["et0_fao_evapotranspiration"][i],
        })

    return {
        "source": "Open-Meteo",
        "latitude": latitude,
        "longitude": longitude,
        "provenance": provenance,
        "forecast": forecast,
    }

def get_weather(latitude: float, longitude: float) -> dict:
    try:
        result = get_open_meteo_weather(latitude, longitude)

        # Prefer a live alternative over stale primary data.
        if result["provenance"]["mode"] != "stale":
            return result

        try:
            alternative = get_met_weather(latitude, longitude)

            if alternative["provenance"]["mode"] != "stale":
                return alternative

        except DataUnavailable:
            pass

        return result

    except DataUnavailable:
        try:
            return get_met_weather(latitude, longitude)

        except DataUnavailable:
            raise DataUnavailable("Both weather providers are unavailable.")