---
id: ADR-C-022
type: adr
title: Hosted vector store for retrieval: Pinecone Serverless behind a VectorIndex port, sqlite-vec local twin
status: proposed
date: 2026-09-26
scope: cloud
tags: [vectors, retrieval, pinecone, firestore, lancedb, sqlite-vec, adk]
supersedes: []
relates_to: [ADR-C-007, ADR-L-006, ADR-C-012, ADR-L-012]
source: [AI-Solutions-Lab-LLC/sobres docs/adr/0002-vector-store-for-filings-retrieval.md, AI-Solutions-Lab-LLC/sobres openspec/changes/0019-sec-filings-intelligence/design.md, AI-Solutions-Lab-LLC/sobres issue #93]
---

# ADR-C-022: Hosted vector store for retrieval: Pinecone Serverless behind a VectorIndex port, sqlite-vec local twin

## Context

sobres change 0019 (SEC filings intelligence) has two vector workloads. Year-over-year
change scores compare a few hundred vectors per company against the same company's prior
filing and stay in numpy over SQLite; no vector database. Corpus retrieval ("what did NVDA
say about export controls, as of last March?") for the ADK agent, the website and
`filings search` needs a whole-corpus index: ~250 companies × 6 years ≈ 200–500k chunks at
768 dimensions (0.6–1.5 GB), two users, tens of queries a day, a few thousand upserts a day
after a one-time backfill, second-level latency, and every query filtered by
`available_at <= as_of` so point-in-time retrieval never leaks a passage that was not yet
public. Priorities in order: cost, efficiency, ease of use, ADK integration, Google Cloud
integration. Hosted profile: Cloud Run + Firestore + GCS; the local CLI must work with no
cloud. The lake seed ADR-C-007 says "pgvector on Supabase; dedicated vector DB only past a
measured threshold"; sobres is not Supabase-centric (0018 chose Firestore), so this ADR
records the divergence rather than picking silently.

## Decision drivers

- $0 at launch, a written trigger for the first paid tier.
- Mandatory `as_of` metadata filter; refuse queries against an index built with a
  different embedder.
- ADK reaches every non-Google store through one `FunctionTool`; "ADK-native" only
  distinguishes Vertex AI Search / RAG Engine, which cost idle money or hide chunking.
- No second database in the local profile (sobres storage rule).

## Options considered

Weights: cost 35, efficiency 20, ease 20, ADK 15, Google 10. Prices read 2026-09-20 and
must be re-checked at purchase (sources in the sobres ADR).

| Option | List cost at this scale | Cost | Eff. | Ease | ADK | GCP | Weighted |
|---|---|---|---|---|---|---|---|
| **Pinecone Serverless** | Starter $0 (2 GB, 2M write / 1M read units per month, 5 indexes); Standard $50/month minimum | 4 | 5 | 5 | 4 | 2 | **4.15** |
| Firestore vector search | reads billed as document reads, within free quota; 2,048-dim cap, KNN only, no hybrid/rerank | 5 | 4 | 3 | 4 | 5 | **4.25** |
| LanceDB on GCS | storage only (~$0.02/GB-month); open format, no vendor, no secret; single writer | 5 | 4 | 3 | 4 | 4 | 4.15 |
| sqlite-vec (local only) | $0 | 5 | 4 | 4 | 4 | 1 | 3.95 |
| Vertex AI RAG Engine | bundled, not verifiable per month; managed chunking | 2 | 4 | 4 | 5 | 5 | 3.65 |
| Qdrant Cloud free | free node; auto-suspends after a week idle | 4 | 4 | 4 | 4 | 2 | 3.70 |
| Cloud SQL / AlloyDB pgvector | ~$10–30/month idle; a second database | 3 | 4 | 3 | 4 | 4 | 3.45 |
| Vertex AI Vector Search | ~$65–100/month idle node minimum | 1 | 5 | 3 | 4 | 5 | 3.05 |
| Weaviate Cloud | from $45/month | 2 | 4 | 4 | 4 | 2 | 3.10 |
| OpenSearch Serverless | historic floor ~$175/month; off-stack | 1 | 4 | 3 | 3 | 1 | 2.50 |

Firestore edges Pinecone by a tenth on "no new vendor"; Pinecone wins ease and retrieval
features (namespaces, hybrid, rerank, purpose-built SDK). At this scale both are ~$0, so the
decision is ergonomics versus one more vendor and one more secret.

## Decision

1. **Pinecone Serverless** as the hosted retrieval adapter, matching the owner's lean:
   Starter ($0); move to Standard only when the corpus passes 2 GB or the backfill exceeds
   monthly write units, recorded as a decision. One index per embedding model; namespaces
   per environment; metadata `cik`, `form`, `fiscal_year`, `item`, `accession`,
   `available_at` (epoch seconds so `$lte` works), `embedder`. API key entered with
   `secrets set pinecone_api_key` (ADR-C-012), never stored locally in cloud mode.
2. **sqlite-vec** as the local adapter (ADR-L-006), so search works on a laptop with no
   cloud and the offline suite has a real index.
3. **Firestore vector search** (no-new-vendor) and **LanceDB on GCS** (open-format) as
   documented fallbacks, not built until there is a reason.
4. A `VectorIndex` protocol (`upsert`, `query(vector, k, filters, as_of)`,
   `delete_by_accession`, `stats`) with one conformance suite every adapter passes,
   including the point-in-time filter and the embedder-mismatch refusal.
5. **ADK integration through one `FunctionTool`** wrapping `VectorIndex.query` with
   `as_of` mandatory; revisit Vertex AI RAG Engine only if the agent becomes the primary
   surface.
6. Change scores stay in numpy over SQLite.

## Consequences

- New settings `vector_index` (`sqlite` default, `pinecone`, later `firestore` |
  `lancedb`), `pinecone_api_key` (secret), `pinecone_index`, region; doctor checks
  `provider:pinecone` (reachable, index exists, dimension matches the pinned embedder) and
  `extra:vectors` (sqlite-vec loadable).
- Risks: vendor pricing change (port + two fallbacks), dimension drift (refused by the
  conformance rule), Starter's five-index limit (one per embedder suffices).
- Relation to ADR-C-007: pgvector on Supabase remains the answer for a Supabase-centric
  app; this ADR applies when the operational store is Firestore or when retrieval
  ergonomics dominate. Decide per project and cite which applies.

## Portability

Local twin: ADR-L-006 (`sqlite-vec` inside the one SQLite file). The `VectorIndex` port and
the conformance suite are the boundary; a single-currency-style rule applies: a local run
fetches nothing from Pinecone and imports no Pinecone SDK.

## Follow-ups

- Re-check Pinecone, Firestore and Vertex prices at purchase; record the Standard trigger.
- Service catalog rows: Pinecone Serverless (Starter / Standard), Firestore vector search,
  LanceDB on GCS, with cost tiers at 0 / 100 / 10k users.
