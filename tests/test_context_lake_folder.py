"""The context lake is a plain, empty folder, never a submodule."""

from __future__ import annotations

import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def tracked(*args: str) -> list[str]:
    out = subprocess.run(
        ["git", "ls-files", *args],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return out.splitlines()


def test_no_gitmodules_and_no_gitlink() -> None:
    assert not (REPO_ROOT / ".gitmodules").exists()
    staged = subprocess.run(
        ["git", "ls-files", "-s", "context-lake"],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    assert "160000" not in staged
    assert ".gitmodules" not in (REPO_ROOT / ".templatesyncignore").read_text()


def test_only_gitkeep_is_tracked_and_it_is_empty() -> None:
    assert tracked("context-lake") == ["context-lake/.gitkeep"]
    assert (REPO_ROOT / "context-lake" / ".gitkeep").stat().st_size == 0
