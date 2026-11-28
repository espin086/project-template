"""HTTP adapter tests. Behaviour lives in the library; these check wiring only."""

from __future__ import annotations

import subprocess
import sys

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from project_template import __version__, greet
from project_template.rest.app import create_app


def _client() -> TestClient:
    return TestClient(create_app(), raise_server_exceptions=False)


def test_healthz_and_version() -> None:
    client = _client()
    health = client.get("/healthz")
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}
    version = client.get("/version")
    assert version.status_code == 200
    assert version.json() == {"version": __version__}


def test_hello_matches_library() -> None:
    response = _client().post("/hello", json={"name": "JJ"})
    assert response.status_code == 200
    assert response.json() == {"message": greet("JJ")}


def test_blank_name_is_422_without_traceback() -> None:
    response = _client().post("/hello", json={"name": "  "})
    assert response.status_code == 422
    assert response.json() == {"detail": "name must not be empty"}
    assert "Traceback" not in response.text


def test_unexpected_error_is_500_without_traceback(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(_name: str) -> str:
        raise RuntimeError("secret detail")

    monkeypatch.setattr("project_template.rest.app.greet", boom)
    response = _client().post("/hello", json={"name": "JJ"})
    assert response.status_code == 500
    assert response.json() == {"detail": "internal error"}
    assert "secret detail" not in response.text


def test_import_creates_no_app_or_socket() -> None:
    code = (
        "import socket\n"
        "def deny(*a, **k):\n    raise AssertionError('socket opened')\n"
        "socket.socket.connect = deny\nsocket.socket.bind = deny\n"
        "import project_template.rest.app as m\n"
        "from fastapi import FastAPI\n"
        "assert not [v for v in vars(m).values() if isinstance(v, FastAPI)]\n"
    )
    result = subprocess.run(
        [sys.executable, "-I", "-c", code], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr
    assert isinstance(create_app(), FastAPI)
