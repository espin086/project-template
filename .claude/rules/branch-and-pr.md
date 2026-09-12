# Branch, then pull request. Never commit to main.

1. `git switch main && git pull` then `git switch -c <type>/<slug>` (feat, fix, chore, docs,
   refactor, test, ci, spec, release).
2. Conventional-commit messages: `type(scope): summary`.
3. `git push -u origin <branch>`; `gh pr create` using `.github/pull_request_template.md`.
4. Stop there. Wait for `All checks passed`, `PR gates` and the two Claude reviews. Fix
   findings, then squash-merge. No force push, no direct push to `main` (denied in settings).
