#!/usr/bin/env python
"""
Command-line interface for py3plex.

This module provides a comprehensive CLI tool for multilayer network analysis
with full coverage of main algorithms.
"""

import argparse
import json
import random
import shutil
import sys
import tempfile
import traceback
from pathlib import Path
from typing import Any, Dict, List, Optional

import networkx as nx
import numpy as np

from py3plex import __version__
from py3plex.core import multinet
from py3plex.core.nx_compat import nx_write_gpickle
from py3plex.logging_config import get_logger

# Get logger for CLI module
logger = get_logger(__name__)


def _convert_to_simple_graph(G: nx.Graph) -> nx.Graph:
    """Convert a multigraph to a simple graph for algorithms that don't support multigraphs.

    Args:
        G: Input graph (may be MultiGraph or Graph)

    Returns:
        Simple graph (no parallel edges)
    """
    pass



def _normalize_network_nodes(
    network: "multinet.multi_layer_network",
) -> "multinet.multi_layer_network":
    """Normalize network nodes from string representations to tuples.

    When loading from GraphML, nodes are stored as strings like "('node1', 'layer1')".
    This function converts them back to proper tuples so statistics functions work correctly.

    Args:
        network: Network with potentially string-formatted nodes

    Returns:
        Network with tuple nodes
    """
    pass


def _parse_node(node: Any) -> tuple:
    """Parse a node that might be a tuple or string representation of a tuple.

    Args:
        node: Node that can be a tuple or string

    Returns:
        Tuple representation of the node
    """
    pass


def _load_network_from_stdin(input_format: str = "multiedgelist") -> "multinet.multi_layer_network":
    """Load a network from stdin.

    Args:
        input_format: Expected format of stdin data ('multiedgelist', 'edgelist', 'json')

    Returns:
        Loaded multi_layer_network object
    """
    pass


def _load_network(file_path: str) -> "multinet.multi_layer_network":
    """Load a network from file or stdin (use '-' for stdin).

    Args:
        file_path: Path to the network file, or '-' for stdin

    Returns:
        Loaded multi_layer_network object
    """
    pass


def _get_layer_names(network: "multinet.multi_layer_network") -> List[str]:
    """Extract unique layer names from a multilayer network.

    Args:
        network: py3plex multi_layer_network object

    Returns:
        List of unique layer names
    """
    layers = set()

    # Handle case where core_network might not be initialized
    if network.core_network is None:
        return []

    try:
        for node in network.get_nodes():
            # Nodes are tuples of (node_id, layer_name)
            if isinstance(node, tuple) and len(node) >= 2:
                layers.add(node[1])
    except (AttributeError, TypeError):
        # If get_nodes fails, try getting from core_network directly
        # AttributeError: if get_nodes is not available or core_network is None
        # TypeError: if the network structure is unexpected
        try:
            for node in network.core_network.nodes():
                if isinstance(node, tuple) and len(node) >= 2:
                    layers.add(node[1])
        except (AttributeError, TypeError) as e:
            # Log the error for debugging but continue
            logger.debug(f"Could not extract layer names: {e}")

    return sorted(layers)


def _determine_input_type(file_path: str) -> str:
    """Determine network input type from file extension.

    Args:
        file_path: Path to the input file

    Returns:
        Input type string for load_network
    """
    pass


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser for py3plex CLI.

    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        prog="py3plex",
        description="Py3plex - A library for multilayer network analysis and visualization",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Quick Start:
  # New to py3plex? Start here:
  py3plex tutorial             # Interactive step-by-step tutorial
  py3plex quickstart           # Quick demo with example graph
  py3plex selftest             # Verify installation
  py3plex --version            # Show version
  py3plex --help               # Show this help

