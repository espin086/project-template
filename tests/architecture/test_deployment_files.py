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


def test_dockerfile_uses_uv_sync_locked_and_no_pip() -> None:
    dockerfile = (REPO_ROOT / "Dockerfile").read_text()
    assert "uv sync --locked --no-dev --no-editable --all-extras" in dockerfile
    assert "COPY --from=build /opt/venv /opt/venv" in dockerfile
    assert "pip install" not in dockerfile
    assert "pip3 install" not in dockerfile
    assert dockerfile.count("\nFROM ") == 2, "build and runtime stages"
    assert "USER 10001:10001" in dockerfile.split("AS runtime", 1)[1]


def test_compose_api_service_binds_explicitly() -> None:
    compose = (REPO_ROOT / "compose.yaml").read_text()
    api = compose.split("\n  api:", 1)[1]
    assert '["serve", "--host", "0.0.0.0", "--port", "8000"]' in api
    assert '"127.0.0.1:8000:8000"' in api, "publish on host loopback only"
