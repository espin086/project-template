"""CLI adapter tests. Behaviour lives in core; these check wiring only."""

from __future__ import annotations

import sys

import pytest
from typer.testing import CliRunner

from project_template import __version__
from project_template.cli.main import app

runner = CliRunner()


def test_version_flag() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.stdout


def test_hello_default() -> None:
    result = runner.invoke(app, ["hello"])
    assert result.exit_code == 0
    assert "Hello, world." in result.stdout


def test_hello_empty_name_is_usage_error() -> None:
    result = runner.invoke(app, ["hello", "   "])
    assert result.exit_code == 2


def test_serve_defaults_to_loopback(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[dict[str, object]] = []
    monkeypatch.setattr("uvicorn.run", lambda app, **kw: calls.append({"app": app, **kw}))
    result = runner.invoke(app, ["serve"])
    assert result.exit_code == 0
    assert calls[0]["host"] == "127.0.0.1"
    assert calls[0]["port"] == 8000


def test_serve_passes_host_and_port(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[dict[str, object]] = []
    monkeypatch.setattr("uvicorn.run", lambda app, **kw: calls.append(kw))
    result = runner.invoke(app, ["serve", "--host", "0.0.0.0", "--port", "9000"])  # noqa: S104
    assert result.exit_code == 0
    assert calls[0] == {"host": "0.0.0.0", "port": 9000}  # noqa: S104


def test_serve_without_api_extra_exits_3_with_install_line(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setitem(sys.modules, "uvicorn", None)
    result = runner.invoke(app, ["serve"])
    assert result.exit_code == 3
    assert 'uv tool install "project-template[api]"' in result.output
    assert 'pip install "project-template[api]"' in result.output


def test_mcp_without_extra_exits_3_with_install_line(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "project_template.mcp_server.server", None)
    result = runner.invoke(app, ["mcp"])
    assert result.exit_code == 3
    assert 'uv tool install "project-template[mcp]"' in result.output
    assert 'pip install "project-template[mcp]"' in result.output
