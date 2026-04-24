"""
Advanced random graph generators for multilayer networks.

Implements multilayer variants of:
- Erdős-Rényi (ER) models
- Barabási-Albert (BA) preferential attachment
- Stochastic Block Models (SBM)
- Multilayer SBM with inter-layer dependencies

Authors: py3plex contributors
Date: 2025
"""

from typing import List, Optional, Union
import numpy as np
import networkx as nx


def multilayer_barabasi_albert(
    n: int,
    m: int,
    num_layers: int,
    interlayer_prob: float = 0.1,
    directed: bool = False,
    seed: Optional[int] = None
) -> Union[nx.MultiGraph, nx.MultiDiGraph]:
    """Generate multilayer Barabási-Albert preferential attachment network.
    
    Creates a scale-free network in each layer with preferential attachment,
    plus random inter-layer connections.
    
    Args:
        n: Number of nodes per layer
        m: Number of edges to attach from new node (m < n)
        num_layers: Number of layers
        interlayer_prob: Probability of inter-layer edges (must be in [0, 1])
        directed: Whether to create directed networks
        seed: Random seed for reproducibility
        
    Returns:
        NetworkX MultiGraph or MultiDiGraph with multilayer structure
        
    Raises:
        ValueError: If parameters are invalid (n <= 0, m <= 0, m >= n, 
                   num_layers <= 0, or interlayer_prob not in [0, 1])
        
    Algorithm:
        For each layer:
        1. Generate BA network with preferential attachment
        2. Add inter-layer edges between corresponding nodes
        
    References:
        - Barabási, A. L., & Albert, R. (1999). "Emergence of scaling in
          random networks." Science, 286(5439), 509-512.
        - Gómez, S., et al. (2013). "Diffusion dynamics on multiplex networks."
          Physical Review Letters, 110(2), 028701.
    """
    # Parameter validation
    if n <= 0:
        raise ValueError(f"n must be positive, got {n}")
    if m <= 0:
        raise ValueError(f"m must be positive, got {m}")
    if m >= n:
        raise ValueError(f"m must be less than n, got m={m}, n={n}")
    if num_layers <= 0:
        raise ValueError(f"num_layers must be positive, got {num_layers}")
    if not 0 <= interlayer_prob <= 1:
        raise ValueError(f"interlayer_prob must be in [0, 1], got {interlayer_prob}")
    
    # Initialize RNG consistently
    rng = np.random.RandomState(seed)
    
    # Use RNG to generate seed for NetworkX functions
    nx_seed = None if seed is None else rng.randint(0, 2**31)
    
    if directed:
        G = nx.MultiDiGraph()
    else:
        G = nx.MultiGraph()
    
    # Generate BA network for each layer
    for layer in range(num_layers):
        layer_graph = nx.barabasi_albert_graph(n, m, seed=nx_seed)
        
        # Add nodes with layer information
        for node in layer_graph.nodes():
            G.add_node((node, layer), layer=layer)
        
        # Add edges within layer
        for u, v in layer_graph.edges():
            G.add_edge((u, layer), (v, layer), layer=layer, edge_type='intra')
    
    # Add inter-layer edges
    if interlayer_prob > 0:
        for node in range(n):
            for l1 in range(num_layers):
                for l2 in range(l1 + 1, num_layers):
                    if rng.random() < interlayer_prob:
                        G.add_edge(
                            (node, l1), (node, l2),
                            edge_type='inter',
                            layers=(l1, l2)
                        )
    
    return G


