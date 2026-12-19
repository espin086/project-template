# Infrastructure and application code in one repository

Keeping infrastructure as code (IaC) next to the application code is common for microservices,
ML systems and cloud-native apps. The pattern is service-aligned infrastructure: the team that
owns the application also owns the infrastructure it needs to run.

This is guidance for projects built from the template. Nothing here is implemented yet; the
deployment contract it must respect is [change 0004](../openspec/changes/0004-cloud-deployment/proposal.md)
and `.claude/rules/cloud-deploy.md`.

## 1. Same repository or separate repositories

| Dimension | Same repository | Separate repositories |
|---|---|---|
| Application-specific infrastructure | Excellent | More coordination |
| Shared enterprise infrastructure | Less suitable | Excellent |
| Deployment coordination | Simpler | More complex |
| Version consistency | Strong | Requires coordination |
| Security boundaries | Less granular | Stronger |
| Developer autonomy | High | Potentially lower |
| Separation of duties | Requires controls | Easier to enforce |

The rule that decides it is lifecycle ownership. Infrastructure that exists only to support one
application and shares its lifecycle belongs with that application.

## 2. Recommended layout

For an AI application or MCP server:

```text
my-ai-service/
├── .github/
│   └── workflows/
│       ├── app-ci.yml
│       ├── app-cd.yml
│       ├── infra-ci.yml
│       ├── infra-cd.yml
│       └── drift-detection.yml
├── src/
├── tests/
├── infrastructure/
│   ├── modules/
│   └── environments/
│       ├── dev/
│       ├── staging/
│       └── prod/
├── openspec/
├── docs/
│   └── adr/
├── Dockerfile
├── pyproject.toml
└── README.md
```

Same repository does not mean same deployment pipeline. Application and infrastructure get
independent CI/CD workflows.

## 3. Path-based triggers

| Change | Infrastructure pipeline | Application pipeline |
|---|---|---|
| Python code | none | runs |
| Terraform code | runs | none |
| Both | runs | runs, coordinated |
| Documentation | none | none |

When both change, orchestrate the deployment dependencies explicitly (infrastructure first, then
the application that needs it) instead of letting the two pipelines race.

## 4. What belongs where

Use a hybrid ownership model.

| Central platform repository | Application repository |
|---|---|
| VPCs and subnets | Lambda functions |
| Organization-level IAM | Application IAM roles |
| Shared Kubernetes clusters | ECS services |
| Centralized security | Application-specific S3 buckets |
| Shared DNS | DynamoDB tables |
| Enterprise networking | Bedrock knowledge bases |
| Shared Terraform modules | Application-specific vector stores |
| Reusable CI/CD workflows | API Gateway endpoints |

## 5. Three repository types

| Repository | Responsibility |
|---|---|
| `platform-infrastructure` | Shared foundational cloud resources |
| `terraform-modules` | Versioned, reusable infrastructure components |
| `ai-service-*` | Application code and service-specific IaC |

Each service repository consumes approved, versioned Terraform modules and reusable GitHub
Actions workflows from the central repositories. This balances central governance with
decentralized execution: teams deploy independently without giving up security, compliance or
architectural consistency.

## 6. Defaults for new projects

- Independent deployment workflows for the application and for infrastructure.
- Path-based triggers, as in section 3.
- Separate IAM permissions for the application pipeline and the infrastructure pipeline.
- Approval gates on production.

## Reconcile with the cloud deployment contract

Change 0004 says CI never applies infrastructure: plan, apply and destroy run from an operator's
terminal, and CI uses OIDC only to roll an already-scanned image by digest. The layout above lists
`infra-cd.yml` and `drift-detection.yml`. Until change 0004 is amended, keep them within that
contract:

- `infra-ci.yml` formats, validates and plans, and posts the plan. It does not apply.
- `infra-cd.yml` is added only after 0004 allows CI to apply, and then only behind the production
  approval gate with a role scoped to the repository, branch and environment.
- `drift-detection.yml` runs a read-only plan on a schedule and opens an issue on drift.
