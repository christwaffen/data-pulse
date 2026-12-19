from datetime import UTC, datetime

from pydantic import BaseModel, Field


class Location(BaseModel):
    city: str = Field(min_length=1)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class HourlyForecast(BaseModel):
    time: datetime
    temperature_c: float
    humidity_percent: int = Field(ge=0, le=100)
    wind_kmh: float = Field(ge=0)
    pm25_ug_m3: float = Field(ge=0)
    pm10_ug_m3: float = Field(ge=0)


class CollectionBatch(BaseModel):
    location: Location
    records: list[HourlyForecast] = Field(min_length=1)
    collected_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    source: str = "Open-Meteo / CAMS ENSEMBLE"
