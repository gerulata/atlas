"""Atlas through its Python module (``atlas-graph`` on PyPI), on the CPU."""

import numpy as np
import atlas_graph as atlas

import common


def load(n, pairs, run):
    # Atlas keeps a graph as an on-disk bundle and maps it into memory; building the bundle is
    # its load step. Giving the nodes 0..n-1 explicitly keeps result rows in node order.
    return atlas.from_arrow(
        nodes={"id": np.arange(n, dtype=np.int64)},
        edges={"source": pairs[:, 0], "target": pairs[:, 1]},
        out=run.a.out / "graph.atlas",
        directed=False,
        overwrite=True,
    )


def column(b, result, name):
    return b.analysis(result, name).to_numpy(zero_copy_only=False)


def analysis(name, col, out, seeded=False):
    def task(b, run):
        stats = b.run(name, seed=run.a.seed) if seeded else b.run(name)
        run.save(out, column(b, name, col))
        run.result["tool_stats"] = {k: v for k, v in stats.items() if isinstance(v, (int, float))}

    return task


def layout(b, run):
    slot = b.layout("graph-ne", seed=run.a.seed)
    pos = b.positions(slot).flatten().to_numpy(zero_copy_only=False).reshape(-1, 2)
    run.save("positions", pos)
    run.note("graph NE with its defaults")


def betweenness(b, run):
    analysis("betweenness", "betweenness", "betweenness", seeded=True)(b, run)
    if "exact" in run.result["tool_stats"]:
        run.note("method=auto: exact where that takes seconds, otherwise sampled with an absolute error bound of 0.005")
    else:
        run.note("sampled with an absolute error bound of 0.005 (1.4.0 has no exact mode)")


if __name__ == "__main__":
    common.main(
        "atlas",
        atlas.__version__,
        load,
        {
            "wcc": analysis("wcc", "component", "component"),
            "pagerank": analysis("pagerank", "pagerank", "pagerank"),
            "kcore": analysis("cores", "core", "core"),
            "clustering": analysis("clustering", "clustering", "clustering"),
            "louvain": analysis("louvain", "community", "community", seeded=True),
            "leiden": analysis("leiden", "community", "community", seeded=True),
            "betweenness": betweenness,
            "layout": layout,
        },
    )