Examples:
  # Check/lint a graph data file for errors
  py3plex check network.csv                      # Validate CSV file
  py3plex check network.edgelist                 # Validate edgelist file
  py3plex check network.csv --strict             # Treat warnings as errors

  # Create a random multilayer network with 100 nodes and 3 layers
  py3plex create --nodes 100 --layers 3 --type random --probability 0.1 --output network.edgelist

  # Create an Erdős-Rényi multilayer network
  py3plex create --nodes 50 --layers 2 --type er --probability 0.05 --output network.edgelist

  # Load and display network information
  py3plex load network.edgelist --info

  # Compute basic statistics for a network
  py3plex load network.edgelist --stats

  # Get comprehensive multilayer statistics
  py3plex stats network.edgelist --measure all

  # Compute specific statistics (layer density, clustering, etc.)
  py3plex stats network.edgelist --measure layer_density
  py3plex stats network.edgelist --measure node_activity

  # Visualize a network with multilayer layout
  py3plex visualize network.edgelist --output network.png --layout multilayer

  # Visualize using NetworkX layouts
  py3plex visualize network.edgelist --output network.png --layout spring

  # Detect communities using different algorithms
  py3plex community network.edgelist --algorithm louvain --output communities.json
  py3plex community network.edgelist --algorithm label_prop --output communities.json

  # Compute node centrality measures
  py3plex centrality network.edgelist --measure degree --top 20 --output centrality.json
  py3plex centrality network.edgelist --measure betweenness --output centrality.json

  # Convert between formats
  py3plex convert network.edgelist --output network.graphml
  py3plex convert network.graphml --output network.json

  # Aggregate multilayer network into single layer
  py3plex aggregate network.edgelist --method sum --output aggregated.edgelist

Unix Piping (use '-' for stdin):
  # Pipe network data to query command
  cat network.edgelist | py3plex query - "SELECT nodes COMPUTE degree"

  # Query and output JSON for further processing
  py3plex query network.edgelist "SELECT nodes WHERE degree > 5 COMPUTE betweenness_centrality" | jq '.nodes[:5]'

  # Use DSL builder syntax
  py3plex query network.edgelist --dsl "Q.nodes().where(layer='social').compute('degree')"

  # Load network from stdin
  cat network.edgelist | py3plex load - --stats

Note: The recommended format for multilayer networks is the multiedgelist/edgelist format
      (.edgelist or .txt). GraphML (.graphml) and other formats are also supported.

For detailed help on any command, run:
  py3plex <command> --help

Example:
  py3plex create --help    # Shows all options for creating networks
  py3plex help             # Shows this help information

