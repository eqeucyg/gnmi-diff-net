"""Dry-run gNMI config differ."""

from .diff import Change, diff_configs, flatten

__all__ = ["Change", "diff_configs", "flatten"]
__version__ = "0.1.0"
