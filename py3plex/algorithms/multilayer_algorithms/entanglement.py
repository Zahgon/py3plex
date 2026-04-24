#!/usr/bin/env python3
"""Authors: Benjamin Renoust (github.com/renoust)
Date: 2018/02/13
Description: Loads a Detangler JSON format graph and compute unweighted entanglement analysis with Py3Plex
"""
import itertools
import math
import sys
from typing import Any, Dict, List, Tuple

import numpy as np
from scipy import spatial
from scipy.sparse.csgraph import connected_components, csgraph_from_dense

from ...logging_config import get_logger

logger = get_logger(__name__)
logger.info("Python version: %s", sys.version)


# Build the R and C matrix
def build_occurrence_matrix(network: Any) -> Tuple[np.ndarray, List[Any]]:
    """
    Build occurrence matrix from multilayer network.

    Args:
        network: Multilayer network object

    Returns:
        Tuple of (c_matrix, layers) where c_matrix is the normalized occurrence matrix
        and layers is the list of layer names
    """
    pass


# proceeds with block decomposition
def compute_blocks(c_matrix: np.ndarray) -> Tuple[List[List[int]], List[np.ndarray]]:
    """
    Compute block decomposition of occurrence matrix.

    Args:
        c_matrix: Occurrence matrix

    Returns:
        Tuple of (indices, blocks) where indices are the layer indices in each block
        and blocks are the submatrices for each block
    """
    pass


# computes entanglement for one block
def compute_entanglement(block_matrix: np.ndarray) -> Tuple[List[float], List[float]]:
    """
    Compute entanglement metrics for a block.

    Args:
        block_matrix: Block submatrix

    Returns:
        Tuple of ([intensity, homogeneity, normalized_homogeneity], gamma_layers)
    """
    pass


def compute_entanglement_analysis(network: Any) -> List[Dict[str, Any]]:
    """
    Compute full entanglement analysis for a multilayer network.

    Args:
        network: Multilayer network object

    Returns:
        List of block analysis dictionaries with entanglement metrics
    """
    pass


if __name__ == "__main__":
    # Example usage - requires a network object to be defined
    #
    # logger.info("%d connected components of layers", len(analysis))
    # for i, b in enumerate(analysis):
    #     logger.info("--- block %d", i)
    #     logger.info("Covering layers: %s", layer_labels)
    #
    #     logger.info("Entanglement intensity: %f", b["Entanglement intensity"])
    #     logger.info("Layer entanglement: %s", b["Layer entanglement"])
    #     logger.info("Entanglement homogeneity: %f", b["Entanglement homogeneity"])
    #     logger.info("Normalized homogeneity: %f", b["Normalized homogeneity"])
    pass