For more information, visit: https://github.com/SkBlaz/py3plex
        """,
    )

    parser.add_argument("--version", action="version", version=f"py3plex {__version__}")

    subparsers = parser.add_subparsers(
        dest="command",
        title="commands",
        metavar="COMMAND",
        help="Available commands (run 'py3plex COMMAND --help' for details)",
    )

    # HELP command
    subparsers.add_parser("help", help="Show detailed help information about py3plex")

    # CHECK command
    check_parser = subparsers.add_parser(
        "check", help="Lint and validate graph data files"
    )
    check_parser.add_argument(
        "input",
        help="Input file to check (CSV, edgelist, or multiedgelist format)",
    )
    check_parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as errors (exit with error code if warnings found)",
    )
    check_parser.add_argument(
        "--format",
        choices=["csv", "edgelist", "multiedgelist", "auto"],
        default="auto",
        help="Expected file format (default: auto-detect)",
    )

    # CREATE command
    create_parser = subparsers.add_parser(
        "create", help="Create a new multilayer network"
    )
    create_parser.add_argument(
        "--nodes", type=int, default=10, help="Number of nodes (default: 10)"
    )
    create_parser.add_argument(
        "--layers", type=int, default=2, help="Number of layers (default: 2)"
    )
    create_parser.add_argument(
        "--type",
        choices=["random", "er", "ba", "ws"],
        default="random",
        help="Network model (default: random): random (random multilayer), er (Erdős-Rényi), ba (Barabási-Albert), ws (Watts-Strogatz)",
    )
    create_parser.add_argument(
        "--probability",
        type=float,
        default=0.1,
        help="Edge probability for ER/WS networks (default: 0.1)",
    )
    create_parser.add_argument(
        "--output",
        "-o",
        required=True,
        help="Output file path (recommended format: .edgelist or .txt for multiedgelist; also supports .graphml, .gexf, .gpickle)",
    )
    create_parser.add_argument(
        "--seed", type=int, help="Random seed for reproducibility"
    )

    # LOAD command
    load_parser = subparsers.add_parser(
        "load", help="Load and inspect a multilayer network (use '-' for stdin)"
    )
    load_parser.add_argument("input", help="Input network file (use '-' for stdin)")
    load_parser.add_argument(
        "--info", action="store_true", help="Display network information"
    )
    load_parser.add_argument(
        "--stats", action="store_true", help="Display basic statistics"
    )
    load_parser.add_argument("--output", "-o", help="Save output to file (JSON format)")
    load_parser.add_argument(
        "--input-format",
        dest="input_format",
        choices=["auto", "multiedgelist", "edgelist", "json"],
        default="auto",
        help="Input format for stdin data (default: auto-detect)",
    )

    # COMMUNITY command
    community_parser = subparsers.add_parser(
        "community", help="Detect communities in the network"
    )
    community_parser.add_argument("input", help="Input network file (use '-' for stdin)")
    community_parser.add_argument(
        "--algorithm",
        "-a",
        choices=["louvain", "infomap", "label_prop"],
        default="louvain",
        help="Community detection algorithm (default: louvain): louvain, infomap, or label_prop (label propagation)",
    )
    community_parser.add_argument(
        "--output", "-o", help="Output file for community assignments (JSON)"
    )
    community_parser.add_argument(
        "--resolution",
        type=float,
        default=1.0,
        help="Resolution parameter for Louvain (default: 1.0)",
    )

    # CENTRALITY command
    centrality_parser = subparsers.add_parser(
        "centrality", help="Compute node centrality measures"
    )
    centrality_parser.add_argument("input", help="Input network file (use '-' for stdin)")
    centrality_parser.add_argument(
        "--measure",
        "-m",
        choices=["degree", "betweenness", "closeness", "eigenvector", "pagerank"],
        default="degree",
        help="Centrality measure (default: degree): degree, betweenness, closeness, eigenvector, or pagerank",
    )
    centrality_parser.add_argument(
        "--output", "-o", help="Output file for centrality scores (JSON)"
    )
    centrality_parser.add_argument("--top", type=int, help="Show only top N nodes")

    # STATS command
    stats_parser = subparsers.add_parser(
        "stats", help="Compute multilayer network statistics"
    )
    stats_parser.add_argument("input", help="Input network file (use '-' for stdin)")
    stats_parser.add_argument(
        "--measure",
        "-m",
        choices=[
            "all",
            "density",
            "clustering",
            "layer_density",
            "node_activity",
            "versatility",
            "edge_overlap",
        ],
        default="all",
        help="Statistic (default: all): all, density, clustering, layer_density, node_activity, versatility, or edge_overlap",
    )
    stats_parser.add_argument(
        "--layer", help="Specific layer for layer-specific statistics"
    )
    stats_parser.add_argument(
        "--output", "-o", help="Output file for statistics (JSON)"
    )

    # VISUALIZE command
    viz_parser = subparsers.add_parser(
        "visualize", help="Visualize the multilayer network"
    )
    viz_parser.add_argument("input", help="Input network file (use '-' for stdin)")
    viz_parser.add_argument(
        "--output",
        "-o",
        required=True,
        help="Output image file (e.g., network.png)",
    )
    viz_parser.add_argument(
        "--layout",
        choices=["spring", "circular", "kamada_kawai", "multilayer"],
        default="multilayer",
        help="Layout algorithm (default: multilayer): spring, circular, kamada_kawai, or multilayer",
    )
    viz_parser.add_argument(
        "--width", type=int, default=12, help="Figure width in inches (default: 12)"
    )
    viz_parser.add_argument(
        "--height", type=int, default=8, help="Figure height in inches (default: 8)"
    )

    # AGGREGATE command
    aggregate_parser = subparsers.add_parser(
        "aggregate", help="Aggregate multilayer network into single layer"
    )
    aggregate_parser.add_argument("input", help="Input network file (use '-' for stdin)")
    aggregate_parser.add_argument(
        "--method",
        choices=["sum", "mean", "max", "min"],
        default="sum",
        help="Aggregation method (default: sum): sum, mean, max, or min",
    )
    aggregate_parser.add_argument(
        "--output", "-o", required=True, help="Output file for aggregated network"
    )

    # CONVERT command
    convert_parser = subparsers.add_parser(
        "convert", help="Convert network between different formats"
    )
    convert_parser.add_argument("input", help="Input network file (use '-' for stdin)")
    convert_parser.add_argument(
        "--output",
        "-o",
        required=True,
        help="Output file path - Format determined by extension: .graphml (GraphML), .gexf (GEXF), .gpickle (NetworkX pickle), .json (JSON)",
    )

    # QUERY command - Execute DSL queries on networks (supports Unix piping)
    query_parser = subparsers.add_parser(
        "query",
        help="Execute DSL queries on networks (supports stdin with '-')",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Unix Piping Examples:
  # Pipe network data and run a query
  cat network.edgelist | py3plex query - "SELECT nodes WHERE layer='social' COMPUTE degree"

  # Chain commands: create -> query
  py3plex create --nodes 50 --layers 3 -o /dev/stdout --format json | py3plex query - --json "SELECT nodes COMPUTE degree ORDER BY degree DESC LIMIT 10"

  # Use with the Python DSL builder syntax
  py3plex query network.edgelist --dsl "Q.nodes().where(layer='social').compute('degree')"

DSL Query Syntax:
  SELECT nodes|edges
  [FROM LAYER("name") [+ LAYER("name2")]]
  [WHERE condition [AND condition ...]]
  [COMPUTE measure [AS alias], ...]
  [ORDER BY field [DESC]]
  [LIMIT n]

Examples:
  # Get all nodes in the social layer
  py3plex query network.edgelist "SELECT nodes WHERE layer='social'"

  # Compute degree and betweenness for high-degree nodes
  py3plex query network.edgelist "SELECT nodes WHERE degree > 5 COMPUTE betweenness_centrality ORDER BY betweenness_centrality DESC LIMIT 20"

  # Get nodes from multiple layers
  py3plex query network.edgelist 'SELECT nodes FROM LAYER("social") + LAYER("work")'
        """,
    )
    query_parser.add_argument(
        "input",
        help="Input network file (use '-' for stdin)",
    )
    query_parser.add_argument(
        "query",
        nargs="?",
        help="DSL query string (if not provided, reads from --query-file)",
    )
    query_parser.add_argument(
        "--query-file", "-f",
        help="File containing DSL query",
    )
    query_parser.add_argument(
        "--output", "-o",
        help="Output file (JSON format). If not specified, outputs to stdout",
    )
    query_parser.add_argument(
        "--format",
        choices=["json", "csv", "table"],
        default="json",
        help="Output format (default: json)",
    )
    query_parser.add_argument(
        "--input-format",
        dest="input_format",
        choices=["auto", "multiedgelist", "edgelist", "json"],
        default="auto",
        help="Input format for stdin data (default: auto-detect)",
    )
    query_parser.add_argument(
        "--dsl",
        action="store_true",
        help="Interpret query as Python DSL builder syntax (e.g., Q.nodes().compute('degree'))",
    )

    # DSL-LINT command
    lint_parser = subparsers.add_parser(
        "dsl-lint",
        help="Lint and analyze DSL queries for potential issues",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
DSL Lint - Static Analysis for DSL Queries

Analyzes DSL queries for potential issues including:
  - Unknown layers or attributes (DSL001, DSL002)
  - Type mismatches (DSL101)
  - Unsatisfiable or redundant predicates (DSL201, DSL202)
  - Performance issues (PERF301, PERF302)

Examples:
  # Lint a query string
  py3plex dsl-lint "SELECT nodes FROM LAYER('unknown') WHERE degree > 'foo'"
  
  # Lint with network context for schema validation
  py3plex dsl-lint "SELECT nodes WHERE degree > 5" --network network.edgelist
  
  # Lint a query from a file
  py3plex dsl-lint --query-file query.txt --network network.edgelist
  
  # Show detailed explanation
  py3plex dsl-lint "SELECT nodes" --explain --network network.edgelist

Exit codes:
  0 - No errors found
  1 - Errors found
  2 - Command error
        """,
    )
    lint_parser.add_argument(
        "query",
        nargs="?",
        help="DSL query string to lint (if not provided, reads from --query-file)",
    )
    lint_parser.add_argument(
        "--query-file", "-f",
        help="File containing DSL query to lint",
    )
    lint_parser.add_argument(
        "--network", "-n",
        help="Network file for schema-aware linting (optional but recommended)",
    )
    lint_parser.add_argument(
        "--explain", "-e",
        action="store_true",
        help="Show detailed query explanation with type info and execution plan",
    )
    lint_parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text)",
    )

    # SELFTEST command
    selftest_parser = subparsers.add_parser(
        "selftest", help="Run self-test to verify installation and core functionality"
    )
    selftest_parser.add_argument(
        "--verbose", "-v", action="store_true", help="Show detailed output"
    )

    # QUICKSTART command
    quickstart_parser = subparsers.add_parser(
        "quickstart",
        help="Quick start guide - creates a demo graph and shows basic operations",
    )
    quickstart_parser.add_argument(
        "--keep-files",
        action="store_true",
        help="Keep generated files instead of cleaning them up",
    )
    quickstart_parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Directory for output files (default: temporary directory)",
    )

    # RUN-CONFIG command
    run_config_parser = subparsers.add_parser(
        "run-config",
        help="Run workflow from YAML/JSON configuration file",
    )
    run_config_parser.add_argument(
        "config",
        help="Path to workflow configuration file (.yaml, .yml, or .json)",
    )
    run_config_parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Only validate configuration without running workflow",
    )

    # TUTORIAL command
    tutorial_parser = subparsers.add_parser(
        "tutorial",
        help="Interactive tutorial mode - learn py3plex step by step",
    )
    tutorial_parser.add_argument(
        "--step",
        "-s",
        type=int,
        default=None,
        choices=[1, 2, 3, 4, 5, 6],
        help="Run a specific tutorial step (1-6). If not specified, runs all steps.",
    )
    tutorial_parser.add_argument(
        "--non-interactive",
        action="store_true",
        help="Run without pausing between steps (for automated testing)",
    )
    tutorial_parser.add_argument(
        "--keep-files",
        action="store_true",
        help="Keep generated files instead of cleaning them up",
    )
    tutorial_parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Directory for output files (default: temporary directory)",
    )

    # CAPABILITIES command
    cap_parser = subparsers.add_parser(
        "capabilities",
        help="Show runtime capability report (installed backends, algorithms, plugins, etc.)",
    )
    cap_parser.add_argument(
        "--json",
        action="store_true",
        dest="output_json",
        help="Print raw JSON output (machine-readable)",
    )
    cap_parser.add_argument(
        "--pretty",
        action="store_true",
        dest="output_pretty",
        help="Print a formatted table (default behaviour)",
    )
    cap_parser.add_argument(
        "--flat",
        action="store_true",
        dest="output_flat",
        help="Print flat key=value capability map (LLM-friendly)",
    )
    cap_parser.add_argument(
        "--fingerprint",
        action="store_true",
        dest="output_fingerprint",
        help="Print SHA-256 fingerprint of the capability report",
    )

    # EXPERIMENT command group
    from py3plex.experiments.cli import add_experiment_subparser

    add_experiment_subparser(subparsers)

    # OUT-OF-CORE command group
    from py3plex.out_of_core.cli import build_ooc_parser

    build_ooc_parser(subparsers)

    return parser


def cmd_create(args: argparse.Namespace) -> int:
    """Create a new multilayer network.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def cmd_load(args: argparse.Namespace) -> int:
    """Load and inspect a network.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def cmd_community(args: argparse.Namespace) -> int:
    """Detect communities in the network.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def cmd_centrality(args: argparse.Namespace) -> int:
    """Compute node centrality measures.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def cmd_stats(args: argparse.Namespace) -> int:
    """Compute multilayer network statistics.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def cmd_visualize(args: argparse.Namespace) -> int:
    """Visualize the multilayer network.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def cmd_aggregate(args: argparse.Namespace) -> int:
    """Aggregate multilayer network into single layer.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def cmd_convert(args: argparse.Namespace) -> int:
    """Convert network between different formats.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def cmd_query(args: argparse.Namespace) -> int:
    """Execute DSL queries on networks with Unix piping support.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def cmd_dsl_lint(args: argparse.Namespace) -> int:
    """Lint and analyze DSL queries.
    
    Args:
        args: Parsed command-line arguments
        
    Returns:
        Exit code (0 for no errors, 1 for errors found, 2 for command error)
    """
    pass


def cmd_help(args: argparse.Namespace) -> int:
    """Show detailed help information.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def cmd_selftest(args: argparse.Namespace) -> int:
    """Run self-test to verify installation and core functionality.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def cmd_quickstart(args: argparse.Namespace) -> int:
    """Run quickstart demo - creates a tiny demo graph and demonstrates basic operations.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def cmd_capabilities(args: argparse.Namespace) -> int:
    """Show the runtime capability report.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def cmd_check(args: argparse.Namespace) -> int:
    """Lint and validate a graph data file.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success, non-zero for errors)
    """
    pass


def cmd_run_config(args: argparse.Namespace) -> int:
    """Run workflow from configuration file.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def _tutorial_wait_for_input(non_interactive: bool, prompt: str = "Press Enter to continue...") -> None:
    """Wait for user input unless in non-interactive mode.

    Args:
        non_interactive: If True, skip waiting for input
        prompt: The prompt to display
    """
    pass


# Tutorial step names - used for display and consistency
TUTORIAL_STEP_NAMES = {
    1: "Understanding Multilayer Networks",
    2: "Creating Your First Network",
    3: "Exploring Network Structure",
    4: "Computing Network Statistics",
    5: "Detecting Communities",
    6: "Visualizing Networks",
}


def _create_tutorial_network() -> "multinet.multi_layer_network":
    """Create the sample network used in the tutorial.

    Returns:
        A multilayer network with friendship and work layers
    """
    pass


def cmd_tutorial(args: argparse.Namespace) -> int:
    """Run interactive tutorial mode to learn py3plex step by step.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success)
    """
    pass


def main(argv: Optional[List[str]] = None) -> int:
    """Main entry point for the CLI.

    Args:
        argv: Command-line arguments (defaults to sys.argv)

    Returns:
        Exit code (0 for success, non-zero for errors)
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return 0

    # Configure logging level based on verbosity (if added)
    # This allows for future --verbose/-v and --quiet/-q flags

    # Dispatch to command handlers
    command_handlers = {
        "help": cmd_help,
        "check": cmd_check,
        "create": cmd_create,
        "load": cmd_load,
        "query": cmd_query,
        "dsl-lint": cmd_dsl_lint,
        "community": cmd_community,
        "centrality": cmd_centrality,
        "stats": cmd_stats,
        "visualize": cmd_visualize,
        "aggregate": cmd_aggregate,
        "convert": cmd_convert,
        "selftest": cmd_selftest,
        "quickstart": cmd_quickstart,
        "run-config": cmd_run_config,
        "tutorial": cmd_tutorial,
        "capabilities": cmd_capabilities,
    }

    # Experiment command group dispatches via its own dispatcher
    if args.command == "experiment":
        from py3plex.experiments.cli import dispatch_experiment

        return dispatch_experiment(args)

    # Out-of-core command group
    if args.command == "ooc":
        from py3plex.out_of_core.cli import dispatch_ooc

        return dispatch_ooc(args)

    handler = command_handlers.get(args.command)
    if handler:
        return handler(args)
    else:
        logger.error(f"Unknown command '{args.command}'")
        return 1


if __name__ == "__main__":
    sys.exit(main())
