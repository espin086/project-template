# Changelog

All notable changes to this project are recorded here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[SemVer](https://semver.org/). A push to `main` whose version is not yet on
PyPI publishes that version (see `docs/RELEASING.md`).

## [Unreleased]

- Share Claude/Codex instructions and linked skills; standardize issue-first planning, small PRs and hosting inquiry/home-page templates.

### Added

- Connect the private AISL context lake as a pinned submodule, link the CLI/FastAPI
  review package, and keep automated review checkout independent of lake credentials.

## [0.1.0] - 2026-09-12

### Added

- Template foundation: `src/` layout with pure `core/` and thin `cli/`, architecture tests,
  CI (ruff, mypy, pytest matrix, build smoke, Docker build + Trivy, pip-audit, CodeQL),
  version-gated release to PyPI, Docker Hub and GHCR, PR gates (OpenSpec, CHANGELOG,
  SemVer, Conventional Commits), Claude PR review, `.claude/` harness reading the
  `context-lake` submodule, OpenSpec change `0000-template-foundation`.

[Unreleased]: https://github.com/AI-Solutions-Lab-LLC/project-template/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/AI-Solutions-Lab-LLC/project-template/releases/tag/v0.1.0
