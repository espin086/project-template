---
name: review-pr
description: Review a PR, or self-review the current branch before it is pushed, against its issue, its OpenSpec change and the context-lake rules when the project has any. Used by the reviewer agent locally, by every author before a push, and by claude-review.yml in CI.
arguments: [pr]
allowed-tools: Read, Grep, Glob, Bash(gh pr:*), Bash(gh issue:*), Bash(git diff:*), Bash(git log:*), Bash(git status:*), Bash(make check:*), Bash(python3 scripts/self_review.py:*)
---

Apply the workflow in `CONTRIBUTING.md` before these steps. For implementation, verify
the linked issue and planning PR merged into the default branch. Work in small task commits;
use the standard PR template. An active change folder alone is insufficient authorization.

# /review-pr [number | self]

1. Diff: `gh pr diff $0` (or `git diff origin/main...HEAD`). Files list first.
2. Issue: read the issue the PR closes. Missing acceptance criteria = finding. Score each
   criterion met, partial or not met, with `path:line` evidence.
3. Spec: find the change the PR body links under `openspec/changes/`. Read `proposal.md`,
   `tasks.md`, `specs/`. Map every behaviour change to a scenario and every scenario to a
   test. Unmapped = finding.
4. Lake, when `context-lake/README.md` exists: that index, then only the pages relevant to touched modules. Any diff
   that contradicts a lake decision = finding with the page path.
5. Correctness pass over the diff: `references/checklist.md`.
6. Hygiene: CHANGELOG line present; version bump has a section; layering intact.
7. Output: `VERDICT: PASS|WARN|BLOCK` then `path:line: severity: problem. fix.` lines,
   under 40. Severity is Must fix, Should fix or Consider (`templates/review-comment.md`).
   Any Must fix is BLOCK; Should fix only is WARN. In CI post it with `gh pr comment`.

## Self mode: your own branch, before the push

`/review-pr self` (Codex: `$review-pr self`). Required by `.claude/rules/self-review-before-push.md`;
run it when `pre_push_gate.sh` or `pr-preflight-gate.sh` reports no self-review for the commit.
Review once when the branch is finished, not per commit.

1. Commit everything. Run `make check` and keep its real result.
2. `python3 scripts/self_review.py init` writes a blank `review.json` for `HEAD` and prints its
   path. `templates/self-review.example.json` is a filled one.
3. Run steps 1 to 6 above on `git diff origin/main...HEAD`, as strictly as on someone else's PR.
   Give every check in `review.json` a status (`pass`, `attention`, `fail`, `na`, `unknown`) and a
   note that says what was found. A check that could not be done is `unknown`, with the reason,
   and goes in `not_checked`.
4. Fix every Must fix finding, commit, then start again from step 1: a commit makes the review
   stale. Add each fix to `fixed`. Leave a Should fix open only with the reason in its `fix`.
5. `python3 scripts/self_review.py record <review.json>`. Never set `"accepted"` or pass
   `--accept` yourself; only the person who read the open findings does.
6. `python3 scripts/self_review.py render <review.json>` prints the Self-review section. Put it
   in the PR body under `## Self-review` (`/ship` does this).
