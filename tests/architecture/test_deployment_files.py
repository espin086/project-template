"""Development, CI and the image all install from the committed lock."""

from __future__ import annotations

import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_makefile_and_ci_install_from_the_lock() -> None:
    tracked = subprocess.run(
        ["git", "ls-files", "uv.lock"],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split()
    assert tracked == ["uv.lock"]

    makefile = (REPO_ROOT / "Makefile").read_text()
    assert "uv sync --locked --all-extras" in makefile
    assert "uv build" in makefile
    assert "uv export --locked" in makefile
    assert "pip freeze" not in makefile
    assert "python -m build" not in makefile

    ci = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text()
    assert "uv lock --check" in ci
    assert "uv sync --locked --all-extras" in ci
    assert "pip install -e" not in ci
    assert "lock-check" in ci

    release = (REPO_ROOT / ".github" / "workflows" / "release.yml").read_text()
    assert "uv build" in release
    assert "python -m build" not in release
