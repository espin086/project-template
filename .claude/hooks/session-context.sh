#!/usr/bin/env bash
# SessionStart: inject the smallest useful orientation. Index only, never page bodies.
set -u
root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$root" || exit 0
branch="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo '?')"
active=""
if [ -d openspec/changes ]; then
  active="$(ls -1 openspec/changes 2>/dev/null | grep -v '^archive$' | tr '\n' ' ')"
fi
lake_state="missing (run: git submodule update --init)"
if [ -f context-lake/README.md ]; then
  lake_state="context-lake/README.md ($(git -C context-lake rev-parse --short HEAD 2>/dev/null))"
elif [ -d context-lake ]; then
  lake_state="present but no README.md index"
fi
cat <<MSG
[project-template harness] branch=${branch}. Active OpenSpec changes: ${active:-none}.
Context lake index: ${lake_state}. Read the index first; open only the pages a task needs.
Procedures are skills: /lake /propose /ship /review-pr /release. Hard rules: CLAUDE.md.
MSG
exit 0
