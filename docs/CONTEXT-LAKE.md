# Shared context setup

This template connects to the private `AI-Solutions-Lab-LLC/context-lake`
repository through the `context-lake/` Git submodule. The parent tracks an
exact commit; it does not follow a moving branch on install or build.

The initial pin is `de42bd55f7b2268443fa4e46c13e74f99bdab144`, containing the
requested [CLI/FastAPI review package](https://github.com/AI-Solutions-Lab-LLC/context-lake/blob/de42bd55f7b2268443fa4e46c13e74f99bdab144/docs/proposals/python-cli-template/README.md).
It includes the template blueprint, source audit, database adapter ADRs, and
the path from an open-source CLI to Docker and enterprise hosting.
The review is proposed, not a claim that those features are implemented here.
The pin now also carries the lake's change 0010: the first six canonical ADRs under
`context/30-adr/` (ADR-L-013, ADR-C-001, ADR-C-011, ADR-C-012, ADR-C-022, ADR-C-023),
which template changes 0003 and 0004 cite. Note that the lake repository's default branch
is not named `main`; check `git -C context-lake remote show origin` before assuming it.

## Authorized maintainer setup

Use existing GitHub access to the private repository; no token belongs in a URL
or tracked config. From the template's root:

```bash
git submodule update --init -- context-lake
git submodule status -- context-lake
```

Start with `context-lake/README.md`, then follow its template-review link.
For local-file navigation, the review is at
`context-lake/docs/proposals/python-cli-template/README.md`.

The submodule is separate from the template source, so a plain clone can leave
it uninitialized. A generated GitHub template must retain both `.gitmodules`
and the mode-160000 gitlink; check `git ls-files --stage context-lake` before
assuming initialization succeeded. If generation omits the gitlink, a maintainer
must add the confirmed remote and restore the reviewed pin on a setup branch.

## Without lake access

Skip initialization. The installed CLI, package build, unit tests, and normal
CI do not need private context. Use `README.md`, `CONTRIBUTING.md`,
`openspec/project.md`, and the active OpenSpec change as the local contract.
Automated review must report unavailable lake conformance rather than trying
to fetch private files or claiming it checked them. Existing optional AI review
still needs its separately configured AI credentials.

Core logic remains pure; commands are thin adapters. User-visible changes get
spec scenarios and tests, plus a changelog entry. The additional FastAPI,
database-port, and enterprise architecture is a review blueprint until adopted.

Never include private lake prose, local databases, embeddings, or credentials
in package artifacts, images, or public review comments. Existing packaging
and Docker exclusions cover `context-lake/`.

## Update or restore the pin

Publish and review the lake change first. On a template feature branch, fetch
the lake remote and check out the intended full commit, then stage only the
gitlink and describe the affected decisions in the PR. Do not use automatic
`git submodule update --remote` in setup or CI.

To restore a prior version, revert the template pin change and run
`git submodule update --init -- context-lake`. Preserve referenced lake commits
and avoid rewriting their history.

The initial review lives on `docs/python-cli-template-context` in the lake
until its PR merges. Keep that commit reachable. This integration is stacked
on the template's foundation PR; both changes must land before the complete
template can be generated from `main`.
