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


def test_readme_lists_every_install_path() -> None:
    readme = (ROOT / "README.md").read_text()
    name = _project()["name"]
    for command in (
        f'uv tool install "{name}[all]"',
        f'uvx --from "{name}[mcp]"',
        f'pip install "{name}[all]"',
        f"brew install espin086/tap/{name}",
        f"docker run --rm espin086/{name}",
    ):
        assert command in readme, command
    for extra in ("[api]", "[mcp]", "[all]"):
        assert extra in readme
    releasing = (ROOT / "docs" / "RELEASING.md").read_text()
    assert "BREW_TAP_TOKEN" in releasing
    assert "BREW_TAP=" in releasing
