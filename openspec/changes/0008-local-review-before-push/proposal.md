---
change: 0008-local-review-before-push
milestone: template v0.3.0
depends_on: [0002-review-workflow]
status: implemented
issue: https://github.com/espin086/project-template/issues/52
---

# 0008: Review locally, and fix locally, before a branch is pushed

Closes #52. The maintainer asked for this change and its implementation in one session, so the
plan and the code land in one pull request (`.claude/rules/one-pr-per-spec.md`). This is an
exception to the plan-first sequence in `CONTRIBUTING.md`, stated here so a reviewer can refuse it.

## Why

A contributor to a project made from this template can push a branch nobody has read, their own
author included. The first review then happens on GitHub: it costs the maintainer a round trip and
a CI run for problems the author could have found in minutes. The maintainer's own setup already
prevents this with git hooks, agent hooks and a self-review that must pass before a pull request
opens, but that setup lives on one laptop. A contributor who clones the template gets none of it,
and Codex users get less than Claude users.

## Outcome

Everyone who runs `make install` works under the same rules, whichever tool they use:

- A branch name carries its issue number (`feat/12-retry`).
- Before a push, the author reviews the whole diff locally with the `review-pr` skill in self
  mode, fixes what it finds, and records the verdict for the exact commit:
  `python3 scripts/self_review.py record <review.json>`.
- A push is refused without a passing record. Claude and Codex are stopped earlier, with the
  steps to take.
- The pull request shows the result: a rendered Self-review section that PR gate 6 requires.
- Reviews use one finding format with three severities, and the pull request template asks where
  the risk is and which decisions need a second opinion.

## What changes

| Area | Change |
|---|---|
| `scripts/self_review.py` | New. `init`, `record`, `render`, `status`. Records to `<git-dir>/pr-preflight/<sha>.json`. Standard library only. |
| `scripts/pre_push_gate.sh` | New. A pre-commit hook at the pre-push stage: issue number in the branch name, passing record for the pushed commit. Skips when nothing is being pushed (CI, `make hooks`). |
| `.claude/hooks/pr-preflight-gate.sh` | New. Stops an agent before a push or a new pull request without a passing record. |
| `.claude/hooks/branch-issue-link.sh` | New. Stops an agent creating a branch with no issue number. |
| `.claude/settings.json`, `.codex/hooks.json` | Both run the two new hooks and the existing `pr-issue-link.sh`. |
| `.pre-commit-config.yaml` | Adds `pre-push-gate` and `no-database-files`. |
| `.github/scripts/check_pr_gates.py` | Gate 6: the PR body carries a passing Self-review section. Label `skip-self-review`; bots exempt. |
| `.github/pull_request_template.md` | Adds "Where to look hardest", "Decisions to discuss" and "Self-review". |
| `.claude/skills/review-pr/` | Self mode, an issue step, and `templates/review-comment.md` and `templates/self-review.example.json`. |
| Rules and docs | `self-review-before-push.md`, `issue-linked-branch.md`, `AGENTS.md`, `CONTRIBUTING.md`, `/ship`, the reviewer agent, `CHANGELOG.md`. |

## Decisions

- **The gate lives in git, not only in an agent.** A pre-push hook covers a person, Claude and
  Codex with one check. The agent hooks exist to stop earlier and explain; they are not the
  boundary.
- **The record is keyed by commit.** A commit after the review makes it stale, so "reviewed"
  always means "this exact tree".
- **CI checks the statement, not the review.** A local record cannot be verified on GitHub.
  Gate 6 requires the author to publish the result; the maintainer's review tests it.
- **Only a person accepts an open Must fix finding.** `--accept` needs `"accepted": true` in the
  review file, and the rules tell agents never to set it.
- **No test run in the pre-push hook.** `make check` stays the author's step and its result is
  part of the review. CI runs the suite; running it a third time on every push buys little.

## Non-goals

No change to who merges, no required second human approval, no automatic posting of reviews, no
server-side proof that a local review happened, and no change to the stronger plan-ancestry gate
tracked in change 0002 and issue #3.

## Risks and rollback

- A contributor without an agent fills `review.json` by hand. `self_review.py init` writes the
  blank file and the skill lists the steps; this is slower than an agent run, by design.
- pre-commit hands a hook the first branch of a push only. A push of several branches at once
  checks the first; the agent hook refuses such a push, and a person is told to push one branch
  per command.
- `SKIP=pre-push-gate` and `--no-verify` bypass the local hook. Gate 6 still fails the pull
  request, and the maintainer sees the missing section.
- Pull requests already open fail gate 6 until their body has the section or the maintainer adds
  `skip-self-review`.
- Rollback: revert this change. No data or published artifact depends on it.

## Sources

- The maintainer's harness: its git pre-push hook, `branch-issue-link.sh`,
  `pr-preflight-gate.py`, the `pr-review` skill's self-review mode and its pull request and
  review-comment templates. Ported and reduced to what a single repository needs; no client or
  tracker specifics.
- `.claude/rules/pr-issue-link.md`, `.claude/rules/one-pr-per-spec.md`, change 0002.
