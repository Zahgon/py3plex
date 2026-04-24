"""CLI subcommands for the Network Experiment Registry.

Registers an ``experiment`` sub-group into the main py3plex CLI with five
commands:

* ``py3plex experiment list``   – list stored experiments
* ``py3plex experiment show``   – show full detail of one experiment
* ``py3plex experiment run``    – record a query result as an experiment (via
  a simple JSON config file)
* ``py3plex experiment reproduce`` – reproduce a stored experiment
* ``py3plex experiment export`` – export experiment metadata to JSON or CSV

All commands accept ``--store-dir`` to override the default registry path.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional


def _get_store(args: argparse.Namespace) -> "Any":
    """Return an ExperimentStore, using --store-dir if provided."""
    pass


# ---------------------------------------------------------------------------
# list
# ---------------------------------------------------------------------------


def cmd_experiment_list(args: argparse.Namespace) -> int:
    """List stored experiments."""
    pass


# ---------------------------------------------------------------------------
# show
# ---------------------------------------------------------------------------


def cmd_experiment_show(args: argparse.Namespace) -> int:
    """Show full detail of one experiment."""
    pass


# ---------------------------------------------------------------------------
# run
# ---------------------------------------------------------------------------


def cmd_experiment_run(args: argparse.Namespace) -> int:
    """Record a query result as an experiment from a JSON config file.

    Config file schema (all optional fields marked with ?):

    .. code-block:: json

        {
          "network": "/path/to/network.csv",
          "input_type": "multiedgelist",
          "directed": false,
          "query": "SELECT nodes COMPUTE degree",
          "tags": ["demo", "v1"],
          "notes": "exploratory run"
        }
    """
    pass


# ---------------------------------------------------------------------------
# reproduce
# ---------------------------------------------------------------------------


def cmd_experiment_reproduce(args: argparse.Namespace) -> int:
    """Attempt to reproduce a stored experiment."""
    pass


# ---------------------------------------------------------------------------
# export
# ---------------------------------------------------------------------------


def cmd_experiment_export(args: argparse.Namespace) -> int:
    """Export experiment metadata to JSON or CSV."""
    pass


# ---------------------------------------------------------------------------
# Parser factory
# ---------------------------------------------------------------------------


def add_experiment_subparser(subparsers: argparse.Action) -> None:  # type: ignore[type-arg]
    """Register the ``experiment`` command group into *subparsers*.

    Args:
        subparsers: The ``_SubParsersAction`` returned by
            ``parser.add_subparsers()``.
    """
    exp_parser = subparsers.add_parser(
        "experiment",
        help="Network Experiment Registry commands",
    )
    exp_parser.add_argument(
        "--store-dir",
        metavar="DIR",
        default=None,
        help="Override the experiment registry directory.",
    )

    exp_sub = exp_parser.add_subparsers(dest="exp_command", help="Experiment sub-commands")

    # list
    list_p = exp_sub.add_parser("list", help="List stored experiments")
    list_p.add_argument("--tags", default=None, help="Comma-separated tag filter")
    list_p.add_argument("--engine", default=None, help="Filter by engine name")
    list_p.add_argument("--limit", type=int, default=None, help="Maximum rows to show")
    list_p.add_argument(
        "--format", choices=["table", "json"], default="table", help="Output format"
    )

    # show
    show_p = exp_sub.add_parser("show", help="Show full detail of an experiment")
    show_p.add_argument("id", help="Experiment ID (full or prefix)")

    # run
    run_p = exp_sub.add_parser(
        "run", help="Run a query from a JSON config and record it as an experiment"
    )
    run_p.add_argument("config", help="Path to JSON experiment config file")

    # reproduce
    repr_p = exp_sub.add_parser("reproduce", help="Reproduce a stored experiment")
    repr_p.add_argument("id", help="Experiment ID to reproduce")

    # export
    export_p = exp_sub.add_parser("export", help="Export experiment metadata")
    export_p.add_argument("id", help="Experiment ID to export")
    export_p.add_argument(
        "--output", "-o", default=None, metavar="FILE", help="Output file path"
    )
    export_p.add_argument(
        "--format", choices=["json", "csv"], default="json", help="Export format"
    )


def dispatch_experiment(args: argparse.Namespace) -> int:
    """Dispatch ``experiment <sub-command>`` to the right handler.

    Args:
        args: Parsed arguments (``args.command == "experiment"``).

    Returns:
        Exit code.
    """
    handlers = {
        "list": cmd_experiment_list,
        "show": cmd_experiment_show,
        "run": cmd_experiment_run,
        "reproduce": cmd_experiment_reproduce,
        "export": cmd_experiment_export,
    }

    sub = getattr(args, "exp_command", None)
    if sub is None:
        print("Usage: py3plex experiment <list|show|run|reproduce|export>")
        return 0

    handler = handlers.get(sub)
    if handler is None:
        print(f"Unknown experiment sub-command: {sub!r}", file=sys.stderr)
        return 1

    return handler(args)
