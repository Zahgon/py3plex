"""
MultiXRank: Random Walk with Restart on Universal Multilayer Networks

This module implements the MultiXRank algorithm described in:
Baptista et al. (2022), "Universal multilayer network exploration by random walk
with restart", Communications Physics, 5, 170.

MultiXRank performs random walk with restart (RWR) on a supra-heterogeneous
adjacency matrix built from multiple multiplexes connected by bipartite blocks.

References:
    - Paper: https://doi.org/10.1038/s42005-022-00937-9
    - arXiv: https://arxiv.org/abs/2106.07869
    - Package: https://github.com/anthbapt/multixrank
    - Docs: https://multixrank-doc.readthedocs.io/
"""

from typing import TYPE_CHECKING, Any, Dict, List, Optional, Tuple, Union, cast

import numpy as np
import scipy.sparse as sp

from py3plex.logging_config import get_logger

if TYPE_CHECKING:
    from py3plex.core import multinet

logger = get_logger(__name__)


class MultiXRank:
    """
    MultiXRank: Universal multilayer network exploration by random walk with restart.

    This class implements the MultiXRank algorithm for node prioritization and
    ranking in universal multilayer networks. It builds a supra-heterogeneous
    adjacency matrix from multiple multiplexes and bipartite inter-multiplex
    connections, then performs random walk with restart.

    Attributes:
        multiplexes (Dict[str, sp.spmatrix]): Dictionary of multiplex supra-adjacency matrices
        bipartite_blocks (Dict[Tuple[str, str], sp.spmatrix]): Inter-multiplex connection matrices
        restart_prob (float): Restart probability (r) for RWR
        epsilon (float): Convergence threshold
        max_iter (int): Maximum number of iterations
        node_order (Dict[str, List]): Node ordering for each multiplex
        supra_matrix (sp.spmatrix): Built supra-heterogeneous adjacency matrix
        transition_matrix (sp.spmatrix): Column-stochastic transition matrix
    """

    def __init__(
        self,
        restart_prob: float = 0.4,
        epsilon: float = 1e-6,
        max_iter: int = 100000,
        verbose: bool = True,
    ):
        """
        Initialize MultiXRank.

        Args:
            restart_prob: Restart probability (r) for RWR. Common values: 0.3-0.5
            epsilon: Convergence threshold for L1 norm of probability difference
            max_iter: Maximum number of RWR iterations
            verbose: Whether to log progress information
        """
        self.multiplexes: Dict[str, sp.spmatrix] = {}
        self.bipartite_blocks: Dict[Tuple[str, str], sp.spmatrix] = {}
        self.restart_prob = restart_prob
        self.epsilon = epsilon
        self.max_iter = max_iter
        self.verbose = verbose
        self.node_order: Dict[str, List] = {}
        self.supra_matrix: Optional[sp.spmatrix] = None
        self.transition_matrix: Optional[sp.spmatrix] = None
        self._multiplex_dims: Dict[str, int] = {}
        self._multiplex_offsets: Dict[str, int] = {}

    def add_multiplex(
        self,
        name: str,
        supra_adjacency: Union[sp.spmatrix, np.ndarray],
        node_order: Optional[List] = None,
    ):
        """
        Add a multiplex to the universal multilayer network.

        Args:
            name: Unique identifier for this multiplex
            supra_adjacency: Supra-adjacency matrix for the multiplex (can be from
                           multi_layer_network.get_supra_adjacency_matrix())
            node_order: Optional list of node IDs in the order they appear in the matrix.
                       If None, uses integer indices.
        """
        pass

    def add_bipartite_block(
        self,
        multiplex_from: str,
        multiplex_to: str,
        bipartite_matrix: Union[sp.spmatrix, np.ndarray],
        weight: float = 1.0,
    ):
        """
        Add a bipartite block connecting two multiplexes.

        Args:
            multiplex_from: Name of source multiplex
            multiplex_to: Name of target multiplex
            bipartite_matrix: Matrix of connections (rows: from, cols: to)
            weight: Optional weight to scale this bipartite block
        """
        pass

    def build_supra_heterogeneous_matrix(
        self, block_weights: Optional[Dict[Union[str, Tuple[str, str]], float]] = None
    ):
        """
        Build the supra-heterogeneous adjacency matrix S.

        This constructs the universal multilayer network matrix by:
        1. Placing each multiplex supra-adjacency on the block diagonal
        2. Adding bipartite blocks for inter-multiplex connections

        Args:
            block_weights: Optional dictionary to weight blocks. Keys can be:
                          - Multiplex names (to weight within-multiplex edges)
                          - Tuple (multiplex_from, multiplex_to) for bipartite blocks

        Returns:
            The supra-heterogeneous adjacency matrix
        """
        pass

    def column_normalize(self, handle_dangling: str = "uniform") -> sp.spmatrix:
        """
        Column-normalize the supra-heterogeneous matrix to create a stochastic transition matrix.

        This ensures each column sums to 1, making the matrix suitable for RWR.

        Args:
            handle_dangling: How to handle dangling nodes (columns with zero sum):
                           - 'uniform': Distribute mass uniformly across all nodes
                           - 'self': Add self-loop (mass stays at the node)
                           - 'ignore': Leave as zero (not recommended for RWR)

        Returns:
            Column-stochastic transition matrix
        """
        pass

    def random_walk_with_restart(
        self,
        seed_nodes: Union[List[int], Dict[str, List], np.ndarray],
        seed_weights: Optional[np.ndarray] = None,
        multiplex_name: Optional[str] = None,
    ) -> np.ndarray:
        """
        Perform Random Walk with Restart (RWR) from seed nodes.

        Args:
            seed_nodes: Seed node specification. Can be:
                       - List of global indices in the supra-matrix
                       - Dict mapping multiplex names to lists of local node indices
                       - NumPy array of global indices
            seed_weights: Optional weights for seed nodes (must match length of seed_nodes).
                         If None, uniform weights are used.
            multiplex_name: If seed_nodes is a list/array of local indices, specify
                          which multiplex they belong to

        Returns:
            Steady-state probability vector (length = total nodes across all multiplexes)
        """
        pass

    def _convert_seed_nodes_to_global(
        self,
        seed_nodes: Union[List[int], Dict[str, List], np.ndarray],
        multiplex_name: Optional[str] = None,
    ) -> List[int]:
        """
        Convert seed node specification to global indices.

        Args:
            seed_nodes: Seed nodes in various formats
            multiplex_name: Multiplex name if seed_nodes are local indices

        Returns:
            List of global indices in the supra-matrix
        """
        pass

    def aggregate_scores(
        self, scores: np.ndarray, aggregation: str = "sum"
    ) -> Dict[str, Dict]:
        """
        Aggregate scores per multiplex and optionally per physical node.

        Args:
            scores: Probability vector from RWR (length = total supra-matrix dimension)
            aggregation: How to aggregate scores ('sum', 'mean', 'max')

        Returns:
            Dictionary mapping multiplex names to dictionaries of node scores
        """
        pass

    def get_top_ranked(
        self,
        scores: np.ndarray,
        k: int = 10,
        multiplex: Optional[str] = None,
        exclude_seeds: bool = True,
        seed_nodes: Optional[Union[List[int], Dict[str, List]]] = None,
    ) -> List[Tuple]:
        """
        Get top-k ranked nodes from RWR scores.

        Args:
            scores: Probability vector from RWR
            k: Number of top nodes to return
            multiplex: If specified, only return nodes from this multiplex
            exclude_seeds: Whether to exclude seed nodes from results
            seed_nodes: Seed nodes to exclude (if exclude_seeds=True)

        Returns:
            List of (global_index, score) tuples, sorted by score descending
        """
        pass


