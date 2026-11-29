"""Rename the template package after `Use this template`.

    python scripts/rename.py my-project [--owner github-login]

Replaces `project-template` / `project_template` / `ProjectTemplate` /
`espin086/project-template` across tracked files and moves `src/project_template/`. That covers
the distribution, extras, console script, image, formula class and MCP server name.
`--owner` also replaces the template's GitHub owner (`espin086`) in CODEOWNERS, URLs and badges.
Idempotent; run once.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_OWNER = "espin086"
SKIP = ("context-lake/", ".git/", "scripts/rename.py")


def main() -> int:
    args = sys.argv[1:]
    owner = None
    if len(args) == 3 and args[1] == "--owner":
        owner = args[2]
        args = args[:1]
    if len(args) != 1 or (
        owner is not None and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", owner)
    ):
        print(__doc__)
        return 2
    dist = args[0].lower()
    if not re.fullmatch(r"[a-z][a-z0-9-]*", dist):
        print("name must be lowercase kebab-case")
        return 2
    pkg = dist.replace("-", "_")
    klass = "".join(part.capitalize() for part in dist.split("-"))
    files = subprocess.run(
        ["git", "ls-files"],  # noqa: S607
        check=True,
        capture_output=True,
        text=True,
        cwd=ROOT,
    ).stdout.splitlines()
    changed = 0
    for rel in files:
        if rel.startswith(SKIP) or not (ROOT / rel).is_file():
            continue
        path = ROOT / rel
        try:
            text = path.read_text()
        except UnicodeDecodeError:
            continue
        new = (
            text.replace("ProjectTemplate", klass)
            .replace("project_template", pkg)
            .replace("project-template", dist)
        )
        if owner:
            new = new.replace(TEMPLATE_OWNER, owner)
        if new != text:
            path.write_text(new)
            changed += 1
    src = ROOT / "src" / "project_template"
    if src.exists():
        src.rename(ROOT / "src" / pkg)
    print(f"renamed to {dist} ({pkg}); {changed} files edited. Review `git diff`, then commit.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
