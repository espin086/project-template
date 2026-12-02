# Rule: review the branch locally, and fix what it finds, before pushing

## What this rule says

A reviewer's time and a CI run are spent only on work its author has already reviewed. Before a
branch is pushed or its pull request opens, the author (a person, Claude or Codex) reviews the
whole diff against the default branch on their own machine, fixes the findings there, and records
the verdict for the exact commit.

1. **Commit everything.** The review is of `HEAD`. Uncommitted changes are not in it.
2. **Run the gate.** `make check` (lint, types, offline tests, OpenSpec, agent links).
3. **Review.** Claude: `/review-pr self`. Codex: `$review-pr self`. By hand: the same steps in
   `.claude/skills/review-pr/SKILL.md`. Start from `python3 scripts/self_review.py init`, which
   writes a blank `review.json` for `HEAD`. Every check in it gets an answer.
4. **Fix locally.** Each Must fix finding is fixed and committed, then the review runs again: a
   commit makes the earlier verdict stale. List what was fixed under `fixed`, so the pull request
   shows what the review caught. Should fix findings are fixed or left as named open items.
5. **Record.** `python3 scripts/self_review.py record <review.json>`. No Must fix finding and no
   failed check records `pass`. Anything else records `fail` and the push stays blocked.
6. **Show it.** `python3 scripts/self_review.py render <review.json>` prints the Self-review
   section. Paste it into the pull request body, where the template says.

Findings use three severities. **Must fix**: a demonstrated correctness, security or
required-process failure. **Should fix**: a material improvement that can be deferred with a
reason. **Consider**: optional. Format: `.claude/skills/review-pr/templates/review-comment.md`.

## Opening with a Must fix finding still open

Only the person who read the findings can do this. They set `"accepted": true` in `review.json`
and record with `--accept`; the pull request then says "open findings accepted" and lists them.
An agent never sets `accepted` and never passes `--accept` on its own.

## Enforcement

- `scripts/pre_push_gate.sh` runs as a git pre-push hook (installed by `make install`) and
  refuses a push whose commit has no passing record. It runs in git, so it covers people and
  every agent.
- `.claude/hooks/pr-preflight-gate.sh` stops Claude and Codex (`.codex/hooks.json`) before
  `git push` and `gh pr create`, and says what to do.
- Gate 6 of `.github/scripts/check_pr_gates.py` fails a pull request whose body has no rendered
  Self-review section with a `pass` or `accepted` verdict. The `skip-self-review` label, with a
  reason in the body, is the maintainer's exception. Bots are exempt.

A local record cannot be verified by CI. Gate 6 checks that the author states the review and its
result in public; the maintainer's review checks that the statement is true.

## Why

Findings caught before the push cost one local commit. The same findings caught in review cost a
round trip for two people and another CI run, and the ones nobody catches ship. Applying to your
own branch the standard you apply to other people's is the cheapest review there is.
