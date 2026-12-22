"""Command-line entry point for the dry-run gNMI config differ."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .diff import Change, diff_configs

try:
    import yaml
except ImportError:  # pragma: no cover - optional dependency
    yaml = None


def load_config(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in {".yaml", ".yml"}:
        if yaml is None:
            raise SystemExit("PyYAML is required for YAML snapshots: pip install pyyaml")
        data = yaml.safe_load(text)
    else:
        data = json.loads(text)
    if not isinstance(data, dict):
        raise SystemExit(f"{path}: expected a mapping at the top level")
    return data


def format_change(change: Change) -> str:
    if change.op == "update":
        return f"~ {change.path}: {change.old!r} -> {change.new!r}"
    if change.op == "add":
        return f"+ {change.path}: {change.new!r}"
    return f"- {change.path}: {change.old!r}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gnmi-diff",
        description="Compare two gNMI config snapshots and plan changes without pushing.",
    )
    parser.add_argument("current", type=Path, help="current device config (JSON or YAML)")
    parser.add_argument("desired", type=Path, help="desired device config (JSON or YAML)")
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="show the plan without pushing (always on)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    changes = diff_configs(load_config(args.current), load_config(args.desired))
    if args.json:
        payload = {"dry_run": True, "changes": [change.to_dict() for change in changes]}
        print(json.dumps(payload, indent=2))
    elif not changes:
        print("no changes")
    else:
        print(f"{len(changes)} change(s) (dry-run):")
        for change in changes:
            print(format_change(change))
    return 2 if changes else 0


if __name__ == "__main__":
    sys.exit(main())
