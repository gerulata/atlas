# Results: AMD Ryzen Threadripper 3960X 24-Core Processor, 247 GB

- Ubuntu 26.04.1 LTS (kernel 7.0.0-43-generic); 48 logical CPUs; GPU NVIDIA TITAN RTX
- Atlas 1.5.0-dev+4e5f944, Atlas (GPU) 1.5.0-dev+4e5f944, Gephi 0.11.4 (toolkit), graph-tool 4.1, igraph 1.0.0, NetworKit 11.3, NetworkX 3.7
- leidenalg 0.12.0, Python 3.13.18, openjdk version "21.0.13.1" 2026-11-17 LTS
- benchmark commit `bdc714b`

Each cell is the median time of the task alone (without loading the graph) over the repeats, then a quality score where the task has one. **n/a**: the tool has no such algorithm. **DNF**: did not finish within the time ceiling of 10.0 min per run, loading included (a tool that didn't finish a task on a smaller graph isn't run on the larger ones, and is DNF there too). **too large**: not attempted (NetworkX above 5 million edges). See [METHODOLOGY.md](../../METHODOLOGY.md) for what each task runs in each tool and how quality is scored.

| Dataset | Nodes | Edges |
|---|--:|--:|
| facebook | 4,039 | 88,234 |
| email-enron | 36,692 | 183,831 |
| com-amazon | 334,863 | 925,872 |
| com-dblp | 317,080 | 1,049,866 |
| com-youtube | 1,134,890 | 2,987,624 |
| soc-pokec | 1,632,803 | 22,301,964 |
| com-livejournal | 3,997,962 | 34,681,189 |
| com-orkut | 3,072,441 | 117,185,083 |

## Load the edge list

![Load the edge list times](charts/load.png)

| Dataset | Atlas | Atlas (GPU) | Gephi | graph-tool | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|--:|--:|
| facebook | 4 ms | 134 ms | 246 ms | 7 ms | 21 ms | 30 ms | 76 ms |
| email-enron | 7 ms | 143 ms | 475 ms | 10 ms | 46 ms | 68 ms | 207 ms |
| com-amazon | 14 ms | 294 ms | 1.85 s | 52 ms | 269 ms | 406 ms | 1.87 s |
| com-dblp | 14 ms | 294 ms | 2.00 s | 54 ms | 297 ms | 428 ms | 1.96 s |
| com-youtube | 40 ms | 793 ms | 5.47 s | 140 ms | 867 ms | 1.35 s | 5.04 s |
| soc-pokec | 139 ms | 6.37 s | 41.0 s | 692 ms | 8.80 s | 10.7 s | too large |
| com-livejournal | 223 ms | 9.10 s | 76.2 s | 1.12 s | 12.1 s | 15.8 s | too large |
| com-orkut | 614 ms | 31.1 s | 4.2 min | 3.14 s | 46.1 s | 56.4 s | too large |

## Connected components

Quality: 1 = same components as the reference.

![Connected components times](charts/wcc.png)

| Dataset | Atlas | Gephi | graph-tool | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|--:|
| facebook | <1 ms · 1 | 91 ms · 1 | 1 ms · 1 | <1 ms · 1 | <1 ms · 1 | 7 ms · 1 |
| email-enron | 1 ms · 1 | 1.16 s · 1 | 4 ms · 1 | 4 ms · 1 | 3 ms · 1 | 29 ms · 1 |
| com-amazon | 8 ms · 1 | 1.39 s · 1 | 100 ms · 1 | 119 ms · 1 | 54 ms · 1 | 568 ms · 1 |
| com-dblp | 7 ms · 1 | 1.36 s · 1 | 84 ms · 1 | 99 ms · 1 | 52 ms · 1 | 546 ms · 1 |
| com-youtube | 18 ms · 1 | 4.87 s · 1 | 245 ms · 1 | 240 ms · 1 | 161 ms · 1 | 1.57 s · 1 |
| soc-pokec | 39 ms · 1 | 24.0 s · 1 | 878 ms · 1 | 1.02 s · 1 | 627 ms · 1 | too large |
| com-livejournal | 68 ms · 1 | 36.6 s · 1 | 1.60 s · 1 | 1.93 s · 1 | 1.21 s · 1 | too large |
| com-orkut | 55 ms · 1 | 2.1 min · 1 | 2.71 s · 1 | 3.06 s · 1 | 1.96 s · 1 | too large |

Not available in Atlas (GPU).

## PageRank

Quality: L1 distance from the exact PageRank (lower is better).

![PageRank times](charts/pagerank.png)

