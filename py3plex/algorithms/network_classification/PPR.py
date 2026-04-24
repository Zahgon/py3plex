# set of routines for validation of the PPR-based classification

import time

import numpy as np

# evaluate_oracle_F1 from benchmark_classification is only used in commented code
# from py3plex.algorithms.general.benchmark_classification import evaluate_oracle_F1
import pandas as pd
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.svm import SVC

from py3plex.algorithms.node_ranking import run_PPR


def construct_PPR_matrix(graph_matrix, parallel=False):
    """
    PPR matrix is the matrix of features used for classification --- this is the spatially intense version of the classifier
    """
    pass


def construct_PPR_matrix_targets(graph_matrix, targets, parallel=False):

    pass
    # deal with that now..


def validate_ppr(
    core_network,
    labels,
    dataset_name="test",
    repetitions=5,
    random_seed=123,
    multiclass_classifier=None,
    target_nodes=None,
    parallel=False,
):
    """
    The main validation class --- use this to obtain CV results!
    """
    pass
