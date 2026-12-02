#!/usr/bin/env bash
# PreToolUse hook (Claude Code and Codex): a new branch name carries its GitHub issue number.
#
# Fires in a Bash call on `git switch -c`, `git checkout -b`, `git worktree add -b` and
# `git branch <new> [<start>]`. A name with no number set off by / _ or - (fix/86-slug, 86-slug)
# is denied with the way to fix it. main, master and release/* are exempt. Listing, deleting,
# renaming and querying branches are not checked, and neither is text that only mentions a
# command (a commit message, a heredoc body). Rule: .claude/rules/issue-linked-branch.md
#
# Same input and output contract as pr-issue-link.sh. Needs only bash and python3.
set -u
input="$(cat)"
# The program is Python in single quotes on purpose: nothing in it is shell-expanded.
# shellcheck disable=SC2016
printf '%s' "$input" | python3 -c '
import json, re, shlex, sys

ISSUE = re.compile(r"(?:^|[/_-])\d+(?:[/_-]|$)")
EXEMPT = re.compile(r"^(?:main|master|release/.*)$")
VALUE_OPTS = ("-C", "-c", "--git-dir", "--work-tree", "--namespace")
KEYWORDS = ("then", "do", "else", "elif", "time", "!", "{")
CREATE = {
    "switch": ("-c", "-C", "--create", "--force-create"),
    "checkout": ("-b", "-B"),
    "worktree": ("-b", "-B"),
}
# `git branch` creates a branch only in these forms; any other flag lists, deletes or queries.
BRANCH_CREATE_FLAGS = ("-f", "--force", "-t", "--track", "--no-track", "-q", "--quiet")

try:
    event = json.load(sys.stdin)
except ValueError:
    sys.exit(0)
if str(event.get("tool_name") or "") != "Bash":
    sys.exit(0)
args = event.get("tool_input") or {}
command = str(args.get("command") or "") if isinstance(args, dict) else ""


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


names = []
for words in segments(command):
    if words[0] != "git":
        continue
    rest = words[1:]
    while rest and rest[0].startswith("-"):
        rest = rest[2:] if rest[0] in VALUE_OPTS else rest[1:]
    if not rest:
        continue
    sub, tail = rest[0], rest[1:]
    if sub in CREATE:
        for i, w in enumerate(tail):
            if w in CREATE[sub] and i + 1 < len(tail):
                names.append(tail[i + 1])
                break
            if w.startswith("--create=") or w.startswith("--force-create="):
                names.append(w.split("=", 1)[1])
                break
    elif sub == "branch":
        flags = [w for w in tail if w.startswith("-")]
        pos = [w for w in tail if not w.startswith("-")]
        if pos and all(w in BRANCH_CREATE_FLAGS for w in flags):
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
