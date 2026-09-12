# project-template

## What this is

The AI Solutions Lab template for a Python CLI/library repo. Made from `Use this template`
on GitHub, then `python scripts/rename.py <name>` and `git submodule update --init`.

## Where things live

| Thing | Path |
|---|---|
| Design decisions, rules, templates (shared across projects) | `context-lake/` (submodule) |
| Specs and changes for this repo | `openspec/` |
| Agent harness (hooks, agents, skills, rules) | `.claude/`, index in `CLAUDE.md` |
| Package | `src/project_template/` (`core/` pure, `cli/` adapter) |
| Gates | `.github/workflows/{ci,pr-gates,claude-review,codeql}.yml` |
| Release | `.github/workflows/release.yml`, `docs/RELEASING.md` |

## The one architectural rule

Logic in `core/` is pure and tested against known answers. Adapters hold no logic.
`tests/architecture/test_layering.py` enforces it.
