from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text
from testcontainers.community.postgres import PostgresContainer

from runvault.api.app import create_app

ROOT = Path(__file__).parents[1]


@pytest.fixture(scope="session")
def database_url():
    with PostgresContainer("postgres:17.12", driver="psycopg") as postgres:
        yield postgres.get_connection_url()


@pytest.fixture(scope="session")
def server_env(database_url):
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("RUNVAULT_DATABASE_URL", database_url)
        mp.setenv("RUNVAULT_S3_ENDPOINT_URL", "http://localhost:9000")
        mp.setenv("RUNVAULT_S3_ACCESS_KEY", "test")
        mp.setenv("RUNVAULT_S3_SECRET_KEY", "test")
        yield


@pytest.fixture(scope="session")
def alembic_config(server_env):
    config = Config(ROOT / "alembic.ini")
    command.upgrade(config, "head")
    return config


@pytest.fixture(scope="session")
def app(alembic_config):
    app = create_app()
    yield app
    app.state.engine.dispose()


@pytest.fixture
def clean_db(app):
    yield
    with app.state.engine.begin() as connection:
        connection.execute(text("TRUNCATE projects CASCADE"))


@pytest.fixture
def client(app, clean_db):
    return TestClient(app)
