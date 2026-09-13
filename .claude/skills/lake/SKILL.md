---
name: lake
description: Look something up in the context lake (design decisions, rules, templates, prior art) and cite the page. Use before any architecture, naming, data, security, or process decision.
allowed-tools: Read, Grep, Glob, Bash(git -C context-lake:*)
---
# /lake <question>

1. If `context-lake/README.md` is missing: `git submodule update --init` and retry.
2. Read `context-lake/README.md` only. It is the index.
3. Follow at most three links that match the question. Grep the lake for a distinctive
   word only if the index gives nothing (`grep -rli --include='*.md' <word> context-lake`).
4. Answer with the decision and the page path(s). If the lake is silent, say so and propose
   what to write back (see `.claude/rules/context-lake-first.md`).
