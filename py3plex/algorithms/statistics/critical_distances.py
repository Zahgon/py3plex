# added critical distance diagrams

# plot the results of the run

from os import makedirs
from os.path import exists
from typing import Any, List, Optional, Tuple

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager, rc

from ...logging_config import get_logger

logger = get_logger(__name__)


def center(width: float, n: int) -> Tuple[float, float]:
    """
    Computes free space on the figure on both sides.
    :param width:
    :param n: number of algorithms
    :return:
    """
    pass


def diagram(
    list_of_algorithms: List[Tuple[str, float]],
    the_algorithm_candidate: Optional[str],
    output_figure_file: Optional[str],
    fontsize: int = 10,
) -> Optional[str]:
    """
    Draws critical distance diagram for Nemenyi or Bonferroni-Dunn post-hoc test.
    The diagram is shown if output_figure_file is None, and saved otherwise
    to the file.
    :param list_of_algorithms: [[(alg_name1, avg_rank1)], ...]
    :param critical_distance:
    :param output_figure_file: If not none, the diagram produced is saved to the specified file.
    Otherwise, the diagram is shown.
    :param the_algorithm_candidate: If we were performing Bonferroni-Dunn post-hcc test (1 vs all),
    this is the algorithm  from the list list_of_algorithms, which the other algorithms are compared to.
    If we were performing Nemenyi post-hoc test (all vs all), this should be None.
    :return: output_figure_file
    """
    pass


def remove_backslash(file_name: str) -> str:
    pass


results: List[Any] = []

# try:

#     for i in range(1, len(sys.argv)):
#         option_name, option_value = sys.argv[i].strip().split("=")
#         options[option_name] = option_value

#     with open(results_file, "r") as f:
#         for x in f:
#             ime, rang = x.split(" ")
#             results.append([ime, float(rang)])
#     if options["out"] is not None:
#         options["out"] = remove_backslash(options["out"])
#     diagram(results, critical_distance_value, options["the_algorithm"], options["out"])
# except:
#     message += traceback.format_exc()
#     message += """\n
# python ranks2pdf.py results=<results file> [the_algorithm=<the algorithm>] [out=<output file>]
# The options are the following:

# the_algorithm: name of the algorithm as it appears in results_file.
# The results and output file are strings of form path/to/the/file
# The results file contains lines that are of form:

# <N: number of algorithms> <critical distance> <something>   # we read only the critical distance
# alg_name1 avg_rank1
# alg_nameN avg_rankN

# Options in brackets are optional. For the meaning of the arguments, see the docstring of the method diagram.
# """

# else:
# finally:
#     print(message)


def plot_critical_distance(
    fname: Any,
    groupby: Optional[List[str]] = None,
    groupby_target: str = "macro_F",
    outfile: str = "./micro_cd.pdf",
    aggregator: str = "mean",
    crit_dist: bool = False,
    fontsize: int = 10,
) -> None:

    pass
