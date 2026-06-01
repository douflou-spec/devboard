"""Météo via Open-Meteo (API gratuite, SANS clé).

PHASE 2 du PLAN.md. Testé par tests/test_weather_api.py (Phase 6).

Endpoints :
  - Geocoding : https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1
  - Forecast  : https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}
                &current=temperature_2m,weather_code,wind_speed_10m
                &daily=temperature_2m_max,temperature_2m_min&timezone=auto

En cas d'erreur réseau / ville introuvable -> retourner None (jamais d'exception).
"""

from __future__ import annotations

import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# Codes WMO -> (emoji, label).
WMO_CODES: dict[int, tuple[str, str]] = {
    0: ("☀️", "Clair"),
    1: ("🌤️", "Plutôt clair"),
    2: ("⛅", "Partiellement nuageux"),
    3: ("☁️", "Couvert"),
    45: ("🌫️", "Brouillard"),
    48: ("🌫️", "Brouillard givrant"),
    51: ("🌦️", "Bruine légère"),
    53: ("🌦️", "Bruine modérée"),
    55: ("🌧️", "Bruine dense"),
    61: ("🌧️", "Pluie légère"),
    63: ("🌧️", "Pluie modérée"),
    65: ("🌧️", "Pluie forte"),
    71: ("🌨️", "Neige légère"),
    73: ("🌨️", "Neige modérée"),
    75: ("❄️", "Neige forte"),
    77: ("🌨️", "Grains de neige"),
    80: ("🌧️", "Averses légères"),
    81: ("🌧️", "Averses modérées"),
    82: ("⛈️", "Averses violentes"),
    85: ("🌨️", "Averses de neige"),
    86: ("❄️", "Averses de neige fortes"),
    95: ("⛈️", "Orage"),
    96: ("⛈️", "Orage avec grêle"),
    99: ("⛈️", "Orage avec forte grêle"),
}


def describe_code(code: int) -> tuple[str, str]:
    """Mappe un code WMO vers (emoji, label). Fallback ('❓','Inconnu') si absent."""
    return WMO_CODES.get(code, ("❓", "Inconnu"))


async def get_weather(city: str) -> dict | None:
    """Récupère la météo courante pour `city`.

    Retourne un dict :
        {
          "city": str, "emoji": str, "condition": str,
          "temp": float, "temp_min": float, "temp_max": float, "wind": float
        }
    ou None en cas d'erreur (réseau, ville introuvable). Timeout 10s.
    """
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            # 1. Geocoding : ville -> (lat, lon)
            geo_resp = await client.get(
                GEOCODING_URL,
                params={"name": city, "count": 1, "language": "fr", "format": "json"},
            )
            geo_resp.raise_for_status()
            geo_data = geo_resp.json()

            results = geo_data.get("results")
            if not results:
                return None  # Ville introuvable

            lat = results[0]["latitude"]
            lon = results[0]["longitude"]
            resolved_city = results[0].get("name", city)

            # 2. Forecast : (lat, lon) -> météo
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

            # min/max du jour courant (premier élément de la liste daily)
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
        # Toute erreur (réseau, timeout, JSON malformé, KeyError…) → None
        return None
