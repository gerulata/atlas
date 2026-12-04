"""NetworKit (parallel C++ with OpenMP)."""

import networkit as nk
import numpy as np

import common


def load(n, pairs, run):
    nk.engineering.setSeed(run.a.seed, True)
    ones = np.ones(len(pairs), dtype=np.float64)
    g = nk.GraphFromCoo((ones, (pairs[:, 0].astype(np.uint64), pairs[:, 1].astype(np.uint64))), n=n, weighted=False, directed=False)
    g.indexEdges()
    return g


def wcc(g, run):
    cc = nk.components.ConnectedComponents(g)
    cc.run()
    run.save("component", np.array(cc.getPartition().getVector(), dtype=np.int64))


def pagerank(g, run):
    pr = nk.centrality.PageRank(g, damp=0.85, tol=1e-8, normalized=False)
    pr.norm = nk.centrality.Norm.L1_NORM
    pr.run()
    run.save("pagerank", np.array(pr.scores()))


def kcore(g, run):
    cd = nk.centrality.CoreDecomposition(g)
    cd.run()
    run.save("core", np.array(cd.scores(), dtype=np.int64))


def clustering(g, run):
    lcc = nk.centrality.LocalClusteringCoefficient(g, turbo=True)
    lcc.run()
    run.save("clustering", np.array(lcc.scores()))


def louvain(g, run):
    plm = nk.community.PLM(g, refine=False)
    plm.run()
    run.save("community", np.array(plm.getPartition().getVector(), dtype=np.int64))
    run.note("PLM (parallel Louvain) without refinement")


def leiden(g, run):
    pl = nk.community.ParallelLeiden(g)
    pl.run()
    run.save("community", np.array(pl.getPartition().getVector(), dtype=np.int64))


def betweenness(g, run):
    b = nk.centrality.Betweenness(g, normalized=False)
    b.run()
    # NetworKit counts each unordered pair of an undirected graph twice.
    run.save("betweenness", np.array(b.scores()) / 2.0)


if __name__ == "__main__":
    common.main(
        "networkit",
        nk.__version__,
        load,
        {
            "wcc": wcc,
            "pagerank": pagerank,
            "kcore": kcore,
            "clustering": clustering,
            "louvain": louvain,
            "leiden": leiden,
            "betweenness": betweenness,
        },
    )
