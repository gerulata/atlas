"""graph-tool (C++ with OpenMP), run from its own conda environment (see tools/fetch.sh)."""

import warnings

import graph_tool.all as gt
import numpy as np

with warnings.catch_warnings():
    warnings.simplefilter("ignore")  # graph-tool-base has no cairo; sfdp doesn't draw
    from graph_tool.draw import sfdp_layout

import common


def load(n, pairs, run):
    gt.seed_rng(run.a.seed)
    np.random.seed(run.a.seed)
    g = gt.Graph(directed=False)
    g.add_vertex(n)
    g.add_edge_list(pairs)
    return g


def wcc(g, run):
    comp, _ = gt.label_components(g)
    run.save("component", comp.a.astype(np.int64))


def pagerank(g, run):
    run.save("pagerank", gt.pagerank(g, damping=0.85, epsilon=1e-8, max_iter=1000).a.copy())


def kcore(g, run):
    run.save("core", gt.kcore_decomposition(g).a.astype(np.int64))


def clustering(g, run):
    run.save("clustering", gt.local_clustering(g, undirected=True).a.copy())


def betweenness(g, run):
    vb, _ = gt.betweenness(g, norm=False)
    run.save("betweenness", vb.a.copy())


def layout(g, run):
    pos = sfdp_layout(g)
    run.save("positions", pos.get_2d_array([0, 1]).T.copy())
    run.note("sfdp with its defaults (multilevel, runs until it converges)")


if __name__ == "__main__":
    common.main(
        "graph-tool",
        gt.__version__.split(" ")[0],
        load,
        {
            "wcc": wcc,
            "pagerank": pagerank,
            "kcore": kcore,
            "clustering": clustering,
            "betweenness": betweenness,
            "layout": layout,
        },
    )
