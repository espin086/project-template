# Context lake first

`context-lake/` (git submodule) is the design memory for every AISL project: decisions,
rules, templates, prior art. Before deciding anything about architecture, naming, data,
security, or process: read `context-lake/README.md`, follow only the links that match the
task, and cite the page path in your reasoning and in the PR body. If the lake has no answer,
decide, then write the decision back to the lake in a separate PR against the lake repo
(`git -C context-lake switch -c ...`) and bump the submodule pointer here.
Never paste lake pages wholesale into prompts or files; link them.

If the lake is unavailable, use local docs/specs and disclose that limit. Never auto-fetch
private context during builds or reviews; do not claim conformance to unread pages.
