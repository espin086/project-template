#!/usr/bin/env bash
# PreToolUse hook (Claude Code and Codex): no push and no pull request before a local self-review.
#
# Fires on `git push` and `gh pr create` in a Bash call and on MCP create_pull_request tools.
# The pushed commit must have a passing verdict recorded by scripts/self_review.py. Without one
# the call is denied with the steps to review, fix and record. A push of several branches at once
# is denied, because the git pre-push gate (scripts/pre_push_gate.sh) checks one branch per push.
# Rule: .claude/rules/self-review-before-push.md
#
# Best effort by design: it reads the command text, so a push hidden inside `sh -c "..."` or a
# script is not seen here. The git pre-push gate is the boundary. Text that only mentions a
# command (a heredoc body, a commit message, an echo) is not mistaken for the command.
# Same input and output contract as pr-issue-link.sh. Needs only bash, git and python3.
set -u
input="$(cat)"
# The program is Python in single quotes on purpose: nothing in it is shell-expanded.
# shellcheck disable=SC2016
printf '%s' "$input" | python3 -c '
import json, os, re, shlex, subprocess, sys

RULE = "Rule: .claude/rules/self-review-before-push.md."
VALUE_OPTS = ("-C", "-c", "--git-dir", "--work-tree", "--namespace")
KEYWORDS = ("then", "do", "else", "elif", "time", "!", "{")

try:
    event = json.load(sys.stdin)
except ValueError:
    sys.exit(0)
tool = str(event.get("tool_name") or "")
args = event.get("tool_input") or {}
if not isinstance(args, dict):
    sys.exit(0)


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason + " " + RULE,
    }}))
    sys.exit(0)


def segments(command):
    """The simple commands in a shell line, as word lists. Heredoc bodies are dropped."""
    command = re.sub(r"(<<-?\s*([\x22\x27]?)(\w+)\2[^\n]*)\n.*?\n[ \t]*\3\b", r"\1", command, flags=re.S)
    lex = shlex.shlex(command.replace("\n", " ; "), posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    try:
        tokens = list(lex)
    except ValueError:
        tokens = command.split()
    words = []
    for token in tokens + [";"]:
        if token and all(ch in ";&|()<>" for ch in token):
            while words and (words[0] in KEYWORDS or re.fullmatch(r"\w+=\S*", words[0])):
                words = words[1:]
            if words:
                yield words
            words = []
        else:
            words.append(token)


def status(where, commit):
    """An empty string when that commit may be pushed, else what self_review.py said."""
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, cwd=where)
    root = top.stdout.strip()
    script = os.path.join(root, "scripts", "self_review.py")
    if top.returncode != 0 or not os.path.isfile(script):
        return ""  # not this repository: nothing to check
    done = subprocess.run(["python3", script, "status", commit], capture_output=True, text=True, cwd=root)
    return "" if done.returncode == 0 else (done.stdout.strip() or "no self-review recorded for " + commit)


blocked = ""
if tool == "Bash":
    for words in segments(str(args.get("command") or "")):
        where = "."
        if words[0] == "git":
            rest = words[1:]
            while rest and rest[0].startswith("-"):
                if rest[0] == "-C" and len(rest) > 1:
                    where = rest[1]
                rest = rest[2:] if rest[0] in VALUE_OPTS else rest[1:]
            if not rest or rest[0] != "push":
                continue
            tail = rest[1:]
            if any(w in ("--delete", "-d", "--tags", "--dry-run", "-n") for w in tail):
                continue  # ships no new branch commit
            refs = [w for w in tail if not w.startswith("-")][1:]
            if any(w in ("--all", "--mirror", "--branches") for w in tail) or len(refs) > 1:
                deny("Blocked: this pushes several branches at once. Push one branch per command, "
                     "so each pushed commit is checked for its own self-review.")
            if refs and refs[0].startswith(":"):
                continue  # deletes a remote branch
            source = refs[0].lstrip("+").split(":")[0] if refs else "HEAD"
            blocked = status(where, source or "HEAD")
        elif words[:3] == ["gh", "pr", "create"]:
            blocked = status(where, "HEAD")
        if blocked:
            break
elif tool.endswith("create_pull_request"):
    blocked = status(".", "HEAD")

if blocked:
    deny(
        "Blocked: " + blocked + ". A branch is reviewed locally, and what the review finds is "
        "fixed locally, before it is pushed or its pull request opens. 1) Commit everything. "
        "2) Run the review-pr skill in self mode (/review-pr self) on the diff against the default "
        "branch. 3) Fix every Must fix finding, commit, and review again: a commit makes the "
        "earlier verdict stale. 4) python3 scripts/self_review.py record <review.json>, then put "
        "the output of `self_review.py render <review.json>` in the pull request body. Never set "
        "\"accepted\" yourself; only the person who read the findings does."
    )
'
exit 0
