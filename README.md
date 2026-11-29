# project-template

[Project home page](site/index.html) · [Contribution workflow](CONTRIBUTING.md) · [Claude/Codex harness](docs/AGENT-HARNESS.md) · [Hosting profiles](docs/HOSTING-PROFILES.md)

Template for a Python CLI + library repo. Spec-driven (OpenSpec), an optional
`context-lake/` folder for design memory, Claude Code harness, and a release pipeline
that ships to PyPI, Docker Hub, GHCR and GitHub Releases from a version bump.

## Start a project

```
gh repo create espin086/<name> --template espin086/project-template --private --clone
cd <name>
python scripts/rename.py <name>            # renames package, dist, image
make install                               # uv venv, editable install, pre-commit
make check                                 # ruff, mypy, pytest, openspec validate
```

Then follow `docs/RELEASING.md` one-time setup (PyPI trusted publisher, `ANTHROPIC_API_KEY`,
`scripts/apply-ruleset.sh`, `RELEASE_ENABLED`).

## Install a project built from this template

Replace `project-template` with the project's name. The adapters are optional extras: `api`
for `serve` (FastAPI and uvicorn), `mcp` for `mcp` (the MCP server), `all` for both. Without
an extra the command exits 3 and prints the install line.

| Path | Command | Adapters |
|---|---|---|
| uv tool | `uv tool install "project-template[all]"` | `[api]`, `[mcp]` or `[all]` |
| uvx, no install | `uvx --from "project-template[mcp]" project-template mcp` | name the extra in `--from` |
| pip | `pip install "project-template[all]"` | `[api]`, `[mcp]` or `[all]` |
| Homebrew | `brew install espin086/tap/project-template` | all included |
| Docker | `docker run --rm espin086/project-template --version` | all included |

Homebrew needs a tap: see the tap setup in `docs/RELEASING.md`. The MCP server is set up for
Claude Code and Codex in `docs/MCP.md`. `project-template serve` binds `127.0.0.1:8000`;
in a container pass `serve --host 0.0.0.0` and publish the port.

## Shared context

`context-lake/` is a plain folder, empty in the template (it holds only `.gitkeep`). A
project decides how to fill it: copy decision pages in, or keep a lake elsewhere and point
agents at it. The package, the image and CI never need it. See
[context setup](docs/CONTEXT-LAKE.md), and [migrating](docs/MIGRATING.md) for a project
that still has the old submodule.

## How work flows

| Step | Tool | Enforced by |
|---|---|---|
| Decide | read `context-lake/README.md` if present (`/lake`) | `.claude/rules/context-lake-first.md`, conformance review |
| Spec | `openspec new change <slug>` (`/propose`) | `pr-gates.yml` fails PRs without a change folder |
| Build | test first, `core/` pure, `cli/` thin | `tests/architecture/`, `mypy --strict`, ruff |
| Ship | branch, `make check`, PR (`/ship`) | ruleset: PR required, `All checks passed` + `PR gates` |
| Review | two Claude passes + `@claude` on demand | `claude-review.yml` |
| Release | bump `__about__.py` + CHANGELOG (`/release`) | `release.yml`, version-gated |
| Evolve | weekly `template-sync.yml` PR | `.templatesyncignore` protects project files |

## Layout

```
src/project_template/   core/ (pure logic)  cli/ rest/ mcp_server/ (thin adapters)  __about__.py (version)
tests/                  core, cli, architecture, packaging, release-script and gate contracts
openspec/               config.yaml, project.md, changes/, specs/
context-lake/           optional folder: decisions, rules, templates (empty in the template)
.claude/                settings.json, hooks/, agents/, skills/, rules/  (see docs/HARNESS.md)
.github/                workflows/{ci,pr-gates,claude-review,release,codeql,labeler,template-sync}.yml
Dockerfile compose.yaml Makefile .pre-commit-config.yaml
```

## Docs

- `CONTRIBUTING.md` the loop from idea to merged PR
- `docs/RELEASING.md` release flow, one-time setup and the Homebrew tap
- `docs/MCP.md` the MCP server for Claude Code and Codex
- `docs/HARNESS.md` what each hook, agent, skill and rule does and why it is small
- `SECURITY.md` what every PR is checked for
