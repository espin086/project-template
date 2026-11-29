"""OpenTelemetry setup for the adapters. The only module that imports ``opentelemetry``.

Telemetry is off unless ``OTEL_EXPORTER_OTLP_ENDPOINT`` (or the traces variant) is set and the
``otel`` extra is installed. With neither, nothing is imported and nothing is exported: ``tracer()``
and ``meter()`` return no-op objects that need no SDK. ``core/`` never imports this module.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

SERVICE_NAME = "project-template"
EXTRA_SPEC = "project-template[otel]"
ENDPOINT_VARS = ("OTEL_EXPORTER_OTLP_ENDPOINT", "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT")

# The only span attributes that leave the process. Request bodies, tool arguments, headers and
# secrets are not on it, so a new attribute is a reviewed change to this set.
ALLOWED_ATTRIBUTES = frozenset(
    {
        "cli.command",
        "mcp.tool",
        "http.method",
        "http.request.method",
        "http.route",
        "http.status_code",
        "http.response.status_code",
        "surface",
        "outcome",
        "error.type",
    }
)


class _NoopSpan:
    def set_attribute(self, key: str, value: Any) -> None:
        return None

    def set_attributes(self, attributes: dict[str, Any]) -> None:
        return None

    def __enter__(self) -> _NoopSpan:
        return self

    def __exit__(self, *exc: object) -> None:
        return None


class _NoopTracer:
    def start_as_current_span(self, name: str, **kwargs: Any) -> _NoopSpan:
        return _NoopSpan()


class _NoopInstrument:
    def add(self, amount: float, attributes: dict[str, Any] | None = None) -> None:
        return None

    def record(self, amount: float, attributes: dict[str, Any] | None = None) -> None:
        return None


class _NoopMeter:
    def create_counter(self, name: str, **kwargs: Any) -> _NoopInstrument:
        return _NoopInstrument()

    def create_histogram(self, name: str, **kwargs: Any) -> _NoopInstrument:
        return _NoopInstrument()


class _State:
    tracer_provider: Any = None
    meter_provider: Any = None
    tracer: Any = _NoopTracer()
    meter: Any = _NoopMeter()
    warned: bool = False


_state = _State()


def endpoint_configured() -> bool:
    return any(os.environ.get(name) for name in ENDPOINT_VARS)


def enabled() -> bool:
    return _state.tracer_provider is not None


def setup(*, span_exporter: Any = None, metric_reader: Any = None) -> bool:
    """Turn telemetry on when configured. Returns whether it is on. Safe to call repeatedly.

    ``span_exporter`` and ``metric_reader`` let tests install in-memory ones; they count as
    configuration, so no endpoint is needed.
    """
    if enabled():
        return True
    if not (endpoint_configured() or span_exporter is not None or metric_reader is not None):
        return False
    try:
        from opentelemetry.sdk.metrics import MeterProvider
        from opentelemetry.sdk.resources import SERVICE_NAME as RESOURCE_SERVICE_NAME
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor, SimpleSpanProcessor
    except ImportError:
        if not _state.warned:
            _state.warned = True
            print(
                "telemetry: an OTLP endpoint is set but the 'otel' extra is not installed, "
                f'so nothing is exported. Install it with: pip install "{EXTRA_SPEC}"',
                file=sys.stderr,
            )
        return False

    resource = Resource.create({RESOURCE_SERVICE_NAME: SERVICE_NAME})
    tracer_provider = TracerProvider(resource=resource)
    if span_exporter is not None:
        tracer_provider.add_span_processor(SimpleSpanProcessor(span_exporter))
    else:
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

        tracer_provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))

    readers = [metric_reader] if metric_reader is not None else []
    if metric_reader is None:
        from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
        from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader

        readers = [PeriodicExportingMetricReader(OTLPMetricExporter())]
    meter_provider = MeterProvider(resource=resource, metric_readers=readers)

    _state.tracer_provider = tracer_provider
    _state.meter_provider = meter_provider
    _state.tracer = tracer_provider.get_tracer(SERVICE_NAME)
    _state.meter = meter_provider.get_meter(SERVICE_NAME)
    return True


def shutdown() -> None:
    """Flush and turn telemetry off again. Tests call this between cases."""
    for provider in (_state.tracer_provider, _state.meter_provider):
        if provider is not None:
            provider.shutdown()
    _state.tracer_provider = None
    _state.meter_provider = None
    _state.tracer = _NoopTracer()
    _state.meter = _NoopMeter()
    _state.warned = False


def tracer() -> Any:
    return _state.tracer


def meter() -> Any:
    return _state.meter


def allowed(attributes: dict[str, Any]) -> dict[str, Any]:
    """Keep only allowlisted attributes. Everything else is dropped, never exported."""
    return {k: v for k, v in attributes.items() if k in ALLOWED_ATTRIBUTES}


@contextmanager
def span(name: str, **attributes: Any) -> Iterator[Any]:
    """One span with allowlisted attributes. A no-op without telemetry."""
    with tracer().start_as_current_span(name) as current:
        current.set_attributes(allowed(attributes))
        yield current
