# Contributing

Sole-maintainer repo, but the process is the same for a human or an agent.

## The loop

1. **Spec first.** Anything that changes `src/`, `.github/`, `.claude/`, `Dockerfile` or
   `pyproject.toml` starts as an OpenSpec change: `openspec new change <slug>` (or
   `/opsx:propose` in Claude Code). Write `proposal.md` with the user-visible outcome and
   non-goals, `tasks.md` with tasks under two hours each, and spec deltas under `specs/`.
   Design decisions that outlive the change go into `context-lake/`, not the PR body.
2. **Branch.** `git switch -c feat/<slug>` from an up-to-date `main`. Never commit on `main`;
   pre-commit and the ruleset both refuse.
3. **Test, then code.** Every scenario in the spec delta gets a test that names it. Pure logic
   in `core/`, adapters in `cli/`. `tests/architecture/` enforces the layering.
4. **Log it.** Add a line under `## [Unreleased]` in `CHANGELOG.md`.
5. **`make check`** locally. It is the same gate CI runs.
6. **PR.** Title in Conventional Commits form (`feat(cli): ...`). Fill the template, link the
   change folder. CI, PR gates and two Claude reviews run automatically. Fix what they find.
7. **Merge** when `All checks passed` is green. Squash-merge keeps history one line per PR.
8. **Archive** the change: `openspec archive <slug>` in a follow-up commit, or in the same PR
   if the work is complete.

## Releasing

Bump `src/project_template/__about__.py`, move the `[Unreleased]` notes under a
`## [x.y.z] - YYYY-MM-DD` heading, merge. `release.yml` does the rest. Details in
`docs/RELEASING.md`.

## Labels that bypass a gate

`skip-openspec`, `skip-changelog`. Use them for typo fixes and dependency bumps, and say why
in the PR body. Dependabot and template-sync PRs carry them automatically.
