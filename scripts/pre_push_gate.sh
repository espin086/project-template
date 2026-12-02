#!/usr/bin/env bash
# git pre-push gate (run by pre-commit, stage pre-push): a branch is pushed only when
#   1. its name carries the issue number (feat/12-slug), and
#   2. a local self-review passed for the exact commit being pushed.
# Applies to people, Claude and Codex alike, because it runs in git, not in an agent.
# Limit: pre-commit hands a hook the first branch of a push only, so push one branch per
# command. A push of several branches at once checks the first and lets the rest through.
# Rules: .claude/rules/issue-linked-branch.md and .claude/rules/self-review-before-push.md.
#
# pre-commit sets PRE_COMMIT_REMOTE_BRANCH only for a real push. Under `make hooks` and in CI
# (--all-files) nothing is being pushed, so there is nothing to gate.
set -euo pipefail

remote_ref=${PRE_COMMIT_REMOTE_BRANCH:-}
if [ -z "$remote_ref" ]; then
  echo "pre-push gate: not a push, skipped."
  exit 0
fi
# pre-commit gives no PRE_COMMIT_TO_REF when every commit is new to the remote (the first push
# to an empty repository). The pushed commit is then the tip of the local branch.
sha=${PRE_COMMIT_TO_REF:-}
[ -n "$sha" ] || sha=$(git rev-parse --verify --quiet "${PRE_COMMIT_LOCAL_BRANCH:-HEAD}^{commit}" || git rev-parse HEAD)
case "$remote_ref" in
  refs/heads/*) branch=${remote_ref#refs/heads/} ;;
  *) exit 0 ;;  # tags and other refs
esac
case "$branch" in
  main|master)
    echo "pre-push gate: no direct pushes to $branch. Push a branch and open a pull request." >&2
    exit 1 ;;
esac

case "$branch" in release/*) numbered=1 ;; *) numbered=0 ;; esac
if [ "$numbered" = 0 ] && ! printf '%s' "$branch" | grep -Eq '(^|[/_-])[0-9]+([/_-]|$)'; then
  echo "pre-push gate: branch '$branch' has no issue number in its name." >&2
  echo "  Name it <type>/<issue>-<slug> (git branch -m feat/12-short-slug), or start from the" >&2
  echo "  issue: gh issue develop <n> --checkout. See .claude/rules/issue-linked-branch.md." >&2
  exit 1
fi

root=$(git rev-parse --show-toplevel)
if ! python3 "$root/scripts/self_review.py" status "$sha" >&2; then
  echo "pre-push gate: review this commit locally and fix what it finds before pushing." >&2
  echo "  Claude: /review-pr self    Codex: \$review-pr self    By hand: the same steps in" >&2
  echo "  .claude/skills/review-pr/SKILL.md, then python3 scripts/self_review.py record <review.json>." >&2
  echo "  See .claude/rules/self-review-before-push.md." >&2
  exit 1
fi
