import httpx
import pytest


@pytest.fixture
def sample_api(mocker):
    weather = {
        "time": ["2026-01-01T10:00"],
        "temperature_2m": [-2.5],
        "relative_humidity_2m": [80],
        "wind_speed_10m": [11.0],
    }
    air = {"time": ["2026-01-01T10:00"], "pm2_5": [15.3], "pm10": [21.0]}
    request = httpx.Request("GET", "https://example.org")
    responses = [
        httpx.Response(200, json={"hourly": data}, request=request) for data in (weather, air)
    ]
    return mocker.patch("httpx.get", side_effect=responses)
