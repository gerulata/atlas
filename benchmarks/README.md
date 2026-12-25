# Atlas benchmarks

We compare [Atlas](https://gerulata.com/atlas), Gephi, graph-tool, igraph with leidenalg,
NetworKit and NetworkX on public SNAP graphs. The [methodology](METHODOLOGY.md)
describes the tasks, the time limits and the quality checks.

| Results | Atlas build tested | Graphs | Largest graph |
| --- | --- | ---: | ---: |
| [Linux · Threadripper 3960X](results/amd-ryzen-threadripper-3960x-24-core-247gb/README.md) | 1.5.0-dev+4e5f944 | 8 | 117,185,083 edges |
| [macOS · M2 Ultra](results/apple-m2-ultra-64gb/README.md) | 1.4.0 | 6 | 22,301,964 edges |

The Linux measurements are from the December 5–6 prerelease. Atlas 1.5.0 retains the
same graph algorithms with updated dependencies. The Mac measurements predate these
changes. Both reports retain the exact build identifiers and the original measurements.

## How to read the Linux result

The [website](https://gerulata.com/atlas#proof) counts one test per task and graph and
ranks unrounded median times. It always uses the Atlas Python runner for graph loading
and analysis, and the GPU CLI for layout. The report also includes the CPU layout.

Atlas had the lowest median time in **63 of 64** comparisons with at least two finishers.
NetworKit was faster for Louvain on Facebook (4.58 ms versus 5.51 ms). Only Atlas
completed the LiveJournal and Orkut layouts within the protocol, so those two results
do not count as wins. Betweenness was measured on the two smallest graphs.
The ranking measures speed. Check modularity, neighbourhood preservation and the other
quality scores alongside it, especially when comparing different layout algorithms.

## Run it

From this folder (`benchmarks/`). You need [uv](https://docs.astral.sh/uv/), curl and about 10 GB of disk for the small and
medium tiers (30 GB with the large tier). macOS (Apple silicon or Intel) and Linux x86_64 are
supported.

```sh
uv sync                        # Atlas, igraph, leidenalg, NetworKit, NetworkX (pinned in uv.lock)
tools/fetch.sh                 # JDK 21 + Gephi toolkit, graph-tool (conda-forge), Atlas command line
uv run bench data --tier medium+   # download and convert the datasets (checked by SHA-256)
out=$(mktemp -d "$PWD/results/run-XXXXXX")
uv run bench run --tier medium+ --out "$out"
uv run bench report --out "$out"   # README.md, summary.csv and charts
```

Use `large+` in both tier arguments to include LiveJournal and Orkut. The Atlas CLI and
Python package are pinned to 1.5.0. Keep a separate results directory for each build.
The runner resumes any recorded graph/task/tool/repeat in that directory, even if
the software has changed. Reuse the same directory only to resume an interrupted run.

Run part of it with `--datasets facebook,com-dblp`, `--tools atlas,gephi`,
`--tasks pagerank,leiden`, `--repeats 1` or `--timeout 300` (the ceiling per run, 600 s by
default; a run that doesn't finish within it is reported as DNF). The tiers are `small`
(up to 1 million edges), `medium` (up to 22 million) and `large` (up to 117 million, which
needs 64 GB of memory); `small+` and `medium+` include the smaller tiers.

### In Docker (Linux x86_64)

```sh
docker build -t atlas-benchmarks .
mkdir -p data results
out=$(mktemp -d results/run-XXXXXX)
atlas_benchmark_container() {
    docker run --rm --user "$(id -u):$(id -g)" -v "$PWD/data:/bench/data" \
        -v "$PWD/results:/bench/results" atlas-benchmarks "$@"
}
atlas_benchmark_container run --tier small+ --out "/bench/$out"
atlas_benchmark_container report --out "/bench/$out"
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
