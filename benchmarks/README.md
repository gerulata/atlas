# Atlas benchmarks

A reproducible benchmark of [Atlas](https://gerulata.com/atlas) against the graph tools people
use for the same work: **Gephi**, **graph-tool**, **igraph** (with leidenalg), **NetworKit**
and **NetworkX**. It times connected components, PageRank, k-cores, clustering, Louvain and
Leiden communities, betweenness and layout on eight public SNAP graphs, from 88 thousand to
117 million edges, and scores every answer against an exact reference, so a fast wrong answer
doesn't win.

- Results: [results/apple-m2-ultra-64gb](results/apple-m2-ultra-64gb/README.md)
- How it works and what's fair: [METHODOLOGY.md](METHODOLOGY.md)

## Run it

From this folder (`benchmarks/`). You need [uv](https://docs.astral.sh/uv/), curl and about 10 GB of disk for the small and
medium tiers (30 GB with the large tier). macOS (Apple silicon or Intel) and Linux x86_64 are
supported.

```sh
uv sync                        # Atlas, igraph, leidenalg, NetworKit, NetworkX (pinned in uv.lock)
tools/fetch.sh                 # JDK 21 + Gephi toolkit, graph-tool (conda-forge), Atlas command line
uv run bench data --tier medium+   # download and convert the datasets (checked by SHA-256)
uv run bench run --tier medium+    # 10-minute ceiling per run; resumes where it stopped
uv run bench report                # results/<machine>/README.md, summary.csv and charts
```

Run part of it with `--datasets facebook,com-dblp`, `--tools atlas,gephi`,
`--tasks pagerank,leiden`, `--repeats 1` or `--timeout 300` (the ceiling per run, 600 s by
default; a run that doesn't finish within it is reported as DNF). The tiers are `small`
(up to 1 million edges), `medium` (up to 22 million) and `large` (up to 117 million, which
needs 64 GB of memory); `small+` and `medium+` include the smaller tiers.

### In Docker (Linux x86_64)

```sh
docker build -t atlas-benchmarks .
mkdir -p data results
alias bench='docker run --rm --user "$(id -u):$(id -g)" -v "$PWD/data:/bench/data" -v "$PWD/results:/bench/results" atlas-benchmarks'
bench run --tier small+
bench report
```

The container has every tool but Atlas's GPU layout.

## How it's built

```
bench/datasets.py      the datasets, their SHA-256 digests, the conversion to one canonical edge list
bench/runners/         one runner per tool: build the graph, run one task, write the result
bench/runners/gephi/   the Gephi runner (Java, against the Gephi toolkit)
bench/harness.py       one process per run; time, peak memory, timeouts, repeats, resume
bench/quality.py       exact references and the scores
bench/report.py        tables and charts
tools/fetch.sh         the tools that don't come from PyPI, pinned by SHA-256
```

A runner is a small program that takes `--data`, `--task`, `--out` and `--seed`, prints one
JSON line and writes its per-node result as a raw array (see `bench/runners/common.py`). To
add a tool, write a runner and register it in `bench/tools.py`.

## Who made this

The Atlas developers at Gerulata wrote this benchmark. We tried to give every tool its best
documented settings and to say where the comparison is uneven (see
[METHODOLOGY.md](METHODOLOGY.md)). If you maintain one of these tools and know a faster or
better setting, a pull request to its runner is welcome, or
[open an issue](https://github.com/gerulata/atlas/issues/new?template=benchmark.yml); the
results will be re-run with it.

The datasets are from the [Stanford Large Network Dataset Collection](https://snap.stanford.edu/data/)
(Jure Leskovec and Andrej Krevl, 2014).
