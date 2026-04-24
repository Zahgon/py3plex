# visualize benchmarks

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from ..logging_config import get_logger

logger = get_logger(__name__)

sns.set_style("whitegrid")

palette = "Set3"


def plot_core_macro(fname: pd.DataFrame) -> int:
    """
    A very simple visualization of the results..
    """
    sns.pointplot(
        "percent_train",
        "macro_F",
        hue="setting",
        data=fname,
        markers=["p"] * 10,
        ci="sd",
        linestyles=["-", "--", "-.", ":"] * 5,
    )
    plt.show()

    return 1


def plot_core_micro(fname: pd.DataFrame) -> int:
    """
    A very simple visualization of the results..
    """
    sns.lineplot("percent_train", "micro_F", hue="setting", data=fname)
    plt.show()

    return 1


palette = "Set3"
cnames = ["percent_train", "micro_F", "macro_F", "setting", "dataset", "time"]


def plot_core_macro_box(fname: str) -> int:

    pass


def plot_core_micro_grid(fname: str) -> None:

    pass


def plot_core_macro_gg(fnamex: pd.DataFrame) -> None:
    pass


def plot_core_micro_gg(fnamex: pd.DataFrame) -> None:

    pass


def plot_core_time_gg(fname: str) -> None:

    pass

    #       + geom_boxplot()
    #       + theme(axis_text_x=element_text(rotation=90, hjust=1))
    #       + theme_bw()
    #       + facet_wrap('~dataset')
    #       )
    # gx.draw()
    # plt.show()


def plot_core_variability(fname: str) -> None:

    pass
    # for each dataset, take all variability and get it to a box plot


def plot_core_time(fnamex: pd.DataFrame) -> int:

    pass


def plot_critical_distance(fname: str, num_algo: int = 14) -> None:

    pass


def plot_mean_times(fn: pd.DataFrame) -> None:

    # for each dataset, plot times.
    pass


def plot_robustness(infile: pd.DataFrame) -> None:

    pass

    #       + geom_density_2d(aes(color='percent_train'))
    #       +xlab("Macro F score")
    #       +ylab("Micro F score")
    #       + theme(axis_text=element_text(size=15))
    #       + theme(axis_title=element_text(size=15))
    #       + theme_bw()
    # )
    # gx.draw()
    # plt.show()


def generic_grouping(
    fname: pd.DataFrame,
    score_name: str,
    threshold: float = 1.0,
    percentages: bool = True,
) -> pd.DataFrame:
    fname = fname[fname["percent_train"] < threshold]
    sub1 = fname[["percent_train", score_name, "setting", "dataset"]]
    if percentages:
        sub1["dataset"] = sub1["dataset"] + "_" + sub1["percent_train"].astype(str)
    grouped = sub1.groupby(["dataset", "setting"]).agg(["mean", "std"])
    grouped.score_name = np.round(grouped[score_name], 3)
    stdacc = np.round(grouped[score_name, "std"], 2)
    meanacc = np.round(grouped[score_name, "mean"], 2)
    acc_agg = meanacc.map(str) + " (" + stdacc.map(str) + ")"

    grouped = (
        grouped.drop([("percent_train", "mean")], axis=1)
        .drop([("percent_train", "std")], axis=1)
        .drop([(score_name, "std")], axis=1)
    )
    grouped[(score_name, "mean")] = acc_agg
    grouped = grouped.reset_index()
    grouped.columns = ["dataset", "setting", "score"]

    if percentages:
        df0 = grouped.pivot(index="dataset", columns="setting", values="score")
    else:
        df0 = grouped.pivot(index="dataset", columns="setting", values="score").T
    return df0


def table_to_latex(fname, outfolder="../final_results/tables/", threshold=1):

    pass
