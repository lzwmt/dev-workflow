#!/usr/bin/env python3
"""Summarize the dev-workflow score ledger. Standard library only."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def default_ledger() -> Path:
    return Path.home() / ".devflow-scores" / "scores.jsonl"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize the score ledger")
    parser.add_argument("--ledger", type=Path, default=None)
    args = parser.parse_args(argv)
    ledger = args.ledger if args.ledger is not None else default_ledger()
    if not ledger.exists():
        print("NO_DATA")
        return 0
    if not ledger.is_file():
        print("FAIL ledger is not a file")
        return 1
    try:
        text = ledger.read_text(encoding="utf-8")
    except OSError as exc:
        print("FAIL ledger: {0}".format(exc))
        return 1

    parsed, invalid_lines = load_rows(text)
    latest: dict[tuple[str, str], dict] = {}
    order: list[tuple[str, str]] = []
    for row in parsed:
        key = (row["slug"], row["issue"])
        if key not in latest:
            order.append(key)
        latest[key] = row

    rows = [latest[key] for key in order]
    if invalid_lines:
        print("WARN invalid_lines={0}".format(invalid_lines))
    if not rows:
        print("NO_DATA")
        return 0

    print("总单数 {0}".format(len(rows)))
    print("一次通过率 {0}".format(_pct(_first_pass(rows), len(rows))))
    print("平均 spec_rounds {0}".format(_avg(rows, "spec_rounds")))
    print("平均 impl_rounds {0}".format(_avg(rows, "impl_rounds")))
    _section("executor", rows, lambda row: row["executor"])
    _section("model", rows, lambda row: row["model"])
    _section(
        "benchmark",
        [row for row in rows if isinstance(row.get("benchmark"), str) and row["benchmark"] != ""],
        lambda row: row["benchmark"],
    )
    return 0


def _section(title: str, rows: list[dict], key_of) -> None:
    print("[{0}]".format(title))
    grouped: dict[str, list[dict]] = {}
    for row in rows:
        grouped.setdefault(key_of(row), []).append(row)
    for name in sorted(grouped):
        group = grouped[name]
        print(
            "{0} 单数={1} 一次通过率={2} 平均 impl_rounds={3}".format(
                name,
                len(group),
                _pct(_first_pass(group), len(group)),
                _avg(group, "impl_rounds"),
            )
        )


def load_rows(text: str) -> tuple[list[dict], int]:
    rows: list[dict] = []
    invalid_lines = 0
    for line in text.splitlines():
        if line.strip() == "":
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            invalid_lines += 1
            continue
        if not _valid(row):
            invalid_lines += 1
            continue
        rows.append(row)
    return rows, invalid_lines


def _valid(row: object) -> bool:
    if not isinstance(row, dict):
        return False
    for key in ("slug", "issue", "date", "executor", "model"):
        value = row.get(key)
        if not isinstance(value, str) or value == "":
            return False
    for key in ("spec_rounds", "impl_rounds", "blockers_total", "rework_rounds"):
        value = row.get(key)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            return False
    duration = row.get("duration_min")
    if isinstance(duration, bool) or not isinstance(duration, (int, float)) or duration < 0:
        return False
    if not isinstance(row.get("merged"), bool):
        return False
    return True


def _first_pass(rows: list[dict]) -> int:
    return sum(1 for row in rows if row["impl_rounds"] <= 1 and row["rework_rounds"] == 0)


def _pct(part: int, whole: int) -> str:
    if whole == 0:
        return "0%"
    scaled = part * 100
    if scaled % whole == 0:
        return "{0}%".format(scaled // whole)
    return "{0:.2f}%".format(part * 100 / whole)


def _avg(rows: list[dict], key: str) -> str:
    total = sum(row[key] for row in rows)
    count = len(rows)
    if total % count == 0:
        return str(total // count)
    tenths = total * 10
    if tenths % count == 0:
        return "{0:.1f}".format(tenths // count / 10)
    return "{0:.4f}".format(total / count).rstrip("0").rstrip(".")


if __name__ == "__main__":
    raise SystemExit(main())
