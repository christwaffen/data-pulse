from pathlib import Path

import pytest
from pydantic import ValidationError

from data_pulse.config import get_settings


def test_env_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATA_DIR", raising=False)
    (tmp_path / ".env").write_text("DATA_DIR=reports", encoding="utf-8")
    assert get_settings().data_dir == Path("reports")


def test_environment(monkeypatch):
    monkeypatch.setenv("APP_ENV", "prod")
    assert get_settings().app_env == "prod"


@pytest.mark.parametrize("timeout", ["0", "-1"])
def test_invalid_timeout(timeout, monkeypatch):
    monkeypatch.setenv("HTTP_TIMEOUT", timeout)
    with pytest.raises(ValidationError):
        get_settings()
