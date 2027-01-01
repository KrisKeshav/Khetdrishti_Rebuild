import httpx

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

def get_weather(latitude: float, longitude: float) -> dict:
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

    response = httpx.get(
        OPEN_METEO_URL,
        params=params,
        timeout=15.0,
    )

    response.raise_for_status()
    data = response.json()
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
        "forecast": forecast,
    }


