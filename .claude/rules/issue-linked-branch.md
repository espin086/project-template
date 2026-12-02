# Rule: work starts on a branch that names its issue

The branch carries the issue number from the first commit, so the pull request inherits the link
and nothing depends on remembering to add it later. Companion to `pr-issue-link.md`.

- Start from the issue: `gh issue develop <n> --checkout`.
- A branch you name yourself has the number in it: `spec/<n>-<slug>` for a planning PR,
  `feat/<n>-<slug>`, `fix/<n>-<slug>`, `docs/<n>-<slug>`, `chore/<n>-<slug>` otherwise. The PR
  body still needs `Closes #<n>`.
- The check is for a number set off by `/`, `_` or `-`. It cannot tell an issue number from
  another number, so `fix/2024-cleanup` passes; the reviewer checks it is the issue.
- No issue yet: open one first (`gh issue create`), then branch.
- `main`, `master` and `release/*` are exempt from the name check. A release branch still
  needs its self-review before a push. Bot branches (Dependabot, template sync) are
  made in CI, where these hooks do not run.

## Enforcement

- `.claude/hooks/branch-issue-link.sh` stops Claude and Codex (`.codex/hooks.json`) at
  `git switch -c`, `git checkout -b`, `git worktree add -b` and `git branch <new>` when the
  name has no issue number.
  Switching to an existing branch is not checked.
- `scripts/pre_push_gate.sh`, the git pre-push hook installed by `make install`, refuses to push
  a branch whose name has no issue number. That covers a branch made by hand.
