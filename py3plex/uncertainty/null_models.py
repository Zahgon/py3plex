"""Null model engine for statistical significance testing.

This module provides utilities for generating null models of multilayer networks
and computing z-scores and p-values for observed metrics.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional
import copy

import numpy as np
import networkx as nx

from py3plex.core import multinet
from py3plex._parallel import parallel_map, spawn_seeds
from py3plex import config


def _generate_and_compute_null(args):
    """Generate a null model and compute metric on it.
    
    This is a module-level function so it can be pickled for multiprocessing.
    
    Parameters
    ----------
    args : tuple
        Tuple of (graph, metric_fn, model, seed, index)
        
    Returns
    -------
    np.ndarray
        Metric values for this null model, indexed by the index list
    """
    pass


def null_model_metric(
    graph: multinet.multi_layer_network,
    metric_fn: Callable[[multinet.multi_layer_network], Dict[Any, float]],
    n_null: int = 200,
    model: str = "degree_preserving",
    random_state: Optional[int] = None,
    n_jobs: Optional[int] = None,
) -> Dict[str, np.ndarray]:
    """Compute metric on null models for statistical significance testing.
    
    This function generates null models of the network (e.g., via degree-preserving
    rewiring) and computes the metric on each null network. It then computes
    z-scores and p-values for the observed metric values.
    
    Parameters
    ----------
    graph : multi_layer_network
        The multilayer network to analyze.
    metric_fn : callable
        Function that takes a network and returns a dict mapping items (usually
        nodes) to metric values. Must have signature:
        metric_fn(network) -> Dict[item_id, float]
    n_null : int, default=200
        Number of null model replicates to generate.
    model : str, default="degree_preserving"
        Null model type:
        - "degree_preserving": Rewire edges while preserving degree sequence
        - "erdos_renyi": Random graph with same density
        - "configuration": Configuration model matching degree distribution
    random_state : int, optional
        Random seed for reproducibility.
    n_jobs : int, optional
        Number of parallel jobs. If None, uses config.DEFAULT_N_JOBS.
        If 1, runs serially. If >1, runs in parallel.
    
    Returns
    -------
    dict
        Dictionary with keys:
        - "observed": np.ndarray of shape (n_items,) with observed metric values
        - "mean_null": np.ndarray of shape (n_items,) with mean null values
        - "std_null": np.ndarray of shape (n_items,) with std of null values
        - "zscore": np.ndarray of shape (n_items,) with z-scores
        - "pvalue": np.ndarray of shape (n_items,) with two-tailed p-values
        - "index": List of item IDs
        - "n_null": Number of null replicates used
        - "model": String describing the null model
    
    Examples
    --------
    >>> from py3plex.core import multinet
    >>> from py3plex.uncertainty.null_models import null_model_metric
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
    >>> # Compute null model statistics
    >>> null_result = null_model_metric(
    ...     net, degree_metric, n_null=100, model="degree_preserving"
    ... )
    >>> null_result["zscore"]  # Z-scores for each node
    >>> null_result["pvalue"]  # P-values for each node
    
    Notes
    -----
    - Z-scores indicate how many standard deviations the observed value is from
      the null distribution mean
    - P-values are two-tailed by default: P(|Z| >= |Z_observed|) under the null.
      For one-tailed tests, users can compute p_one_sided = p_two_sided / 2 and
      check the sign of z-score to determine the direction.
    - High |z-score| and low p-value indicate statistical significance
    """
    # Compute observed metric
    observed_result = metric_fn(graph)
    if not isinstance(observed_result, dict):
        raise TypeError(
            "metric_fn must return a dict mapping items to values. "
            f"Got {type(observed_result)}"
        )
    
    # Handle empty result
    if not observed_result:
        return {
            "observed": np.array([]),
            "mean_null": np.array([]),
            "std_null": np.array([]),
            "zscore": np.array([]),
            "pvalue": np.array([]),
            "index": [],
            "n_null": n_null,
            "model": model,
        }
    
    # Get sorted list of items for consistent indexing
    index = sorted(observed_result.keys(), key=lambda x: str(x))
    n_items = len(index)
    
    # Convert observed to array
    observed = np.array([observed_result[item] for item in index])
    
    # Determine number of jobs
    if n_jobs is None:
        n_jobs = getattr(config, 'DEFAULT_N_JOBS', 1)
    
    # Generate child seeds for deterministic parallel execution
    child_seeds = spawn_seeds(random_state, n_null)
    
    # Prepare arguments for each null model
    null_args = [
        (graph, metric_fn, model, child_seed, index)
        for child_seed in child_seeds
    ]
    
    # Generate null models and compute metrics in parallel or serial
    null_samples_list = parallel_map(
        _generate_and_compute_null,
        null_args,
        n_jobs=n_jobs,
        backend=getattr(config, 'DEFAULT_PARALLEL_BACKEND', 'multiprocessing'),
    )
    
    # Stack results into array: (n_null, n_items)
    null_samples = np.array(null_samples_list)
    
    # Compute null statistics
    mean_null = np.mean(null_samples, axis=0)
    # For a single replicate, ddof=1 yields NaNs; treat as 0 variability.
    ddof = 1 if n_null > 1 else 0
    std_null = np.std(null_samples, axis=0, ddof=ddof)
    
    # Compute z-scores (handle zero std)
    with np.errstate(divide='ignore', invalid='ignore'):
        zscore = (observed - mean_null) / std_null
        zscore = np.where(std_null == 0, 0.0, zscore)
    
    # Compute two-tailed p-values
    # P(|Z| >= |Z_observed|) = 2 * P(Z >= |Z_observed|) for symmetric distribution
    # Use empirical p-value: fraction of null samples more extreme than observed
    pvalue = np.zeros(n_items)
    for j in range(n_items):
        obs_val = observed[j]
        null_vals = null_samples[:, j]
        
        # Two-tailed: count how many null values are as extreme or more extreme
        n_more_extreme = np.sum(np.abs(null_vals - mean_null[j]) >= np.abs(obs_val - mean_null[j]))
        pvalue[j] = (n_more_extreme + 1) / (n_null + 1)  # Add 1 to avoid p=0
    
    return {
        "observed": observed,
        "mean_null": mean_null,
        "std_null": std_null,
        "zscore": zscore,
        "pvalue": pvalue,
        "index": index,
        "n_null": n_null,
        "model": model,
    }


def _generate_degree_preserving_null(
    graph: multinet.multi_layer_network,
    rng: np.random.Generator,
) -> multinet.multi_layer_network:
    """Generate a degree-preserving null model via edge rewiring.
    
    Parameters
    ----------
    graph : multi_layer_network
        Original network.
    rng : np.random.Generator
        Random number generator.
    
    Returns
    -------
    multi_layer_network
        Null model with same degree sequence but rewired edges.
    
    Notes
    -----
    Uses double-edge swap: repeatedly pick two edges (u1,v1) and (u2,v2),
    and rewire them to (u1,v2) and (u2,v1) if this doesn't create self-loops
    or duplicate edges.
    """
    pass


def _generate_erdos_renyi_null(
    graph: multinet.multi_layer_network,
    rng: np.random.Generator,
) -> multinet.multi_layer_network:
    """Generate an Erdős-Rényi null model with same density.
    
    Parameters
    ----------
    graph : multi_layer_network
        Original network.
    rng : np.random.Generator
        Random number generator.
    
    Returns
    -------
    multi_layer_network
        Null model with random edges at same density.
    """
    pass


def _generate_configuration_null(
    graph: multinet.multi_layer_network,
    rng: np.random.Generator,
) -> multinet.multi_layer_network:
    """Generate a configuration model null preserving degree distribution.
    
    Parameters
    ----------
    graph : multi_layer_network
        Original network.
    rng : np.random.Generator
        Random number generator.
    
    Returns
    -------
    multi_layer_network
        Null model matching degree distribution.
    
    Notes
    -----
    This is a simplified version that uses NetworkX's configuration model
    on the core network, then maps back to multilayer structure.
    """
    pass
