# Lake-ready decision drafts (staged, not lake pages)

These files are written in the context lake's canonical document model
(`context-lake/openspec/project.md` → "Document model"; required ADR headings Context /
Decision drivers / Options considered / Decision / Consequences / Portability / Follow-ups)
so they can be moved into `context-lake/context/30-adr/{local,cloud}/` by a separate PR
against the lake, as `.claude/rules/context-lake-first.md` requires. They are **not** lake
pages yet and claim no conformance. This PR was scoped to the template repository only.

| Draft | Lifts | Relates to lake seed | Note for the lake PR |
|---|---|---|---|
| `ADR-L-013-settings-and-doctor.md` | sobres `settings.py`, `doctor.py`, 0001/0014; template change 0003 | ADR-L-013 (seeded, unwritten) | Fills the seed |
| `ADR-C-001-cloud-target.md` | template change 0004 | ADR-C-001 (seed says AWS only when a client requires it) | **Divergence logged, not silently picked**: AWS becomes a supported second target behind one port |
| `ADR-C-011-infrastructure-as-code.md` | sobres 0018 `hosting.md` "Terraform layout and practices" | ADR-C-011 (seeded) | Fills the seed; adds the AWS state backend twin |
| `ADR-C-012-secrets-in-cloud-mode.md` | sobres 0018 OH14–OH16, `credentials-and-integration.md` | ADR-C-012 (seeded) | Fills the seed |
| `ADR-C-022-hosted-vector-store-retrieval.md` | sobres `docs/adr/0002-vector-store-for-filings-retrieval.md` | ADR-C-007 (seed: pgvector on Supabase), ADR-L-006 | **Divergence logged**: Pinecone Serverless for a Firestore-hosted app with sqlite-vec local twin; pgvector stays the answer when the app is Supabase-centric |
| `ADR-C-023-managed-authentication.md` | sobres `docs/adr/0001-managed-authentication.md` | ADR-C-005 (seed: Firebase Auth / Identity Platform when fully GCP) | Confirms the seed with sobres' research and adds passwordless email links |

Landing conditions for the lake PR: ids `ADR-C-022`/`023` are the next free after the
seeded 001–021; `relates_to` ids must exist in the lake before `lake validate` passes, so the
drafts land with or after lake changes 0002/0003 or drop the unresolved references; every
`status` is `proposed`; no value of any secret appears (only names). The sobres originals
stay in `sobres/docs/adr/` as the project-local record.
