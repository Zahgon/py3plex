"""Statistical comparison utilities for counterfactual analysis.

This module provides functions to compare baseline and counterfactual
results using various statistical measures.
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from scipy import stats


def compute_delta_stats(baseline: pd.DataFrame,
                       counterfactuals: List[pd.DataFrame],
                       metric: str) -> Dict[str, float]:
    """Compute delta statistics between baseline and counterfactuals.
    
    Args:
        baseline: Baseline DataFrame
        counterfactuals: List of counterfactual DataFrames
        metric: Metric column name
        
    Returns:
        Dictionary with delta_mean, delta_std, delta_ci_low, delta_ci_high
    """
    pass


def compute_empirical_pvalue(baseline: pd.DataFrame,
                            counterfactuals: List[pd.DataFrame],
                            metric: str,
                            item_id: Any) -> float:
    """Compute empirical p-value for a specific item.
    
    The p-value represents the fraction of counterfactual runs where
    the metric value is more extreme than the baseline.
    
    Args:
        baseline: Baseline DataFrame
        counterfactuals: List of counterfactual DataFrames
        metric: Metric column name
        item_id: Item ID to analyze
        
    Returns:
        Empirical p-value (0 to 1)
    """
    pass


def compute_rank_correlation(baseline: pd.DataFrame,
                            counterfactual: pd.DataFrame,
                            metric: str,
                            method: str = "kendall") -> float:
    """Compute rank correlation between baseline and counterfactual.
    
    Args:
        baseline: Baseline DataFrame
        counterfactual: Single counterfactual DataFrame
        metric: Metric column name
        method: "kendall" (tau) or "spearman"
        
    Returns:
        Correlation coefficient (-1 to 1)
    """
    pass


def compute_topk_overlap(baseline: pd.DataFrame,
                        counterfactual: pd.DataFrame,
                        metric: str,
                        k: int) -> float:
    """Compute Jaccard overlap of top-k items.
    
    Args:
        baseline: Baseline DataFrame
        counterfactual: Single counterfactual DataFrame
        metric: Metric column name to rank by
        k: Size of top-k set
        
    Returns:
        Jaccard coefficient (0 to 1)
    """
    pass


def compute_community_stability(baseline: pd.DataFrame,
                                counterfactual: pd.DataFrame,
                                community_col: str = "community",
                                metric: str = "vi") -> float:
    """Compute community stability using variation of information or ARI.
    
    Args:
        baseline: Baseline DataFrame with community assignments
        counterfactual: Counterfactual DataFrame with community assignments
        community_col: Column name for community assignments
        metric: "vi" (variation of information) or "ari" (adjusted Rand index)
        
    Returns:
        Stability score (VI: lower is better, ARI: 1 is perfect)
    """
    pass


def stable_top_k(baseline: pd.DataFrame,
                counterfactuals: List[pd.DataFrame],
                metric: str,
                k: int,
                threshold: float = 0.8) -> List[Any]:
    """Find items stably in top-k across counterfactuals.
    
    Args:
        baseline: Baseline DataFrame
        counterfactuals: List of counterfactual DataFrames
        metric: Metric to rank by
        k: Size of top-k set
        threshold: Minimum fraction of runs to be in (0-1)
        
    Returns:
        List of item IDs that are stably in top-k
    """
    pass


def fragile_nodes(baseline: pd.DataFrame,
                 counterfactuals: List[pd.DataFrame],
                 metric: str,
                 n: int = 5) -> List[Any]:
    """Find the n most fragile items (highest CV).
    
    Args:
        baseline: Baseline DataFrame
        counterfactuals: List of counterfactual DataFrames
        metric: Metric to analyze
        n: Number of fragile items to return
        
    Returns:
        List of item IDs with highest coefficient of variation
    """
    pass


def layer_sensitivity(baseline: pd.DataFrame,
                     counterfactuals: List[pd.DataFrame],
                     metric: str,
                     layer_col: str = "layer") -> pd.DataFrame:
    """Compute per-layer sensitivity statistics.
    
    Args:
        baseline: Baseline DataFrame with layer column
        counterfactuals: List of counterfactual DataFrames
        metric: Metric to analyze
        layer_col: Column name for layer information
        
    Returns:
        DataFrame with per-layer statistics
    """
    pass
