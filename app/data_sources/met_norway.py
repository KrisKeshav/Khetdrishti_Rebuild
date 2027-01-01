from datetime import datetime, timedelta, timezone
from collections import defaultdict

from app.fetch import fetch_json, DataUnavailable

MET_URL = (
    "https://api.met.no/weatherapi/"
    "locationforecast/2.0/compact"
)

IST = timezone(timedelta(hours=5, minutes=30))

def validate_met(delta: dict):
    series = data.get("properties", {}).get("timeseries")
    if not isinstance(series, list) or not series:
        raise ValueError("Missing MET Norway forecast")

def get_met_weather(latitude: float, longitude: float) -> dict:
    params = {
        "lat": round(latitude, 4),
        "lon": round(longitude, 4),
    }

    delta, provenance = fetch_json(
        MET_URL,
        params=params,
        ttl=3600,
        validate=validate_met,
    )

    days = defaultdict(
        lambda: {
            "temperatures": [],
            "rainfall": 0.0,
            "rain_available": False,
        }
    )

    try:
        for item in data["properties"]["timeseries"]:
            timestamp = datetime.fromisoformat(item["time"].replace("Z", "+00:00")).astimezone(IST)

            day = timestamp.date().isoformat()
            details = item["data"]

            temp = details["instant"]["details"].get("air_temperature")

            if temp is not None:
                days[day]["temperatures"].append(temp)

            # Use non-overlapping forecast intervals
            interval = (details.get("next_1_hours") or details.get("next_6_hours"))

            if interval:
                rain = interval["details"].get("precipitation_amount")

                if rain is not None:
                    days[day]["rainfall"] += rain
                    days[day]["rain_available"] = True

            forecast = []

            for day, values in sorted(days.items()):
                temps = values["temperatures"]

                if not temps:
                    continue

                forecast.append({
                    "date": day,
                    "max_temperature_c": max(temps),
                    "min_temperature_c": min(temps),
                    "rainfall_mm": (round(values["rainfall"], 1) if values["rain_available"] else None),
                    "et0_mm": None,
                })

    except (KeyError, TypeError, ValueError) as exc:
        raise DataUnavailable("Invalid MET Norway forecast") from exc

    if not forecast:
        raise DataUnavailable("Empty MET Norway forecast")

    return {
        "source": "MET Norway",
        "latitude": latitude,
        "longitude": longitude,
        "provenance": provenance,
        "forecast": forecast[:7],
    }