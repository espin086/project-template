"""MCP adapter tests over the SDK's in-process client. No network, no subprocess."""

from __future__ import annotations

import inspect

import anyio
from mcp import Client
from mcp_types import TextContent

import project_template
from project_template import greet
from project_template.mcp_server.server import build_server

EXEMPT: set[str] = set()


def _public_callables() -> dict[str, object]:
    named = {n: getattr(project_template, n) for n in project_template.__all__}
    return {n: o for n, o in named.items() if callable(o) and n not in EXEMPT}


def _run(coro_fn):  # type: ignore[no-untyped-def]
    return anyio.run(coro_fn)


def test_tools_mirror_public_api() -> None:
    async def go() -> list[tuple[str, str | None]]:
        async with Client(build_server()) as client:
            listed = await client.list_tools()
            return [(t.name, t.description) for t in listed.tools]

    tools = dict(_run(go))
    expected = _public_callables()
    assert set(tools) == set(expected)
    for name, fn in expected.items():
        first_line = inspect.getdoc(fn).splitlines()[0]  # type: ignore[arg-type]
        assert tools[name] == first_line


def test_greet_tool_matches_library() -> None:
    async def go() -> tuple[bool, str]:
        async with Client(build_server()) as client:
            result = await client.call_tool("greet", {"name": "JJ"})
            block = result.content[0]
            assert isinstance(block, TextContent)
            return result.is_error, block.text

    is_error, text = _run(go)
    assert not is_error
    assert text == greet("JJ")


def test_blank_name_is_a_tool_error() -> None:
    async def go() -> tuple[bool, str, bool]:
        async with Client(build_server()) as client:
            bad = await client.call_tool("greet", {"name": "  "})
            block = bad.content[0]
            assert isinstance(block, TextContent)
            good = await client.call_tool("greet", {"name": "JJ"})  # server kept running
            return bad.is_error, block.text, good.is_error

    is_error, text, still_ok = _run(go)
    assert is_error
    assert "name must not be empty" in text
    assert not still_ok
