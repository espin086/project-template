"""One span per MCP tool call."""

from __future__ import annotations

import anyio
from mcp import Client

from project_template.mcp_server.server import build_server


def _call(name: str) -> bool:
    async def go() -> bool:
        async with Client(build_server()) as client:
            return (await client.call_tool("greet", {"name": name})).is_error

    return anyio.run(go)


def test_tool_call_emits_one_span(spans: object) -> None:
    assert _call("JJ") is False
    (done,) = spans.get_finished_spans()  # type: ignore[attr-defined]
    assert done.name == "mcp.greet"
    assert dict(done.attributes or {}) == {"surface": "mcp", "mcp.tool": "greet"}


def test_failed_tool_call_is_an_error_span(spans: object) -> None:
    assert _call("   ") is True
    (done,) = spans.get_finished_spans()  # type: ignore[attr-defined]
    assert done.status.status_code.name == "ERROR"
    assert [e.name for e in done.events] == ["exception"]
