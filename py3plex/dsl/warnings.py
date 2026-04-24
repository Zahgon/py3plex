"""Performance and semantic warning system for DSL v2.

This module provides non-blocking warnings for expensive operations,
multilayer semantic issues, and other common pitfalls.

Warnings are:
- Non-blocking (never raise exceptions)
- Suppressible (via context manager or config)
- Actionable (suggest alternatives)
- Context-aware (only trigger when ambiguity is high)
"""

import warnings
import logging
from typing import Any, Dict, List, Optional, Set
from contextlib import contextmanager

logger = logging.getLogger(__name__)


# Global warning suppression state
_SUPPRESSED_WARNINGS: Set[str] = set()


class Py3plexWarning(UserWarning):
    """Base class for py3plex DSL warnings."""
    pass


class PerformanceWarning(Py3plexWarning):
    """Warning for potentially expensive operations."""
    pass


class MultilayerSemanticWarning(Py3plexWarning):
    """Warning for multilayer network semantic issues."""
    pass


# Stable machine-readable warning catalog used by validation/execution surfaces.
#
# Schema per warning code:
# - severity: "error" | "warning" | "info"
# - cause: concise root-cause explanation
# - likely_intent: what an agent/user likely meant
# - suggested_fixes: list of actionable repair steps
# - autofixable: whether a deterministic autofix is usually possible
STRUCTURED_WARNING_CATALOG: Dict[str, Dict[str, Any]] = {
    "execute_too_early": {
        "severity": "error",
        "cause": "Query building method used after execution result creation.",
        "likely_intent": "Filter or transform before execute().",
        "suggested_fixes": [
            "Move where()/compute()/grouping methods before execute().",
            "Use result.to_pandas() filtering for post-execution filtering.",
        ],
        "autofixable": True,
    },
    "replica_vs_physical_node_ambiguity": {
        "severity": "warning",
        "cause": "Multilayer results return node replicas by default.",
        "likely_intent": "Count or rank physical nodes rather than replicas.",
        "suggested_fixes": [
            "Use QueryResult.physical_nodes() for physical node counts.",
            "Use per-layer grouping to make replica semantics explicit.",
        ],
        "autofixable": True,
    },
    "aggregate_degree_ambiguity": {
        "severity": "warning",
        "cause": "Degree in multilayer graphs can mean aggregate, intra-layer, or inter-layer.",
        "likely_intent": "Compute a specific degree variant explicitly.",
        "suggested_fixes": [
            "Use compute('degree', kind='aggregate|intra|inter').",
            "Use from_layers()/per_layer() to constrain semantics.",
        ],
        "autofixable": True,
    },
    "expensive_centrality": {
        "severity": "warning",
        "cause": "Expensive centrality requested on large graph.",
        "likely_intent": "Complete analysis faster while preserving intent.",
        "suggested_fixes": [
            "Use per_layer() or from_layers() to reduce workload.",
            "Use approximate mode in compute(..., approx=True).",
        ],
        "autofixable": True,
    },
    "high_uq_cost": {
        "severity": "warning",
        "cause": "High uncertainty sample count relative to graph size.",
        "likely_intent": "Estimate uncertainty with lower runtime.",
        "suggested_fixes": [
            "Reduce n_samples.",
            "Use stratified_perturbation or seed method for quick checks.",
        ],
        "autofixable": True,
    },
    "missing_metric": {
        "severity": "error",
        "cause": "Query references a metric that has not been computed.",
        "likely_intent": "Use metric in where/order/coverage logic.",
        "suggested_fixes": [
            "Add .compute('<metric>') before referencing the metric.",
            "Enable autocompute if available.",
        ],
        "autofixable": True,
    },
    "active_grouping_required": {
        "severity": "error",
        "cause": "Operation requires grouped context.",
        "likely_intent": "Apply operation per layer or per group.",
        "suggested_fixes": [
            "Call per_layer(), per_layer_pair(), or group_by(...) first.",
        ],
        "autofixable": True,
    },
    "grouping_not_ended": {
        "severity": "error",
        "cause": "Coverage or global operation called while grouping still active.",
        "likely_intent": "Flatten grouped result before coverage/global operation.",
        "suggested_fixes": [
            "Call end_grouping() before coverage()/global operations.",
        ],
        "autofixable": True,
    },
}


