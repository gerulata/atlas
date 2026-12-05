# Methodology

## What is compared

| Tool | Version | Language of the algorithms | Parallel |
|---|---|---|---|
| Atlas (`atlas-graph` Python module) | as in the results | Rust | yes, all cores |
| Atlas command line, GPU layout only | as in the results | Rust, WebGPU | GPU |
| Gephi toolkit | 0.11.4 | Java (Temurin 21) | ForceAtlas2 only |
| graph-tool | 4.1 (conda-forge) | C++ | OpenMP, all cores |
| igraph (python-igraph) + leidenalg | 1.0.0 + 0.12.0 | C | no |
| NetworKit | 11.3 | C++ | OpenMP, all cores |
| NetworkX | 3.7 | Python | no |

Every tool runs with its default number of threads, which for the parallel ones is every
core. The single-threaded tools are not handicapped by this: it is what their users get.

Gephi is driven through the Gephi toolkit, the library build of the Gephi desktop app. The
statistics and ForceAtlas2 are the same code the app runs, without the app's rendering.

## Datasets

All graphs are public SNAP datasets, downloaded from snap.stanford.edu and checked against
the SHA-256 digests in `bench/datasets.py`.

| Name | Tier | Nodes | Edges |
|---|---|--:|--:|
| facebook (ego-Facebook) | small | 4,039 | 88,234 |
| email-enron | small | 36,692 | 183,831 |
| com-amazon | small | 334,863 | 925,872 |
| com-dblp | small | 317,080 | 1,049,866 |
| com-youtube | medium | 1,134,890 | 2,987,624 |
| soc-pokec | medium | 1,632,803 | 22,301,964 |
| com-livejournal | large | 3,997,962 | 34,681,189 |
| com-orkut | large | 3,072,441 | 117,185,083 |

Each is converted once to the same canonical form, which every tool reads: a simple
undirected graph (self-loops and duplicate edges removed; soc-Pokec, which is directed, has
each pair of opposite edges merged, and email-Enron lists each edge both ways), with nodes numbered `0..n-1` in the
order of their original IDs and stored as little-endian int64 pairs in `edges.bin`. Using
undirected graphs throughout keeps the tasks comparable: modularity, k-cores, clustering and
force-directed layout are defined on undirected graphs, and PageRank on an undirected graph
has no dangling nodes, so the tools' different treatments of sinks don't matter.

## How a run is measured

- **One process per run.** For each (dataset, task, tool) the harness starts a fresh process
  that builds the tool's graph from `edges.bin`, runs the task and writes the per-node result
  (scores, a partition or positions) as a raw array. No run inherits a warm cache, a JIT or
  a loaded graph from another.
- **Time** is the task alone, measured inside the process with a monotonic clock around the
  call, not including building the graph. Building the graph is reported separately as the
  `load` task. Atlas keeps graphs as memory-mapped bundles on disk, which later sessions open
  in milliseconds. Since the development build after 1.4.0, its import returns once the graph
  is built in memory and writes the bundle in the background, and an analysis returns once
  its result is computed and stores it in the background, so neither write is in the times.
  In 1.4.0 both were.
- **Memory** is the peak resident set size of the process and of any process it starts, so it
  includes the interpreter or JVM and the loaded graph. On macOS it comes from `wait4`; on
  Linux from the process's own `VmHWM`, because there a process started by another takes
  over the starter's peak, which would add the harness's memory to every run. Gephi's heap may grow to three quarters of the
  machine's memory, and the JVM collects garbage lazily, so Gephi's peak overstates what it
  needs.
- **Time ceiling.** Every run has the same ceiling: 10 minutes from the start of the
  process, loading the graph included. A run still going then is stopped and reported as
  **did not finish** (DNF). A tool that doesn't finish a task on one graph is not run on
  that task for the larger graphs that follow, and is reported DNF there too: it would only
  take longer. NetworkX is not run on graphs above 5 million edges ("too large"), because
  it would need more memory than the machine has, not only more time. `--timeout` sets
  another ceiling, and `bench report` holds recorded runs to the ceiling of the last run.
- **Repeats.** Each run that takes under a minute is repeated three times with seeds 1, 2
  and 3, and the median is reported with the range. A longer run is run once: its spread
  is small next to its length.
- **Results** go to `results/<machine>/runs.jsonl`, one line per run, with the tool's
  version, timings, peak memory and quality scores. `bench report` writes the tables and
  charts from that file alone.

## Tasks

The same task runs the algorithm each tool offers for it, with the tool's defaults unless
the table says otherwise. "n/a" means the tool has no such algorithm.

