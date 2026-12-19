# Data Pulse – EcoSense

EcoSense pobiera godzinową prognozę pogody i jakości powietrza dla Lubina. Dla każdej godziny pokazuje temperaturę (°C), wilgotność względną (%), prędkość wiatru (km/h) oraz stężenia pyłów PM2.5 i PM10 (µg/m³). Czas podawany jest w UTC. Są to prognozy modelowe, a nie odczyty z lokalnego czujnika.

## Uruchomienie

Otwórz folder z plikiem `pyproject.toml` w PyCharmie. W terminalu wykonaj kolejno:

```powershell
uv sync
uv run data-pulse info
uv run data-pulse fetch --limit 10 --save
```

W PyCharmie wybierz interpreter `.venv\Scripts\python.exe` (Windows), oznacz `src` jako Sources Root i wybierz pytest jako domyślny program do testów.

Polecenie `info` wyświetla konfigurację i sprawdza oba API. W poleceniu `fetch` parametr `--limit` określa liczbę godzin prognozy od bieżącej godziny włącznie (1–72, domyślnie 10). Program łączy dane tylko wtedy, gdy zgadzają się godziny obu prognoz. Opcja `--save` zapisuje wynik w pliku `data/ecosense_*.json`. Bez niej program wyświetla samą tabelę.

## Ustawienia

Program działa bez klucza API i bez pliku `.env`. Aby zmienić ustawienia, skopiuj `.env.example` do `.env`. W PowerShellu służy do tego polecenie `Copy-Item .env.example .env`.

- `CITY` to etykieta w tabeli. Dla innego miasta zmień również współrzędne `LATITUDE` i `LONGITUDE`.
- `APP_ENV` określa środowisko (`dev` lub `prod`).
- `API_BASE_URL` i `AIR_API_BASE_URL` wskazują serwisy pogody i jakości powietrza.
- `HTTP_TIMEOUT` to limit czasu w sekundach, a `DATA_DIR` to katalog zapisu danych.

## Testy

```powershell
uv run ruff check .
uv run mypy src
uv run pytest --cov=src
```

Testy korzystają z przykładowych odpowiedzi API i działają offline po instalacji zależności.

## Źródła

- [Open-Meteo – prognoza pogody](https://open-meteo.com/en/docs)
- [Open-Meteo – jakość powietrza](https://open-meteo.com/en/docs/air-quality-api), dane CAMS ENSEMBLE (Copernicus Atmosphere Monitoring Service).
