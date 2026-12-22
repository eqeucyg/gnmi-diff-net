"""Build inverse rollback plans for reviewed config changes."""

from __future__ import annotations

from typing import Any, Iterable

from .diff import Change, diff_configs


def invert(change: Change) -> Change:
    """Return the single change that undoes ``change``."""
    if change.op == "add":
        return Change("remove", change.path, change.new, None)
    if change.op == "remove":
        return Change("add", change.path, None, change.old)
    return Change("update", change.path, change.new, change.old)


def rollback_plan(changes: Iterable[Change]) -> list[Change]:
    """Return inverse changes in reverse order (last change undone first)."""
    return [invert(change) for change in reversed(list(changes))]


def rollback_from_snapshots(
    current: dict[str, Any], desired: dict[str, Any]
) -> list[Change]:
    """Compute the plan that restores ``current`` after ``desired`` is pushed."""
    return diff_configs(desired, current)


def render_plan(changes: Iterable[Change]) -> list[str]:
    """Render a numbered rollback plan for a change ticket."""
    lines: list[str] = []
    for step, change in enumerate(rollback_plan(changes), start=1):
        lines.append(f"{step}. {change.op} {change.path} -> {change.new!r}")
    return lines
