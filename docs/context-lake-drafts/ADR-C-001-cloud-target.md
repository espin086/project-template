---
id: ADR-C-001
type: adr
title: Cloud target is a per-project setting: Google Cloud default, AWS supported, never pinned
status: proposed
date: 2026-09-26
scope: cloud
tags: [cloud, gcp, aws, deployment, portability]
supersedes: []
relates_to: [ADR-C-002, ADR-C-011, ADR-C-012, ADR-L-013]
source: [AI-Solutions-Lab-LLC/project-template openspec/changes/0004-cloud-deployment, AI-Solutions-Lab-LLC/sobres openspec/changes/0018-pre-earnings-options-poc/hosting.md, AI-Solutions-Lab-LLC/sobres openspec/changes/0018-pre-earnings-options-poc/specs/options-hosting/spec.md, JJ requirement 2026-09-26 issue project-template#10]
---

# ADR-C-001: Cloud target is a per-project setting: Google Cloud default, AWS supported, never pinned

## Context

The lake seed for ADR-C-001 says "Google Cloud, `us-central1`; AWS/Azure only when a client
requires it". On 2026-09-26 JJ required the template CLI to support AWS as well as Google
Cloud, and to never be pinned to a project he owns. sobres 0018 had already found a real project
id written into prose as if it were a default, and fixed it with scenario
OH16 "project and region are configuration with no default". This ADR records the
divergence from the seed rather than picking silently (lake `CLAUDE.md`).

## Decision drivers

- Client work may mandate AWS; a template that cannot target it forks the codebase.
- A template must carry no identifier of any real project, account, bucket or registry.
- One codebase, local and hosted (non-negotiable 6); a second provider must be an adapter,
  not a branch.
- Low idle cost first (ADR-0007 in the template review: scale-to-zero compute).

## Options considered

| Option | Portability | Idle cost | Operational simplicity | Lock-in | Weighted (30/25/25/20) |
|---|---|---|---|---|---|
| **GCP default + AWS adapter behind `CloudTarget`** | 5 | 5 | 4 | 4 | **4.55** |
| GCP only (seed) | 2 | 5 | 5 | 2 | 3.40 |
| Provider-neutral abstraction layer (Crossplane, SST) | 4 | 3 | 2 | 3 | 3.05 |
| Kubernetes everywhere (GKE/EKS) | 5 | 1 | 1 | 4 | 2.75 |

## Decision

- `cloud_target` is a setting with choices `gcp` (documented default in prose, **no
  default in code**) and `aws`. `gcp_project` / `aws_account_id`, `cloud_region`,
  `cloud_env` and `secrets_backend` are settings with no default; a missing one exits 3
  with the `config set` fix before any vendor call.
- No module, template, test, workflow or document carries a project id, account id,
  service-account address, bucket or registry host; an architecture test scans for them.
- Ambient vendor configuration (`CLOUDSDK_CORE_PROJECT`, `AWS_PROFILE`, `AWS_REGION`) is
  not read; every vendor call passes the tool's values explicitly.
- Resource mapping, one port each: Cloud Run service ↔ App Runner / ECS Fargate service
  (private ingress); Cloud Run Job + Scheduler ↔ ECS Fargate task + EventBridge Scheduler;
  Secret Manager ↔ Secrets Manager; Artifact Registry ↔ ECR; GCS ↔ S3; WIF ↔ IAM OIDC role;
  billing budget ↔ AWS Budgets.
- Both adapters pass one conformance suite and a bounded real smoke before they are called
  supported.

## Consequences

- Two Terraform root modules with identical variables and outputs; the CLI reads outputs
  without a per-target branch.
- AWS has no prior AISL reference; the first AWS smoke is the acceptance evidence.
- The seed's `us-central1` becomes a documented example, not a value in code.

## Portability

Local twin: the CLI process / Compose with `secrets_backend=file` and no cloud settings; a
local run imports no vendor SDK. The `CloudTarget` and `SecretsBackend` ports are the
boundary; `tests/architecture` fails on a vendor import outside the adapters.

## Follow-ups

- Revisit if a third provider is required twice, or if the AWS smoke shows the mapping
  needs a different compute primitive (ECS instead of App Runner).
- Service catalog rows for App Runner, ECS Fargate, EventBridge Scheduler, Secrets Manager
  with cost tiers at 0 / 100 / 10k users (lake change 0003).
