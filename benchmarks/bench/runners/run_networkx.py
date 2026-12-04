"""NetworkX, pure Python (no backend)."""

import networkx as nx
import numpy as np

import common


def load(n, pairs, run):
    g = nx.Graph()
    g.add_nodes_from(range(n))
    g.add_edges_from(pairs.tolist())
    return g


def by_node(g, values: dict, dtype=np.float64):
    out = np.zeros(g.number_of_nodes(), dtype=dtype)
    for k, v in values.items():
        out[k] = v
    return out


def wcc(g, run):
    run.save("component", common.membership_from_sets(len(g), nx.connected_components(g)))


def pagerank(g, run):
    # networkx stops when the L1 change is below n·tol; this asks for an L1 change below 1e-8.
    run.save("pagerank", by_node(g, nx.pagerank(g, alpha=0.85, tol=1e-8 / len(g), max_iter=1000)))


def kcore(g, run):
    run.save("core", by_node(g, nx.core_number(g), np.int64))


def clustering(g, run):
    run.save("clustering", by_node(g, nx.clustering(g)))


def louvain(g, run):
    run.save("community", common.membership_from_sets(len(g), nx.community.louvain_communities(g, seed=run.a.seed)))


def leiden(g, run):
    comms = nx.community.leiden_communities(g, seed=run.a.seed, metric="modularity")
    run.save("community", common.membership_from_sets(len(g), comms))


def betweenness(g, run):
    run.save("betweenness", by_node(g, nx.betweenness_centrality(g, normalized=False)))


def layout(g, run):
    iters = run.a.layout_iterations or 500
    pos = nx.forceatlas2_layout(g, max_iter=iters, seed=run.a.seed)
    run.save("positions", np.array([pos[i] for i in range(len(g))]))
    run.note(f"ForceAtlas2, {iters} iterations")


if __name__ == "__main__":
    common.main(
        "networkx",
        nx.__version__,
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
