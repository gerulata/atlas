"""python-igraph (the C core), with leidenalg for Leiden."""

import random

import igraph as ig
import leidenalg
import numpy as np

import common


def load(n, pairs, run):
    ig.set_random_number_generator(random.Random(run.a.seed))
    return ig.Graph(n=n, edges=pairs, directed=False)


def wcc(g, run):
    run.save("component", np.array(g.connected_components().membership))


def pagerank(g, run):
    run.save("pagerank", np.array(g.pagerank(damping=0.85, implementation="prpack")))
    run.note("PRPACK: solves the linear system exactly, no tolerance")


def kcore(g, run):
    run.save("core", np.array(g.coreness()))


def clustering(g, run):
    run.save("clustering", np.array(g.transitivity_local_undirected(mode="zero")))


def louvain(g, run):
    run.save("community", np.array(g.community_multilevel().membership))


def leiden(g, run):
    part = leidenalg.find_partition(g, leidenalg.ModularityVertexPartition, seed=run.a.seed, n_iterations=2)
    run.save("community", np.array(part.membership))
    run.note(f"leidenalg {leidenalg.__version__}, 2 iterations (its default)")


def betweenness(g, run):
    run.save("betweenness", np.array(g.betweenness(directed=False)))


def layout(g, run):
    run.save("positions", np.array(g.layout_drl().coords))
    run.note("DrL with its defaults")


if __name__ == "__main__":
    common.main(
        "igraph",
        ig.__version__,
        load,
        {
            "wcc": wcc,
            "pagerank": pagerank,
            "kcore": kcore,
            "clustering": clustering,
            "louvain": louvain,
            "leiden": leiden,
            "betweenness": betweenness,
            "layout": layout,
        },
    )
