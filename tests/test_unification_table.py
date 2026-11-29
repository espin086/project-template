"""The reconciliation table in change 0005 names files that really exist."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
CHANGE = REPO_ROOT / "openspec" / "changes" / "0005-one-template-every-surface"
WINNERS = {"this", "personal", "merge", "remove"}
ROW = re.compile(r"^\|\s*`(?P<file>[^`]+)`\s*\|\s*(?P<winner>\w+)\s*\|\s*(?P<task>[^|]+?)\s*\|")


def rows() -> list[tuple[str, str, str]]:
    text = (CHANGE / "unification.md").read_text()
    return [
        (m["file"], m["winner"], m["task"]) for line in text.splitlines() if (m := ROW.match(line))
    ]


def ticked(task: str) -> bool:
    tasks = (CHANGE / "tasks.md").read_text()
    return re.search(rf"^- \[x\] \*\*{re.escape(task)}\.", tasks, re.MULTILINE) is not None


def test_table_is_not_empty_and_uses_known_winners() -> None:
    found = rows()
    assert len(found) > 40
    assert {winner for _, winner, _ in found} <= WINNERS


def test_every_listed_file_exists_on_the_winning_side() -> None:
    missing: list[str] = []
    for file, winner, task in rows():
        if winner in {"this", "merge"} and not (REPO_ROOT / file).exists():
            missing.append(f"{file} (winner {winner}) is not in this repository")
        if winner == "personal" and ticked(task) and not (REPO_ROOT / file).exists():
            missing.append(f"{file} was not ported although task {task} is ticked")
    assert not missing, "\n".join(missing)


@pytest.mark.parametrize("winner", ["remove", "personal"])
def test_ported_or_removed_rows_name_their_task(winner: str) -> None:
    for file, w, task in rows():
        if w == winner:
            assert re.fullmatch(r"[A-H]\d", task), f"{file} needs a task id, got {task!r}"
