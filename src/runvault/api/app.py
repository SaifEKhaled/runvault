from fastapi import FastAPI
from sqlalchemy import create_engine

from runvault import __version__
from runvault.api import runs
from runvault.api.settings import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    app = FastAPI(title="RunVault", version=__version__)
    app.state.settings = settings
    app.state.engine = create_engine(settings.database_url.get_secret_value(), pool_pre_ping=True)
    app.include_router(runs.router)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app
