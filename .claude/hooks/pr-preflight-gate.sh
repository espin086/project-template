#!/usr/bin/env bash
# PreToolUse hook (Claude Code and Codex): no push and no pull request before a local self-review.
#
# Fires on `git push` and `gh pr create` in a Bash call and on MCP create_pull_request tools.
# HEAD must have a passing verdict recorded by scripts/self_review.py. Without one the call is
# denied with the steps to review, fix and record. The git pre-push gate (scripts/pre_push_gate.sh)
# checks the same record for the exact pushed commit, for people as well as agents.
# Rule: .claude/rules/self-review-before-push.md
#
# Same input and output contract as pr-issue-link.sh. Needs only bash, git and python3.
set -u
input="$(cat)"
# shellcheck disable=SC2016
printf '%s' "$input" | python3 -c '
import json, re, subprocess, sys

try:
    event = json.load(sys.stdin)
except ValueError:
    sys.exit(0)
tool = str(event.get("tool_name") or "")
args = event.get("tool_input") or {}
if not isinstance(args, dict):
    sys.exit(0)

START = r"(?:^|[;&|(\n]|\$\()\s*(?:\w+=\S*\s+)*"
if tool == "Bash":
    command = str(args.get("command") or "")
    pushing = re.search(START + r"git\s+(?:-C\s+\S+\s+)?push\b([^;&|\n]*)", command)
    opening = re.search(START + r"gh\s+pr\s+create\b", command)
    if pushing and re.search(r"\s(?:--delete|-d|--tags)\b|\s:\S", pushing.group(1)):
        pushing = None  # deleting a branch or pushing tags ships no new code
    if not (pushing or opening):
        sys.exit(0)
elif not tool.endswith("create_pull_request"):
    sys.exit(0)

def git(*a):
    r = subprocess.run(["git", *a], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""

root = git("rev-parse", "--show-toplevel")
if not root:
    sys.exit(0)
status = subprocess.run(
    ["python3", root + "/scripts/self_review.py", "status"], capture_output=True, text=True, cwd=root
)
if status.returncode == 0:
    sys.exit(0)

reason = (
    "Blocked: " + (status.stdout.strip() or "no self-review recorded for HEAD") + ". A branch is "
    "reviewed locally, and what the review finds is fixed locally, before it is pushed or its pull "
    "request opens. 1) Commit everything. 2) Run the review-pr skill in self mode (/review-pr self) "
    "on the diff against the default branch. 3) Fix every Must fix finding, commit, and review "
    "again: a commit makes the earlier verdict stale. 4) python3 scripts/self_review.py record "
    "<review.json>, then put the output of `self_review.py render` in the pull request body. "
    "Never set \"accepted\" yourself; only the person who read the findings does. "
    "Rule: .claude/rules/self-review-before-push.md."
)
print(json.dumps({"hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "deny",
    "permissionDecisionReason": reason,
}}))
'
exit 0
