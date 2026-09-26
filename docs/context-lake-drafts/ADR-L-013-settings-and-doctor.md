---
id: ADR-L-013
type: adr
title: Settings declared once; init, doctor, config and secrets derived from the declaration
status: proposed
date: 2026-09-26
scope: local
tags: [settings, doctor, secrets, cli]
supersedes: []
relates_to: [ADR-L-003, ADR-L-016, ADR-C-012]
source: [AI-Solutions-Lab-LLC/sobres src/sobres/settings.py, AI-Solutions-Lab-LLC/sobres src/sobres/doctor.py, AI-Solutions-Lab-LLC/sobres tests/cli/test_settings.py, AI-Solutions-Lab-LLC/sobres tests/cli/test_doctor.py, AI-Solutions-Lab-LLC/project-template openspec/changes/0003-settings-and-doctor]
---

# ADR-L-013: Settings declared once; init, doctor, config and secrets derived from the declaration

## Context

Every AISL CLI needs configuration (API keys, a database URL, log level, a cloud target),
a first-run prompt, a way to show and set values, and a way to find out why an install does
not work. sobres wrote this once (`settings.py`, `doctor.py`) and the pattern held through
nineteen changes: one `Setting` per value, a `Check` registry where a failing result must
carry its fix, an architecture test that fails on any `os.environ` read outside the
resolution chain, and a test that every setting and provider has a doctor check. Other
repos re-derived it by hand or not at all (`docs/research/repo-survey.md`: GPT-Jobhunter,
jjutils read env vars ad hoc).

## Decision drivers

- A missing secret must be found by name with the command that fixes it, never by a
  traceback (sobres non-negotiable "works with no API key").
- Four consumers (`init`, `doctor`, `config`, `secrets`) must never drift from each other.
- A value must never reach stdout, stderr, a log or shell history.
- The same "does this install work" must serve the laptop, the container health check and
  the hosted health endpoint.

## Options considered

| Option | Drift risk | Secret safety | Diagnosability | Score (1–5) |
|---|---|---|---|---|
| **Registry of `Setting` + `Check` declarations (sobres)** | none: derived | masked by name rule, redacted at formatter | every fail carries a fix | **5** |
| pydantic-settings alone | low for reading; no doctor/prompt derivation | field-level | none built in | 3 |
| Ad hoc `os.getenv` per module | high | per call site | none | 1 |
| Config-file-only (TOML) with a schema | medium (env parity by hand) | file mode only | partial | 2 |

## Decision

- Every configurable value is one `Setting` (key, env, description, type, default,
  `required`, `secret`, `obtain`, `affects`, `advanced`, `choices`, `validate_live`) in
  `settings.py`; resolution is flag → env → `0600` config file → default.
- No module outside `settings.py`, `config.py`, `cli/main.py` reads `os.environ`; an AST
  test enforces it and fails on an undeclared env name.
- `doctor` is a registry of `Check`s (name, category, `run`, optional idempotent `fix`,
  `network`); a `fail` without a `fix_hint` cannot be constructed; `--offline` skips
  network checks; `--fix` never touches a secret; `--strict` fails on warnings; output is
  grouped by category with a `→ fix` line under every warn/fail; `--format json` is one
  document; exit `0` means it works.
- `secrets set <key>` prompts without echo or reads stdin, never argv; `secrets check` and
  `doctor` report `present`/`missing` by name; redaction happens at the formatter.
- Health is doctor: the container `HEALTHCHECK` and any `/health` run `run_checks()`.

## Consequences

- Adding a setting is one declaration; forgetting its doctor check fails the build.
- A project gains `init`, `doctor`, `config`, `secrets` for free from the template.
- The registry sits beside `core/`, not inside it, so `core/` stays free of I/O.
- Cost: one more file to read on startup; negligible.

## Portability

Cloud twin: ADR-C-012 (secrets in cloud mode). The same `Setting` declarations select
`secrets_backend=gcp|aws`; `doctor --cloud` registers checks in the `cloud` category; the
`SecretsBackend` port hides where a value lives. A single-file local install runs with no
cloud SDK imported.

## Follow-ups

- Template change 0003 implements it; sobres is the reference.
- `lake audit` rule: `settings.py` present, no `os.environ` outside the chain, every
  setting has a check (enforceable once ADR is accepted).
