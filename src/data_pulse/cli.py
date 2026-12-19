import httpx
import typer
from rich.console import Console
from rich.table import Table

from data_pulse.config import AppSettings, get_settings
from data_pulse.domain.models import CollectionBatch
from data_pulse.services.collector import DataCollector
from data_pulse.storage.local_store import LocalJsonStore

app = typer.Typer(help="EcoSense – godzinowa prognoza pogody i jakości powietrza")
console = Console(markup=False)


def load_data(settings: AppSettings, limit: int) -> CollectionBatch:
    try:
        return DataCollector(settings).fetch_records(limit)
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError) as error:
        console.print("Błąd pobierania danych:", str(error), style="red")
        raise typer.Exit(1) from error


@app.command()
def info() -> None:
    settings = get_settings()
    console.print("Środowisko:", settings.app_env)
    console.print("Miasto:", settings.city, settings.latitude, settings.longitude)
    console.print("Pogoda:", settings.api_base_url)
    console.print("Powietrze:", settings.air_api_base_url)
    console.print("Limit czasu (s):", settings.http_timeout)
    console.print("Katalog danych:", str(settings.data_dir))
    load_data(settings, 1)
    console.print("Oba API działają.", style="green")


@app.command()
def fetch(limit: int = typer.Option(10, min=1, max=72), save: bool = False) -> None:
    settings = get_settings()
    batch = load_data(settings, limit)
    table = Table(
        "Czas UTC",
        "°C",
        "Wilg. %",
        "Wiatr km/h",
        "PM2.5",
        "PM10",
        title=f"EcoSense | {batch.location.city} | Prognoza godzinowa",
        caption=f"Pyły w µg/m³ | {batch.source}",
    )
    for record in batch.records:
        table.add_row(
            record.time.strftime("%d.%m %H:%M"),
            str(record.temperature_c),
            str(record.humidity_percent),
            str(record.wind_kmh),
            str(record.pm25_ug_m3),
            str(record.pm10_ug_m3),
        )
    console.print(table)

    if save:
        try:
            path = LocalJsonStore(settings.data_dir).save_batch(batch)
        except OSError as error:
            console.print("Błąd zapisu:", str(error), style="red")
            raise typer.Exit(1) from error
        console.print("Zapisano:", str(path))
