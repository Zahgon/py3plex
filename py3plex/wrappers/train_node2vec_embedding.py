# wrapper for the C++ version of the Node2Vec algorithm
import ast
import multiprocessing as mp
import os
import shutil
import subprocess
import tempfile
import time
from typing import Any, List, Optional, Tuple

from sklearn import linear_model
from sklearn.multiclass import OneVsRestClassifier

from py3plex.core.nx_compat import nx_info
from py3plex.exceptions import ExternalToolError

from ..logging_config import get_logger
from .benchmark_nodes import benchmark_node_classification

logger = get_logger(__name__)

# Default binary path - can be overridden by environment variable
DEFAULT_NODE2VEC_BINARY = os.environ.get("PY3PLEX_NODE2VEC_BINARY", "./node2vec")


def call_node2vec_binary(
    input_graph: str,
    output_graph: str,
    p: float = 1,
    q: float = 1,
    dimension: int = 128,
    directed: bool = False,
    weighted: bool = True,
    binary: Optional[str] = None,
    timeout: int = 300,
) -> None:
    """
    Call the Node2Vec C++ binary with specified parameters.

    Args:
        input_graph: Path to input graph file
        output_graph: Path to output embedding file
        p: Return parameter
        q: In-out parameter
        dimension: Embedding dimension
        directed: Whether graph is directed
        weighted: Whether graph is weighted
        binary: Path to node2vec binary (defaults to PY3PLEX_NODE2VEC_BINARY env var or "./node2vec")
        timeout: Maximum execution time in seconds

    Raises:
        ExternalToolError: If binary is not found or execution fails
    """
    if binary is None:
        binary = DEFAULT_NODE2VEC_BINARY

    # Check if binary exists
    if not os.path.isfile(binary) and not shutil.which(binary):
        raise ExternalToolError(
            f"Node2Vec binary not found at '{binary}'. "
            f"Please install node2vec and set the path via the 'binary' parameter "
            f"or the PY3PLEX_NODE2VEC_BINARY environment variable. "
            f"See: https://github.com/snap-stanford/snap/tree/master/examples/node2vec"
        )

    input_params: List[str] = []
    input_params.append(binary)
    input_params.append("-i:" + input_graph)
    input_params.append("-o:" + output_graph)
    input_params.append("-d:" + str(dimension))
    input_params.append("-p:" + str(p))
    input_params.append("-q:" + str(q))
    input_params.append("-v")
    logger.info("Node2vec parameters: %s", " ".join(input_params))
    if directed:
        input_params.append("-d")
    if weighted:
        input_params.append("-w")

    try:
        result = subprocess.run(
            input_params,
            check=True,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        logger.debug("Node2Vec output: %s", result.stdout)
    except subprocess.TimeoutExpired as e:
        raise ExternalToolError(
            f"Node2Vec execution timed out after {timeout} seconds. "
            f"Consider increasing the timeout or reducing the graph size."
        ) from e
    except subprocess.CalledProcessError as e:
        raise ExternalToolError(
            f"Node2Vec execution failed with exit code {e.returncode}. "
            f"stdout: {e.stdout}\nstderr: {e.stderr}"
        ) from e
    except FileNotFoundError as e:
        raise ExternalToolError(
            f"Failed to execute Node2Vec binary at '{binary}': {e}"
        ) from e


def n2v_embedding(
    G: Any,
    targets: Any,
    verbose: bool = False,
    sample_size: float = 0.5,
    outfile_name: str = "test.emb",
    p: Optional[float] = None,
    q: Optional[float] = None,
    binary_path: Optional[str] = None,
    parameter_range: Optional[List[float]] = None,
    embedding_dimension: int = 128,
    timeout: int = 300,
) -> None:
    """
    Train Node2Vec embeddings with parameter optimization.

    Args:
        G: NetworkX graph
        targets: Target labels for nodes
        verbose: Whether to print verbose output
        sample_size: Sample size for training
        outfile_name: Output embedding file name
        p: Return parameter (None triggers grid search)
        q: In-out parameter (None triggers grid search)
        binary_path: Path to node2vec binary (defaults to PY3PLEX_NODE2VEC_BINARY env var or "./node2vec")
        parameter_range: Range of parameters to search
        embedding_dimension: Dimension of embeddings
        timeout: Maximum execution time in seconds per call
    """
    pass


def learn_embedding(
    core_network: Any,
    labels: Optional[List[Any]] = None,
    ssize: float = 0.5,
    embedding_outfile: str = "out.emb",
    p: float = 0.1,
    q: float = 0.1,
    binary_path: Optional[str] = None,
    parameter_range: str = "[0.25,0.50,1,2,4]",
    timeout: int = 300,
) -> Tuple[str, float]:
    """
    Learn node embeddings for a network.

    Args:
        core_network: NetworkX graph
        labels: Node labels
        ssize: Sample size
        embedding_outfile: Output file for embeddings
        p: Return parameter
        q: In-out parameter
        binary_path: Path to node2vec binary (defaults to PY3PLEX_NODE2VEC_BINARY env var or "./node2vec")
        parameter_range: String representation of parameter range list
        timeout: Maximum execution time in seconds per call

    Returns:
        Tuple of (method_name, elapsed_time)
    """
    pass
