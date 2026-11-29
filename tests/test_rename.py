"""``scripts/rename.py`` renames every name, and the renamed copy still passes its own tests."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
OLD = re.compile(r"project_template|project-template|ProjectTemplate")
HISTORY = ("openspec/changes/", "CHANGELOG.md", "context-lake/", "uv.lock")


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout


@pytest.fixture(scope="module")
def renamed(tmp_path_factory: pytest.TempPathFactory) -> Path:
    copy = tmp_path_factory.mktemp("rename") / "copy"
    for rel in _git(ROOT, "ls-files").splitlines():
        src = ROOT / rel
        if src.is_file() or src.is_symlink():
            (copy / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, copy / rel, follow_symlinks=False)
    _git(copy, "init", "-q")
    _git(copy, "add", "-A")
    result = subprocess.run(
        [sys.executable, "scripts/rename.py", "acme-tool"],
        cwd=copy,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    _git(copy, "add", "-A")  # the moved package must show in ls-files, as after a real commit
    return copy


def test_no_old_names_remain_outside_history(renamed: Path) -> None:
    leftovers: list[str] = []
    for rel in _git(renamed, "ls-files").splitlines():
        path = renamed / rel
        if rel.startswith(HISTORY) or rel == "scripts/rename.py" or not path.is_file():
            continue
        try:
            text = path.read_text()
        except UnicodeDecodeError:
            continue
        if OLD.search(text):
            leftovers.append(rel)
    assert not leftovers, leftovers
    assert (renamed / "src" / "acme_tool" / "rest" / "app.py").exists()
    assert not (renamed / "src" / "project_template").exists()
    pyproject = (renamed / "pyproject.toml").read_text()
    assert 'acme-tool = "acme_tool.cli.main:app"' in pyproject
    assert '"acme-tool[api,mcp,otel]"' in pyproject
    server = (renamed / "src/acme_tool/mcp_server/server.py").read_text()
    assert 'MCPServer("acme-tool"' in server


def test_renamed_copy_passes_its_own_checks(renamed: Path) -> None:
    src = str(renamed / "src")
    env = {**os.environ, "PYTHONPATH": src, "MYPYPATH": src}
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-m",
            "not network",
            "-p",
            "no:cacheprovider",
            "--deselect",
            "tests/test_rename.py",
            "tests",
        ],
        cwd=renamed,
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    assert result.returncode == 0, result.stdout[-3000:] + result.stderr[-1000:]
