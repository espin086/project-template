"""Contract tests for .github/scripts/check_pr_gates.py against a throwaway git repo."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / ".github" / "scripts" / "check_pr_gates.py"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=repo, check=True, capture_output=True, text=True
    ).stdout.strip()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    r = tmp_path / "r"
    r.mkdir()
    git(r, "init", "-q", "-b", "main")
    git(r, "config", "user.email", "t@t")
    git(r, "config", "user.name", "t")
    (r / ".github" / "scripts").mkdir(parents=True)
    shutil.copy(SCRIPT, r / ".github" / "scripts" / "check_pr_gates.py")
    (r / "src" / "project_template").mkdir(parents=True)
    (r / "src" / "project_template" / "__about__.py").write_text('__version__ = "0.1.0"\n')
    (r / "CHANGELOG.md").write_text("# Changelog\n\n## [Unreleased]\n\n## [0.1.0] - 2026-01-01\n")
    (r / "openspec" / "changes").mkdir(parents=True)
    git(r, "add", "-A")
    git(r, "commit", "-qm", "init")
    return r


def run(
    repo: Path,
    base: str,
    head: str,
    title: str = "feat: x",
    labels: str = "",
    author: str = "someone",
) -> tuple[int, str]:
    env = {
        **os.environ,
        "BASE_SHA": base,
        "HEAD_SHA": head,
        "PR_TITLE": title,
        "PR_LABELS": labels,
        "PR_AUTHOR": author,
    }
    p = subprocess.run(
        [sys.executable, str(repo / ".github/scripts/check_pr_gates.py")],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
    )
    return p.returncode, p.stdout + p.stderr


def commit(repo: Path, msg: str = "c") -> str:
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", msg)
    return git(repo, "rev-parse", "HEAD")


def test_src_change_without_spec_or_changelog_fails(repo: Path) -> None:
    base = git(repo, "rev-parse", "HEAD")
    (repo / "src" / "project_template" / "x.py").write_text("x = 1\n")
    head = commit(repo)
    code, out = run(repo, base, head)
    assert code == 1
    assert "openspec gate" in out
    assert "changelog gate" in out


def test_labels_bypass(repo: Path) -> None:
    base = git(repo, "rev-parse", "HEAD")
    (repo / "src" / "project_template" / "x.py").write_text("x = 1\n")
    head = commit(repo)
    code, out = run(repo, base, head, labels="skip-openspec,skip-changelog")
    assert code == 0, out


def test_spec_and_changelog_pass(repo: Path) -> None:
    base = git(repo, "rev-parse", "HEAD")
    (repo / "src" / "project_template" / "x.py").write_text("x = 1\n")
    (repo / "openspec" / "changes" / "0001-x").mkdir()
    (repo / "openspec" / "changes" / "0001-x" / "proposal.md").write_text("# x\n")
    (repo / "CHANGELOG.md").write_text(
        "# Changelog\n\n## [Unreleased]\n- x\n\n## [0.1.0] - 2026-01-01\n"
    )
    head = commit(repo)
    code, out = run(repo, base, head)
    assert code == 0, out


def test_version_bump_needs_section(repo: Path) -> None:
    base = git(repo, "rev-parse", "HEAD")
    (repo / "src" / "project_template" / "__about__.py").write_text('__version__ = "0.2.0"\n')
    head = commit(repo)
    code, out = run(
        repo, base, head, title="release: v0.2.0", labels="skip-openspec,skip-changelog"
    )
    assert code == 1
    assert "version gate" in out


def test_bad_title_fails(repo: Path) -> None:
    base = git(repo, "rev-parse", "HEAD")
    (repo / "docs.md").write_text("hi\n")
    head = commit(repo)
    code, out = run(repo, base, head, title="Update stuff")
    assert code == 1
    assert "title gate" in out


def test_bot_skips_openspec_changelog_and_title_gates(repo: Path) -> None:
    base = git(repo, "rev-parse", "HEAD")
    (repo / "pyproject.toml").write_text("[project]\nname = 'x'\n")
    (repo / "src" / "project_template" / "x.py").write_text("x = 1\n")
    head = commit(repo)
    code, out = run(repo, base, head, title="deps: bump x", author="dependabot[bot]")
    assert code == 0, out


def test_bot_still_needs_a_version_section(repo: Path) -> None:
    base = git(repo, "rev-parse", "HEAD")
    (repo / "src" / "project_template" / "__about__.py").write_text('__version__ = "0.2.0"\n')
    head = commit(repo)
    code, out = run(repo, base, head, title="build(deps): x", author="dependabot[bot]")
    assert code == 1
    assert "version gate" in out


def test_human_named_like_a_bot_prefix_is_not_exempt(repo: Path) -> None:
    base = git(repo, "rev-parse", "HEAD")
    (repo / "src" / "project_template" / "x.py").write_text("x = 1\n")
    head = commit(repo)
    code, out = run(repo, base, head, title="deps: bump x", author="botanist")
    assert code == 1
    assert "openspec gate" in out and "title gate" in out
