# Changelog

All notable changes to this project are recorded here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[SemVer](https://semver.org/). A push to `main` whose version is not yet on
PyPI publishes that version (see `docs/RELEASING.md`).

## [Unreleased]

### Added

- Infrastructure guide (`docs/INFRASTRUCTURE.md`): when infrastructure as code lives in the application repo, the layout, path-based CI/CD, what belongs in a central platform repo, and how it fits the change 0004 rule that CI never applies (#61).
- UI/UX template references in the README, quickstart, agent read order and terminal UI docs,
  with a shared guide in `docs/UI-UX.md` explaining access and the existing Textual guidance (#59).
- README standard (`docs/README-STANDARD.md`): every project README leads with the value it adds (why it
  matters, what you can do with it, see it in action), then setup and technical detail, in one shared palette.
  The template's own README follows it and `tests/test_readme.py` enforces the order (#56).
- Terminal UI: `project-template tui` opens a Textual app over the public API, installed with the new `tui`
  extra (`all` includes it). `--light` starts in the light theme; Ctrl+T switches. Without the extra the
  command exits 3 with the install line.
- Standard colors for terminal screens: `house-dark` and `house-light` in `tui/theme.py`, every text color
  tested to a 4.5 to 1 contrast ratio. Layout rules in `tui/app.tcss`. Practices and the color table in
  `docs/TUI.md`.
- Tracing: one `tui.<action>` span per terminal UI action; `tui` is a new `surface` label on the metrics.

- Local review before push: `scripts/self_review.py` records a self-review verdict for the exact commit,
  and a git pre-push hook refuses a push without a passing one. Claude and Codex are stopped by the same
  check before `git push` and `gh pr create`. PR gate 6 requires the rendered Self-review section in the
  PR body (`skip-self-review` label for a maintainer exception).
- Branch names carry the issue number: enforced for Claude and Codex at branch creation and for everyone at push.
- Review templates: a finding and review-body format with Must fix, Should fix and Consider, and risk and
  decision tables in the pull request template.
- A pre-commit hook refuses database files.

### Fixed

- The coverage badge publishes on its first run: the job clears the new `badges` branch with `git rm --force`.

## [0.2.0] - 2026-11-29

- `scorecard.yml` (OpenSSF Scorecard) runs weekly and on `main` once the repository is public. The README
  badge line is in `docs/RELEASING.md` and is added after the first published result.
- `scripts/rename.py` is tested to carry the new name and `--owner` through the README badges, the
  coverage endpoint URL, the banner text and the image alt text.
- README opens with an SVG banner, one sentence, live status badges (CI, coverage, CodeQL, license),
  install commands and a labeled "Built with" row, then what each surface offers and the command that
  proves it. No badge states a fixed result. Cloud deploy buttons arrive with changes 0003 and 0004.
- `scripts/coverage_badge.py` writes a Shields endpoint JSON from `coverage.xml`; the `Coverage badge`
  workflow publishes it to the `badges` branch after a green CI run on `main`.
- Compose profile `observability` (one `grafana/otel-lgtm` container, ports on loopback),
  `docs/OBSERVABILITY.md`, and QUICKSTART stage 3, "See a trace".
- Telemetry guard rails: `core/` may not import `opentelemetry` or the telemetry module, only
  `telemetry.py` imports `opentelemetry`, and every exported span passes the attribute allowlist (query
  strings, headers and bodies never leave the process).
- Metrics per surface (`project_template.requests` counter and `project_template.duration` histogram,
  labeled `surface` and `outcome`) and `trace_id` / `span_id` on every log record while telemetry is on.
- Spans on every surface when telemetry is configured: `cli.hello`, `http.<METHOD> <route>` (an incoming
  `traceparent` is continued) and `mcp.<tool>`. A failure sets the span status to ERROR and records the
  exception once; messages of input-bearing exception types are not recorded. `serve` and `mcp` are not
  wrapped in a span, since their work is traced per request and per tool call.
- `otel` extra and `project_template.telemetry`: `setup()`, `tracer()`, `meter()`, a span-attribute
  allowlist and a no-op path. Off unless `OTEL_EXPORTER_OTLP_ENDPOINT` is set; without the extra it
  warns once on stderr and carries on. Floors: `opentelemetry-api`, `-sdk`, `-exporter-otlp` 1.45,
  `opentelemetry-instrumentation-fastapi` 0.66b0. `all` now includes `otel`.
- Every third-party action in every workflow is pinned to a full commit SHA with its tag in a comment
  (`astral-sh/setup-uv` moved from the non-existent `v10` tag to `v10.4.0`). `claude-review.yml` defaults to
  read-only permissions. Tests fail on an unpinned action, a missing `permissions` block or a
  `pull_request_target` workflow that checks out code or reads secrets.
- `QUICKSTART.md` with the create and run-locally stages, each ending in a command and its expected
  output. A `quickstart` CI job runs them in a renamed copy.
- Runbooks in `docs/runbooks/`: index, template, deploy, rollback, incident, rotate-secret and release.
  Deploy, rollback and rotate-secret cover local and container paths until cloud deploy lands.
- CODEOWNERS lists each area (`.github/`, `deploy/`, `openspec/`, the telemetry module). New issue forms
  `plan` and `incident`; the pull request template asks for observability and deploy impact.
  `scripts/rename.py` takes `--owner <github-login>` to set the owner everywhere.
- Pre-commit now also checks shell (`shellcheck`), the lock file, workflows and issue forms
  (`check-jsonschema`), changed OpenSpec folders, relative Markdown links and Terraform under
  `deploy/`. Hooks are pinned; `mypy` and `tflint` run at push. `make hooks` runs every stage and CI
  runs the same two stages with `--all-files`.
- Ruff is the only formatter (`ruff format` plus Ruff's import rule, line length 100). The Black and
  isort instructions are gone from `AGENTS.md`, `CONTRIBUTING.md` and the pull request template.
- One template for every surface (change 0005): public Python API at the package root, optional
  HTTP (`serve`) and MCP (`mcp`) adapters, Homebrew formula from a release, and a rename script
  that covers all of them. See the entries below for each piece.
- `AGENTS.md` and the layering rule name the three adapters (`cli/`, `rest/`, `mcp_server/`) and the
  thinness limits; the architecture test forbids `core/` from importing any of them.
- `scripts/rename.py` also renames the formula class (`ProjectTemplate`), and a test renames a
  temporary copy and runs that copy's own tests. The new names covered: extras, console script,
  image, formula class and MCP server name.
- README lists every install path (uv tool, uvx, pip, Homebrew, Docker) and each adapter extra;
  `docs/RELEASING.md` documents the Homebrew tap setup (`BREW_TAP`, `BREW_TAP_TOKEN`).
- Release workflow: a `publish-brew` job renders the formula and opens a pull request on the Homebrew
  tap. It runs only for public PyPI releases when the repository variable `BREW_TAP` is set,
  authenticates with the `BREW_TAP_TOKEN` secret, and never pushes to the tap's default branch.
- `scripts/brew_formula.py` renders a Homebrew formula for a release: a virtualenv in `libexec`,
  hash-pinned wheels from `uv export`, then the project's sdist. Pure render plus a thin
  `main`, tested against a committed known-answer formula.
- `docs/MCP.md`: how to run the MCP server and register it with Claude Code and Codex using `uvx`.
- `project-template mcp` runs the MCP server over stdio: stdout carries protocol messages only,
  logs go to stderr. Without the `mcp` extra it exits 3 and prints the uv and pip install lines.
- MCP adapter (extra `mcp`, SDK `mcp>=2.0`): `project_template.mcp_server.server.build_server()` exposes
  one tool per public callable, named after the function with the docstring's first line as its
  description. A `ValueError` becomes a tool error carrying its message.
- `compose.yaml` gains an `api` service that runs `serve --host 0.0.0.0` inside the container and
  publishes port 8000 on the host's loopback only (`docker compose up api`).
- `project-template serve [--host 127.0.0.1] [--port 8000]` runs the HTTP adapter with uvicorn,
  bound to loopback by default. Without the `api` extra it exits 3 and prints the uv and pip
  install lines.
- HTTP adapter (extra `api`): `project_template.rest.app.create_app()` serves `GET /healthz`,
  `GET /version` and `POST /hello`. A `ValueError` is a 422 with its message, any other
  error a 500 with no traceback. Importing the module creates no app and opens no socket.
- The package root is the public Python API: `from project_template import greet, __version__`.
  `__all__` is pinned by a snapshot test, importing loads no adapter, and a typed consumer
  script passes `mypy --strict`.
- The image installs from the lock: a multi-stage Dockerfile runs `uv sync --locked --no-dev
  --no-editable --all-extras` into a virtualenv and copies it into a non-root runtime stage. No
  `pip install` remains in the image build.
- CI `install-smoke` job builds the wheel, installs it with `uv tool install` in a clean home and
  runs `project-template --version`.
- `uv.lock` is committed. `make install` runs `uv sync --locked --all-extras`, `make build` runs
  `uv build`, `make audit` audits the exported lock, and CI checks `uv lock --check`, installs
  from the lock and builds with uv. The release build uses uv too.
- Packaging: SPDX `license = "MIT"` with `license-files` (PEP 639), dev tools in
  `[dependency-groups]` (PEP 735) so no `dev` extra is published, and extras `api`, `mcp` and
  `all` for the planned adapters. `hatchling>=1.27`.
- A test builds the wheel and sdist with files in `context-lake/` and proves none ship;
  `hatchling` joins the dev tools so the build runs offline.
- Harness treats an empty `context-lake/` as normal: the session hook reports it once,
  `lake-lookup.sh` stays silent, and rules, skills, agents and docs no longer tell anyone to
  initialize or bump a submodule.
- A `no-lake-gitlink` pre-commit hook refuses a commit that records a submodule at
  `context-lake/` and prints the commands that fix it.
- Remove the `context-lake` submodule. The folder stays, tracked only as an empty
  `context-lake/.gitkeep`, so a clone needs no credentials. See `docs/MIGRATING.md` for the steps a downstream project runs.
- The template names its real owner: repository URLs, the Docker image namespace
  (`espin086/project-template`), docs and site no longer name the former organization, and
  the package authors carry no email address.
- Every pull request closes a GitHub issue: PR gate 5 checks `closingIssuesReferences`
  (Dependabot exempt, no label bypass), and a `pr-issue-link` hook stops Claude Code and Codex
  from opening a PR with no closing keyword. Ported from the archived personal template.
- PR template, `AGENTS.md` and `CONTRIBUTING.md` say every PR closes an issue (`Closes #N`), not
  only the last one of a feature.
- Plan settings registry, `doctor`, secrets checks (change 0003) and project-agnostic, secure
  GCP/AWS deployment (change 0004); add the cloud-deploy and settings-and-doctor rules;
  pin `context-lake` to change 0010, which records the earlier project's and the template's decisions as ADRs.
- Share Claude/Codex instructions and linked skills; standardize issue-first planning, small PRs and hosting inquiry/home-page templates.
- CI: bot-authored PRs (Dependabot) skip the Claude review jobs and the OpenSpec, CHANGELOG
  and title gates; a missing `ANTHROPIC_API_KEY` warns and skips instead of failing;
  Dependabot pip titles use `build(deps)`; Claude review runs no longer cancel each other
  through their own comments; Docker builds rebuild the runtime stage so `apt-get upgrade`
  picks up current Debian security patches.

### Added

- Connect the private AISL context lake as a pinned submodule, link the CLI/FastAPI
  review package, and keep automated review checkout independent of lake credentials.

### Fixed

- Install commands use the GitHub source; the PyPI name `project-template` belongs to another project.

## [0.1.0] - 2026-09-12

### Added

- Template foundation: `src/` layout with pure `core/` and thin `cli/`, architecture tests,
  CI (ruff, mypy, pytest matrix, build smoke, Docker build + Trivy, pip-audit, CodeQL),
  version-gated release to PyPI, Docker Hub and GHCR, PR gates (OpenSpec, CHANGELOG,
  SemVer, Conventional Commits), Claude PR review, `.claude/` harness reading the
  `context-lake` submodule, OpenSpec change `0000-template-foundation`.

[Unreleased]: https://github.com/espin086/project-template/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/espin086/project-template/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/espin086/project-template/releases/tag/v0.1.0