def multilayer_stochastic_block_model(
    block_sizes: List[int],
    block_probs: np.ndarray,
    num_layers: int,
    interlayer_prob: float = 0.1,
    directed: bool = False,
    seed: Optional[int] = None
) -> Union[nx.MultiGraph, nx.MultiDiGraph]:
    """Generate multilayer stochastic block model network.
    
    Creates networks with community structure in each layer, where edges
    within and between blocks follow specified probabilities.
    
    Args:
        block_sizes: List of block sizes (number of nodes in each block)
        block_probs: Matrix of edge probabilities between blocks (k x k)
        num_layers: Number of layers
        interlayer_prob: Probability of inter-layer edges (must be in [0, 1])
        directed: Whether to create directed networks
        seed: Random seed for reproducibility
        
    Returns:
        NetworkX MultiGraph or MultiDiGraph with block structure
        
    Raises:
        ValueError: If parameters are invalid (empty block_sizes, num_layers <= 0,
                   or interlayer_prob not in [0, 1])
        
    Example:
        >>> # Two blocks with strong within-block, weak between-block connections
        >>> sizes = [50, 50]
        >>> probs = np.array([[0.8, 0.1], [0.1, 0.8]])
        >>> G = multilayer_stochastic_block_model(sizes, probs, num_layers=3)
        
    References:
        - Holland, P. W., et al. (1983). "Stochastic blockmodels."
          Social Networks, 5(2), 109-137.
        - Bazzi, M., et al. (2016). "Community detection in temporal multilayer
          networks." SIAM Journal on Applied Mathematics, 76(2), 504-537.
    """
    # Parameter validation
    if not block_sizes:
        raise ValueError("block_sizes cannot be empty")
    if any(s <= 0 for s in block_sizes):
        raise ValueError(f"All block sizes must be positive, got {block_sizes}")
    if num_layers <= 0:
        raise ValueError(f"num_layers must be positive, got {num_layers}")
    if not 0 <= interlayer_prob <= 1:
        raise ValueError(f"interlayer_prob must be in [0, 1], got {interlayer_prob}")
    
    # Initialize RNG consistently
    rng = np.random.RandomState(seed)
    
    # Use RNG to generate seed for NetworkX functions
    nx_seed = None if seed is None else rng.randint(0, 2**31)
    
    if directed:
        G = nx.MultiDiGraph()
    else:
        G = nx.MultiGraph()
    
    # Generate SBM for each layer
    for layer in range(num_layers):
        layer_graph = nx.stochastic_block_model(
            block_sizes, block_probs, directed=directed, seed=nx_seed
        )
        
        # Add nodes with layer information
        for node, data in layer_graph.nodes(data=True):
            G.add_node((node, layer), layer=layer, block=data.get('block', 0))
        
        # Add edges within layer
        for u, v in layer_graph.edges():
            G.add_edge((u, layer), (v, layer), layer=layer, edge_type='intra')
    
    # Add inter-layer edges (between corresponding nodes)
    if interlayer_prob > 0:
        total_nodes = sum(block_sizes)
        for node in range(total_nodes):
            for l1 in range(num_layers):
                for l2 in range(l1 + 1, num_layers):
                    if rng.random() < interlayer_prob:
                        G.add_edge(
                            (node, l1), (node, l2),
                            edge_type='inter',
                            layers=(l1, l2)
                        )
    
    return G


def multilayer_sbm_with_dependencies(
    block_sizes: List[int],
    intralayer_probs: List[np.ndarray],
    interlayer_probs: np.ndarray,
    directed: bool = False,
    seed: Optional[int] = None
) -> Union[nx.MultiGraph, nx.MultiDiGraph]:
    """Generate multilayer SBM with layer-dependent block probabilities.
    
    Each layer can have different within/between block connection probabilities,
    and inter-layer connections depend on block membership.
    
    Args:
        block_sizes: List of block sizes
        intralayer_probs: List of probability matrices, one per layer
        interlayer_probs: 3D array of inter-layer edge probabilities [layer1, layer2, block]
        directed: Whether to create directed networks
        seed: Random seed for reproducibility
        
    Returns:
        NetworkX MultiGraph or MultiDiGraph with dependent block structure
        
    Raises:
        ValueError: If parameters are invalid (empty block_sizes, empty intralayer_probs)
        
    Example:
        >>> sizes = [30, 30]
        >>> # Different connectivity patterns in each layer
        >>> layer1_probs = np.array([[0.9, 0.1], [0.1, 0.9]])
        >>> layer2_probs = np.array([[0.5, 0.5], [0.5, 0.5]])
        >>> intralayer = [layer1_probs, layer2_probs]
        >>> # Inter-layer connections depend on blocks
        >>> interlayer = np.zeros((2, 2, 2))
        >>> interlayer[0, 1, 0] = 0.8  # Block 0: strong coupling
        >>> interlayer[0, 1, 1] = 0.2  # Block 1: weak coupling
        >>> G = multilayer_sbm_with_dependencies(sizes, intralayer, interlayer)
        
    References:
        - Peixoto, T. P. (2015). "Inferring the mesoscale structure of layered,
          edge-valued, and time-varying networks." Physical Review E, 92(4), 042807.
    """
    pass


