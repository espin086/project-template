## What

<!-- One paragraph. What changes for a user or for the repo. -->

## OpenSpec change

<!-- Required for anything touching src/, .github/, .claude/, Dockerfile, pyproject.toml.
     Link the folder: openspec/changes/<name>/  (or add the `skip-openspec` label and say why). -->

## Context lake

<!-- Which context-lake pages did you read or update? Design decisions go into the lake, not the PR. -->

## Checklist

- [ ] Every new behaviour has a scenario in the change's `specs/` and a test that names it
- [ ] `make check` passes locally (ruff, mypy, pytest offline, openspec validate)
- [ ] No business logic in `cli/`; no I/O in `core/` (`tests/architecture/` is green)
- [ ] `CHANGELOG.md` updated under `[Unreleased]` (or `skip-changelog` label with reason)
- [ ] If releasing: `__about__.py` bumped and the `## [x.y.z]` CHANGELOG section exists
- [ ] `tasks.md` boxes in the change are checked
