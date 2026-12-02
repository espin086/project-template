#!/usr/bin/env python3
"""Record, read and render the local self-review a branch needs before it is pushed.

Usage (from inside the checkout):
    self_review.py init [path]             write a blank review.json for HEAD and print its path
    self_review.py record <review.json> [--accept]
    self_review.py render <review.json>    print the "Self-review" section for the PR body
    self_review.py status [<commit>]       exit 0 when that commit (default HEAD) may be pushed

`record` writes <git-dir>/pr-preflight/<sha>.json. The pre-push gate (scripts/pre_push_gate.sh)
and the agent hook (.claude/hooks/pr-preflight-gate.sh) read it before a push or `gh pr create`.
`render` prints the verdict that was recorded, so the pull request cannot say more than the record.

- No Must fix finding, and no check that failed or could not be checked: verdict "pass".
- Otherwise, with --accept and "accepted": true in review.json: verdict "accepted". Only the
  person who read the findings sets "accepted"; an agent never sets it for them.
- Otherwise: verdict "fail" and the push stays blocked.

The review is of one commit. A commit made after it makes it stale: review again.
Rule: .claude/rules/self-review-before-push.md. Needs only python3 and git.
"""

from __future__ import annotations

import datetime
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

MARKER_DIR = "pr-preflight"
# Every review answers all of these. One left out is reported, never silently passed.
CHECKS = {
    "issue": "Issue is linked and has acceptance criteria",
    "plan": "OpenSpec plan",
    "scenarios": "Implementation matches the scenarios",
    "tests": "Tests prove the change",
    "layering": "Layering",
    "security": "Security and secrets",
    "docs": "Changelog and docs",
    "lake": "Context lake decisions",
    "validation": "make check",
}
MARKS = {"pass": "✅", "attention": "⚠️", "fail": "❌", "na": "➖", "unknown": "❓"}  # noqa: RUF001
BLOCKING = ("fail", "unknown")  # a check that failed, or that nobody could do
SEVERITIES = ("Must fix", "Should fix", "Consider")
PASSING = ("pass", "accepted")
LISTS = ("checks", "findings", "validation")


def git(*args: str) -> str:
    done = subprocess.run(["git", *args], capture_output=True, text=True, check=False)  # noqa: S603, S607
    return done.stdout.strip() if done.returncode == 0 else ""


def marker_dir() -> Path:
    return Path(git("rev-parse", "--path-format=absolute", "--git-common-dir")) / MARKER_DIR


def rows(review: dict[str, Any], key: str) -> list[dict[str, Any]]:
    value = review.get(key)
    return [row for row in value if isinstance(row, dict)] if isinstance(value, list) else []


def problems(review: dict[str, Any], head: str) -> list[str]:
    """What stops this review.json from being recorded at all."""
    found = []
    if review.get("mode") != "self":
        found.append('"mode" must be "self"')
    for key in LISTS:
        value = review.get(key, [])
        if not isinstance(value, list) or len(rows(review, key)) != len(value):
            found.append(f'"{key}" must be a list of objects')
    pr = review.get("pr")
    reviewed = str(pr.get("head_sha", "")) if isinstance(pr, dict) else ""
    if reviewed != head:
        found.append(
            f"the review is of {reviewed[:12] or 'no commit'} but HEAD is {head[:12]}; a commit "
            "after the review makes it stale, so review again"
        )
    if not str(review.get("summary", "")).strip():
        found.append('"summary" is empty: say the call in one or two sentences')
    checks = {c.get("id"): c for c in rows(review, "checks")}
    for check_id in CHECKS:
        status = (checks.get(check_id) or {}).get("status")
        if status not in MARKS:
            found.append(f'check "{check_id}" needs a status: {", ".join(MARKS)}')
        elif status != "pass" and not str(checks[check_id].get("note", "")).strip():
            found.append(f'check "{check_id}" is {status} and needs a note saying why')
    for finding in rows(review, "findings"):
        if finding.get("severity") not in SEVERITIES:
            found.append(f"finding {finding.get('title', '?')!r} needs a severity: {SEVERITIES}")
        for key in ("title", "where", "fix"):
            if not str(finding.get(key, "")).strip():
                found.append(f"a finding has no {key!r}")
    if not rows(review, "validation"):
        found.append('"validation" is empty: list each command run and its real result')
    return found


def verdict_of(review: dict[str, Any], accept: bool) -> tuple[str, int, int]:
    findings = rows(review, "findings")
    must = sum(1 for f in findings if f.get("severity") == "Must fix")
    should = sum(1 for f in findings if f.get("severity") == "Should fix")
    blocked = any(c.get("status") in BLOCKING for c in rows(review, "checks"))
    if not must and not blocked:
        return "pass", must, should
    return ("accepted" if accept and review.get("accepted") is True else "fail"), must, should


def cmd_init(argv: list[str], head: str) -> int:
    path = Path(argv[0]) if argv else marker_dir() / "review.json"
    base = git("symbolic-ref", "--short", "refs/remotes/origin/HEAD") or "origin/main"
    skeleton = {
        "mode": "self",
        "pr": {"head_sha": head, "base": base},
        "issue": "#",
        "summary": "",
        "checks": [{"id": check_id, "status": "unknown", "note": ""} for check_id in CHECKS],
        "findings": [],
        "fixed": [],
        "validation": [],
        "not_checked": [],
        "accepted": False,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(skeleton, indent=2) + "\n", encoding="utf-8")
    print(path)
    return 0


