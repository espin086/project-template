---
id: ADR-C-023
type: adr
title: Managed authentication: Firebase Authentication / Identity Platform with Google sign-in and passwordless email links
status: proposed
date: 2026-09-26
scope: cloud
tags: [auth, firebase, identity-platform, passwordless, gcp]
supersedes: []
relates_to: [ADR-C-005, ADR-C-012, ADR-C-018]
source: [AI-Solutions-Lab-LLC/sobres docs/adr/0001-managed-authentication.md, AI-Solutions-Lab-LLC/sobres openspec/changes/0018-pre-earnings-options-poc/hosting.md, docs/research/repo-survey.md haplos Supabase Auth]
---

# ADR-C-023: Managed authentication: Firebase Authentication / Identity Platform with Google sign-in and passwordless email links

## Context

sobres (React SPA + FastAPI on Cloud Run, Firestore operational store, no Supabase) needs
Google-account sign-in and sign-in with any ordinary email address, very low cost, close
Google Cloud integration and **no email operations**: the provider sends authentication
mail; the owner runs no SMTP, queue or manual link sending. The owner chose an emailed
sign-in link without a password over email/password. The lake seed ADR-C-005 says "do not
build auth; Supabase Auth when the DB is Supabase; Firebase Auth / Identity Platform when
fully GCP". sobres' research confirms the GCP branch and adds the passwordless-link method
and the cost model. A valid login is never authorization to read licensed data, deploy or
trade; admission stays server-side.

## Decision drivers

- Both methods with provider-sent mail, no SMTP credential.
- $0 at initial scale, published MAU pricing beyond.
- Stays in the GCP project the app already runs in; no new vendor when avoidable.
- Server-side session with CSRF protection; no downloaded service-account key.

## Options considered

Prices and limits read 2026-09-19 (sources in the sobres ADR); re-check before enabling.

| Service | Google + email link | Email operations | Cost at 2 / 100 / 1,000 MAU | Fit |
|---|---|---|---|---|
| **Firebase Auth / Identity Platform** | both native | Google-managed templates; Blaze needed for a usable link quota (Spark: 5/day) | $0 within 50k MAU; ~$0.0055/MAU beyond | **recommended** |
| Clerk | both; polished components | Clerk sends; production domain/DNS setup | Hobby 50k MRU; Pro $25/month | runner-up if UI speed dominates; new vendor |
| Supabase Auth | passwordless supported | default SMTP is team-only, 2/hour; custom SMTP required | $0 tier | the answer when the DB is Supabase (ADR-C-005 seed) |
| Auth0 | social + passwordless | built-in sender is for testing; separate provider needed | free tier | more email setup than needed |

## Decision

- Use **Firebase Authentication** in the existing GCP project, with the **Identity
  Platform** upgrade recorded as the default variant (same product family, published MAU
  pricing) and base Firebase Auth recorded as the cheaper-at-scale alternative; never
  upgrade a project silently. Enable native Google sign-in and email-link sign-in with
  Google-managed templates on a billing-enabled (Blaze) setup. Built-in Google provider,
  not custom OIDC, for the cost model.
- Web SDK requests the sign-in mail; the backend exchanges a fresh ID token at a
  CSRF-protected endpoint for a Secure, HttpOnly, SameSite session cookie via the Admin SDK
  with the attached Cloud Run identity (no JSON key), validating project, issuer,
  audience, expiry, revocation and verified identity, and re-checking application
  authorization on requests.
- Key roles by stable provider user id; explicit verified account linking; never merge on
  an email string. Links and tokens never reach logs; resend cooldowns and generic
  responses.
- The Firebase web `apiKey` is public configuration restricted to the required APIs, not a
  secret (ADR-C-012 applies to nothing here except a client secret if the chosen flow needs
  one).
- Tests: Auth Emulator with synthetic identities for both methods, admission/denial,
  expiry, replay, revocation, linking, CSRF; production rejects emulator configuration; a
  separately authorized staging check exercises a real Google login and a real emailed link.

## Consequences

- No SendGrid/SES/Resend credential; one more GCP product to enable; billing must be on.
- Provider template limitations accepted initially.
- Admission remains a separate server-side allowlist/role check; broadening sign-in
  methods does not broaden access.

## Portability

Local twin: the local profile uses the tool's own deployment token (sobres 0005) and must
not bypass the hosted identity boundary; the Auth Emulator is the local stand-in for tests.
The session-exchange endpoint and the admission check are the port; Firebase is the adapter.

## Follow-ups

- Confirm base vs Identity Platform variant before enabling; record it.
- Reconcile with sobres 0018 H0/D3 and OH6 (two allowlisted identities) in one change.
- Service catalog row: Identity Platform, with cost tiers at 0 / 100 / 10k users.