| Dataset | Atlas | Gephi | graph-tool | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|--:|
| facebook | 2 ms · 3.5e-09 | 478 ms · 1.5e-08 | 14 ms · 4.4e-08 | 10 ms · 3.2e-13 | 4 ms · 4.4e-08 | 167 ms · 4.4e-08 |
| email-enron | 6 ms · 2.8e-09 | 4.33 s · 2.6e-11 | 27 ms · 5.8e-09 | 27 ms · 8.3e-14 | 20 ms · 5.8e-09 | 362 ms · 5.8e-09 |
| com-amazon | 32 ms · 2.6e-09 | 93.3 s · 6.9e-11 | 79 ms · 4.1e-08 | 209 ms · 8.3e-14 | 113 ms · 4.1e-08 | 2.81 s · 4.1e-08 |
| com-dblp | 30 ms · 3.6e-09 | 67.0 s · 3.3e-10 | 82 ms · 3.8e-08 | 197 ms · 3.2e-14 | 118 ms · 3.8e-08 | 2.80 s · 3.8e-08 |
| com-youtube | 117 ms · 2.9e-09 | 4.1 min · 1.6e-11 | 659 ms · 5.1e-09 | 905 ms · 4.7e-13 | 1.24 s · 5.1e-09 | 8.31 s · 5.1e-09 |
| soc-pokec | 348 ms · 3.6e-09 | DNF | 2.14 s · 1.6e-08 | 4.76 s · 1.2e-15 | 2.58 s · 1.6e-08 | too large |
| com-livejournal | 821 ms · 3.4e-09 | DNF | 5.68 s · 3.9e-08 | 8.14 s · 1.2e-14 | 6.48 s · 3.9e-08 | too large |
| com-orkut | 1.91 s · 3.2e-09 | DNF | 18.8 s · 5.4e-08 | 24.5 s · 9.5e-16 | 16.9 s · 5.4e-08 | too large |

Not available in Atlas (GPU).

