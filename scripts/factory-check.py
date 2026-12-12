#!/usr/bin/env python3
"""Validate factory.yaml. Depends only on the standard library and PyYAML.

Script paths are resolved next to this file (scripts/), not next to the
YAML being checked, so a copy of factory.yaml under /tmp still resolves.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("FAIL missing pyyaml")
    raise SystemExit(1)

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parent

REQUIRED_FIELDS = [
    "slug",
    "issue",
    "date",
    "executor",
    "model",
    "spec_rounds",
    "impl_rounds",
    "blockers_total",
    "rework_rounds",
    "duration_min",
    "merged",
]
OPTIONAL_FIELDS = ["merge_sha", "notes", "benchmark", "supersedes"]
TOP_KEYS = {
    "name",
    "schemaVersion",
    "workers",
    "secrets",
    "triggers",
    "stages",
    "scoring",
}
WORKER_IDS = {
    "coordinator",
    "executor",
    "reviewer",
}
WORKER_KEYS = ("id", "role", "model", "limits")
TRIGGER_KEYS = ("name", "kind", "delivery")
STAGE_KEYS = ("id", "name", "inputs", "outputs", "gate", "script", "next")
SCORING_KEYS = ("ledger_path", "required_fields", "optional_fields")
SCRIPT_LITERALS = {"owner", "manual"}
SECRET_NAME = re.compile(r"^[A-Z][A-Z0-9_]{0,63}$")


def main(argv: list[str]) -> int:
    if len(argv) > 2:
        print("FAIL unexpected arguments")
        return 1
    path = Path(argv[1]) if len(argv) == 2 else ROOT / "factory.yaml"
    if not path.is_file():
        print("FAIL file not found: {0}".format(path))
        return 1
    try:
        text = path.read_text(encoding="utf-8")
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        print("FAIL yaml parse: {0}".format(exc))
        return 1
    failures = collect(data)
    if failures:
        for item in failures:
            print("FAIL {0}".format(item))
        return 1
    print("FACTORY_CHECK_OK")
    return 0


def collect(data: object) -> list[str]:
    failures: list[str] = []

    def fail(message: str) -> None:
        failures.append(message)

    if not isinstance(data, dict):
        fail("document must be a map")
        return failures

    extra = sorted(set(data) - TOP_KEYS)
    missing = sorted(TOP_KEYS - set(data))
    for key in extra:
        fail("unknown top-level key: {0}".format(key))
    for key in missing:
        fail("missing top-level key: {0}".format(key))

    if "name" in data and not _nonempty_str(data.get("name")):
        fail("name must be a non-empty string")
    if "schemaVersion" in data and data.get("schemaVersion") != "1":
        fail('schemaVersion must be "1"')

    _workers(data.get("workers"), fail)
    _secrets(data.get("secrets"), fail)
    _triggers(data.get("triggers"), fail)
    _stages(data.get("stages"), fail)
    _scoring(data.get("scoring"), fail)
    return failures


def _workers(value: object, fail) -> None:
    if not isinstance(value, list):
        fail("workers must be a list")
        return
    seen: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            fail("workers[{0}] must be a map".format(index))
            continue
        _exact_keys(item, WORKER_KEYS, "workers[{0}]".format(index), fail)
        for key in WORKER_KEYS:
            if key in item and not _nonempty_str(item.get(key)):
                fail("workers[{0}].{1} must be a non-empty string".format(index, key))
        worker_id = item.get("id")
        if _nonempty_str(worker_id):
            seen.append(worker_id)
    if len(seen) != len(set(seen)):
        fail("worker id is not unique")
    if not WORKER_IDS.issubset(set(seen)):
        fail("workers missing a required id")


def _secrets(value: object, fail) -> None:
    if not isinstance(value, list):
        fail("secrets must be a list")
        return
    for index, item in enumerate(value):
        if not isinstance(item, str):
            fail("secrets[{0}] must be a string".format(index))
            continue
        suspected = any(char.islower() for char in item) or "=" in item or len(item) > 64
        if suspected or SECRET_NAME.fullmatch(item) is None:
            if suspected:
                fail("secrets[{0}] looks like a value".format(index))
            else:
                fail("secrets[{0}] is not a secret name".format(index))


def _triggers(value: object, fail) -> None:
    if not isinstance(value, list):
        fail("triggers must be a list")
        return
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            fail("triggers[{0}] must be a map".format(index))
            continue
        label = "triggers[{0}]".format(index)
        _exact_keys(item, TRIGGER_KEYS, label, fail)
        for key in TRIGGER_KEYS:
            if key in item and not _nonempty_str(item.get(key)):
                fail("{0}.{1} must be a non-empty string".format(label, key))


def _stages(value: object, fail) -> None:
    if not isinstance(value, list):
        fail("stages must be a list")
        return
    if len(value) != 14:
        fail("stages must contain exactly 14 gates, found {0}".format(len(value)))
    ids: list[str] = []
    by_id: dict[str, dict] = {}
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            fail("stages[{0}] must be a map".format(index))
            continue
        label = "stages[{0}]".format(index)
        _exact_keys(item, STAGE_KEYS, label, fail)
        for key in ("id", "name", "inputs", "outputs", "gate", "next"):
            if key in item and not _nonempty_str(item.get(key)):
                fail("{0}.{1} must be a non-empty string".format(label, key))
        stage_id = item.get("id")
        if _nonempty_str(stage_id):
            if stage_id == "end":
                fail("{0}.id must not be end".format(label))
            elif stage_id in by_id:
                fail("duplicate stage id: {0}".format(stage_id))
            else:
                ids.append(stage_id)
                by_id[stage_id] = item
        _script(item.get("script"), label, fail)
    if not ids or ids[0] != "grill":
        fail("first stage id must be grill")
    if "grill" not in by_id:
        return
    current = "grill"
    visited: list[str] = []
    for _ in range(14):
        if current not in by_id:
            fail("next points to missing id: {0}".format(current))
            return
        if current in visited:
            fail("stage cycle at {0}".format(current))
            return
        visited.append(current)
        nxt = by_id[current].get("next")
        if not _nonempty_str(nxt):
            fail("stage {0} next is empty".format(current))
            return
        current = nxt
    if current != "end":
        fail("chain ended at {0}, want end".format(current))
    if set(visited) != set(by_id):
        fail("chain did not visit every stage")


def _script(name: object, label: str, fail) -> None:
    if not isinstance(name, str) or name == "":
        fail("{0}.script must be a non-empty string".format(label))
        return
    if name in SCRIPT_LITERALS:
        return
    if "/" in name or "\\" in name or name in {".", ".."}:
        fail("{0}.script must be a script filename or owner/manual".format(label))
        return
    if not (SCRIPTS_DIR / name).is_file():
        fail("{0}.script not found: {1}".format(label, name))


def _scoring(value: object, fail) -> None:
    if not isinstance(value, dict):
        fail("scoring must be a map")
        return
    _exact_keys(value, SCORING_KEYS, "scoring", fail)
    if "ledger_path" in value and not _nonempty_str(value.get("ledger_path")):
        fail("scoring.ledger_path must be a non-empty string")
    if "required_fields" in value and value.get("required_fields") != REQUIRED_FIELDS:
        fail("scoring.required_fields does not match the score fields")
    if "optional_fields" in value and value.get("optional_fields") != OPTIONAL_FIELDS:
        fail("scoring.optional_fields does not match the score fields")


def _exact_keys(item: dict, keys: tuple[str, ...], label: str, fail) -> None:
    extra = sorted(set(item) - set(keys))
    missing = sorted(set(keys) - set(item))
    for key in extra:
        fail("{0} unknown key: {1}".format(label, key))
    for key in missing:
        fail("{0} missing key: {1}".format(label, key))


def _nonempty_str(value: object) -> bool:
    return isinstance(value, str) and value != ""


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
