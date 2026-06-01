"""Tests weather_api — PHASE 6 du PLAN.md.

respx 0.23 mocke httpx au niveau du transport → intercepte AsyncClient.
asyncio_mode = "auto" (pyproject.toml) → pas besoin de @pytest.mark.asyncio.

Cas couverts :
  - describe_code() : code connu -> (emoji, label) exact ; code inconnu -> fallback.
  - get_weather() succès : dict de sortie complet et bien typé.
  - get_weather() ville introuvable (geocoding results=[]) -> None.
  - get_weather() erreur réseau (ConnectError) -> None, pas d'exception.
  - get_weather() erreur HTTP (500) -> None, pas d'exception.
"""

from __future__ import annotations

import httpx
import pytest
import respx

from devboard.services.weather_api import (
    FORECAST_URL,
    GEOCODING_URL,
    WMO_CODES,
    describe_code,
    get_weather,
)

# ── Payloads de mock réutilisables ────────────────────────────────────────────

_GEO_PARIS = {
    "results": [{"name": "Paris", "latitude": 48.8534, "longitude": 2.3488}]
}

_FORECAST_SUNNY = {
    "current": {
        "temperature_2m": 22.5,
        "weather_code": 0,          # Clair / ☀️
        "wind_speed_10m": 15.0,
    },
    "daily": {
        "temperature_2m_max": [27.0],
        "temperature_2m_min": [16.0],
    },
}

# ── Tests describe_code (synchrones) ─────────────────────────────────────────


def test_describe_code_known():
    """Chaque code WMO connu retourne l'emoji et le label corrects."""
    for code, (emoji, label) in WMO_CODES.items():
        result = describe_code(code)
        assert result == (emoji, label), f"Code {code}: attendu {(emoji, label)}, obtenu {result}"


def test_describe_code_unknown():
    """Un code WMO inconnu retourne le fallback ('❓', 'Inconnu')."""
    emoji, label = describe_code(99999)
    assert emoji == "❓"
    assert label == "Inconnu"


# ── Tests get_weather (async, mockés) ────────────────────────────────────────


@respx.mock
async def test_get_weather_success():
    """Cas nominal : renvoie un dict complet avec les bons types et valeurs."""
    respx.get(GEOCODING_URL).mock(return_value=httpx.Response(200, json=_GEO_PARIS))
    respx.get(FORECAST_URL).mock(return_value=httpx.Response(200, json=_FORECAST_SUNNY))

    result = await get_weather("Paris")

    assert result is not None, "Le résultat ne doit pas être None en cas de succès"

    # Structure : toutes les clés présentes
    expected_keys = {"city", "emoji", "condition", "temp", "temp_min", "temp_max", "wind"}
    assert expected_keys.issubset(result.keys()), f"Clés manquantes : {expected_keys - result.keys()}"

    # Valeurs issues du mock
    assert result["city"] == "Paris"
    assert result["temp"] == 22.5
    assert result["temp_max"] == 27.0
    assert result["temp_min"] == 16.0
    assert result["wind"] == 15.0

    # Mapping code WMO 0 → ☀️ / Clair
    assert result["emoji"] == "☀️"
    assert result["condition"] == "Clair"

    # Types
    for key in ("temp", "temp_min", "temp_max", "wind"):
        assert isinstance(result[key], float), f"{key} doit être float, got {type(result[key])}"


@respx.mock
async def test_get_weather_city_not_found():
    """Ville introuvable (geocoding results=[]) → retourne None sans exception."""
    respx.get(GEOCODING_URL).mock(
        return_value=httpx.Response(200, json={"results": []})
    )

    result = await get_weather("CityThatDoesNotExist12345")
    assert result is None


@respx.mock
async def test_get_weather_network_error():
    """Erreur réseau sur le geocoding → retourne None sans exception."""
    respx.get(GEOCODING_URL).mock(side_effect=httpx.ConnectError("Connexion refusée"))

    result = await get_weather("Paris")
    assert result is None


@respx.mock
async def test_get_weather_http_error():
    """Erreur HTTP 500 sur le geocoding → retourne None sans exception."""
    respx.get(GEOCODING_URL).mock(
        return_value=httpx.Response(500, text="Internal Server Error")
    )

    result = await get_weather("Paris")
    assert result is None


@respx.mock
async def test_get_weather_forecast_error():
    """Géocodage OK mais forecast en erreur → retourne None sans exception."""
    respx.get(GEOCODING_URL).mock(return_value=httpx.Response(200, json=_GEO_PARIS))
    respx.get(FORECAST_URL).mock(side_effect=httpx.ConnectError("Timeout"))

    result = await get_weather("Paris")
    assert result is None
