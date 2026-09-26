---
id: ADR-C-012
type: adr
title: Secrets by execution location: 0600 file locally, vendor secret store in cloud mode, never on disk or argv
status: proposed
date: 2026-09-26
scope: cloud
tags: [secrets, security, gcp, aws, doctor]
supersedes: []
relates_to: [ADR-L-013, ADR-C-001, ADR-C-011]
source: [AI-Solutions-Lab-LLC/sobres openspec/changes/0018-pre-earnings-options-poc/hosting.md, AI-Solutions-Lab-LLC/sobres openspec/changes/0018-pre-earnings-options-poc/specs/options-hosting/spec.md OH14-OH16, AI-Solutions-Lab-LLC/sobres openspec/changes/0018-pre-earnings-options-poc/credentials-and-integration.md, AI-Solutions-Lab-LLC/context-lake docs/proposals/python-cli-template/hosting-and-automation.md]
---

# ADR-C-012: Secrets by execution location: 0600 file locally, vendor secret store in cloud mode, never on disk or argv

## Context

sobres 0018 audited an existing GCP project and found: secrets present in Secret Manager
under predictable names, one malformed value, no runtime IAM proof, and a project id that
had crept into prose. Its remedy (OH14–OH16): `SOBRES_SECRETS_BACKEND` = `file` | `gcp`;
in `gcp` mode the local file holds no secret and `doctor` fails if one is found; `doctor
--cloud` lists every required secret by name as present/missing with the fix; `secrets set`
prompts without echo and forwards the value from memory to `gcloud secrets versions add
--data-file=-`; `secrets list` shows names and versions only; no command accepts a value as
an argument. The template review's "secrets by execution location" table says the same for
local, Actions, deployment and runtime. JJ requires the CLI to find missing secrets both
locally and in the cloud.

## Decision drivers

- A value must never be on disk in cloud mode, in argv, in a log, in Terraform state, or
  in CI output.
- The operator must learn what is missing by name and how to fix it, before a deploy.
- Runtime identities read only the secrets they consume.
- AWS parity.

## Options considered

| Option | Value exposure | Discoverability of gaps | Rotation | Weighted (45/30/25) |
|---|---|---|---|---|
| **`SecretsBackend` port: file / Secret Manager / Secrets Manager; values on stdin only; doctor names gaps** | 5 | 5 | 4 | **4.75** |
| `.env` files synced to the cloud | 1 | 2 | 2 | 1.55 |
| Terraform variables in `.tfvars` | 1 | 3 | 2 | 1.85 |
| Vault / external secrets operator | 5 | 4 | 5 | 4.70 (rejected: a service to run for a sole operator) |

## Decision

- `secrets_backend` setting: `file` (default; `0600` config file), `gcp` (Secret Manager),
  `aws` (Secrets Manager). Runtime in hosted mode resolves through the attached service
  identity; the operator's commands use their own session.
- `secrets set <key>`: no-echo prompt or stdin → `gcloud secrets versions add
  --data-file=-` / `aws secretsmanager put-secret-value --secret-string file:///dev/stdin`;
  a value on argv is a usage error.
- `secrets check` and `doctor` (`secret:<key>`): every `secret=True` setting by name,
  `present` / `missing → run: <cli> secrets set <key>`; in cloud mode a secret found in
  the local file is a failure with the remove-and-re-enter fix.
- `secrets list`: names, backend, version numbers only.
- Terraform creates containers and per-secret IAM bindings (`secretAccessor` / resource
  policy on one ARN); versions are added by the human; runtime env vars bind to a pinned
  version, never `latest` without a rollout decision.
- CI for pull requests holds no secret; a protected integration job may read values into
  memory through OIDC only.
- Rotation: add a new version, roll the revision, smoke, revoke the old; record who, when,
  which revision, rollback version. Automated rotation is a later change.

## Consequences

- One more setting and two optional extras (`[gcp]`, `[aws]`) for runtime reads.
- The doctor report becomes the credential inventory (names and presence), replacing
  hand-kept tables like sobres' `credentials-and-integration.md` inventory.
- Local-only users see no change.

## Portability

Local twin: ADR-L-013. Same `Setting` declarations, same `secrets` commands, `file`
backend; no vendor SDK or CLI invoked. The `SecretsBackend` conformance suite is what makes
a third store a new file.

## Follow-ups

- Decide SSM Parameter Store SecureString vs Secrets Manager for AWS on cost at 0 / 100 /
  10k users when the AWS adapter lands.
