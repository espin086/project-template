"""FastAPI adapter. Import creates no app and opens no socket; call ``create_app()``."""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from project_template import __version__, greet, telemetry


class HelloRequest(BaseModel):
    """Body of ``POST /hello``."""

    name: str = "world"


class HelloResponse(BaseModel):
    """Reply of ``POST /hello``."""

    message: str


def _bad_input(_request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc)})


def _unexpected(_request: Request, _exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": "internal error"})


def create_app() -> FastAPI:
    """Build the application. A factory, so tests need no server."""
    app = FastAPI(title="project-template", version=__version__)
    app.add_exception_handler(ValueError, _bad_input)
    app.add_exception_handler(Exception, _unexpected)

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        """Liveness probe."""
        return {"status": "ok"}

    @app.get("/version")
    def version() -> dict[str, str]:
        """Return the package version."""
        return {"version": __version__}

    @app.post("/hello")
    def hello(body: HelloRequest) -> HelloResponse:
        """Greet by name."""
        return HelloResponse(message=greet(body.name))

    telemetry.instrument_app(app)
    return app
