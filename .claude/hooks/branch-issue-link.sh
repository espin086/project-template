#!/usr/bin/env bash
# PreToolUse hook (Claude Code and Codex): a new branch name carries its GitHub issue number.
#
# Fires on `git switch -c`, `git checkout -b` and `git branch <new>` in a Bash call. A name with
# no issue number (fix/86-slug, 86-slug) is denied with the way to fix it. main, master and
# release/* are exempt. Rule: .claude/rules/issue-linked-branch.md
#
# Same input and output contract as pr-issue-link.sh. Needs only bash and python3.
set -u
input="$(cat)"
# shellcheck disable=SC2016
printf '%s' "$input" | python3 -c '
import json, re, shlex, sys

ISSUE = re.compile(r"(?:^|[/_-])\d+(?:[/_-]|$)")
EXEMPT = re.compile(r"^(?:main|master|release/.*)$")

try:
    event = json.load(sys.stdin)
except ValueError:
    sys.exit(0)
if str(event.get("tool_name") or "") != "Bash":
    sys.exit(0)
args = event.get("tool_input") or {}
command = str(args.get("command") or "") if isinstance(args, dict) else ""

names = []
for seg in re.split(r"[;&|\n]+", command):
    try:
        words = shlex.split(seg)
    except ValueError:
        words = seg.split()
    while words and re.fullmatch(r"\w+=\S*", words[0]):
        words = words[1:]
    if len(words) < 3 or words[0] != "git":
        continue
    rest = words[1:]
    while rest and rest[0] in ("-C", "-c") and len(rest) > 2:  # git global options
        rest = rest[2:]
    if not rest:
        continue
    sub, tail = rest[0], rest[1:]
    if sub in ("switch", "checkout"):
        flag = {"switch": ("-c", "-C", "--create", "--force-create"), "checkout": ("-b", "-B")}[sub]
        for i, w in enumerate(tail):
            if w in flag and i + 1 < len(tail):
                names.append(tail[i + 1])
                break
    elif sub == "branch":
        pos = [w for w in tail if not w.startswith("-")]
        other = ("-d", "-D", "-m", "-M", "-c", "-C", "--delete", "--move", "--copy", "--list", "-l")
        if pos and not any(w in other for w in tail):
            names.append(pos[0])

bad = [n for n in names if not EXEMPT.match(n) and not ISSUE.search(n)]
if not bad:
    sys.exit(0)
reason = (
    "Blocked: creating branch " + ", ".join(repr(n) for n in bad) + ". Its name has no GitHub "
    "issue number, so its pull request cannot be tied to the work it does. Start from the issue: "
    "gh issue develop <n> --checkout, or name the branch <type>/<n>-short-slug (feat/12-add-retry). "
    "With no issue yet, gh issue create first, then branch. "
    "Rule: .claude/rules/issue-linked-branch.md."
)
print(json.dumps({"hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "deny",
    "permissionDecisionReason": reason,
}}))
'
exit 0
