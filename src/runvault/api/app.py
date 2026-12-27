from fastapi import FastAPI

from runvault import __version__
from runvault.api.settings import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    app = FastAPI(title="RunVault", version=__version__)
    app.state.settings = settings or Settings()

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app
