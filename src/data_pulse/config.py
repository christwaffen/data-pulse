from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_env: Literal["dev", "prod"] = "dev"
    api_base_url: str = "https://api.open-meteo.com"
    air_api_base_url: str = "https://air-quality-api.open-meteo.com"
    http_timeout: float = Field(default=10.0, gt=0)
    data_dir: Path = Path("data")
    city: str = Field(default="Lubin", min_length=1)
    latitude: float = Field(default=51.4, ge=-90, le=90)
    longitude: float = Field(default=16.2, ge=-180, le=180)


def get_settings() -> AppSettings:
    return AppSettings()
