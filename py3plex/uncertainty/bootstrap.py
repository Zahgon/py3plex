"""Bootstrap engine for uncertainty estimation.

This module provides a generic bootstrap helper that can be used to estimate
uncertainty for any graph metric via resampling.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Union
import copy

import numpy as np
import networkx as nx

from py3plex.core import multinet
from py3plex._parallel import parallel_map, spawn_seeds
from py3plex import config


def _bootstrap_single_replicate(args):
    """Generate and compute metric for a single bootstrap replicate.
    
    This is a module-level function so it can be pickled for multiprocessing.
    
    Parameters
    ----------
    args : tuple
        Tuple of (graph, metric_fn, unit, mode, seed, index)
        
    Returns
    -------
    np.ndarray
        Metric values for this replicate, indexed by the index list
    """
    pass


def bootstrap_metric(
    graph: multinet.multi_layer_network,
    metric_fn: Callable[[multinet.multi_layer_network], Dict[Any, float]],
    n_boot: int = 50,  # Standardized to match DSL default
    unit: str = "edges",
    mode: str = "resample",
    ci: float = 0.95,
    random_state: Optional[int] = None,
    n_jobs: Optional[int] = None,
) -> Dict[str, np.ndarray]:
    """Bootstrap a metric for uncertainty estimation.
    
    This function resamples the graph by unit (edges, nodes, or layers) and
    recomputes the metric on each bootstrap sample to estimate uncertainty.
    
    Parameters
    ----------
    graph : multi_layer_network
        The multilayer network to analyze.
    metric_fn : callable
        Function that takes a network and returns a dict mapping items (usually
        nodes) to metric values. Must have signature:
        metric_fn(network) -> Dict[item_id, float]
    n_boot : int, default=200
        Number of bootstrap replicates.
    unit : str, default="edges"
        What to resample: "edges", "nodes", or "layers".
    mode : str, default="resample"
        Resampling mode:
        - "resample": Sample with replacement (classic bootstrap)
        - "permute": Permute the units (permutation test)
    ci : float, default=0.95
        Confidence interval level (e.g., 0.95 for 95% CI).
    random_state : int, optional
        Random seed for reproducibility.
    n_jobs : int, optional
        Number of parallel jobs. If None, uses config.DEFAULT_N_JOBS.
        If 1, runs serially. If >1, runs in parallel.
    
    Returns
    -------
    dict
        Dictionary with keys:
        - "mean": np.ndarray of shape (n_items,) with mean values
        - "std": np.ndarray of shape (n_items,) with standard errors
        - "ci_low": np.ndarray of shape (n_items,) with lower CI bounds
        - "ci_high": np.ndarray of shape (n_items,) with upper CI bounds
        - "index": List of item IDs
        - "n_boot": Number of bootstrap replicates used
        - "method": String describing the bootstrap method
    
    Examples
    --------
    >>> from py3plex.core import multinet
    >>> from py3plex.uncertainty.bootstrap import bootstrap_metric
    >>> 
    >>> # Create a network
    >>> net = multinet.multi_layer_network(directed=False)
    >>> net.add_edges([["a", "L0", "b", "L0", 1.0]], input_type="list")
    >>> 
    >>> # Define metric function
    >>> def degree_metric(network):
    ...     result = {}
    ...     for node in network.get_nodes():
    ...         result[node] = network.core_network.degree(node)
    ...     return result
    >>> 
    >>> # Bootstrap
    >>> boot_result = bootstrap_metric(
    ...     net, degree_metric, n_boot=100, unit="edges"
    ... )
    >>> boot_result["mean"]  # Mean degree values
    >>> boot_result["ci_low"]  # Lower CI bounds
    
    Notes
    -----
    - For "edges" unit: resamples edges with replacement
    - For "nodes" unit: resamples nodes with replacement
    - For "layers" unit: resamples layers with replacement
    - The metric_fn must be able to handle graphs with different structure
    """
    if n_boot <= 0:
        raise ValueError("n_boot must be positive")

    # Compute original metric to get item IDs
    original_result = metric_fn(graph)
    if not isinstance(original_result, dict):
        raise TypeError(
            "metric_fn must return a dict mapping items to values. "
            f"Got {type(original_result)}"
        )
    
    # Handle empty result
    if not original_result:
        return {
            "mean": np.array([]),
            "std": np.array([]),
            "ci_low": np.array([]),
            "ci_high": np.array([]),
            "index": [],
            "n_boot": n_boot,
            "method": f"bootstrap_{mode}_{unit}",
        }
    
    # Get sorted list of items for consistent indexing
    index = sorted(original_result.keys(), key=lambda x: str(x))
    n_items = len(index)
    
    # Determine number of jobs
    if n_jobs is None:
        n_jobs = getattr(config, 'DEFAULT_N_JOBS', 1)
    
    # Generate child seeds for deterministic parallel execution
    child_seeds = spawn_seeds(random_state, n_boot)
    
    # Prepare arguments for each bootstrap replicate
    replicate_args = [
        (graph, metric_fn, unit, mode, child_seed, index)
        for child_seed in child_seeds
    ]
    
    # Run bootstrap replicates in parallel or serial
    samples_list = parallel_map(
        _bootstrap_single_replicate,
        replicate_args,
        n_jobs=n_jobs,
        backend=getattr(config, 'DEFAULT_PARALLEL_BACKEND', 'multiprocessing'),
    )
    
    # Stack results into array: (n_boot, n_items)
    samples = np.array(samples_list)
    
    # Compute statistics
    mean = np.mean(samples, axis=0)
    # For a single replicate, ddof=1 yields NaNs; treat as 0 variability.
    ddof = 1 if n_boot > 1 else 0
    std = np.std(samples, axis=0, ddof=ddof)
    
    # Compute confidence intervals using percentile method
    alpha = 1 - ci
    lower_percentile = (alpha / 2) * 100
    upper_percentile = (1 - alpha / 2) * 100
    ci_low = np.percentile(samples, lower_percentile, axis=0)
    ci_high = np.percentile(samples, upper_percentile, axis=0)
    
    return {
        "mean": mean,
        "std": std,
        "ci_low": ci_low,
        "ci_high": ci_high,
        "index": index,
        "n_boot": n_boot,
        "method": f"bootstrap_{mode}_{unit}",
    }


def _resample_edges(
    graph: multinet.multi_layer_network,
    mode: str,
    rng: np.random.Generator,
) -> multinet.multi_layer_network:
    """Resample edges from a multilayer network.
    
    Parameters
    ----------
    graph : multi_layer_network
        Original network.
    mode : str
        "resample" for sampling with replacement, "permute" for shuffling.
    rng : np.random.Generator
        Random number generator.
    
    Returns
    -------
    multi_layer_network
        New network with resampled edges.
    """
    pass


def _resample_nodes(
    graph: multinet.multi_layer_network,
    mode: str,
    rng: np.random.Generator,
) -> multinet.multi_layer_network:
    """Resample nodes from a multilayer network.
    
    Parameters
    ----------
    graph : multi_layer_network
        Original network.
    mode : str
        "resample" for sampling with replacement, "permute" for shuffling.
    rng : np.random.Generator
        Random number generator.
    
    Returns
    -------
    multi_layer_network
        New network with subgraph induced by resampled nodes.
    """
    pass


def _resample_layers(
    graph: multinet.multi_layer_network,
    mode: str,
    rng: np.random.Generator,
) -> multinet.multi_layer_network:
    """Resample layers from a multilayer network.
    
    Parameters
    ----------
    graph : multi_layer_network
        Original network.
    mode : str
        "resample" for sampling with replacement, "permute" for shuffling.
    rng : np.random.Generator
        Random number generator.
    
    Returns
    -------
    multi_layer_network
        New network with resampled layers.
    """
    pass