def multixrank_from_py3plex_networks(
    networks: Dict[str, "multinet.multi_layer_network"],
    bipartite_connections: Optional[
        Dict[Tuple[str, str], Union[sp.spmatrix, np.ndarray]]
    ] = None,
    seed_nodes: Optional[Dict[str, List]] = None,
    restart_prob: float = 0.4,
    epsilon: float = 1e-6,
    max_iter: int = 100000,
    verbose: bool = True,
) -> Tuple[MultiXRank, np.ndarray]:
    """
    Convenience function to run MultiXRank on py3plex multi_layer_network objects.

    Args:
        networks: Dictionary mapping names to multi_layer_network objects
        bipartite_connections: Optional dict of inter-network connection matrices
        seed_nodes: Dict mapping network names to lists of seed node IDs
        restart_prob: Restart probability for RWR
        epsilon: Convergence threshold
        max_iter: Maximum iterations
        verbose: Whether to log progress

    Returns:
        Tuple of (MultiXRank object, scores array)

    Example:
        >>> from py3plex.core import multinet
        >>> net1 = multinet.multi_layer_network()
        >>> net1.load_network('network1.edgelist', ...)
        >>> net2 = multinet.multi_layer_network()
        >>> net2.load_network('network2.edgelist', ...)
        >>>
        >>> networks = {'net1': net1, 'net2': net2}
        >>> seed_nodes = {'net1': ['node1', 'node2']}
        >>>
        >>> mxr, scores = multixrank_from_py3plex_networks(
        ...     networks, seed_nodes=seed_nodes
        ... )
        >>>
        >>> # Get aggregated scores per network
        >>> aggregated = mxr.aggregate_scores(scores)
    """
    pass
