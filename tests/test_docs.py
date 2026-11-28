"""Docs must name what the package really ships."""

from __future__ import annotations

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _project() -> dict[str, object]:
    return tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]  # type: ignore[no-any-return]


def test_mcp_doc_names_the_real_console_script() -> None:
    project = _project()
    scripts = project["scripts"]
    assert isinstance(scripts, dict)
    (cli,) = scripts
    doc = (ROOT / "docs" / "MCP.md").read_text()
    assert f'uvx --from "{project["name"]}[mcp]" {cli} mcp' in doc
    assert f'"args": ["--from", "{project["name"]}[mcp]", "{cli}", "mcp"]' in doc
