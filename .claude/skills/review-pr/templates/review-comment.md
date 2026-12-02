# Review comment template

Reader: the author deciding what to change, and the maintainer deciding whether it blocks merge.
Used for a review of someone else's pull request and for findings in a self-review.

## The review body

```
VERDICT: PASS | WARN | BLOCK

<The call in one or two sentences: the verdict and the main reason. Not a list of files.>

Reviewed commit: <sha>. Scope: <whole diff against main, or what was left out and why>.
Issue: #<n> <title>, <k> of <m> acceptance criteria met. Plan: openspec/changes/<slug>/.

Must fix: <count>   Should fix: <count>   Consider: <count>
Not checked: <what could not be checked, and why>
```

BLOCK when any Must fix finding is open. WARN when only Should fix findings are. PASS otherwise.

## One finding

```
**[Must fix | Should fix | Consider] <the problem and its consequence in one line>**

At <path:line on the reviewed commit>, <concrete trigger> causes <observed behaviour>.
<Who is affected, and the evidence or the smallest reproduction.>

**Requested change:** <the smallest correct fix, or the decision needed>
**Validation:** <how to show the fix works; the real test result when there is one>
(spec: openspec/changes/<slug>/... | lake: context-lake/<page>, when one applies)
```

The one-line form for CI comments and the reviewer agent:
`path:line: severity: problem. fix.`

## Severities

- **Must fix.** A demonstrated correctness, security or required-process failure: a scenario
  with no test, a secret in the diff, `core/` importing I/O, a PR that closes no issue.
- **Should fix.** A material improvement. It can be deferred when the author says why.
- **Consider.** Optional. Never blocks.

## Before posting

- Every finding names a line that is in the current diff. Broader points go in the body.
- A question is labelled as a question, not written as a finding.
- No finding rests on preference alone, and none repeats what Ruff or mypy already reports.
- One review submission where possible. Drafting a review is not posting it.
