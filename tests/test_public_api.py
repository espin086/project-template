"""The package root is the public API. These tests make a change to it a visible diff."""

from __future__ import annotations

import inspect
import subprocess
import sys
import textwrap
from pathlib import Path

import project_template

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ["__version__", "greet"]


def test_all_matches_snapshot() -> None:
    assert sorted(project_template.__all__) == sorted(SNAPSHOT)


def test_every_public_name_is_documented_and_typed() -> None:
    for name in project_template.__all__:
        obj = getattr(project_template, name)  # AttributeError means a missing name
        if not callable(obj):
            continue
        assert inspect.getdoc(obj), f"{name} has no docstring"
        sig = inspect.signature(obj)
        assert sig.return_annotation is not inspect.Signature.empty, f"{name} has no return type"
        for param in sig.parameters.values():
            assert param.annotation is not inspect.Parameter.empty, f"{name}.{param.name} untyped"


def test_import_has_no_side_effects_and_loads_no_adapter() -> None:
    code = textwrap.dedent(
        """
        import sys
        import project_template
        bad = [m for m in ("typer", "fastapi", "uvicorn", "mcp", "rich") if m in sys.modules]
        assert not bad, bad
        """
    )
    result = subprocess.run(
        [sys.executable, "-I", "-c", code], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == ""
    assert result.stderr == ""


def test_consumer_script_typechecks(tmp_path: Path) -> None:
    script = tmp_path / "consumer.py"
    script.write_text(
        "from project_template import __version__, greet\n\n"
        "text: str = greet('JJ')\n"
        "version: str = __version__\n"
    )
    result = subprocess.run(
        [sys.executable, "-m", "mypy", "--strict", str(script)],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
