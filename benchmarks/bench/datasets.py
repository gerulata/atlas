"""Dataset registry: download, verify and canonicalise public graphs.

Every dataset becomes the same canonical form, which is what every tool reads:

- ``data/<name>/edges.bin``: little-endian int64 pairs ``(u, v)`` with ``u < v``, sorted,
  no self-loops and no duplicates: a simple undirected graph.
- ``data/<name>/edges.tsv``: the same edges as text, for tools and people that want text.
- ``data/<name>/meta.json``: node and edge counts, the source, and SHA-256 digests of the
  download and of ``edges.bin``.

Node IDs are relabelled to ``0..n-1`` in order of the original IDs, so a tool's per-node
output (a score, a community, a position) is an array indexed by node.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import shutil
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


@dataclass(frozen=True)
class Dataset:
    name: str
    url: str
    sha256: str  # of the downloaded file; checked before use
    tier: str
    about: str
    # Counts after canonicalisation, checked after conversion.
    nodes: int
    edges: int


SNAP = "https://snap.stanford.edu/data"

DATASETS = {
    d.name: d
    for d in [
        Dataset(
            "facebook",
            f"{SNAP}/facebook_combined.txt.gz",
            "125e84db872eeba443d270c70315c256b0af43a502fcfe51f50621166ad035d7",
            "small",
            "SNAP ego-Facebook: friendships among survey participants' friends",
            4_039,
            88_234,
        ),
        Dataset(
            "email-enron",
            f"{SNAP}/email-Enron.txt.gz",
            "55cfead79b1f0161786179a48796c2a119bd7026a246238b257b6be9d8b69b68",
            "small",
            "SNAP email-Enron: who emailed whom at Enron",
            36_692,
            183_831,
        ),
        Dataset(
            "com-amazon",
            f"{SNAP}/bigdata/communities/com-amazon.ungraph.txt.gz",
            "bb4b9fcf549c9174049e885e9a0a4057c9724846e7297c4a1ea299b8e92eec34",
            "small",
            "SNAP com-Amazon: co-purchased products",
            334_863,
            925_872,
        ),
        Dataset(
            "com-dblp",
            f"{SNAP}/bigdata/communities/com-dblp.ungraph.txt.gz",
            "9eb0bd30312ddd04e2624f7c36c0983a2e99b116f0385be5a7fce6d6170f4cb3",
            "small",
            "SNAP com-DBLP: co-authorship in computer science",
            317_080,
            1_049_866,
        ),
        Dataset(
            "com-youtube",
            f"{SNAP}/bigdata/communities/com-youtube.ungraph.txt.gz",
            "dff1b97ba7d2fa9c59884b67dcd2275e717ff9501f86ed82ce6582ed4971f3e0",
            "medium",
            "SNAP com-Youtube: friendships",
            1_134_890,
            2_987_624,
        ),
        Dataset(
            "soc-pokec",
            f"{SNAP}/soc-pokec-relationships.txt.gz",
            "1a23e0ec8a4e497752125f6b3f01696fea7fcdb696fa61d1e822faf4d0d69b14",
            "medium",
            "SNAP soc-Pokec: friendships on a Slovak social network (made undirected)",
            1_632_803,
            22_301_964,
        ),
        Dataset(
            "com-livejournal",
            f"{SNAP}/bigdata/communities/com-lj.ungraph.txt.gz",
            "e0e8996341b963ecbe0a572c71446c03fd6e93a6c521578eaae7566c68ff608e",
            "large",
            "SNAP com-LiveJournal: friendships",
            3_997_962,
            34_681_189,
        ),
        Dataset(
            "com-orkut",
            f"{SNAP}/bigdata/communities/com-orkut.ungraph.txt.gz",
            "f73e33fb685f411a10c952f2ba3ea788380b91a17bc636e38da1a23f6c6b2bc6",
            "large",
            "SNAP com-Orkut: friendships",
            3_072_441,
            117_185_083,
        ),
    ]
}

TIERS = ["small", "medium", "large"]


def in_tier(tier: str) -> list[Dataset]:
    """Datasets of a tier, or of every tier up to it with ``small+``-style names."""
    if tier.endswith("+"):
        upto = TIERS[: TIERS.index(tier[:-1]) + 1]
        return [d for d in DATASETS.values() if d.tier in upto]
    return [d for d in DATASETS.values() if d.tier == tier]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 22):
            h.update(chunk)
    return h.hexdigest()


def path(name: str) -> Path:
    return DATA / name


def meta(name: str) -> dict:
    return json.loads((path(name) / "meta.json").read_text())


def download(d: Dataset) -> Path:
    raw = DATA / "raw" / Path(d.url).name
    raw.parent.mkdir(parents=True, exist_ok=True)
    if not raw.exists():
        print(f"downloading {d.url}", file=sys.stderr)
        tmp = raw.with_suffix(raw.suffix + ".part")
        req = urllib.request.Request(d.url, headers={"User-Agent": "atlas-benchmarks"})
        with urllib.request.urlopen(req) as r, open(tmp, "wb") as f:
            shutil.copyfileobj(r, f, 1 << 22)
        tmp.rename(raw)
    digest = sha256(raw)
    if d.sha256 and digest != d.sha256:
        raise SystemExit(
            f"{raw.name}: SHA-256 is {digest}, expected {d.sha256}. "
            "The file changed upstream or the download is corrupt; delete it to retry."
        )
    if not d.sha256:
        print(f"{raw.name}: SHA-256 {digest} (not pinned yet)", file=sys.stderr)
    return raw


def read_snap(raw: Path) -> np.ndarray:
    """Read a SNAP edge list (``#`` comments, then two integer columns) as int64 pairs."""
    import pyarrow as pa
    import pyarrow.csv as pacsv

    with gzip.open(raw, "rt") as f:
        skip = 0
        for line in f:
            if line.startswith("#") or not line.strip():
                skip += 1
                continue
            delimiter = "\t" if "\t" in line else " "
            break
    table = pacsv.read_csv(
        raw,
        read_options=pacsv.ReadOptions(skip_rows=skip, column_names=["u", "v"], block_size=1 << 26),
        parse_options=pacsv.ParseOptions(delimiter=delimiter),
        convert_options=pacsv.ConvertOptions(column_types={"u": pa.int64(), "v": pa.int64()}),
    )
    return np.column_stack(
        [table.column("u").to_numpy(), table.column("v").to_numpy()]
    ).astype(np.int64, copy=False)


def canonicalise(pairs: np.ndarray) -> tuple[int, np.ndarray]:
    """A simple undirected graph: no self-loops, ``u < v``, no duplicates, IDs ``0..n-1``."""
    pairs = pairs[pairs[:, 0] != pairs[:, 1]]
    ids, inverse = np.unique(pairs, return_inverse=True)
    pairs = inverse.reshape(pairs.shape).astype(np.int64)
    pairs.sort(axis=1)
    # One int64 key per edge keeps the deduplication fast and in a predictable order.
    n = len(ids)
    keys = np.unique(pairs[:, 0] * n + pairs[:, 1])
    out = np.empty((len(keys), 2), dtype=np.int64)
    out[:, 0], out[:, 1] = np.divmod(keys, n)
    return n, out


def write_tsv(edges: np.ndarray, dest: Path) -> None:
    import pyarrow as pa
    import pyarrow.csv as pacsv

    table = pa.table({"u": edges[:, 0], "v": edges[:, 1]})
    pacsv.write_csv(
        table, dest, pacsv.WriteOptions(include_header=False, delimiter="\t", quoting_style="none")
    )


def prepare(d: Dataset, force: bool = False) -> Path:
    out = path(d.name)
    if (out / "meta.json").exists() and not force:
        return out
    raw = download(d)
    print(f"{d.name}: canonicalising", file=sys.stderr)
    n, edges = canonicalise(read_snap(raw))
    if (n, len(edges)) != (d.nodes, d.edges):
        raise SystemExit(
            f"{d.name}: got {n:,} nodes and {len(edges):,} edges, "
            f"expected {d.nodes:,} and {d.edges:,}"
        )
    out.mkdir(parents=True, exist_ok=True)
    edges.astype("<i8").tofile(out / "edges.bin")
    write_tsv(edges, out / "edges.tsv")
    (out / "meta.json").write_text(
        json.dumps(
            {
                "name": d.name,
                "about": d.about,
                "tier": d.tier,
                "source": d.url,
                "source_sha256": sha256(raw),
                "nodes": n,
                "edges": int(len(edges)),
                "directed": False,
                "edges_bin_sha256": sha256(out / "edges.bin"),
            },
            indent=2,
        )
        + "\n"
    )
    return out
