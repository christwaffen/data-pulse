import pytest
from pydantic import ValidationError

from data_pulse.domain.models import HourlyForecast, Location


@pytest.mark.parametrize("latitude", [-91, 91])
def test_invalid_latitude(latitude):
    with pytest.raises(ValidationError):
        Location(city="Lubin", latitude=latitude, longitude=16.2)


@pytest.mark.parametrize(
    "field, value",
    [("humidity_percent", 101), ("wind_kmh", -5), ("pm25_ug_m3", -1), ("pm10_ug_m3", -1)],
)
def test_invalid_forecast(field, value):
    data = {
        "time": "2026-01-01T10:00Z",
        "temperature_c": -2.5,
        "humidity_percent": 80,
        "wind_kmh": 11,
        "pm25_ug_m3": 15.3,
        "pm10_ug_m3": 21,
    }
    data[field] = value
    with pytest.raises(ValidationError) as error:
        HourlyForecast.model_validate(data)
    assert error.value.errors()[0]["loc"] == (field,)
