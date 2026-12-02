"""The local self-review record, the pre-push gate and the two agent hooks that read it."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "self_review.py"
GATE = REPO_ROOT / "scripts" / "pre_push_gate.sh"
HOOKS = REPO_ROOT / ".claude" / "hooks"
CHECK_IDS = (
    "issue",
    "plan",
    "scenarios",
    "tests",
    "layering",
    "security",
    "docs",
    "lake",
    "validation",
)
# A test run inside a real pre-push hook must not inherit that push's refs.
CLEAN_ENV = {k: v for k, v in os.environ.items() if not k.startswith(("PRE_COMMIT_", "GIT_"))}
MUST = {"severity": "Must fix", "title": "Secret in a log", "where": "src/x.py:3", "fix": "Mask"}
SHOULD = {"severity": "Should fix", "title": "No metric", "where": "src/x.py:9", "fix": "Add one"}


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=repo, check=True, capture_output=True, text=True, env=CLEAN_ENV
    ).stdout.strip()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    r = tmp_path / "r"
    (r / "scripts").mkdir(parents=True)
    git(r, "init", "-q", "-b", "main")
    git(r, "config", "user.email", "t@t")
    git(r, "config", "user.name", "t")
    shutil.copy(SCRIPT, r / "scripts" / "self_review.py")
    git(r, "add", "-A")
    git(r, "commit", "-qm", "init")
    git(r, "switch", "-qc", "feat/12-retry")
    return r


def tool(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(repo / "scripts" / "self_review.py"), *args],
        cwd=repo,
        capture_output=True,
        text=True,
        env=CLEAN_ENV,
    )


def write_review(repo: Path, **changes: object) -> Path:
    review: dict[str, object] = {
        "mode": "self",
        "pr": {"head_sha": git(repo, "rev-parse", "HEAD"), "base": "origin/main"},
        "issue": "#12 Failed exports are never retried",
        "summary": "The retry matches the plan.",
        "checks": [{"id": i, "status": "pass", "note": ""} for i in CHECK_IDS],
        "findings": [],
        "fixed": ["Blank ids now raise"],
        "validation": [{"command": "make check", "result": "pass"}],
        "accepted": False,
    }
    review.update(changes)
    path = repo.parent / "review.json"
    path.write_text(json.dumps(review))
    return path


def push_gate(repo: Path, branch: str, sha: str | None = None) -> subprocess.CompletedProcess[str]:
    env = {
        **CLEAN_ENV,
        "PRE_COMMIT_REMOTE_BRANCH": f"refs/heads/{branch}",
        "PRE_COMMIT_TO_REF": sha or git(repo, "rev-parse", "HEAD"),
    }
    return subprocess.run(["bash", str(GATE)], cwd=repo, capture_output=True, text=True, env=env)


def hook(name: str, repo: Path, command: str) -> str:
    """The deny reason, or an empty string when the hook lets the command through."""
    payload = {"tool_name": "Bash", "tool_input": {"command": command}}
    done = subprocess.run(
        ["bash", str(HOOKS / name)],
        cwd=repo,
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=CLEAN_ENV,
    )
    assert done.returncode == 0, done.stderr
    if not done.stdout.strip():
        return ""
    out = json.loads(done.stdout)["hookSpecificOutput"]
    assert out["permissionDecision"] == "deny"
    return str(out["permissionDecisionReason"])


# Scenario: A clean review is recorded as pass for the reviewed commit
def test_clean_review_records_pass_and_status_allows_the_commit(repo: Path) -> None:
    assert tool(repo, "status").returncode == 1
    done = tool(repo, "record", str(write_review(repo)))
    assert done.returncode == 0, done.stdout
    assert "recorded pass" in done.stdout
    assert tool(repo, "status").returncode == 0
    assert tool(repo, "status", "HEAD").returncode == 0


# Scenario: A Must fix finding or a failed check blocks the record
def test_must_fix_finding_or_failed_check_records_fail(repo: Path) -> None:
    assert tool(repo, "record", str(write_review(repo, findings=[MUST]))).returncode == 1
    assert tool(repo, "status").returncode == 1
    checks = [{"id": i, "status": "pass", "note": ""} for i in CHECK_IDS]
    checks[3] = {"id": "tests", "status": "fail", "note": "scenario 2 has no test"}
    assert tool(repo, "record", str(write_review(repo, checks=checks))).returncode == 1
    assert tool(repo, "record", str(write_review(repo, findings=[SHOULD]))).returncode == 0


# Scenario: Only a person's acceptance records a review with a Must fix finding
def test_accept_needs_the_accepted_field_set_in_the_review(repo: Path) -> None:
    refused = tool(repo, "record", str(write_review(repo, findings=[MUST])), "--accept")
    assert refused.returncode == 1
    assert '"accepted": true' in refused.stdout
    path = write_review(repo, findings=[MUST], accepted=True)
    assert tool(repo, "record", str(path)).returncode == 1  # the flag is needed too
    assert tool(repo, "record", str(path), "--accept").returncode == 0
    assert "accepted" in tool(repo, "status").stdout


# Scenario: A commit after the review makes it stale
def test_commit_after_the_review_makes_it_stale(repo: Path) -> None:
    path = write_review(repo)
    assert tool(repo, "record", str(path)).returncode == 0
    (repo / "f").write_text("x")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "more")
    assert tool(repo, "status").returncode == 1
    stale = tool(repo, "record", str(path))
    assert stale.returncode == 1
    assert "stale" in stale.stdout


# Scenario: An incomplete review cannot be recorded
def test_every_check_needs_an_answer_and_validation_a_result(repo: Path) -> None:
    checks = [{"id": i, "status": "pass", "note": ""} for i in CHECK_IDS[:-1]]
    missing = tool(repo, "record", str(write_review(repo, checks=checks)))
    assert missing.returncode == 1
    assert '"validation"' in missing.stdout
    checks.append({"id": "validation", "status": "unknown", "note": ""})
    assert "needs a note" in tool(repo, "record", str(write_review(repo, checks=checks))).stdout
    assert tool(repo, "record", str(write_review(repo, validation=[]))).returncode == 1
    assert tool(repo, "record", str(write_review(repo, mode="pr"))).returncode == 1


# Scenario: The blank review lists every check and cannot pass as written
def test_init_writes_a_blank_review_that_cannot_pass_as_is(repo: Path) -> None:
    done = tool(repo, "init")
    path = Path(done.stdout.strip())
    review = json.loads(path.read_text())
    assert review["pr"]["head_sha"] == git(repo, "rev-parse", "HEAD")
    assert [c["id"] for c in review["checks"]] == list(CHECK_IDS)
    assert tool(repo, "record", str(path)).returncode == 1
    assert git(repo, "status", "--porcelain") == ""  # written inside .git, never committed


# Scenario: The rendered section carries the marker the PR gate reads
def test_render_prints_the_marker_checks_findings_and_fixes(repo: Path) -> None:
    sys.path.insert(0, str(REPO_ROOT / ".github" / "scripts"))
    from check_pr_gates import SELF_REVIEW_RE

    out = tool(repo, "render", str(write_review(repo, findings=[SHOULD]))).stdout
    assert SELF_REVIEW_RE.search(out.splitlines()[0])
    assert "## Self-review before push: passed" in out
    assert out.count("| ✅ |") == len(CHECK_IDS)
    assert "No metric" in out and "`src/x.py:9`" in out
    assert "Blank ids now raise" in out and "`make check`: pass" in out
    failed = tool(repo, "render", str(write_review(repo, findings=[MUST]))).stdout
    assert "verdict=fail" in failed
    assert not SELF_REVIEW_RE.search(failed)


# Scenario: A push without a passing review of the pushed commit is refused
def test_push_gate_needs_a_review_of_the_pushed_commit(repo: Path) -> None:
    refused = push_gate(repo, "feat/12-retry")
    assert refused.returncode == 1
    assert "no self-review recorded" in refused.stderr
    assert "self-review-before-push.md" in refused.stderr
    assert tool(repo, "record", str(write_review(repo))).returncode == 0
    reviewed = git(repo, "rev-parse", "HEAD")
    assert push_gate(repo, "feat/12-retry").returncode == 0
    (repo / "f").write_text("x")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "after the review")
    assert push_gate(repo, "feat/12-retry").returncode == 1
    assert push_gate(repo, "feat/12-retry", reviewed).returncode == 0


# Scenario: A branch with no issue number is refused at push
def test_push_gate_needs_an_issue_number_in_the_branch_name(repo: Path) -> None:
    assert tool(repo, "record", str(write_review(repo))).returncode == 0
    refused = push_gate(repo, "feat/retry")
    assert refused.returncode == 1
    assert "no issue number" in refused.stderr
    assert push_gate(repo, "main").returncode == 1
    assert push_gate(repo, "release/1.2.0").returncode == 0


# Scenario: A hook run that is not a push is skipped
def test_push_gate_skips_when_nothing_is_being_pushed(repo: Path) -> None:
    done = subprocess.run(
        ["bash", str(GATE)], cwd=repo, capture_output=True, text=True, env=CLEAN_ENV
    )
    assert done.returncode == 0
    assert "skipped" in done.stdout
    tag = {**CLEAN_ENV, "PRE_COMMIT_REMOTE_BRANCH": "refs/tags/v1", "PRE_COMMIT_TO_REF": "abc"}
    assert subprocess.run(["bash", str(GATE)], cwd=repo, env=tag).returncode == 0


# Scenario: The first push to an empty remote is gated too
def test_push_gate_reads_the_local_branch_when_pre_commit_gives_no_commit(repo: Path) -> None:
    env = {
        **CLEAN_ENV,
        "PRE_COMMIT_REMOTE_BRANCH": "refs/heads/feat/12-retry",
        "PRE_COMMIT_LOCAL_BRANCH": "refs/heads/feat/12-retry",
    }
    refused = subprocess.run(["bash", str(GATE)], cwd=repo, capture_output=True, text=True, env=env)
    assert refused.returncode == 1
    assert "no self-review recorded" in refused.stderr
    assert tool(repo, "record", str(write_review(repo))).returncode == 0
    assert subprocess.run(["bash", str(GATE)], cwd=repo, env=env).returncode == 0


# Scenario: An agent is stopped before a push or a pull request without a review
def test_agent_hook_blocks_push_and_pr_until_the_review_is_recorded(repo: Path) -> None:
    for command in (
        "git push -u origin feat/12-retry",
        "make check && git push",
        "gh pr create --draft --body-file body.md",
    ):
        reason = hook("pr-preflight-gate.sh", repo, command)
        assert "no self-review recorded" in reason, command
        assert "self-review-before-push.md" in reason
    for command in (
        "git status",
        "echo 'then git push'",
        "git push origin --delete old/3-x",
        "git push --tags",
    ):
        assert hook("pr-preflight-gate.sh", repo, command) == "", command
    assert tool(repo, "record", str(write_review(repo))).returncode == 0
    assert hook("pr-preflight-gate.sh", repo, "git push -u origin feat/12-retry") == ""
    assert hook("pr-preflight-gate.sh", repo, "gh pr create --fill") == ""


# Scenario: An agent cannot create a branch with no issue number
def test_agent_hook_blocks_a_new_branch_without_an_issue_number(repo: Path) -> None:
    for command in (
        "git switch -c feat/retry",
        "git checkout -b retry",
        "git fetch && git branch fix/retry",
        "git -C /tmp/x switch --create docs/readme",
    ):
        assert "no GitHub issue number" in hook("branch-issue-link.sh", repo, command), command
    for command in (
        "git switch -c feat/12-retry",
        "git checkout -b 12-retry",
        "git branch spec/7_plan",
        "git switch main",
        "git switch -c release/1.2.0",
        "git branch -d feat/retry",
        "git branch --list",
    ):
        assert hook("branch-issue-link.sh", repo, command) == "", command


# Scenario: Codex runs the same pull request hooks as Claude
def test_codex_and_claude_run_the_same_pull_request_hooks() -> None:
    names = ("branch-issue-link.sh", "pr-preflight-gate.sh", "pr-issue-link.sh")
    codex = (REPO_ROOT / ".codex" / "hooks.json").read_text()
    claude = (REPO_ROOT / ".claude" / "settings.json").read_text()
    for name in names:
        assert (HOOKS / name).is_file()
        assert name in codex and name in claude, name
    config = (REPO_ROOT / ".pre-commit-config.yaml").read_text()
    assert "bash scripts/pre_push_gate.sh" in config


# Scenario: The templates for a pull request and a review ship with the repo
def test_pull_request_and_review_templates_are_present() -> None:
    template = (REPO_ROOT / ".github" / "pull_request_template.md").read_text()
    for needle in ("## Self-review", "## Where to look hardest", "## Decisions to discuss"):
        assert needle in template
    templates = REPO_ROOT / ".claude" / "skills" / "review-pr" / "templates"
    review = json.loads((templates / "self-review.example.json").read_text())
    assert tuple(c["id"] for c in review["checks"]) == CHECK_IDS
    comment = (templates / "review-comment.md").read_text()
    assert all(word in comment for word in ("Must fix", "Should fix", "Consider", "VERDICT"))