| Task | Atlas | Gephi | graph-tool | igraph | NetworKit | NetworkX |
|---|---|---|---|---|---|---|
| wcc | `wcc` | Connected Components | `label_components` | `connected_components` | `ConnectedComponents` | `connected_components` |
| pagerank (damping 0.85) | `pagerank` (L1 change < 1e-8) | PageRank, ε = 1e-8 (default 0.001) | `pagerank`, ε = 1e-8 | `pagerank` (PRPACK, exact) | `PageRank`, tol 1e-8 | `pagerank`, L1 change < 1e-8 |
| kcore | `cores` | n/a (a filter only) | `kcore_decomposition` | `coreness` | `CoreDecomposition` | `core_number` |
| clustering (local) | `clustering` | Clustering Coefficient | `local_clustering` | `transitivity_local_undirected` | `LocalClusteringCoefficient` (turbo) | `clustering` |
| louvain | `louvain`, seeded | Modularity (Louvain, randomised, not seedable) | n/a | `community_multilevel` | `PLM` without refinement | `louvain_communities`, seeded |
| leiden (modularity) | `leiden`, seeded | n/a (plugin only) | n/a | `leidenalg` ModularityVertexPartition, 2 iterations (default), seeded | `ParallelLeiden` | `leiden_communities(metric="modularity")`, seeded |
| betweenness (exact) | `betweenness`, `method=auto`: exact (Brandes) where that takes seconds, as on facebook and email-enron; sampled above, absolute error ≤ 0.005 with probability 0.9. 1.4.0 always sampled | Network Diameter (also closeness and eccentricity) | `betweenness` | `betweenness` | `Betweenness` | `betweenness_centrality` |
| layout | graph NE (default), CPU | ForceAtlas2, 500 iterations, UI defaults for the graph size, all cores | `sfdp_layout` | `layout_drl` | n/a | `forceatlas2_layout`, 500 iterations |
| layout, GPU | SNAP-tFDP, largest component on the GPU (command line) | | | | | |

Exact betweenness costs O(nm), so it runs only on graphs up to 40,000 nodes (facebook and
email-enron). graph-tool's community detection fits stochastic block models, a different
objective than modularity, so it isn't in the Louvain and Leiden rows.

## Quality

Speed means little if the answer is wrong, so every output is scored against references the
harness computes with igraph (exact algorithms; PageRank by PRPACK's linear solve), cached in
`work/ref/`:

- **wcc, kcore**: 1 when the output equals the reference (components up to relabelling).
- **pagerank**: the L1 distance from the exact vector, both scaled to sum to 1.
- **clustering**: the largest absolute difference from the reference.
- **louvain, leiden**: the modularity (resolution 1) of the partition, computed by the
  harness for every tool, and the number of communities. Both algorithms are heuristics,
  so higher modularity at similar time is better.
- **betweenness**: Spearman rank correlation with exact betweenness, and the share of the
  exact top 1 % that the tool also ranks in its top 1 %. Both ignore scale, because tools
  normalise differently and Atlas samples on larger graphs.
- **layout**: neighbourhood preservation. For 2,000 sampled nodes with at least one
  neighbour, the share of a node's k nearest nodes in the drawing that are its graph
  neighbours, with k its degree; the mean is reported. 1 is perfect, and a random drawing
  scores about k/n. It rewards drawings where neighbours sit together, which is what people
  read communities from. The report also draws every layout, coloured by the eight largest
  reference Leiden communities.

## Fairness and limits

- The benchmark is written by the Atlas developers. Every setting is in the runners
  (`bench/runners/`), and better settings for any tool are welcome as a change to its
  runner.
- Layout algorithms optimise different things, and their budgets are not equivalent:
  ForceAtlas2 runs a fixed 500 iterations (Gephi users usually stop it by eye), while sfdp,
  DrL and graph NE stop by their own criteria. Neighbourhood preservation is one view of
  quality; look at the drawings too.
- Gephi's Louvain cannot be seeded, so its repeats differ. Gephi's PageRank stops on a
  relative change per node, a stricter test than an L1 change of the same ε.
- NetworkX is pure Python with no backend; nx-cugraph or graphblas-algorithms would be far
  faster but are different products.
- Each tool reads the canonical binary edge list through its fastest bulk API (Gephi through
  `addAllEdges`). Loading from the tools' own file importers (GraphML, CSV) would be slower
  for all of them.
- Small graphs mostly measure fixed costs (process start-up is excluded, but Gephi works
  through attribute tables). Compare tools on the medium and large tiers for throughput.

## Reproducing

Everything is pinned: the Python tools by `uv.lock`, graph-tool by
`tools/graph-tool.<platform>.lock`, and the JDK, the Gephi toolkit, micromamba and the Atlas
command line by SHA-256 in `tools/fetch.sh`. The datasets are pinned by SHA-256, and the
converted edge lists by the digest in each `meta.json`. The `Dockerfile` builds the whole
setup on Linux x86_64 (without the GPU layout).
