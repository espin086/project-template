"""MCP adapter over the official SDK. One tool per public callable; no logic here."""

from __future__ import annotations

import functools
from collections.abc import Callable
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from project_template import __version__, greet


def _bad_input_is_a_tool_error(fn: Callable[..., Any]) -> Callable[..., Any]:
    """Wrap a public callable so its ``ValueError`` reaches the client as a tool error."""

    @functools.wraps(fn)
    def tool(*args: Any, **kwargs: Any) -> Any:
        try:
            return fn(*args, **kwargs)
        except ValueError as exc:
            raise ToolError(str(exc)) from exc

    return tool


def build_server() -> MCPServer:
    """Build the server. Nothing runs until the caller starts a transport."""
    server = MCPServer("project-template", version=__version__)
    server.add_tool(_bad_input_is_a_tool_error(greet))
    return server
