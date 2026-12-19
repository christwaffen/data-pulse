import httpx
import pytest
from typer.testing import CliRunner

from data_pulse.cli import app
from data_pulse.config import get_settings
from data_pulse.domain.models import CollectionBatch
from data_pulse.services.collector import DataCollector

runner = CliRunner()


def test_fetch_and_save(sample_api, tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("CITY", "Lubin")
    result = runner.invoke(app, ["fetch", "--limit", "1", "--save"])
    assert result.exit_code == 0
    assert "Lubin" in result.output
    assert sample_api.call_count == 2
    assert sample_api.call_args.kwargs["params"]["forecast_hours"] == "1"
    (path,) = (tmp_path / "data").glob("*.json")
    batch = CollectionBatch.model_validate_json(path.read_bytes())
    assert batch.records[0].temperature_c == -2.5
    assert batch.records[0].pm25_ug_m3 == 15.3
    assert batch.records[0].time.isoformat() == "2026-01-01T10:00:00+00:00"


def test_info(sample_api):
    result = runner.invoke(app, ["info"])
    assert result.exit_code == 0
    assert "Oba API działają" in result.output


def test_wrong_hours(mocker):
    get = mocker.patch("httpx.get")
    get.return_value.json.side_effect = [
        {"hourly": {"time": ["2026-01-01T10:00"]}},
        {"hourly": {"time": ["2026-01-01T11:00"]}},
    ]
    with pytest.raises(ValueError, match="wspólnych godzin"):
        DataCollector(get_settings()).fetch_records(1)


def test_invalid_limit():
    with pytest.raises(ValueError):
        DataCollector(get_settings()).fetch_records(0)


def test_connection_error(mocker):
    mocker.patch("httpx.get", side_effect=httpx.ConnectError("offline"))
    result = runner.invoke(app, ["fetch"])
    assert result.exit_code == 1
    assert "offline" in result.output


def test_save_error(sample_api, mocker):
    mocker.patch("data_pulse.cli.LocalJsonStore.save_batch", side_effect=OSError("disk full"))
    result = runner.invoke(app, ["fetch", "--limit", "1", "--save"])
    assert result.exit_code == 1
    assert "disk full" in result.output
