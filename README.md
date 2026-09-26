# project-template

[Project home page](site/index.html) · [Contribution workflow](CONTRIBUTING.md) · [Claude/Codex harness](docs/AGENT-HARNESS.md) · [Hosting profiles](docs/HOSTING-PROFILES.md)

AI Solutions Lab template for a Python CLI + library repo. Spec-driven (OpenSpec), design
memory in the shared `context-lake` submodule, Claude Code harness, and a release pipeline
that ships to PyPI, Docker Hub, GHCR and GitHub Releases from a version bump.

## Start a project

```
gh repo create AI-Solutions-Lab-LLC/<name> --template AI-Solutions-Lab-LLC/project-template --private --clone
cd <name>
python scripts/rename.py <name>            # renames package, dist, image
git submodule update --init -- context-lake # optional: requires private lake access
make install                               # uv venv, editable install, pre-commit
make check                                 # ruff, mypy, pytest, openspec validate
```

Then follow `docs/RELEASING.md` one-time setup (PyPI trusted publisher, `ANTHROPIC_API_KEY`,
`scripts/apply-ruleset.sh`, `RELEASE_ENABLED`).

## Shared context

`context-lake/` is a real submodule pointing to the private
[`AI-Solutions-Lab-LLC/context-lake`](https://github.com/AI-Solutions-Lab-LLC/context-lake)
repository at a fixed commit. Once initialized, start with the
[CLI/FastAPI template review](https://github.com/AI-Solutions-Lab-LLC/context-lake/blob/de42bd55f7b2268443fa4e46c13e74f99bdab144/docs/proposals/python-cli-template/README.md)
for database adapters, local storage, Docker, and enterprise hosting ADRs, then
`context-lake/context/30-adr/README.md` for the first ADRs, all `proposed` (settings and
doctor, cloud target, infrastructure as code, secrets, vector store, authentication).
These documents remain proposals until individually accepted.

The package and normal CI do not require lake access. See
[context setup](docs/CONTEXT-LAKE.md) for initialization, updates, and no-access guidance.

## How work flows

| Step | Tool | Enforced by |
|---|---|---|
| Decide | read `context-lake/README.md` (`/lake`) | `.claude/rules/context-lake-first.md`, conformance review |
| Spec | `openspec new change <slug>` (`/propose`) | `pr-gates.yml` fails PRs without a change folder |
| Build | test first, `core/` pure, `cli/` thin | `tests/architecture/`, `mypy --strict`, ruff |
| Ship | branch, `make check`, PR (`/ship`) | ruleset: PR required, `All checks passed` + `PR gates` |
| Review | two Claude passes + `@claude` on demand | `claude-review.yml` |
| Release | bump `__about__.py` + CHANGELOG (`/release`) | `release.yml`, version-gated |
| Evolve | weekly `template-sync.yml` PR | `.templatesyncignore` protects project files |

## Layout

```
src/project_template/   core/ (pure logic)  cli/ (Typer adapter)  __about__.py (version)
tests/                  core, cli, architecture, packaging, release-script and gate contracts
openspec/               config.yaml, project.md, changes/, specs/
context-lake/           submodule: decisions, rules, templates shared across AISL repos
.claude/                settings.json, hooks/, agents/, skills/, rules/  (see docs/HARNESS.md)
.github/                workflows/{ci,pr-gates,claude-review,release,codeql,labeler,template-sync}.yml
Dockerfile compose.yaml Makefile .pre-commit-config.yaml
```

## Docs

- `CONTRIBUTING.md` the loop from idea to merged PR
- `docs/RELEASING.md` release flow and one-time setup
- `docs/HARNESS.md` what each hook, agent, skill and rule does and why it is small
- `SECURITY.md` what every PR is checked for
