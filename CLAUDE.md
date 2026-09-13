# project-template

Python CLI + library. Pure logic in `src/project_template/core/`, thin adapters in `cli/`.
Spec-driven: no major change without an OpenSpec change folder. Design memory lives in the
`context-lake/` submodule, not in this file.

## Read order (progressive disclosure)

1. `context-lake/README.md` (the lake index) when a task needs a design decision, a rule, or a
   template. Open only the lake pages the index points to. Never read the whole lake.
   If unavailable, read `docs/CONTEXT-LAKE.md` and this repo's specs. Do not claim lake
   conformance or fetch private context automatically during a review or build.
2. `openspec/project.md` and the active change under `openspec/changes/` when implementing.
3. `.claude/rules/` load on their own; each is under 40 lines and points into the lake.
4. Skills (`/lake`, `/propose`, `/ship`, `/review-pr`, `/release`) carry the procedures.

## Commands

```
make install     # uv venv + editable install + pre-commit
make check       # ruff, mypy, pytest (offline), openspec validate  = the PR gate
make docker      # build image and smoke-test --version
openspec new change <slug>   # start a change (or /propose)
```

## Hard rules (the rest are in .claude/rules/ and the lake)

- Never commit on `main`. Branch, PR, green `All checks passed`, squash-merge.
- `core/` never imports I/O, logging, env, or `cli/`. `tests/architecture/` fails otherwise.
- Every scenario in a spec delta has a test that names it. Math and logic tested against known
  answers, never live data (`@pytest.mark.network` for the rest).
- `CHANGELOG.md` `[Unreleased]` gets a line for every user-visible change.
- Release = bump `src/project_template/__about__.py` + CHANGELOG section + merge. Nothing manual.
- Secrets never enter the repo or a prompt. `.claude/settings.json` denies reading them.
