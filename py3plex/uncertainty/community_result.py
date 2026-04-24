"""Probabilistic community detection result with uncertainty quantification.

This module provides ProbabilisticCommunityResult, which extends CommunityDistribution
to provide a backward-compatible interface for DSL v2 community queries with UQ.

The key design principle: maintain deterministic behavior by default, enable
probabilistic behavior when UQ is explicitly requested.

Examples
--------
>>> from py3plex.uncertainty import ProbabilisticCommunityResult
>>> from py3plex.core import multinet
>>> 
>>> # Create network
>>> net = multinet.multi_layer_network(directed=False)
>>> # ... add nodes/edges ...
>>> 
>>> # Deterministic (backward compatible)
>>> result = detect_communities_probabilistic(net, n_runs=1)
>>> result.labels  # Hard labels: Dict[node, community_id]
>>> 
>>> # Probabilistic (UQ-enabled)
>>> result = detect_communities_probabilistic(net, n_runs=50, seed=42)
>>> result.probs  # Membership probabilities: Dict[node, Dict[comm_id, prob]]
>>> result.entropy  # Per-node entropy: Dict[node, float]
>>> result.confidence  # Per-node confidence: Dict[node, float]
>>> result.to_pandas(expand_uncertainty=True)  # Full uncertainty columns
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
import warnings

import numpy as np
import pandas as pd

from .partition import CommunityDistribution, partition_array_to_dict
from py3plex.exceptions import AlgorithmError


class ProbabilisticCommunityResult:
    """Probabilistic community detection result with backward compatibility.
    
    This class wraps CommunityDistribution to provide:
    1. Backward-compatible hard labels (deterministic view)
    2. Probabilistic membership distributions (uncertainty view)
    3. Node-level uncertainty metrics (entropy, confidence)
    4. Community-level stability metrics
    5. Partition-space variability metrics
    
    Parameters
    ----------
    distribution : CommunityDistribution
        The underlying distribution of community partitions.
    consensus_method : str, default='medoid'
        Method for computing consensus partition ('medoid' or 'cluster_coassoc').
    
    Attributes
    ----------
    n_nodes : int
        Number of nodes in the network.
    n_partitions : int
        Number of partitions in the ensemble.
    is_deterministic : bool
        True if only one partition (no uncertainty).
    
    Examples
    --------
    >>> # Create from CommunityDistribution
    >>> dist = CommunityDistribution(partitions=[...], nodes=[...])
    >>> result = ProbabilisticCommunityResult(dist)
    >>> 
    >>> # Access deterministic labels (backward compatible)
    >>> labels = result.labels  # Dict[node, community_id]
    >>> 
    >>> # Access probabilistic information (if n_partitions > 1)
    >>> if not result.is_deterministic:
    ...     probs = result.probs  # Dict[node, Dict[comm_id, prob]]
    ...     entropy = result.entropy  # Dict[node, float]
    ...     confidence = result.confidence  # Dict[node, float]
    """
    
    def __init__(
        self,
        distribution: CommunityDistribution,
        consensus_method: str = 'medoid',
    ):
        """Initialize probabilistic community result."""
        self._dist = distribution
        self._consensus_method = consensus_method
        
        # Lazy evaluation caches
        self._consensus_partition: Optional[np.ndarray] = None
        self._labels_dict: Optional[Dict[Any, int]] = None
        self._probs_dict: Optional[Dict[Any, Dict[int, float]]] = None
        self._entropy_dict: Optional[Dict[Any, float]] = None
        self._confidence_dict: Optional[Dict[Any, float]] = None
        self._margin_dict: Optional[Dict[Any, float]] = None
        
        # Community-level metrics cache
        self._community_stability: Optional[Dict[int, Dict[str, float]]] = None
        
        # Partition-space metrics cache
        self._partition_metrics: Optional[Dict[str, Any]] = None
    
    @property
    def n_nodes(self) -> int:
        """Number of nodes."""
        pass
    
    @property
    def n_partitions(self) -> int:
        """Number of partitions in the ensemble."""
        pass
    
    @property
    def is_deterministic(self) -> bool:
        """True if this is a deterministic result (single partition)."""
        pass
    
    @property
    def nodes(self) -> List[Any]:
        """List of node identifiers."""
        return self._dist.nodes
    
    @property
    def labels(self) -> Dict[Any, int]:
        """Hard community labels (consensus partition).
        
        This provides backward-compatible deterministic labels.
        For n_partitions=1, returns the single partition.
        For n_partitions>1, returns consensus (medoid or cluster-based).
        
        Returns
        -------
        dict
            Mapping from node to community ID.
        
        Examples
        --------
        >>> result = ProbabilisticCommunityResult(dist)
        >>> labels = result.labels
        >>> labels[('A', 'social')]
        0
        """
        pass
    
    @property
    def probs(self) -> Dict[Any, Dict[int, float]]:
        """Membership probabilities P(node in community).
        
        Requires n_partitions > 1. For deterministic results (n_partitions=1),
        returns probabilities of 1.0 for assigned community.
        
        Returns
        -------
        dict
            Nested dict: {node: {community_id: probability}}
        
        Raises
        ------
        AlgorithmError
            If label alignment has not been performed for n_partitions > 1.
        
        Examples
        --------
        >>> result = ProbabilisticCommunityResult(dist)
        >>> probs = result.probs
        >>> probs[('A', 'social')]
        {0: 0.8, 1: 0.15, 2: 0.05}
        """
        pass
    
    @property
    def entropy(self) -> Dict[Any, float]:
        """Per-node entropy H(community assignment).
        
        Higher entropy indicates more uncertainty in community assignment.
        For deterministic results, entropy is 0.0.
        
        Returns
        -------
        dict
            Mapping from node to entropy value (in bits).
        
        Examples
        --------
        >>> result = ProbabilisticCommunityResult(dist)
        >>> entropy = result.entropy
        >>> entropy[('A', 'social')]
        0.75  # Some uncertainty in assignment
        """
        pass
    
    @property
    def confidence(self) -> Dict[Any, float]:
        """Per-node confidence (max membership probability).
        
        Confidence is the probability of the most likely community.
        For deterministic results, confidence is 1.0.
        
        Returns
        -------
        dict
            Mapping from node to confidence value in [0, 1].
        
        Examples
        --------
        >>> result = ProbabilisticCommunityResult(dist)
        >>> confidence = result.confidence
        >>> confidence[('A', 'social')]
        0.85  # 85% probability of consensus community
        """
        pass
    
    @property
    def margin(self) -> Dict[Any, float]:
        """Per-node margin (difference between top 2 membership probabilities).
        
        Margin measures how much more likely the top community is compared to
        the second most likely. Higher margin = more confident assignment.
        For deterministic results, margin is 1.0.
        
        Returns
        -------
        dict
            Mapping from node to margin value in [0, 1].
        
        Examples
        --------
        >>> result = ProbabilisticCommunityResult(dist)
        >>> margin = result.margin
        >>> margin[('A', 'social')]
        0.65  # Top community 65% more likely than second
        """
        pass
    
    @property
    def community_stability(self) -> Dict[int, Dict[str, float]]:
        """Per-community stability metrics.
        
        For each community in the consensus partition, computes:
        - persistence: Fraction of partitions where community exists
        - size_mean: Mean community size across partitions
        - size_std: Standard deviation of community size
        - size_cv: Coefficient of variation (std/mean)
        
        Returns
        -------
        dict
            Nested dict: {community_id: {metric: value}}
        
        Examples
        --------
        >>> result = ProbabilisticCommunityResult(dist)
        >>> stability = result.community_stability
        >>> stability[0]
        {'persistence': 0.95, 'size_mean': 12.5, 'size_std': 1.2, 'size_cv': 0.096}
        """
        pass
    
    def _compute_community_stability(self) -> Dict[int, Dict[str, float]]:
        """Compute community-level stability metrics."""
        pass
    
    @property
    def partition_metrics(self) -> Dict[str, Any]:
        """Partition-space variability metrics.
        
        Computes distribution of partition similarity metrics:
        - vi_mean, vi_std: Variation of Information statistics
        - ari_mean, ari_std: Adjusted Rand Index statistics
        - nmi_mean, nmi_std: Normalized Mutual Information statistics
        
        Returns
        -------
        dict
            Dictionary with summary statistics for partition similarities.
        
        Examples
        --------
        >>> result = ProbabilisticCommunityResult(dist)
        >>> metrics = result.partition_metrics
        >>> metrics['vi_mean']
        0.25  # Average VI distance between partitions
        """
        pass
    
    def _compute_partition_metrics(self) -> Dict[str, Any]:
        """Compute partition-space variability metrics."""
        pass
    
    def to_dict(self, include_probs: bool = False) -> Dict[str, Any]:
        """Export result as dictionary.
        
        Parameters
        ----------
        include_probs : bool, default=False
            If True, include full membership probability distributions.
        
        Returns
        -------
        dict
            Dictionary with community information.
        
        Examples
        --------
        >>> result = ProbabilisticCommunityResult(dist)
        >>> d = result.to_dict(include_probs=True)
        >>> d.keys()
        dict_keys(['labels', 'entropy', 'confidence', 'probs', ...])
        """
        result = {
            'labels': self.labels,
            'entropy': self.entropy,
            'confidence': self.confidence,
            'margin': self.margin,
            'is_deterministic': self.is_deterministic,
            'n_partitions': self.n_partitions,
        }
        
        if include_probs or not self.is_deterministic:
            result['probs'] = self.probs
        
        if not self.is_deterministic:
            result['community_stability'] = self.community_stability
            result['partition_metrics'] = self.partition_metrics
        
        return result
    
    def to_pandas(self, expand_uncertainty: bool = False) -> pd.DataFrame:
        """Export result as pandas DataFrame.
        
        Parameters
        ----------
        expand_uncertainty : bool, default=False
            If True, expand uncertainty information into separate columns:
            - community_id: Hard label
            - community_confidence: Max probability
            - membership_entropy: Entropy
            - membership_margin: Margin
            - p_comm_0, p_comm_1, ...: Top-k membership probabilities
        
        Returns
        -------
        pd.DataFrame
            DataFrame with one row per node.
        
        Examples
        --------
        >>> result = ProbabilisticCommunityResult(dist)
        >>> df = result.to_pandas(expand_uncertainty=True)
        >>> df.columns
        Index(['id', 'community_id', 'community_confidence', 
               'membership_entropy', 'membership_margin', 
               'p_comm_0', 'p_comm_1', ...])
        """
        labels = self.labels
        entropy = self.entropy
        confidence = self.confidence
        margin = self.margin
        
        data = []
        for node in self.nodes:
            row = {
                'id': node,
                'community_id': labels[node],
            }
            
            if expand_uncertainty:
                row['community_confidence'] = confidence[node]
                row['membership_entropy'] = entropy[node]
                row['membership_margin'] = margin[node]
                
                # Add top-k membership probabilities
                if not self.is_deterministic:
                    node_probs = self.probs[node]
                    # Sort by probability descending
                    sorted_probs = sorted(
                        node_probs.items(),
                        key=lambda x: x[1],
                        reverse=True
                    )
                    # Add top-k (e.g., top 3)
                    topk = min(3, len(sorted_probs))
                    for k in range(topk):
                        if k < len(sorted_probs):
                            comm_id, prob = sorted_probs[k]
                            row[f'p_comm_{comm_id}'] = prob
            
            data.append(row)
        
        return pd.DataFrame(data)
