# gnmi-diff-net

Small dry-run differ for gNMI-style network configuration snapshots. It
flattens current and desired JSON/YAML configs into gNMI-like leaf paths and
prints the exact add, remove, and update actions a push would perform, without
touching a device.

## Why

Most change reviews still compare full device configs by eye. A path-level
diff makes drift obvious, keeps change windows short, and gives a rollback
reference before anything is pushed.

## Example topology

```
        +--------+
        | spine1 |
        +--------+
         /      \
   +--------+  +--------+
   | leaf1  |  | leaf2  |
   +--------+  +--------+
```

Both leaves run the same baseline snapshot. After a maintenance change on
`leaf1`, export the running config as JSON or YAML and compare it against the
desired snapshot stored in git.

## Install

Python 3.10+. JSON works with the standard library; YAML needs PyYAML.

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install pyyaml   # only if your snapshots are YAML
```

Run directly from the checkout; no package install is required.

## Usage

```bash
python3 -m gnmi_diff current.json desired.yaml
python3 -m gnmi_diff current.json desired.yaml --json
```

Output is a plan only; the tool never pushes to devices.

```
2 change(s) (dry-run):
~ /interfaces/Ethernet1/mtu: 1500 -> 9000
+ /network-instances/default/protocols/bgp/global/as: 65001
```

Exit codes:

- `0` no drift
- `2` drift detected
- argparse/usage errors exit with `2` as well, so wrap accordingly in CI

## Change windows and rollback

1. Capture the pre-change snapshot into the change ticket.
2. Run the differ against the desired snapshot and review every path.
3. Apply in the change window, preferring one device at a time per topology
   layer (leaves before spine maintenance, never both leaves at once).
4. Re-export after the push and diff again; an empty plan confirms convergence.
5. Roll back by restoring the pre-change snapshot. The module
   `gnmi_diff.rollback` generates the inverse path plan for the same change.

## Layout

```
gnmi_diff/
  __init__.py   public exports
  __main__.py   python -m gnmi_diff entry point
  cli.py        argument parsing, snapshot loading, text/JSON output
  diff.py       leaf-path flattening and add/remove/update computation
docs/
  rollback.md   rollback notes for change windows
```

## License

MIT, see [LICENSE](LICENSE).
