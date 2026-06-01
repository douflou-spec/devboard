"""Weather data via Open-Meteo (free API, NO key required).

Endpoints:
  - Geocoding : https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1
  - Forecast  : https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}
                &current=temperature_2m,weather_code,wind_speed_10m
                &daily=temperature_2m_max,temperature_2m_min&timezone=auto

On network error or city not found -> return None (never raise).
"""

from __future__ import annotations

import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# WMO weather codes -> (emoji, label).
WMO_CODES: dict[int, tuple[str, str]] = {
    0:  ("☀️",  "Clear"),
    1:  ("🌤️", "Mostly clear"),
    2:  ("⛅",  "Partly cloudy"),
    3:  ("☁️",  "Overcast"),
    45: ("🌫️", "Fog"),
    48: ("🌫️", "Icy fog"),
    51: ("🌦️", "Light drizzle"),
    53: ("🌦️", "Moderate drizzle"),
    55: ("🌧️", "Dense drizzle"),
    61: ("🌧️", "Light rain"),
    63: ("🌧️", "Moderate rain"),
    65: ("🌧️", "Heavy rain"),
    71: ("🌨️", "Light snow"),
    73: ("🌨️", "Moderate snow"),
    75: ("❄️",  "Heavy snow"),
    77: ("🌨️", "Snow grains"),
    80: ("🌧️", "Light showers"),
    81: ("🌧️", "Moderate showers"),
    82: ("⛈️",  "Violent showers"),
    85: ("🌨️", "Snow showers"),
    86: ("❄️",  "Heavy snow showers"),
    95: ("⛈️",  "Thunderstorm"),
    96: ("⛈️",  "Thunderstorm with hail"),
    99: ("⛈️",  "Thunderstorm with heavy hail"),
}


def describe_code(code: int) -> tuple[str, str]:
    """Map a WMO code to (emoji, label). Returns ('❓', 'Unknown') if not found."""
    return WMO_CODES.get(code, ("❓", "Unknown"))


async def get_weather(city: str) -> dict | None:
    """Fetch current weather for `city`.

    Returns a dict:
        {
          "city": str, "emoji": str, "condition": str,
          "temp": float, "temp_min": float, "temp_max": float, "wind": float
        }
    or None on error (network, city not found). Timeout: 10 s.
    """
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            # 1. Geocoding: city name -> (lat, lon)
            geo_resp = await client.get(
                GEOCODING_URL,
                params={"name": city, "count": 1, "language": "en", "format": "json"},
            )
            geo_resp.raise_for_status()
            geo_data = geo_resp.json()

            results = geo_data.get("results")
            if not results:
                return None  # City not found

            lat = results[0]["latitude"]
            lon = results[0]["longitude"]
            resolved_city = results[0].get("name", city)

            # 2. Forecast: (lat, lon) -> weather data
            forecast_resp = await client.get(
                FORECAST_URL,
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,weather_code,wind_speed_10m",
                    "daily": "temperature_2m_max,temperature_2m_min",
                    "timezone": "auto",
                },
            )
            forecast_resp.raise_for_status()
            forecast_data = forecast_resp.json()

            current = forecast_data.get("current", {})
            daily = forecast_data.get("daily", {})

            temp = current.get("temperature_2m", 0.0)
            code = int(current.get("weather_code", 0))
            wind = current.get("wind_speed_10m", 0.0)

            # Min/max for today (first element of daily lists)
            daily_max = daily.get("temperature_2m_max", [None])
            daily_min = daily.get("temperature_2m_min", [None])
            temp_max = daily_max[0] if daily_max else None
            temp_min = daily_min[0] if daily_min else None

            emoji, condition = describe_code(code)

            return {
                "city": resolved_city,
                "emoji": emoji,
                "condition": condition,
                "temp": float(temp),
                "temp_min": float(temp_min) if temp_min is not None else float(temp),
                "temp_max": float(temp_max) if temp_max is not None else float(temp),
                "wind": float(wind),
            }

    except Exception:
        # Any error (network, timeout, malformed JSON, KeyError…) → None
        return None
