"""Tests for weather_api.

respx 0.23 mocks httpx at the transport level -> intercepts AsyncClient.
asyncio_mode = "auto" (pyproject.toml) -> no @pytest.mark.asyncio needed.

Cases covered:
  - describe_code(): known code -> correct (emoji, label); unknown -> fallback.
  - get_weather() success: complete and correctly typed output dict.
  - get_weather() city not found (geocoding results=[]) -> None.
  - get_weather() network error (ConnectError) -> None, no exception.
  - get_weather() HTTP error (500) -> None, no exception.
  - get_weather() forecast error (geocoding OK, forecast fails) -> None.
"""

from __future__ import annotations

import httpx
import respx

from devboard.services.weather_api import (
    FORECAST_URL,
    GEOCODING_URL,
    WMO_CODES,
    describe_code,
    get_weather,
)

# ── Reusable mock payloads ────────────────────────────────────────────────────

_GEO_PARIS = {
    "results": [{"name": "Paris", "latitude": 48.8534, "longitude": 2.3488}]
}

_FORECAST_SUNNY = {
    "current": {
        "temperature_2m": 22.5,
        "weather_code": 0,          # Clear / ☀️
        "wind_speed_10m": 15.0,
    },
    "daily": {
        "temperature_2m_max": [27.0],
        "temperature_2m_min": [16.0],
    },
}

# ── describe_code tests (synchronous) ────────────────────────────────────────


def test_describe_code_known():
    """Every known WMO code returns the correct (emoji, label) pair."""
    for code, (emoji, label) in WMO_CODES.items():
        result = describe_code(code)
        assert result == (emoji, label), (
            f"Code {code}: expected {(emoji, label)}, got {result}"
        )


def test_describe_code_unknown():
    """An unknown WMO code returns the fallback ('❓', 'Unknown')."""
    emoji, label = describe_code(99999)
    assert emoji == "❓"
    assert label == "Unknown"


# ── get_weather tests (async, mocked) ────────────────────────────────────────


@respx.mock
async def test_get_weather_success():
    """Happy path: returns a complete dict with correct types and values."""
    respx.get(GEOCODING_URL).mock(return_value=httpx.Response(200, json=_GEO_PARIS))
    respx.get(FORECAST_URL).mock(return_value=httpx.Response(200, json=_FORECAST_SUNNY))

    result = await get_weather("Paris")

    assert result is not None, "Result must not be None on success"

    # All keys present
    expected_keys = {"city", "emoji", "condition", "temp", "temp_min", "temp_max", "wind"}
    assert expected_keys.issubset(result.keys()), (
        f"Missing keys: {expected_keys - result.keys()}"
    )

    # Values from the mock
    assert result["city"] == "Paris"
    assert result["temp"] == 22.5
    assert result["temp_max"] == 27.0
    assert result["temp_min"] == 16.0
    assert result["wind"] == 15.0

    # WMO code 0 -> ☀️ / Clear
    assert result["emoji"] == "☀️"
    assert result["condition"] == "Clear"

    # Types
    for key in ("temp", "temp_min", "temp_max", "wind"):
        assert isinstance(result[key], float), f"{key} must be float, got {type(result[key])}"


@respx.mock
async def test_get_weather_city_not_found():
    """City not found (geocoding results=[]) -> returns None without exception."""
    respx.get(GEOCODING_URL).mock(
        return_value=httpx.Response(200, json={"results": []})
    )

    result = await get_weather("CityThatDoesNotExist12345")
    assert result is None


@respx.mock
async def test_get_weather_network_error():
    """Network error on geocoding -> returns None without exception."""
    respx.get(GEOCODING_URL).mock(side_effect=httpx.ConnectError("Connection refused"))

    result = await get_weather("Paris")
    assert result is None


@respx.mock
async def test_get_weather_http_error():
    """HTTP 500 on geocoding -> returns None without exception."""
    respx.get(GEOCODING_URL).mock(
        return_value=httpx.Response(500, text="Internal Server Error")
    )

    result = await get_weather("Paris")
    assert result is None


@respx.mock
async def test_get_weather_forecast_error():
    """Geocoding OK but forecast fails -> returns None without exception."""
    respx.get(GEOCODING_URL).mock(return_value=httpx.Response(200, json=_GEO_PARIS))
    respx.get(FORECAST_URL).mock(side_effect=httpx.ConnectError("Timeout"))

    result = await get_weather("Paris")
    assert result is None
