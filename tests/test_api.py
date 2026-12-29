import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from runvault.api.app import create_app
from runvault.api.settings import Settings

ENV = {
    "RUNVAULT_DATABASE_URL": "postgresql+psycopg://runvault:dbpass@localhost/runvault",
    "RUNVAULT_S3_ENDPOINT_URL": "http://localhost:9000",
    "RUNVAULT_S3_ACCESS_KEY": "runvault",
    "RUNVAULT_S3_SECRET_KEY": "s3pass",
}


@pytest.fixture
def env(monkeypatch):
    for key, value in ENV.items():
        monkeypatch.setenv(key, value)


def test_settings_from_env(env):
    settings = Settings()
    assert settings.database_url.get_secret_value() == ENV["RUNVAULT_DATABASE_URL"]
    assert settings.s3_endpoint_url == "http://localhost:9000"
    assert settings.s3_access_key == "runvault"
    assert settings.s3_secret_key.get_secret_value() == "s3pass"


def test_secrets_not_in_repr(env):
    assert "pass" not in repr(Settings())


def test_missing_setting_fails_without_leaking(env, monkeypatch):
    monkeypatch.delenv("RUNVAULT_S3_ENDPOINT_URL")
    with pytest.raises(ValidationError) as err:
        create_app()
    assert "s3_endpoint_url" in str(err.value)
    assert "pass" not in str(err.value)


def test_health(env):
    response = TestClient(create_app()).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
