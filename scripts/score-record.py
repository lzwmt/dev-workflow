#!/usr/bin/env python3
"""Append one score row to the dev-workflow ledger. Standard library only."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

INT_FIELDS = (
    ("spec_rounds", "--spec-rounds"),
    ("impl_rounds", "--impl-rounds"),
    ("blockers_total", "--blockers-total"),
    ("rework_rounds", "--rework-rounds"),
)
INT_TEXT = re.compile(r"[0-9]+")
NUMBER_TEXT = re.compile(r"[0-9]+(\.[0-9]+)?")


def default_ledger() -> Path:
    return Path.home() / ".devflow-scores" / "scores.jsonl"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Append one score row")
    parser.add_argument("--slug", required=True)
    parser.add_argument("--issue", required=True)
    parser.add_argument("--date", required=True)
    parser.add_argument("--executor", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--spec-rounds", required=True)
    parser.add_argument("--impl-rounds", required=True)
    parser.add_argument("--blockers-total", required=True)
    parser.add_argument("--rework-rounds", required=True)
    parser.add_argument("--duration-min", required=True)
    parser.add_argument("--merged", required=True, choices=("true", "false"))
    parser.add_argument("--merge-sha")
    parser.add_argument("--notes")
    parser.add_argument("--benchmark")
    parser.add_argument("--ledger", type=Path, default=None)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)

    try:
        row = build_row(args)
    except ValueError as exc:
        print("FAIL {0}".format(exc))
        return 1

    ledger = args.ledger if args.ledger is not None else default_ledger()
    try:
        existing, invalid_lines = load_rows(ledger)
    except OSError as exc:
        print("FAIL ledger: {0}".format(exc))
        return 1
    if invalid_lines:
        print("WARN invalid_lines={0}".format(invalid_lines))

    duplicate = any(item.get("slug") == row["slug"] and item.get("issue") == row["issue"] for item in existing)
    if duplicate and not args.force:
        print("FAIL 已存在 slug={0} issue={1}".format(row["slug"], row["issue"]))
        return 1
    if duplicate and args.force:
        row["supersedes"] = True

    try:
        append_row(ledger, row)
    except OSError as exc:
        print("FAIL ledger: {0}".format(exc))
        return 1
    return 0


def build_row(args: argparse.Namespace) -> dict:
    for label in ("slug", "issue", "date", "model"):
        if not isinstance(getattr(args, label), str) or getattr(args, label) == "":
            raise ValueError("{0} must be a non-empty string".format(label))
    if not args.executor.strip():
        raise ValueError("executor must be non-empty")

    numbers = {}
    raw_numbers = {
        "spec_rounds": args.spec_rounds,
        "impl_rounds": args.impl_rounds,
        "blockers_total": args.blockers_total,
        "rework_rounds": args.rework_rounds,
    }
    for key, _flag in INT_FIELDS:
        text = raw_numbers[key]
        if INT_TEXT.fullmatch(text) is None:
            raise ValueError("{0} must be a non-negative integer".format(key))
        numbers[key] = int(text)

    if NUMBER_TEXT.fullmatch(args.duration_min) is None:
        raise ValueError("duration_min must be a non-negative number")
    if "." in args.duration_min:
        duration = float(args.duration_min)
    else:
        duration = int(args.duration_min)

    merged = args.merged == "true"
    merge_sha = args.merge_sha
    if merged:
        if not isinstance(merge_sha, str) or merge_sha.strip() == "":
            raise ValueError("merged true requires --merge-sha")
        stored_sha = merge_sha
    else:
        stored_sha = None

    return {
        "slug": args.slug,
        "issue": args.issue,
        "date": args.date,
        "executor": args.executor,
        "model": args.model,
        "spec_rounds": numbers["spec_rounds"],
        "impl_rounds": numbers["impl_rounds"],
        "blockers_total": numbers["blockers_total"],
        "rework_rounds": numbers["rework_rounds"],
        "duration_min": duration,
        "merged": merged,
        "merge_sha": stored_sha,
        "notes": args.notes,
        "benchmark": args.benchmark,
    }


def load_rows(path: Path) -> tuple[list[dict], int]:
    rows: list[dict] = []
    invalid = 0
    if not path.exists():
        return rows, invalid
    if not path.is_file():
        raise OSError("ledger is not a file")
    text = path.read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.strip() == "":
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            invalid += 1
            continue
        if not _valid(row):
            invalid += 1
            continue
        rows.append(row)
    return rows, invalid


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


def append_row(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(row, ensure_ascii=False, sort_keys=False)
    prefix = ""
    if path.is_file() and path.stat().st_size > 0:
        with path.open("rb") as handle:
            handle.seek(-1, os.SEEK_END)
            if handle.read(1) != b"\n":
                prefix = "\n"
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(prefix + line + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
