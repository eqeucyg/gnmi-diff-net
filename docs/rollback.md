# Rollback and change windows

The differ plans changes; the device rollback restores the snapshot captured
before the window opened.

## Topology assumptions

- Lab mirrors production: `spine1` plus `leaf1` and `leaf2`.
- Push one layer at a time. Leaves first for access changes; never reload or
  push both leaves in the same step.
- Keep the pre-change export and the desired snapshot in the change ticket.

## Plan

```python
from gnmi_diff.diff import diff_configs
from gnmi_diff.rollback import render_plan, rollback_from_snapshots

changes = diff_configs(current, desired)
for line in render_plan(changes):
    print(line)

restore = rollback_from_snapshots(current, desired)  # diff desired -> current
```

1. Diff current against desired and confirm every path is expected.
2. Attach `render_plan(changes)` to the change ticket before the window.
3. Push the desired snapshot during the window.
4. Re-export and diff again; an empty plan confirms convergence.
5. If validation fails, restore the pre-change snapshot. `restore` is the
   same path-level plan in the opposite direction.

## Device impact

- `add` and `update` on an interface path can flap the interface; schedule
  during the window and check link state after the push.
- `remove` of a BGP neighbor or policy drops the session; keep the rollback
  snapshot on hand before touching routing paths.
- Rollback itself is a config push and needs the same verification as the
  forward change.
