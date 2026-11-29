<p align="center">
  <img src="docs/assets/banner.svg" alt="project-template: one tested Python library, with a CLI, an HTTP API, an MCP server and a terminal UI on top" width="100%">
</p>

A Python template that gives a new project a CLI, an HTTP API, an MCP server and a terminal UI over one tested library, with spec-driven changes, CI, a release pipeline and optional OpenTelemetry tracing already wired.

[![CI](https://github.com/espin086/project-template/actions/workflows/ci.yml/badge.svg)](https://github.com/espin086/project-template/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fespin086%2Fproject-template%2Fbadges%2Fcoverage.json)](https://github.com/espin086/project-template/actions/workflows/ci.yml)
[![CodeQL](https://github.com/espin086/project-template/actions/workflows/codeql.yml/badge.svg)](https://github.com/espin086/project-template/actions/workflows/codeql.yml)
[![License](https://img.shields.io/github/license/espin086/project-template)](https://github.com/espin086/project-template/blob/main/LICENSE)

```bash
gh repo create <you>/<name> --template espin086/project-template --private --clone
cd <name>
python scripts/rename.py <name> --owner <you>   # renames package, image, badges and banner
make install                                    # uv env from the lock file, pre-commit hooks
make check                                      # ruff, mypy, pytest, openspec validate
```

**Built with**
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![uv](https://img.shields.io/badge/uv-DE5FE9?logo=uv&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-000000?logo=modelcontextprotocol&logoColor=white)
![Typer](https://img.shields.io/badge/Typer-000000?logo=typer&logoColor=white)
![Textual](https://img.shields.io/badge/Textual-3F4FD9)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![OpenTelemetry](https://img.shields.io/badge/OpenTelemetry-425CC7?logo=opentelemetry&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-D7FF64?logo=ruff&logoColor=black)
![pre-commit](https://img.shields.io/badge/pre--commit-FAB040?logo=pre-commit&logoColor=black)
![OpenSpec](https://img.shields.io/badge/OpenSpec-444444)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?logo=githubactions&logoColor=white)

## What you get

Each row has a command that proves it, run from a checkout after `make install`.

| Surface | What it is | Prove it |
|---|---|---|
| Library | `greet` and the public API in `project_template`, pure logic in `core/` | `uv run python -c "import project_template as p; print(p.greet('JJ'))"` |
| CLI | Typer command line | `uv run project-template hello JJ` |
| HTTP API | FastAPI adapter, loopback by default | `uv run project-template serve`, then `curl -s http://127.0.0.1:8000/healthz` |
| MCP server | One tool per public function, over stdio | `uv run pytest tests/mcp_server -q` |
| Terminal UI | Textual app with one dark and one light house theme ([practices and colors](docs/TUI.md)) | `uv run project-template tui` |
| Tracing | OpenTelemetry spans and metrics, off until an endpoint is set | [QUICKSTART stage 3](QUICKSTART.md) |
| Quality gate | lint, types, tests with a coverage floor, OpenSpec validation | `make check` |
| Release | PyPI, Docker Hub, GHCR and a GitHub release from a version bump | [release runbook](docs/runbooks/release.md) |

Cloud deploy buttons arrive with changes 0003 and 0004. Until then the template runs locally and
as a container image.

## Terminal UI

`uv run project-template tui` opens a full-screen app over the same public functions the CLI,
the HTTP API and the MCP server call. Add `--light` for the light theme.

![The terminal UI in the dark theme](docs/assets/tui-dark.svg)

| Key | Does |
|---|---|
| Enter | Greet the name in the field |
| Ctrl+L | Clear the field and the result |
| Ctrl+T | Switch between the dark and light theme |
| F1 | Show the key list |
| Ctrl+Q | Quit |

Every project made from the template starts with the same two themes, `house-dark` and
`house-light`. The colors are declared once, in `src/project_template/tui/theme.py`, and a test
holds each text color to a 4.5 to 1 contrast ratio. To rebrand, change the hex values in that
file. The color table, the layout rules and the practices for adding a screen are in
[docs/TUI.md](docs/TUI.md).

## Read next

- [QUICKSTART](QUICKSTART.md) from a new copy to a running app
- [Runbooks](docs/runbooks/README.md) deploy, rollback, incident, rotate-secret, release
- [CHANGELOG](CHANGELOG.md), [CONTRIBUTING](CONTRIBUTING.md) and [SECURITY](SECURITY.md)
- [Observability](docs/OBSERVABILITY.md), [Releasing](docs/RELEASING.md), [Project home page](site/index.html)

## Install a project built from this template

Replace `project-template` with the project's name. The adapters are optional extras: `api`
for `serve` (FastAPI and uvicorn), `mcp` for `mcp` (the MCP server), `tui` for `tui` (the terminal UI), `all` for all three. Without
an extra the command exits 3 and prints the install line.

| Path | Command | Works |
|---|---|---|
| uv tool, from GitHub | `uv tool install "project-template[all] @ git+https://github.com/espin086/project-template"` | now |
| uvx, no install | `uvx --from "project-template[mcp] @ git+https://github.com/espin086/project-template" project-template mcp` | now |
| pip, from GitHub | `pip install "project-template[all] @ git+https://github.com/espin086/project-template"` | now |
| Docker, built locally | `docker build -t project-template . && docker run --rm project-template --version` | now |
| uv tool or pip, from PyPI | `uv tool install "project-template[all]"` | after your project's first PyPI release |
| Homebrew | `brew install espin086/tap/project-template` | after a release with `BREW_TAP` set |
| Docker, from a registry | `docker run --rm espin086/project-template --version` | after a release with registry secrets set |

The name `project-template` on PyPI belongs to another project, so this template itself is
installed from GitHub. A project made from it gets its own name from `scripts/rename.py`, and
the PyPI, Homebrew and registry rows work once that project's release pipeline is set up.

Homebrew needs a tap: see the tap setup in `docs/RELEASING.md`. The MCP server is set up for
Claude Code and Codex in `docs/MCP.md`. `project-template serve` binds `127.0.0.1:8000`;
in a container pass `serve --host 0.0.0.0` and publish the port. `project-template tui` needs an
interactive terminal; see `docs/TUI.md`.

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
src/project_template/   core/ (pure logic)  cli/ rest/ mcp_server/ tui/ (thin adapters)  __about__.py (version)
tests/                  core, cli, rest, mcp_server, tui, architecture, packaging, release-script and gate contracts
openspec/               config.yaml, project.md, changes/, specs/
context-lake/           optional folder: decisions, rules, templates (empty in the template)
.claude/                settings.json, hooks/, agents/, skills/, rules/  (see docs/HARNESS.md)
.github/                workflows/{ci,pr-gates,claude-review,release,codeql,coverage-badge,labeler,template-sync}.yml
Dockerfile compose.yaml Makefile .pre-commit-config.yaml
```

## Docs

- `CONTRIBUTING.md` the loop from idea to merged PR
- `docs/RELEASING.md` release flow, one-time setup and the Homebrew tap
- `docs/MCP.md` the MCP server for Claude Code and Codex
- `docs/TUI.md` the terminal UI: standard colors, look and feel, practices
- `docs/OBSERVABILITY.md` the spans and metrics each surface emits
- `docs/HARNESS.md` what each hook, agent, skill and rule does and why it is small
- `SECURITY.md` what every PR is checked for
