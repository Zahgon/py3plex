# label propagation routines

# Import the actual implementations from label_propagation module
from .label_propagation import (
    label_propagation,
    label_propagation_normalization,
    normalize_amplify_freq,
    normalize_exp,
    normalize_initial_matrix_freq,
    validate_label_propagation,
)

# label propagation algorithms:
import time
from typing import Any, List, Optional

import numpy as np
import pandas as pd
import scipy.sparse as sp
from sklearn.metrics import f1_score
from sklearn.model_selection import ShuffleSplit


def benchmark_classification(
    matrix: sp.spmatrix,
    labels: np.ndarray,
    alpha_value: float = 0.85,
    iterations: int = 30,
    normalization_scheme: str = "freq",
    dataset_name: str = "example",
    verbose: bool = False,
    test_size: Optional[float] = None,
) -> pd.DataFrame:

    # check whether this is integer-based partitioning..
    pass


def label_propagation_tf() -> None:
    # todo..
    pass


__all__ = [
    "label_propagation",
    "label_propagation_normalization",
    "normalize_initial_matrix_freq",
    "normalize_amplify_freq",
    "normalize_exp",
    "benchmark_classification",
    "label_propagation_tf",
    "validate_label_propagation",
]
