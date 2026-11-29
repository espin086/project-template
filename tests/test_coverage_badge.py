"""scripts/coverage_badge.py turns a coverage report into Shields endpoint JSON."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "coverage_badge.py"
spec = importlib.util.spec_from_file_location("coverage_badge", SCRIPT)
assert spec and spec.loader
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_known_report_gives_known_percentage(tmp_path: Path) -> None:
    report = tmp_path / "coverage.xml"
    report.write_text(
        '<coverage lines-covered="90" lines-valid="100" branches-covered="20" branches-valid="30">'
        "</coverage>"
    )
    # 110 of 130 is 84.6 percent: rounded down, never up.
    assert mod.percentage(report) == 84
    assert mod.endpoint(84) == {
        "schemaVersion": 1,
        "label": "coverage",
        "message": "84%",
        "color": "green",
    }


def test_empty_report_is_an_error(tmp_path: Path) -> None:
    report = tmp_path / "coverage.xml"
    report.write_text('<coverage lines-valid="0"></coverage>')
    with pytest.raises(ValueError, match="no measurable"):
        mod.percentage(report)


@pytest.mark.parametrize(
    ("percent", "name"),
    [
        (100, "brightgreen"),
        (90, "brightgreen"),
        (89, "green"),
        (80, "green"),
        (79, "yellowgreen"),
        (70, "yellowgreen"),
        (69, "yellow"),
        (60, "yellow"),
        (59, "orange"),
        (50, "orange"),
        (49, "red"),
        (0, "red"),
    ],
)
def test_color_thresholds(percent: int, name: str) -> None:
    assert mod.color(percent) == name