def multilayer_erdos_renyi(
    n: int,
    p: float,
    num_layers: int,
    interlayer_prob: float = 0.1,
    directed: bool = False,
    seed: Optional[int] = None
) -> Union[nx.MultiGraph, nx.MultiDiGraph]:
    """Generate multilayer Erdős-Rényi random network.
    
    Creates independent ER graphs in each layer with inter-layer connections.
    
    Args:
        n: Number of nodes per layer
        p: Intra-layer edge probability (must be in [0, 1])
        num_layers: Number of layers
        interlayer_prob: Probability of inter-layer edges (must be in [0, 1])
        directed: Whether to create directed networks
        seed: Random seed for reproducibility
        
    Returns:
        NetworkX MultiGraph or MultiDiGraph
        
    Raises:
        ValueError: If parameters are invalid (n <= 0, p not in [0, 1], 
                   num_layers <= 0, or interlayer_prob not in [0, 1])
        
    References:
        - Erdős, P., & Rényi, A. (1960). "On the evolution of random graphs."
          Publication of the Mathematical Institute of the Hungarian Academy
          of Sciences, 5(1), 17-60.
    """
    # Parameter validation
    if n <= 0:
        raise ValueError(f"n must be positive, got {n}")
    if not 0 <= p <= 1:
        raise ValueError(f"p must be in [0, 1], got {p}")
    if num_layers <= 0:
        raise ValueError(f"num_layers must be positive, got {num_layers}")
    if not 0 <= interlayer_prob <= 1:
        raise ValueError(f"interlayer_prob must be in [0, 1], got {interlayer_prob}")
    
    # Initialize RNG consistently
    rng = np.random.RandomState(seed)
    
    # Use RNG to generate seed for NetworkX functions
    nx_seed = None if seed is None else rng.randint(0, 2**31)
    
    if directed:
        G = nx.MultiDiGraph()
    else:
        G = nx.MultiGraph()
    
    # Generate ER network for each layer
    for layer in range(num_layers):
        layer_graph = nx.erdos_renyi_graph(n, p, seed=nx_seed, directed=directed)
        
        # Add nodes with layer information
        for node in layer_graph.nodes():
            G.add_node((node, layer), layer=layer)
        
        # Add edges within layer
        for u, v in layer_graph.edges():
            G.add_edge((u, layer), (v, layer), layer=layer, edge_type='intra')
    
    # Add inter-layer edges
    if interlayer_prob > 0:
        for node in range(n):
            for l1 in range(num_layers):
                for l2 in range(l1 + 1, num_layers):
                    if rng.random() < interlayer_prob:
                        G.add_edge(
                            (node, l1), (node, l2),
                            edge_type='inter',
                            layers=(l1, l2)
                        )
    
    return G


def multilayer_configuration_model(
    degree_sequences: List[List[int]],
    interlayer_edges: int = 0,
    directed: bool = False,
    seed: Optional[int] = None
) -> Union[nx.MultiGraph, nx.MultiDiGraph]:
    """Generate multilayer network with specified degree sequences.
    
    Creates networks where each layer has a specific degree distribution.
    
    Args:
        degree_sequences: List of degree sequences, one per layer
        interlayer_edges: Number of random inter-layer edges to add (must be >= 0)
        directed: Whether to create directed networks
        seed: Random seed for reproducibility
        
    Returns:
        NetworkX MultiGraph or MultiDiGraph
        
    Raises:
        ValueError: If parameters are invalid (empty degree_sequences or interlayer_edges < 0)
        
    References:
        - Newman, M. E. (2003). "The structure and function of complex networks."
          SIAM Review, 45(2), 167-256.
    """
    pass
