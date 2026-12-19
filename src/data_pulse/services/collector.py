from datetime import UTC, datetime

import httpx

from data_pulse.config import AppSettings
from data_pulse.domain.models import CollectionBatch, HourlyForecast, Location


class DataCollector:
    def __init__(self, settings: AppSettings) -> None:
        self.settings = settings

    def _get_hourly(self, url: str, fields: str, limit: int) -> dict:
        params = {
            "latitude": str(self.settings.latitude),
            "longitude": str(self.settings.longitude),
            "forecast_hours": str(limit),
            "hourly": fields,
        }
        response = httpx.get(url, params=params, timeout=self.settings.http_timeout)
        response.raise_for_status()
        return response.json()["hourly"]

    def fetch_records(self, limit: int = 10) -> CollectionBatch:
        if not 1 <= limit <= 72:
            raise ValueError("Wybierz od 1 do 72 godzin.")

        weather_url = self.settings.api_base_url.rstrip("/") + "/v1/forecast"
        air_url = self.settings.air_api_base_url.rstrip("/") + "/v1/air-quality"
        weather = self._get_hourly(
            weather_url, "temperature_2m,relative_humidity_2m,wind_speed_10m", limit
        )
        air = self._get_hourly(air_url, "pm2_5,pm10", limit)

        if weather["time"] != air["time"] or len(weather["time"]) != limit:
            raise ValueError("Brakuje danych dla wspólnych godzin prognozy.")

        records = []
        for i, hour in enumerate(weather["time"]):
            record = HourlyForecast(
                time=datetime.fromisoformat(hour).replace(tzinfo=UTC),
                temperature_c=weather["temperature_2m"][i],
                humidity_percent=weather["relative_humidity_2m"][i],
                wind_kmh=weather["wind_speed_10m"][i],
                pm25_ug_m3=air["pm2_5"][i],
                pm10_ug_m3=air["pm10"][i],
            )
            records.append(record)

        location = Location(
            city=self.settings.city,
            latitude=self.settings.latitude,
            longitude=self.settings.longitude,
        )
        return CollectionBatch(location=location, records=records)
