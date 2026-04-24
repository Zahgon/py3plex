# modules directed towards enrichment of node partitions..

# this python code enables enrichment calculation from graph results from previous step

# this is to calculate enrichment scores

import logging
from collections import defaultdict
from typing import Any, Dict, List, Tuple

import pandas as pd
from scipy.stats import fisher_exact

try:
    from statsmodels.sandbox.stats.multicomp import multipletests  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    multipletests = None

from py3plex.algorithms.term_parsers import read_topology_mappings, read_uniprot_GO

logging.basicConfig(format="%(asctime)s - %(message)s", datefmt="%d-%b-%y %H:%M:%S")
logging.getLogger().setLevel(logging.INFO)

# Module-level globals for parallel processing
_partition_name: str = ""
_alternative: str = "two-sided"
_partition_entries: List[Any] = []
_term_database: Dict[int, Tuple[str, int]] = {}
_map_term_database: Dict[str, List[str]] = {}
_number_of_all_annotated: int = 0
_number_of_communities: int = 0
_normalize_by_comsize: bool = False


def calculate_pval(term: Tuple[str, int], alternative: str = "two-sided") -> float:
    """
    Parallel kernel for computation of p vals. All partitions are considered with respect to agiven GO term! Counts in a given partition are compared to population.

    Args:
        term: Tuple of (query_term, query_term_count_population)
        alternative: Alternative hypothesis for Fisher's exact test

    Returns:
        p-value from Fisher's exact test
    """
    pass


def multiple_test_correction(input_dataset: str) -> None:
    """
    Multiple test correction. Given a dataset with corresponding significance levels, perform MTC.

    Args:
        input_dataset: Path to input file with test results
    """
    pass


def parallel_enrichment(term):
    """
    A simple kernel for parallel computation of p-values. (assuming independence of experiments)
    """
    pass


def _require_statsmodels() -> None:
    """Raise a helpful error if statsmodels is not installed."""
    pass


def compute_enrichment(
    term_dataset,
    term_database,
    topology_map,
    all_counts,
    whole_term_list=False,
    pvalue=0.05,
    multitest_method="fdr_bh",
    alternative="two-sided",
    intra_community=False,
):
    """
    The main method for computing the enrichment of a subnetwork. This work in parallel and also offers methods for multiple test correction.
    """
    pass


# specifiy how this is formatted..
def fet_enrichment_generic(term_dataset, term_database, all_counts, topology_map):
    """
    A generic enrichment method useful for arbitrary partition enrichment (CBSSD baseline).

    term_dataset = defaultdict(list) of node:[a1..an] mappings
    term_datset = Counter object of individual annotation occurrences
    all_counts = number of all annotation occurences

    """
    pass


def fet_enrichment_terms(
    partition_mappings,
    annotation_mappings,
    alternative="two-sided",
    intra_community=False,
    pvalue=0.1,
    multitest_method="fdr_bh",
):
    """
    This is the most generic enrichment process.
    """
    pass


# write this so it uses vanilla data structures
def fet_enrichment_uniprot(partition_mappings, annotation_mappings):
    """
    This is a pre-designed wrapper for uniprot-like annotation.
    """
    pass


if __name__ == "__main__":

    pass
