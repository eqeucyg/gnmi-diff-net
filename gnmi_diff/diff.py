"""Key-path diffing for gNMI-style JSON/YAML configuration snapshots."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterator

MISSING = object()
_METADATA_KEYS = {"timestamp", "source", "generated_at"}


@dataclass(frozen=True)
class Change:
    """One add, remove, or update action at a config leaf path."""

    op: str
    path: str
    old: Any = None
    new: Any = None

    def to_dict(self) -> dict[str, Any]:
        return {"op": self.op, "path": self.path, "old": self.old, "new": self.new}


def _leaf_paths(node: Any, prefix: str = "") -> Iterator[tuple[str, Any]]:
    if isinstance(node, dict):
        for key, value in node.items():
            if not prefix and key in _METADATA_KEYS:
                continue
            path = f"{prefix}/{key}" if prefix else f"/{key}"
            yield from _leaf_paths(value, path)
    elif isinstance(node, list):
        if not node:
            yield prefix, []
        for index, item in enumerate(node):
            yield from _leaf_paths(item, f"{prefix}[{index}]")
    else:
        yield prefix, node


def flatten(config: dict[str, Any]) -> dict[str, Any]:
    """Flatten a config tree into gNMI-like leaf paths."""
    return dict(_leaf_paths(config))


def diff_configs(current: dict[str, Any], desired: dict[str, Any]) -> list[Change]:
    """Return the add/remove/update changes that turn current into desired."""
    before = flatten(current)
    after = flatten(desired)
    changes: list[Change] = []
    for path in sorted(before.keys() | after.keys()):
        old = before.get(path, MISSING)
        new = after.get(path, MISSING)
        if old is MISSING:
            changes.append(Change("add", path, None, new))
        elif new is MISSING:
            changes.append(Change("remove", path, old, None))
        elif old != new:
            changes.append(Change("update", path, old, new))
    return changes