def recorded(sha: str) -> dict[str, Any]:
    """The record for a commit, or an empty dict when there is none."""
    path = marker_dir() / f"{sha}.json"
    try:
        record = json.loads(path.read_text(encoding="utf-8")) if sha else {}
    except (OSError, ValueError):
        return {}
    return record if isinstance(record, dict) else {}


def cmd_status(argv: list[str], head: str) -> int:
    sha = git("rev-parse", "--verify", "--quiet", f"{argv[0]}^{{commit}}") if argv else head
    rec = recorded(sha)
    if not rec:
        print(f"no self-review recorded for {(sha or argv[0])[:12]}")
        return 1
    print(
        f"{sha[:12]}: {rec.get('verdict')} ({rec.get('must', 0)} must fix, "
        f"{rec.get('should', 0)} should fix), {rec.get('recorded_at')}"
    )
    return 0 if rec.get("verdict") in PASSING else 1


def load(path: str, head: str) -> dict[str, Any] | None:
    try:
        review = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"FAIL cannot read {path}: {error}")
        return None
    if not isinstance(review, dict):
        print(f"FAIL {path} must hold one JSON object")
        return None
    found = problems(review, head)
    for line in found:
        print(f"FAIL {line}")
    return None if found else review


def cmd_record(argv: list[str], head: str) -> int:
    review = load(argv[0], head)
    if review is None:
        return 1
    if git("status", "--porcelain"):
        print("WARN uncommitted changes are not part of the reviewed commit")
    accept = "--accept" in argv
    if accept and review.get("accepted") is not True:
        print('FAIL --accept needs "accepted": true, set by the person who read the findings')
        return 1
    verdict, must, should = verdict_of(review, accept)
    record = {
        "verdict": verdict,
        "must": must,
        "should": should,
        "base": review["pr"].get("base", ""),
        "checks": {c["id"]: c["status"] for c in rows(review, "checks")},
        "recorded_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),  # noqa: UP017
    }
    path = marker_dir() / f"{head}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(f"recorded {verdict} for {head[:12]} at {path}")
    if verdict == "fail":
        print(
            "Open: a Must fix finding, or a check that failed or could not be checked. "
            "Fix, commit and review again."
        )
    return 0 if verdict in PASSING else 1


def table(header: str, body: list[str]) -> list[str]:
    columns = header.count("|") - 1
    return [header, "|" + "---|" * columns, *body, ""]


def details(title: str, body: list[str]) -> list[str]:
    return ["<details>", f"<summary><b>{title}</b></summary>", "", *body, "", "</details>", ""]


def cmd_render(argv: list[str], head: str) -> int:
    review = load(argv[0], head)
    if review is None:
        return 1
    verdict = str(recorded(head).get("verdict", ""))
    if not verdict:
        print("FAIL record this review first: self_review.py record <review.json>")
        return 1
    _, must, should = verdict_of(review, False)
    findings = rows(review, "findings")
    consider = sum(1 for f in findings if f.get("severity") == "Consider")
    title = {"pass": "passed", "accepted": "open findings accepted", "fail": "not passed"}[verdict]
    sha = head[:12]
    out = [
        f"<!-- self-review:v1 head={sha} verdict={verdict} -->",
        f"## Self-review before push: {title}",
        "",
        f"> {str(review['summary']).strip()}",
        "",
        *table(
            "| Issue | Open: Must fix | Should fix | Consider | Reviewed commit |",
            [f"| {review.get('issue', '')} | **{must}** | **{should}** | {consider} | `{sha}` |"],
        ),
    ]
    checks = {c["id"]: c for c in rows(review, "checks")}
    out += table(
        "| | Check | Result |",
        [
            f"| {MARKS[checks[i]['status']]} | {label} | {checks[i].get('note', '')} |"
            for i, label in CHECKS.items()
        ],
    )
    out += ["<sub>" + " · ".join(f"{mark} {name}" for name, mark in MARKS.items()) + "</sub>", ""]
    if findings:
        lines = [
            f"| {f['severity']} | {f['title']} | `{f['where']}` | {f['fix']} |" for f in findings
        ]
        out += details(
            f"Open findings ({len(findings)})", table("| Severity | What | Where | Fix |", lines)
        )
    fixed = review.get("fixed")
    if isinstance(fixed, list) and fixed:
        out += details(f"Fixed during self-review ({len(fixed)})", [f"- {line}" for line in fixed])
    runs = [
        f"- `{v.get('command', '')}`: {v.get('result', '')}" for v in rows(review, "validation")
    ]
    out += details("Validation run", runs)
    skipped = review.get("not_checked")
    if isinstance(skipped, list) and skipped:
        out += details("Not checked", [f"- {line}" for line in skipped])
    print("\n".join(out).rstrip())
    return 0


def main(argv: list[str]) -> int:
    commands = {"init": cmd_init, "record": cmd_record, "render": cmd_render, "status": cmd_status}
    name = argv[0] if argv else ""
    # Paths first, flags after, so `record --accept review.json` reads the same as the usage line.
    rest = [a for a in argv[1:] if not a.startswith("--")] + [
        a for a in argv[1:] if a.startswith("--")
    ]
    has_path = bool(rest) and not rest[0].startswith("--")
    if name not in commands or (name in ("record", "render") and not has_path):
        print((__doc__ or "").strip())
        return 2
    head = git("rev-parse", "HEAD")
    if not head:
        print("FAIL not inside a git checkout with a commit")
        return 1
    return commands[name](rest, head)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
