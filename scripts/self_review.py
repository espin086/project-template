#!/usr/bin/env python3
"""Record, read and render the local self-review a branch needs before it is pushed.

Usage (from inside the checkout):
    self_review.py init [path]             write a blank review.json for HEAD and print its path
    self_review.py record <review.json> [--accept]
    self_review.py render <review.json>    print the "Self-review" section for the PR body
    self_review.py status [<commit>]       exit 0 when that commit (default HEAD) may be pushed

`record` writes <git-dir>/pr-preflight/<sha>.json. The pre-push gate (scripts/pre_push_gate.sh)
and the agent hook (.claude/hooks/pr-preflight-gate.sh) read it before a push or `gh pr create`.

- No Must fix finding and no failed check: verdict "pass".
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
SEVERITIES = ("Must fix", "Should fix", "Consider")
PASSING = ("pass", "accepted")


def git(*args: str) -> str:
    done = subprocess.run(["git", *args], capture_output=True, text=True, check=False)  # noqa: S603, S607
    return done.stdout.strip() if done.returncode == 0 else ""


def marker_dir() -> Path:
    return Path(git("rev-parse", "--path-format=absolute", "--git-common-dir")) / MARKER_DIR


def problems(review: dict[str, Any], head: str) -> list[str]:
    """What stops this review.json from being recorded at all."""
    found = []
    if review.get("mode") != "self":
        found.append('"mode" must be "self"')
    reviewed = str((review.get("pr") or {}).get("head_sha", ""))
    if reviewed != head:
        found.append(
            f"the review is of {reviewed[:12] or 'no commit'} but HEAD is {head[:12]}; a commit "
            "after the review makes it stale, so review again"
        )
    if not str(review.get("summary", "")).strip():
        found.append('"summary" is empty: say the call in one or two sentences')
    checks = {c.get("id"): c for c in review.get("checks", [])}
    for check_id in CHECKS:
        status = (checks.get(check_id) or {}).get("status")
        if status not in MARKS:
            found.append(f'check "{check_id}" needs a status: {", ".join(MARKS)}')
        elif status != "pass" and not str(checks[check_id].get("note", "")).strip():
            found.append(f'check "{check_id}" is {status} and needs a note saying why')
    for finding in review.get("findings", []):
        if finding.get("severity") not in SEVERITIES:
            found.append(f"finding {finding.get('title', '?')!r} needs a severity: {SEVERITIES}")
        for key in ("title", "where", "fix"):
            if not str(finding.get(key, "")).strip():
                found.append(f"a finding has no {key!r}")
    if not review.get("validation"):
        found.append('"validation" is empty: list each command run and its real result')
    return found


def verdict_of(review: dict[str, Any], accept: bool) -> tuple[str, int, int]:
    findings = review.get("findings", [])
    must = sum(1 for f in findings if f.get("severity") == "Must fix")
    should = sum(1 for f in findings if f.get("severity") == "Should fix")
    failed = any(c.get("status") == "fail" for c in review.get("checks", []))
    if not must and not failed:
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


def cmd_status(argv: list[str], head: str) -> int:
    sha = git("rev-parse", "--verify", "--quiet", f"{argv[0]}^{{commit}}") if argv else head
    path = marker_dir() / f"{sha}.json"
    if not sha or not path.is_file():
        print(f"no self-review recorded for {(sha or (argv[0] if argv else '?'))[:12]}")
        return 1
    rec = json.loads(path.read_text(encoding="utf-8"))
    print(
        f"{sha[:12]}: {rec.get('verdict')} ({rec.get('must', 0)} must fix, "
        f"{rec.get('should', 0)} should fix), {rec.get('recorded_at')}"
    )
    return 0 if rec.get("verdict") in PASSING else 1


def load(path: str, head: str) -> dict[str, Any] | None:
    review: dict[str, Any] = json.loads(Path(path).read_text(encoding="utf-8"))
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
        "base": (review.get("pr") or {}).get("base", ""),
        "checks": {c["id"]: c["status"] for c in review.get("checks", [])},
        "recorded_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),  # noqa: UP017
    }
    path = marker_dir() / f"{head}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(f"recorded {verdict} for {head[:12]} at {path}")
    if verdict == "fail":
        print("Must fix findings or failed checks are open: fix, commit and review again.")
    return 0 if verdict in PASSING else 1


def table(header: str, rows: list[str]) -> list[str]:
    columns = header.count("|") - 1
    return [header, "|" + "---|" * columns, *rows, ""]


def details(title: str, body: list[str]) -> list[str]:
    return ["<details>", f"<summary><b>{title}</b></summary>", "", *body, "", "</details>", ""]


def cmd_render(argv: list[str], head: str) -> int:
    review = load(argv[0], head)
    if review is None:
        return 1
    verdict, must, should = verdict_of(review, review.get("accepted") is True)
    findings = review.get("findings", [])
    consider = sum(1 for f in findings if f.get("severity") == "Consider")
    title = {"pass": "passed", "accepted": "open findings accepted", "fail": "not passed"}[verdict]
    sha = head[:12]
    out = [
        f"<!-- self-review:v1 head={head[:12]} verdict={verdict} -->",
        f"## Self-review before push: {title}",
        "",
        f"> {str(review['summary']).strip()}",
        "",
        *table(
            "| Issue | Open: Must fix | Should fix | Consider | Reviewed commit |",
            [f"| {review.get('issue', '')} | **{must}** | **{should}** | {consider} | `{sha}` |"],
        ),
    ]
    checks = {c["id"]: c for c in review["checks"]}
    out += table(
        "| | Check | Result |",
        [
            f"| {MARKS[checks[i]['status']]} | {label} | {checks[i].get('note', '')} |"
            for i, label in CHECKS.items()
        ],
    )
    out += ["<sub>" + " · ".join(f"{mark} {name}" for name, mark in MARKS.items()) + "</sub>", ""]
    if findings:
        rows = [
            f"| {f['severity']} | {f['title']} | `{f['where']}` | {f['fix']} |" for f in findings
        ]
        out += details(
            f"Open findings ({len(findings)})", table("| Severity | What | Where | Fix |", rows)
        )
    if review.get("fixed"):
        fixed = [f"- {line}" for line in review["fixed"]]
        out += details(f"Fixed during self-review ({len(fixed)})", fixed)
    runs = [f"- `{v.get('command', '')}`: {v.get('result', '')}" for v in review["validation"]]
    out += details("Validation run", runs)
    if review.get("not_checked"):
        out += details("Not checked", [f"- {line}" for line in review["not_checked"]])
    print("\n".join(out).rstrip())
    return 0


def main(argv: list[str]) -> int:
    commands = {"init": cmd_init, "record": cmd_record, "render": cmd_render, "status": cmd_status}
    needs_file = {"record", "render"}
    if not argv or argv[0] not in commands or (argv[0] in needs_file and len(argv) < 2):
        print((__doc__ or "").strip())
        return 2
    head = git("rev-parse", "HEAD")
    if not head:
        print("FAIL not inside a git checkout with a commit")
        return 1
    return commands[argv[0]](argv[1:], head)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
