---
paths: ["src/**", ".github/**", ".claude/**", "Dockerfile", "pyproject.toml"]
---
# No major change without an OpenSpec change

Any edit under `src/`, `.github/`, `.claude/`, `Dockerfile` or `pyproject.toml` belongs to a
change folder under `openspec/changes/<slug>/` with `proposal.md`, `tasks.md` and spec deltas.
`pr-gates.yml` fails the PR otherwise. Before editing: name the active change. If none exists,
run `/propose` first. Typo-level fixes use the `skip-openspec` label with a one-line reason.
Design decisions that outlive the change are written to `context-lake/`, not to the PR.
