# project-template

## What this is

The AI Solutions Lab template for a Python CLI/library repo. Made from `Use this template`
on GitHub, then `python scripts/rename.py <name>` and `git submodule update --init`.

## Where things live

| Thing | Path |
|---|---|
| Design decisions, rules, templates (shared across projects) | `context-lake/` (submodule) |
| Specs and changes for this repo | `openspec/` |
| Agent harness (hooks, agents, skills, rules) | `AGENTS.md`, linked `.agents/` skills/rules, Claude-specific runtime in `.claude/` |
| Package | `src/project_template/` (`core/` pure, `cli/` adapter) |
| Gates | `.github/workflows/{ci,pr-gates,claude-review,codeql}.yml` |
| Release | `.github/workflows/release.yml`, `docs/RELEASING.md` |
| Settings, doctor, secrets (planned) | `src/<pkg>/{settings,config,doctor}.py`, `secrets/` — change 0003 |
| Cloud deployment, GCP or AWS (planned) | `src/<pkg>/cloud/`, `deploy/terraform/<target>/` — change 0004; rule `.claude/rules/cloud-deploy.md` |
| Decisions behind 0003/0004 | `context-lake/context/30-adr/` ADR-L-013, ADR-C-001, ADR-C-011, ADR-C-012 (lake change 0010, `proposed`) |

## The one architectural rule

Logic in `core/` is pure and tested against known answers. Adapters hold no logic.
`tests/architecture/test_layering.py` enforces it.

Contribution sequence: GitHub issue → OpenSpec planning PR merged by maintainer → small
implementation PRs. See CONTRIBUTING.md. Current path-only gate limitations and the planned
stronger verification are recorded in change 0002.
