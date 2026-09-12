# Security

Report a vulnerability by email to jj.espinoza.la@gmail.com. Do not open a public issue.
Expect an acknowledgement within 72 hours.

## What the repo enforces on every PR

- `pip-audit --strict` over the resolved dependency tree
- `ruff --select S` (bandit rules) over `src/`
- Trivy scan of the built image, CRITICAL and HIGH block
- CodeQL `security-and-quality` on push, PR, and weekly
- `gitleaks` and `detect-private-key` in pre-commit
- Dependabot weekly for pip and GitHub Actions
- The image runs as a non-root user; the sdist excludes `context-lake/` and `.claude/`
- Claude PR review checks secrets handling, input validation and dependency changes
