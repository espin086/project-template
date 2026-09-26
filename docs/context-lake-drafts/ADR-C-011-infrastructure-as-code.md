---
id: ADR-C-011
type: adr
title: Terraform applied only by the CLI from an operator's terminal, remote locked state, plan then apply
status: proposed
date: 2026-09-26
scope: cloud
tags: [terraform, iac, deployment, security]
supersedes: []
relates_to: [ADR-C-001, ADR-C-012, ADR-C-013, ADR-C-021]
source: [AI-Solutions-Lab-LLC/sobres openspec/changes/0018-pre-earnings-options-poc/hosting.md, AI-Solutions-Lab-LLC/project-template openspec/changes/0004-cloud-deployment/specs/cloud-deploy/spec.md, docs/research/repo-survey.md haplos Terraform]
---

# ADR-C-011: Terraform applied only by the CLI from an operator's terminal, remote locked state, plan then apply

## Context

haplos used Terraform with a GCS backend applied from CI (`docs/research/repo-survey.md`).
sobres 0018 tightened the practice for a sole operator: every hosted resource is a
Terraform resource, applied only through `sobres deploy cloud-run` from a human's terminal,
with pinned versions, remote locked state per environment, `plan -out` then `apply
<planfile>`, drift check before every apply, no secrets in variables or state, least
privilege identities, `prevent_destroy` on data, digest-pinned images, and CI limited to
`fmt -check` and `validate`. JJ's 2026-09-26 requirement makes "the CLI may deploy
infrastructure, but securely" a template rule.

## Decision drivers

- A sole operator with no second reviewer needs the tool to refuse unsafe sequences.
- No long-lived credential may exist for CI to apply with.
- A rollback must be an apply of a previous digest, not a console click.
- Data must survive a mistaken destroy.

## Options considered

| Option | Safety for a sole operator | Credential exposure | Reproducibility | Weighted (40/35/25) |
|---|---|---|---|---|
| **Terraform via the CLI, operator identity, CI validates only** | 5 | 5 | 5 | **5.00** |
| Terraform applied from CI with WIF | 3 | 3 | 5 | 3.50 |
| Console + `gcloud`/`aws` scripts | 1 | 3 | 1 | 1.70 |
| Pulumi / CDK via the CLI | 4 | 5 | 4 | 4.35 (rejected only for consistency with the seed and sobres) |

## Decision

1. Every hosted resource is declared under `deploy/terraform/<target>/`; anything created
   by hand is imported or destroyed before acceptance.
2. `required_version` and provider `~>` constraints pinned; lock file committed; the CLI's
   `doctor --cloud` reports a binary outside the range with the install command.
3. Remote state with locking: GCS bucket (versioning, native lock) or S3 bucket
   (versioning, lockfile or DynamoDB table); one state per environment by prefix; local
   state refused.
4. `plan -out` to a saved file; `apply <planfile>`; a plan older than the current state
   serial is rejected; `plan -detailed-exitcode` is the drift check before every apply.
5. No secret in Terraform: containers and IAM bindings only; credential-shaped variables
   `sensitive = true` with no default; values enter through the CLI's `secrets set`.
6. Separate identities for service, job and scheduler invoker; no downloaded keys; the
   deploying human uses their own identity with a scoped deployer role.
7. `prevent_destroy` on buckets, databases and backups; `destroy` removes data only with
   `--include-data`, a typed confirmation and a verified export.
8. Labels/tags `app`, `env`, `managed-by=terraform`; names from one prefix variable.
9. Images by digest; rollback is an apply with the previous digest.
10. CI runs `terraform fmt -check` and `validate` with no credentials; CI never applies.
11. Outputs (service URL, job names, secret names, state bucket) feed the CLI; nothing is
    retyped.

## Consequences

- Deploys are slower than a CI push but every one is reviewed by the person running it.
- A second environment is a variable change, not a copied module.
- Two root modules (GCP, AWS) must keep identical variables and outputs; a test compares them.

## Portability

Local twin: none is needed for infrastructure; the local profile has no hosted resources.
The CLI commands exist in both modes and exit 3 locally with the "no cloud target" fix.

## Follow-ups

- Bootstrap module for the state bucket, run once, documented in the runbook.
- Terraform 1.10+ S3 `use_lockfile` vs DynamoDB: decide when the AWS module lands.
