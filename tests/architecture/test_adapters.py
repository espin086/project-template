"""Adapter rules as tests: adapters call the public API and hold no logic."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[2] / "src" / "project_template"
PKG = "project_template"
ADAPTER_FILES = [
    SRC / "cli" / "main.py",
    SRC / "rest" / "app.py",
    SRC / "mcp_server" / "server.py",
]
PRESENT = [p for p in ADAPTER_FILES if p.exists()]


def _imported_names(path: Path) -> set[str]:
    """Return ``module.name`` for every from-import and ``module`` for plain imports."""
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.update(f"{node.module}.{alias.name}" for alias in node.names)
            names.add(node.module)
    return names


@pytest.mark.parametrize("path", PRESENT, ids=lambda p: p.parent.name)
def test_adapters_import_the_package_root(path: Path) -> None:
    """Adapters reach logic through the package root, never through ``core`` directly."""
    names = _imported_names(path)
    assert any(n == PKG or (n.startswith(f"{PKG}.") and n.count(".") == 1) for n in names)
    assert not [n for n in names if n.startswith(f"{PKG}.core")], (
        f"{path.relative_to(SRC)} imports core directly; import from {PKG} instead"
    )
