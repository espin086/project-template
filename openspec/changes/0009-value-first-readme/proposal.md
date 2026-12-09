---
change: 0009-value-first-readme
milestone: template v0.3.0
depends_on: [0005-one-template-every-surface]
status: implemented
issue: https://github.com/espin086/project-template/issues/56
---

# 0009: Every README leads with the value the project adds

Closes #56. The maintainer asked for the standard and the rewrite in one session, so the plan and the
change land in one pull request (`.claude/rules/one-pr-per-spec.md`).

## Why

A visitor (a hiring manager, a product lead, a possible user) decides from the first screen whether a
project is worth their time. The template's README, and every README copied from it, opened with setup
commands and tooling, so the value of the project was easy to miss.

## What Changes

- `docs/README-STANDARD.md`: the section order (why it matters, what you can do with it, see it in
  action, get started, how it works, status and roadmap, for developers), the writing rules, the house
  palette, the banner and a skeleton.
- `README.md` rewritten to the standard. No content is removed: setup and internals move under
  "Get started", "How it works" and "For developers".
- `tests/test_readme.py`: the first screen has no commands, and the sections appear in the standard's
  order.

## Impact

Docs and one test file. Projects built from the template receive `docs/README-STANDARD.md` through the
weekly sync; their own README stays theirs (`.templatesyncignore`).
