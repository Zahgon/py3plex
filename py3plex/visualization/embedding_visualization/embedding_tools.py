# some misc functions for embeddings

try:  # try to import the parallel variation
    import multiprocessing as mp

    from MulticoreTSNE import MulticoreTSNE as TSNE

    parallel_tsne = True
except ImportError:
    try:
        from sklearn.manifold import TSNE

        parallel_tsne = False
    except ImportError:
        # Neither TSNE implementation is available
        parallel_tsne = False
        TSNE = None

import pandas as pd


def get_2d_coordinates_tsne(multinet, output_format="json", verbose=True):

    pass


def layout_positions_to_json(position_dict):

    pass
