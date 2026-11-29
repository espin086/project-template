"""Shared fixtures."""

from __future__ import annotations

from collections.abc import Iterator

import pytest

from project_template import telemetry


@pytest.fixture
def spans(monkeypatch: pytest.MonkeyPatch) -> Iterator[object]:
    """Turn telemetry on with in-memory exporters. Yields the span exporter."""
    pytest.importorskip("opentelemetry.sdk")
    from opentelemetry.sdk.metrics.export import InMemoryMetricReader
    from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

    for name in telemetry.ENDPOINT_VARS:
        monkeypatch.delenv(name, raising=False)
    telemetry.shutdown()
    exporter = InMemorySpanExporter()
    reader = InMemoryMetricReader()
    assert telemetry.setup(span_exporter=exporter, metric_reader=reader)
    exporter.metric_reader = reader  # type: ignore[attr-defined]
    yield exporter
    telemetry.shutdown()