- Gephi: epsilon 1e-8 (Gephi's default is 0.001)
- igraph: PRPACK: solves the linear system exactly, no tolerance

## k-core decomposition

Quality: 1 = same core numbers as the reference.

![k-core decomposition times](charts/kcore.png)

| Dataset | Atlas | graph-tool | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|
| facebook | 1 ms · 1 | 2 ms · 1 | 1 ms · 1 | 7 ms · 1 | 61 ms · 1 |
| email-enron | 2 ms · 1 | 5 ms · 1 | 4 ms · 1 | 9 ms · 1 | 271 ms · 1 |
| com-amazon | 19 ms · 1 | 108 ms · 1 | 125 ms · 1 | 35 ms · 1 | 2.54 s · 1 |
| com-dblp | 24 ms · 1 | 93 ms · 1 | 103 ms · 1 | 43 ms · 1 | 2.18 s · 1 |
| com-youtube | 68 ms · 1 | 308 ms · 1 | 333 ms · 1 | 130 ms · 1 | 21.9 s · 1 |
| soc-pokec | 236 ms · 1 | 1.72 s · 1 | 1.89 s · 1 | 270 ms · 1 | too large |
| com-livejournal | 413 ms · 1 | 2.80 s · 1 | 3.31 s · 1 | 611 ms · 1 | too large |
| com-orkut | 1.04 s · 1 | 7.98 s · 1 | 9.67 s · 1 | 1.18 s · 1 | too large |

Not available in Atlas (GPU), Gephi.

## Local clustering coefficient

Quality: largest difference from the reference (lower is better).

![Local clustering coefficient times](charts/clustering.png)

| Dataset | Atlas | Gephi | graph-tool | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|--:|
| facebook | <1 ms · 1.1e-16 | 239 ms · 1.1e-16 | 7 ms · 1.1e-16 | 12 ms · 0.0e+00 | 2 ms · 1.1e-16 | 1.35 s · 1.1e-16 |
| email-enron | 2 ms · 1.1e-16 | 500 ms · 1.1e-16 | 22 ms · 1.1e-16 | 19 ms · 0.0e+00 | 10 ms · 1.1e-16 | 2.93 s · 1.1e-16 |
| com-amazon | 8 ms · 1.1e-16 | 3.21 s · 1.1e-16 | 38 ms · 1.1e-16 | 152 ms · 0.0e+00 | 68 ms · 1.1e-16 | 5.17 s · 1.1e-16 |
| com-dblp | 8 ms · 1.1e-16 | 3.06 s · 1.1e-16 | 40 ms · 1.1e-16 | 174 ms · 0.0e+00 | 67 ms · 1.1e-16 | 6.45 s · 1.1e-16 |
| com-youtube | 24 ms · 1.1e-16 | 9.84 s · 1.1e-16 | 998 ms · 1.1e-16 | 678 ms · 0.0e+00 | 309 ms · 1.1e-16 | 2.5 min · 1.1e-16 |
| soc-pokec | 259 ms · 1.1e-16 | 92.6 s · 1.1e-16 | 3.50 s · 1.1e-16 | 8.76 s · 0.0e+00 | 1.66 s · 1.1e-16 | too large |
| com-livejournal | 334 ms · 1.1e-16 | 2.4 min · 1.1e-16 | 8.61 s · 1.1e-16 | 12.3 s · 0.0e+00 | 3.48 s · 1.1e-16 | too large |
| com-orkut | 2.97 s · 1.1e-16 | DNF | 62.4 s · 1.1e-16 | 80.3 s · 0.0e+00 | 10.7 s · 1.1e-16 | too large |

Not available in Atlas (GPU).

## Louvain communities

Quality: modularity of the partition (higher is better).

![Louvain communities times](charts/louvain.png)

| Dataset | Atlas | Gephi | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|
| facebook | 6 ms · 0.8356 | 544 ms · 0.8350 | 25 ms · 0.8349 | 5 ms · 0.8349 | 591 ms · 0.8349 |
| email-enron | 19 ms · 0.6278 | 1.96 s · 0.6049 | 274 ms · 0.6114 | 42 ms · 0.6078 | 2.52 s · 0.6136 |
| com-amazon | 82 ms · 0.9294 | 44.8 s · 0.9263 | 4.05 s · 0.9264 | 234 ms · 0.9238 | 38.2 s · 0.9263 |
| com-dblp | 89 ms · 0.8264 | 45.5 s · 0.8184 | 6.20 s · 0.8208 | 273 ms · 0.8020 | 55.7 s · 0.8212 |
| com-youtube | 258 ms · 0.7294 | 3.5 min · 0.7105 | 16.7 s · 0.7211 | 1.14 s · 0.7236 | 1.9 min · 0.7198 |
| soc-pokec | 773 ms · 0.7166 | DNF | 2.6 min · 0.7167 | 3.29 s · 0.7147 | too large |
| com-livejournal | 1.65 s · 0.7652 | DNF | 5.6 min · 0.7477 | 7.60 s · 0.7544 | too large |
| com-orkut | 4.02 s · 0.6757 | DNF | DNF | 8.85 s · 0.6809 | too large |

Not available in Atlas (GPU), graph-tool.

- Gephi: Modularity (Louvain), randomised node order as in the UI (not seedable)
- NetworKit: PLM (parallel Louvain) without refinement

## Leiden communities

Quality: modularity of the partition (higher is better).

![Leiden communities times](charts/leiden.png)

| Dataset | Atlas | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|
| facebook | 10 ms · 0.8356 | 297 ms · 0.8357 | 34 ms · 0.8357 | 1.30 s · 0.8353 |
| email-enron | 41 ms · 0.6279 | 1.93 s · 0.6192 | 55 ms · 0.6261 | 29.2 s · 0.6093 |
| com-amazon | 254 ms · 0.9330 | 16.9 s · 0.9294 | 390 ms · 0.9326 | 2.8 min · 0.9250 |
| com-dblp | 233 ms · 0.8345 | 19.0 s · 0.8255 | 358 ms · 0.8341 | 3.2 min · 0.8226 |
| com-youtube | 643 ms · 0.7325 | 79.3 s · 0.7230 | 1.69 s · 0.7320 | DNF |
| soc-pokec | 2.30 s · 0.7183 | 6.7 min · 0.7185 | 3.85 s · 0.7173 | too large |
| com-livejournal | 4.65 s · 0.7702 | DNF | 7.97 s · 0.7657 | too large |
| com-orkut | 9.94 s · 0.6885 | DNF | 10.2 s · 0.6785 | too large |

Not available in Atlas (GPU), Gephi, graph-tool.

- igraph: leidenalg 0.12.0, 2 iterations (its default)

## Betweenness centrality

Quality: rank correlation with exact betweenness (1 is perfect).

![Betweenness centrality times](charts/betweenness.png)

| Dataset | Atlas | Gephi | graph-tool | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|--:|
| facebook | 27 ms · 1.000 | 42.9 s · 1.000 | 144 ms · 1.000 | 1.51 s · 1.000 | 212 ms · 1.000 | 65.8 s · 1.000 |
| email-enron | 1.11 s · 1.000 | DNF | 13.8 s · 1.000 | 77.6 s · 1.000 | 14.4 s · 1.000 | DNF |

Not available in Atlas (GPU).

- Atlas: method=auto: exact where that takes seconds, otherwise sampled with an absolute error bound of 0.005
- Gephi: Network Diameter: also computes closeness and eccentricity, as in the UI

## Layout

Quality: neighbourhood preservation (higher is better).

![Layout times](charts/layout.png)

| Dataset | Atlas | Atlas (GPU) | Gephi | graph-tool | igraph | NetworkX |
|---|--:|--:|--:|--:|--:|--:|
| facebook | 208 ms · 0.478 | 460 ms · 0.415 | 8.99 s · 0.445 | 1.50 s · 0.395 | 13.1 s · 0.422 | 4.9 min · 0.276 |
| email-enron | 775 ms · 0.270 | 497 ms · 0.183 | 36.8 s · 0.185 | 12.1 s · 0.132 | 57.3 s · 0.226 | DNF |
| com-amazon | 3.48 s · 0.289 | 1.07 s · 0.116 | 6.6 min · 0.114 | 58.4 s · 0.045 | DNF | DNF |
| com-dblp | 3.11 s · 0.364 | 847 ms · 0.098 | 6.3 min · 0.159 | 59.0 s · 0.049 | DNF | DNF |
| com-youtube | 3.89 s · 0.099 | 1.48 s · 0.007 | DNF | 5.6 min · 0.001 | DNF | DNF |
| soc-pokec | 8.51 s · 0.017 | 8.19 s · 0.003 | DNF | 7.9 min · 0.001 | DNF | too large |
| com-livejournal | 28.6 s · 0.057 | 16.3 s · 0.017 | DNF | DNF | DNF | too large |
| com-orkut | 65.3 s · 0.024 | 49.7 s · 0.006 | DNF | DNF | DNF | too large |

Not available in NetworKit.

- Atlas: graph NE with its defaults
- Atlas (GPU): SNAP-tFDP with its defaults, largest component on the GPU; time includes opening the bundle
- Gephi: ForceAtlas2, 500 iterations, Barnes-Hut true, scaling 2, gravity 1, 48 threads
- graph-tool: sfdp with its defaults (multilevel, runs until it converges)
- igraph: DrL with its defaults
- NetworkX: ForceAtlas2, 500 iterations

![Layouts of facebook](charts/layout-facebook.png)

![Layouts of email-enron](charts/layout-email-enron.png)

![Layouts of com-amazon](charts/layout-com-amazon.png)

![Layouts of com-dblp](charts/layout-com-dblp.png)

![Layouts of com-youtube](charts/layout-com-youtube.png)

![Layouts of soc-pokec](charts/layout-soc-pokec.png)

![Layouts of com-livejournal](charts/layout-com-livejournal.png)

![Layouts of com-orkut](charts/layout-com-orkut.png)

## Peak memory

Peak resident memory of the process for the Leiden run (or Louvain where a tool has no Leiden), including loading the graph. The Java heap of Gephi is allowed to grow to three quarters of the machine's memory, so it holds on to garbage longer than it must.

| Dataset | Atlas | Atlas (GPU) | Gephi | graph-tool | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|--:|--:|
| facebook | 0.11 GiB | 0.10 GiB | 0.34 GiB | 0.26 GiB | 0.10 GiB | 0.15 GiB | 0.11 GiB |
| email-enron | 0.13 GiB | 0.10 GiB | 0.67 GiB | 0.27 GiB | 0.13 GiB | 0.18 GiB | 0.23 GiB |
| com-amazon | 0.22 GiB | 0.10 GiB | 3.38 GiB | 0.32 GiB | 0.37 GiB | 0.47 GiB | 1.21 GiB |
| com-dblp | 0.24 GiB | 0.10 GiB | 3.56 GiB | 0.32 GiB | 0.37 GiB | 0.46 GiB | 1.27 GiB |
| com-youtube | 0.48 GiB | 0.23 GiB | 9.22 GiB | 0.46 GiB | 1.11 GiB | 1.26 GiB | 3.17 GiB |
| soc-pokec | 1.64 GiB | 0.90 GiB | 12.35 GiB | 1.35 GiB | 4.59 GiB | 2.50 GiB |  |
| com-livejournal | 2.69 GiB | 1.41 GiB | 19.90 GiB | 2.05 GiB | 6.04 GiB | 4.55 GiB |  |
| com-orkut | 5.03 GiB | 4.14 GiB | 59.55 GiB | 5.69 GiB | 20.22 GiB | 7.20 GiB |  |
