"""telemetry.py is off by default, warns once without its extra, and drops unlisted attributes."""

from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import Iterator
from typing import Any

import pytest

from project_template import telemetry

pytest.importorskip("opentelemetry.sdk")
from opentelemetry.sdk.metrics.export import InMemoryMetricReader
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter,
)


@pytest.fixture(autouse=True)
def _clean(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    for name in telemetry.ENDPOINT_VARS:
        monkeypatch.delenv(name, raising=False)
    telemetry.shutdown()
    yield
    telemetry.shutdown()


def test_noop_without_endpoint_imports_no_sdk() -> None:
    env = {name: os.environ[name] for name in os.environ if not name.startswith("OTEL_")}
    code = (
        "import sys\n"
        "from project_template import telemetry\n"
        "assert telemetry.setup() is False\n"
        "with telemetry.span('x', {'surface': 'cli'}):\n"
        "    pass\n"
        "bad = [m for m in sys.modules if m.startswith('opentelemetry')]\n"
        "assert not bad, bad\n"
    )
    done = subprocess.run(
        [sys.executable, "-c", code], env=env, capture_output=True, text=True, check=False
    )
    assert done.returncode == 0, done.stderr


def test_missing_extra_warns_once_and_continues(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://127.0.0.1:4318")
    monkeypatch.setitem(sys.modules, "opentelemetry.sdk.metrics", None)
    assert telemetry.setup() is False
    assert telemetry.setup() is False
    with telemetry.span("still-works"):
        pass
    err = capsys.readouterr().err
    assert err.count("telemetry:") == 1
    assert 'pip install "project-template[otel]"' in err


def test_unlisted_attribute_is_dropped() -> None:
    exporter = InMemorySpanExporter()
    assert telemetry.setup(span_exporter=exporter, metric_reader=InMemoryMetricReader()) is True
    with telemetry.span("cli.hello", {"surface": "cli", "request_body": "secret-body"}):
        pass
    (done,) = exporter.get_finished_spans()
    attrs: dict[str, Any] = dict(done.attributes or {})
    assert attrs == {"surface": "cli"}


def test_cli_command_emits_one_span(spans: InMemorySpanExporter) -> None:
    from typer.testing import CliRunner

    from project_template.cli.main import app

    result = CliRunner().invoke(app, ["hello", "JJ"])
    assert result.exit_code == 0
    (done,) = spans.get_finished_spans()
    assert done.name == "cli.hello"
    assert done.status.status_code.name == "UNSET"
    assert dict(done.attributes or {}) == {"surface": "cli", "cli.command": "hello"}


def test_error_sets_status_and_records_once(spans: InMemorySpanExporter) -> None:
    with pytest.raises(RuntimeError), telemetry.span("cli.boom", {"surface": "cli"}):
        raise RuntimeError("kaboom")
    with pytest.raises(ValueError), telemetry.span("cli.bad", {"surface": "cli"}):
        raise ValueError("a user-typed name")
    boom, bad = spans.get_finished_spans()
    assert boom.status.status_code.name == "ERROR"
    assert [e.name for e in boom.events] == ["exception"]
    assert [e.name for e in bad.events] == ["exception"]
    assert "a user-typed name" not in repr(dict(bad.events[0].attributes or {}))
    assert dict(bad.events[0].attributes or {})["exception.type"] == "ValueError"
