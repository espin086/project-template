---
name: ship
description: Take the current branch from working tree to an open pull request that passes the gates. Runs make check, updates CHANGELOG, pushes, opens the PR with the template.
allowed-tools: Read, Edit, Bash(make:*), Bash(git:*), Bash(gh pr:*), Bash(openspec:*)
---
# /ship

1. Refuse on `main`. Confirm an active change under `openspec/changes/` covers this work,
   or that the PR will carry `skip-openspec` with a reason.
2. `make check`. Fix until green. `openspec validate --all`.
3. `CHANGELOG.md` `[Unreleased]` has a line per user-visible change. `tasks.md` boxes ticked.
4. Commit (Conventional Commits), `git push -u origin <branch>`.
5. `gh pr create --fill` then edit the body to the template: What, OpenSpec change (folder
   link), Context lake pages read, checklist. Title `type(scope): summary`.
6. `gh pr checks --watch`. Report the URL and any red check. Do not merge.
