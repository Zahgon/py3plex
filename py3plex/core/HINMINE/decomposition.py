# this is the code for the network decomposition

from collections import defaultdict
from math import log

import numpy as np


def aggregate_sum(input_thing, classes, universal_set):
    pass


def aggregate_weighted_sum(input_thing, classes, universal_set):
    pass


def get_calculation_method(method_name):
    if method_name == "tf":
        return calculate_importance_tf
    elif method_name == "chi":
        return calculate_importance_chi
    elif method_name == "ig":
        return calculate_importance_ig
    elif method_name == "gr":
        return calculate_importance_gr
    elif method_name == "idf":
        return calculate_importance_idf
    elif method_name == "delta":
        return calculate_importance_delta
    elif method_name == "rf":
        return calculate_importance_rf
    elif method_name == "okapi":
        return calculate_importance_okapi
    elif method_name == "w2w":  # TBA
        return calculate_importance_w2w
    else:
        raise Exception("Unknown weighing method")


def get_aggregation_method(method_name):
    pass


def calculate_importances(
    midpoints, classes, universal_set, method, degrees=None, avgdegree=None
):
    pass


def calculate_importance_tf(classes, universal_set, linked_nodes, n, **kwargs):
    """
    Calculates importance of a single midpoint using term frequency weighing.
    :param classes: List of all classes
    :param universal_set: Set of all indices to consider
    :param linked_nodes: Set of all nodes linked by the midpoint
    :param n: Number of elements of universal set
    :return: List of weights of the midpoint for each label in class
    """
    pass


def np_calculate_importance_tf(predicted, label_matrix):
    pass


def calculate_importance_chi(classes, universal_set, linked_nodes, n, **kwargs):
    """
    Calculates importance of a single midpoint using chi-squared weighing.
    :param classes: List of all classes
    :param universal_set: Set of all indices to consider
    :param linked_nodes: Set of all nodes linked by the midpoint
    :param n: Number of elements of universal set
    :return: List of weights of the midpoint for each label in class
    """
    pass


def np_calculate_importance_chi(predicted, label_matrix, actual_pos_nums):
    pass


def calculate_importance_w2w(classes, universal_set, linked_nodes, n, **kwargs):
    pass


def calculate_importance_ig(classes, universal_set, linked_nodes, n, **kwargs):
    """
    Calculates importance of a single midpoint using IG (information gain) weighing
    :param classes: List of all classes
    :param universal_set: Set of all indices to consider
    :param linked_nodes: Set of all nodes linked by the midpoint
    :param n: Number of elements of universal set
    :return: List of weights of the midpoint for each label in class
    """
    pass


def calculate_importance_gr(classes, universal_set, linked_nodes, n, **kwargs):
    """
    Calculates importance of a single midpoint using the GR (gain ratio)
    :param classes: List of all classes
    :param universal_set: Set of all indices to consider
    :param linked_nodes: Set of all nodes linked by the midpoint
    :param n: Number of elements of universal set
    :return: List of weights of the midpoint for each label in class
    """
    pass


def calculate_importance_okapi(
    classes, universal_set, linked_nodes, n, degrees=None, avgdegree=None
):
    pass


def calculate_importance_idf(classes, universal_set, linked_nodes, n, **kwargs):
    """
    Calculates importance of a single midpoint using idf weighing
    :param classes: List of all classes
    :param universal_set: Set of all indices to consider
    :param linked_nodes: Set of all nodes linked by the midpoint
    :param n: Number of elements of universal set
    :return: List of weights of the midpoint for each label in class
    """
    pass


def calculate_importance_delta(classes, universal_set, linked_nodes, n, **kwargs):
    """
    Calculates importance of a single midpoint using delta-idf weighing
    :param classes: List of all classes
    :param universal_set: Set of all indices to consider
    :param linked_nodes: Set of all nodes linked by the midpoint
    :param n: Number of elements of universal set
    :return: List of weights of the midpoint for each label in class
    """
    pass


def calculate_importance_rf(classes, universal_set, linked_nodes, n, **kwargs):
    """
    Calculates importance of a single midpoint using rf weighing
    :param classes: List of all classes
    :param universal_set: Set of all indices to consider
    :param linked_nodes: Set of all nodes linked by the midpoint
    :param n: Number of elements of universal set
    :return: List of weights of the midpoint for each label in class
    """
    pass


def rf_value(predicted_pos_num, tp):
    pass


def ig_value(actual_pos_num, predicted_pos_num, tp, n):
    pass


def gr_value(actual_pos_num, predicted_pos_num, tp, n):
    pass


def chi_value(actual_pos_num, predicted_pos_num, tp, n):
    pass


def hinmine_get_cycles(network, cycle=None):
    if cycle is None:
        candidates = network.calculate_decomposition_candidates()
        cycle = []
        for x in candidates:
            edges = x["edge_list"]
            node = x["node_list"]
            spr = "_____"
            try:
                if node[0] == node[2]:
                    cycle.append(
                        node[0]
                        + spr
                        + edges[0]
                        + spr
                        + node[1]
                        + spr
                        + edges[1]
                        + spr
                        + node[2]
                    )
            except (IndexError, KeyError, TypeError):
                # Skip malformed cycle candidates
                continue

    return cycle


def hinmine_decompose(network, heuristic, cycle=None, parallel=False):
    if cycle is None:
        candidates = network.calculate_decomposition_candidates()
        cycle = []
        for x in candidates:
            edges = x["edge_list"]
            node = x["node_list"]
            spr = "_____"
            try:
                cycle.append(
                    node[0]
                    + spr
                    + edges[0]
                    + spr
                    + node[1]
                    + spr
                    + edges[1]
                    + spr
                    + node[2]
                )
            except (IndexError, KeyError, TypeError):
                # Skip malformed cycle candidates
                continue

        print(
            f"No decomposition cycle provided. Candidate cycles thus used are: {cycle}"
        )

    try:
        cycles = cycle

    except KeyError:
        raise Exception("No decomposition cycle selected")

    hin = network

    if parallel:
        import multiprocessing as mp

        p = mp.Pool(processes=mp.cpu_count())
    else:
        p = None

    cytems = {}
    tx = 0
    for cycle in cycles:
        cname = cycle
        tx += 1
        cycle = cycle.split("_____")
        node_sequence = []
        edge_sequence = []
        for i in range(len(cycle)):
            if i % 2 == 0:
                node_sequence.append(cycle[i])
            else:
                edge_sequence.append(cycle[i])
        degrees = defaultdict(int)
        temps = []
        for item in hin.midpoint_generator(node_sequence, edge_sequence):
            temps.append(item)
            for node in item:
                degrees[node] += 1
        cytems[cname] = len(temps)
        hin.decompose_from_iterator(
            "decomposition",
            heuristic,
            None,
            hin.midpoint_generator(node_sequence, edge_sequence),
            degrees=degrees,
            parallel=parallel,
            pool=p,
        )

    return hin
