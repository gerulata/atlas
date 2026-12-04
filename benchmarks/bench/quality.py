"""Score every tool's output the same way, against references computed here.

The references come from igraph, whose algorithms for these tasks are exact (PRPACK solves
PageRank as a linear system), and are cached in ``work/ref/<dataset>``. Scores:

- ``wcc``, ``kcore``: ``exact`` is 1 when the output equals the reference (components up to
  relabelling).
- ``pagerank``: ``l1`` distance to the reference, after scaling both to sum to 1.
- ``clustering``: the largest absolute difference from the reference.
- ``louvain``, ``leiden``: ``modularity`` (resolution 1) of the partition and ``communities``.
- ``betweenness``: Spearman rank correlation with the exact values, and the share of the
  reference's top 1 % found in the tool's top 1 %; both ignore scale, since tools normalise
  differently and Atlas samples.
- ``layout``: neighbourhood preservation: for 2,000 sampled nodes with neighbours, the share
  of a node's k nearest nodes in the drawing that are its neighbours in the graph (k = its
  degree). 1 is perfect; a random drawing scores about k/n.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from . import datasets

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "work" / "ref"


def _read(path: Path) -> np.ndarray | None:
    for ext, dt in ((".f64", "<f8"), (".i64", "<i8")):
        p = path.with_suffix(ext)
        if p.exists():
            return np.fromfile(p, dtype=dt)
    return None


def _graph(name: str):
    import igraph as ig

    n = datasets.meta(name)["nodes"]
    pairs = np.fromfile(datasets.path(name) / "edges.bin", dtype="<i8").reshape(-1, 2)
    return ig.Graph(n=n, edges=pairs, directed=False)


_graphs: dict = {}


def graph(name: str):
    if name not in _graphs:
        _graphs.clear()
        _graphs[name] = _graph(name)
    return _graphs[name]


def reference(name: str, what: str) -> np.ndarray:
    d = REF / name
    d.mkdir(parents=True, exist_ok=True)
    cached = _read(d / what)
    if cached is not None:
        return cached
    g = graph(name)
    if what == "component":
        v = np.array(g.connected_components().membership, dtype=np.int64)
    elif what == "core":
        v = np.array(g.coreness(), dtype=np.int64)
    elif what == "pagerank":
        v = np.array(g.pagerank(damping=0.85, implementation="prpack"))
    elif what == "clustering":
        v = np.array(g.transitivity_local_undirected(mode="zero"))
    elif what == "betweenness":
        v = np.array(g.betweenness(directed=False))
    elif what == "leiden":
        import leidenalg

        part = leidenalg.find_partition(g, leidenalg.ModularityVertexPartition, seed=1, n_iterations=2)
        v = np.array(part.membership, dtype=np.int64)
    else:
        raise KeyError(what)
    (v.astype("<i8") if v.dtype.kind == "i" else v.astype("<f8")).tofile(
        d / (what + (".i64" if v.dtype.kind == "i" else ".f64"))
    )
    return v


def same_partition(a: np.ndarray, b: np.ndarray) -> bool:
    if a.shape != b.shape:
        return False
    pairs = np.unique(np.stack([a, b]), axis=1).shape[1]
    return pairs == len(np.unique(a)) == len(np.unique(b))


def neighbourhood_preservation(name: str, pos: np.ndarray, sample: int = 2000, seed: int = 1) -> float:
    from scipy.spatial import cKDTree

    g = graph(name)
    deg = np.array(g.degree())
    rng = np.random.default_rng(seed)
    candidates = np.flatnonzero(deg > 0)
    nodes = rng.choice(candidates, size=min(sample, len(candidates)), replace=False)
    if not np.isfinite(pos).all():
        return float("nan")
    tree = cKDTree(pos)
    scores = []
    for v in nodes:
        k = int(deg[v])
        if k >= len(pos):
            continue
        _, idx = tree.query(pos[v], k=k + 1)
        idx = np.atleast_1d(idx)
        near = set(idx[idx != v][:k].tolist())
        scores.append(len(near.intersection(g.neighbors(v))) / k)
    return float(np.mean(scores))


def score(name: str, task: str, out: Path) -> dict:
    n = datasets.meta(name)["nodes"]
    try:
        if task == "wcc":
            v = _read(out / "component")
            return {"exact": float(same_partition(v, reference(name, "component")))}
        if task == "kcore":
            v = _read(out / "core")
            return {"exact": float(np.array_equal(v.astype(np.int64), reference(name, "core")))}
        if task == "pagerank":
            v = _read(out / "pagerank")
            ref = reference(name, "pagerank")
            return {"l1": float(np.abs(v / v.sum() - ref / ref.sum()).sum())}
        if task == "clustering":
            v = np.nan_to_num(_read(out / "clustering"))
            return {"max_error": float(np.abs(v - reference(name, "clustering")).max())}
        if task in ("louvain", "leiden"):
            v = _read(out / "community").astype(np.int64)
            if (v < 0).any():
                return {"error": "some nodes have no community"}
            _, v = np.unique(v, return_inverse=True)
            return {"modularity": float(graph(name).modularity(v.tolist())), "communities": float(v.max() + 1)}
        if task == "betweenness":
            from scipy.stats import spearmanr

            v = _read(out / "betweenness")
            ref = reference(name, "betweenness")
            top = max(1, n // 100)
            overlap = len(set(np.argsort(-v)[:top]) & set(np.argsort(-ref)[:top])) / top
            return {"spearman": float(spearmanr(v, ref).statistic), "top1pct": overlap}
        if task == "layout":
            pos = _read(out / "positions").reshape(-1, 2)
            return {"np": neighbourhood_preservation(name, pos)}
    except (TypeError, ValueError, AttributeError) as e:
        return {"error": f"{type(e).__name__}: {e}"}
    return {}