def build_structured_warning(
    code: str,
    *,
    message: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build a machine-readable warning dictionary from a stable warning code."""
    template = STRUCTURED_WARNING_CATALOG.get(
        code,
        {
            "severity": "warning",
            "cause": "Unknown warning.",
            "likely_intent": "Inspect warning details.",
            "suggested_fixes": [],
            "autofixable": False,
        },
    )
    payload = {
        "code": code,
        "severity": template["severity"],
        "message": message or code.replace("_", " "),
        "cause": template["cause"],
        "likely_intent": template["likely_intent"],
        "suggested_fixes": list(template["suggested_fixes"]),
        "autofixable": bool(template["autofixable"]),
    }
    if details:
        payload["details"] = details
    return payload


@contextmanager
def suppress_warnings(*warning_types: str):
    """Context manager to suppress specific warning types.
    
    Args:
        *warning_types: Warning type names to suppress
            (e.g., "expensive_centrality", "high_uq_samples")
    
    Example:
        >>> from py3plex.dsl.warnings import suppress_warnings
        >>> with suppress_warnings("expensive_centrality"):
        ...     result = Q.nodes().compute("betweenness_centrality").execute(net)
    """
    global _SUPPRESSED_WARNINGS
    old_suppressed = _SUPPRESSED_WARNINGS.copy()
    _SUPPRESSED_WARNINGS.update(warning_types)
    try:
        yield
    finally:
        _SUPPRESSED_WARNINGS = old_suppressed


def is_suppressed(warning_type: str) -> bool:
    """Check if a warning type is currently suppressed.
    
    Args:
        warning_type: Warning type name
        
    Returns:
        True if warning is suppressed
    """
    pass


def warn_expensive_centrality(
    measure: str,
    n_nodes: int,
    n_layers: int,
    has_layer_filter: bool,
    suggest_per_layer: bool = True
) -> None:
    """Warn about expensive centrality computation on large multilayer graphs.
    
    Args:
        measure: The centrality measure being computed
        n_nodes: Number of nodes in the network
        n_layers: Number of layers
        has_layer_filter: Whether layers are filtered
        suggest_per_layer: Whether to suggest per-layer computation
    """
    pass


def warn_high_uq_samples(
    n_samples: int,
    measure: str,
    n_nodes: int,
    suggest_fast_path: bool = True
) -> None:
    """Warn about high UQ n_samples on large networks.
    
    Args:
        n_samples: Number of UQ samples
        measure: The measure being computed with UQ
        n_nodes: Number of nodes
        suggest_fast_path: Whether to suggest reducing samples
    """
    pass


def warn_global_multilayer_stats(
    operation: str,
    n_layers: int,
    suggest_per_layer: bool = True
) -> None:
    """Warn about global statistics on multilayer networks without layer filtering.
    
    Args:
        operation: The operation being performed (e.g., "community_detection")
        n_layers: Number of layers in the network
        suggest_per_layer: Whether to suggest per-layer analysis
    """
    pass


def warn_node_replica_confusion(
    operation: str,
    context: Optional[str] = None
) -> None:
    """Warn about node replica vs physical node confusion.
    
    Args:
        operation: The operation that may be affected
        context: Additional context about the confusion
    """
    pass


def warn_degree_ambiguity(
    degree_type: Optional[str] = None,
    has_layer_filter: bool = False
) -> None:
    """Warn about degree meaning ambiguity in multilayer networks.
    
    Args:
        degree_type: The specific degree type if known
        has_layer_filter: Whether layers are filtered
    """
    pass


def warn_coverage_side_effects(
    mode: str,
    n_groups: int,
    n_initial_items: int,
    n_filtered_items: int
) -> None:
    """Warn about coverage filters removing expected nodes.
    
    Args:
        mode: Coverage mode (all, any, at_least, etc.)
        n_groups: Number of groups
        n_initial_items: Number of items before coverage filter
        n_filtered_items: Number of items after coverage filter
    """
    pass


def warn_global_community_detection(
    n_layers: int,
    method: str = "leiden"
) -> None:
    """Warn about global vs per-layer community detection.
    
    Args:
        n_layers: Number of layers
        method: Community detection method
    """
    pass
