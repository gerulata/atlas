# Results: Apple M2 Ultra, 64 GB

- macOS 27.2.1; 24 logical CPUs; GPU Apple M2 Ultra (60 cores)
- Atlas 1.4.0, Atlas (GPU) 1.4.0, Gephi 0.11.4 (toolkit), graph-tool 4.1, igraph 1.0.0, NetworKit 11.3, NetworkX 3.7
- leidenalg 0.12.0, Python 3.13.11, openjdk version "21.0.13.1" 2026-11-17 LTS
- benchmark commit `92acf53`

Each cell is the median time of the task alone (without loading the graph) over the repeats, then a quality score where the task has one. **n/a**: the tool has no such algorithm. **DNF**: did not finish within the time ceiling of 10.0 min per run, loading included (a tool that didn't finish a task on a smaller graph isn't run on the larger ones, and is DNF there too). **too large**: not attempted (NetworkX above 5 million edges). See [METHODOLOGY.md](../../METHODOLOGY.md) for what each task runs in each tool and how quality is scored.

| Dataset | Nodes | Edges |
|---|--:|--:|
| facebook | 4,039 | 88,234 |
| email-enron | 36,692 | 183,831 |
| com-amazon | 334,863 | 925,872 |
| com-dblp | 317,080 | 1,049,866 |
| com-youtube | 1,134,890 | 2,987,624 |
| soc-pokec | 1,632,803 | 22,301,964 |

Not run on this machine yet: com-livejournal, com-orkut.

## Load the edge list

![Load the edge list times](charts/load.png)

| Dataset | Atlas | Atlas (GPU) | Gephi | graph-tool | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|--:|--:|
| facebook | 129 ms | 222 ms | 170 ms | 3 ms | 9 ms | 18 ms | 36 ms |
| email-enron | 168 ms | 224 ms | 307 ms | 5 ms | 20 ms | 41 ms | 97 ms |
| com-amazon | 481 ms | 298 ms | 1.15 s | 16 ms | 118 ms | 240 ms | 923 ms |
| com-dblp | 479 ms | 272 ms | 1.20 s | 15 ms | 127 ms | 252 ms | 979 ms |
| com-youtube | 1.35 s | 507 ms | 3.56 s | 39 ms | 370 ms | 731 ms | 2.56 s |
| soc-pokec | 8.75 s | 2.89 s | 27.7 s | 227 ms | 4.08 s | 5.39 s | too large |

## Connected components

Quality: 1 = same components as the reference.

![Connected components times](charts/wcc.png)

| Dataset | Atlas | Gephi | graph-tool | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|--:|
| facebook | 25 ms · 1 | 63 ms · 1 | <1 ms · 1 | <1 ms · 1 | <1 ms · 1 | 4 ms · 1 |
| email-enron | 26 ms · 1 | 508 ms · 1 | 2 ms · 1 | 3 ms · 1 | 2 ms · 1 | 16 ms · 1 |
| com-amazon | 38 ms · 1 | 705 ms · 1 | 35 ms · 1 | 46 ms · 1 | 26 ms · 1 | 264 ms · 1 |
| com-dblp | 33 ms · 1 | 648 ms · 1 | 29 ms · 1 | 41 ms · 1 | 22 ms · 1 | 230 ms · 1 |
| com-youtube | 42 ms · 1 | 2.38 s · 1 | 92 ms · 1 | 118 ms · 1 | 67 ms · 1 | 716 ms · 1 |
| soc-pokec | 135 ms · 1 | 14.0 s · 1 | 451 ms · 1 | 557 ms · 1 | 262 ms · 1 | too large |

Not available in Atlas (GPU).

## PageRank

Quality: L1 distance from the exact PageRank (lower is better).

![PageRank times](charts/pagerank.png)

| Dataset | Atlas | Gephi | graph-tool | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|--:|
| facebook | 97 ms · 4.4e-08 | 332 ms · 1.5e-08 | 24 ms · 4.4e-08 | 14 ms · 0.0e+00 | 35 ms · 4.4e-08 | 139 ms · 4.4e-08 |
| email-enron | 184 ms · 5.8e-09 | 1.65 s · 2.5e-11 | 32 ms · 5.8e-09 | 40 ms · 0.0e+00 | 52 ms · 5.8e-09 | 246 ms · 5.8e-09 |
| com-amazon | 243 ms · 4.1e-08 | 36.1 s · 6.9e-11 | 52 ms · 4.1e-08 | 314 ms · 0.0e+00 | 77 ms · 4.1e-08 | 1.41 s · 4.1e-08 |
| com-dblp | 256 ms · 3.8e-08 | 27.7 s · 3.3e-10 | 52 ms · 3.8e-08 | 293 ms · 0.0e+00 | 76 ms · 3.8e-08 | 1.40 s · 3.8e-08 |
| com-youtube | 518 ms · 5.1e-09 | 2.1 min · 1.6e-11 | 305 ms · 5.1e-09 | 971 ms · 0.0e+00 | 282 ms · 5.1e-09 | 4.05 s · 5.1e-09 |
| soc-pokec | 1.49 s · 1.6e-08 | DNF | 1.07 s · 1.6e-08 | 4.96 s · 0.0e+00 | 902 ms · 1.6e-08 | too large |

Not available in Atlas (GPU).

- Gephi: epsilon 1e-8 (Gephi's default is 0.001)
- igraph: PRPACK: solves the linear system exactly, no tolerance

## k-core decomposition

Quality: 1 = same core numbers as the reference.

![k-core decomposition times](charts/kcore.png)

| Dataset | Atlas | graph-tool | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|
| facebook | 32 ms · 1 | 1 ms · 1 | 1 ms · 1 | 22 ms · 1 | 43 ms · 1 |
| email-enron | 27 ms · 1 | 3 ms · 1 | 3 ms · 1 | 23 ms · 1 | 193 ms · 1 |
| com-amazon | 50 ms · 1 | 32 ms · 1 | 42 ms · 1 | 27 ms · 1 | 1.30 s · 1 |
| com-dblp | 49 ms · 1 | 25 ms · 1 | 35 ms · 1 | 82 ms · 1 | 1.01 s · 1 |
| com-youtube | 94 ms · 1 | 90 ms · 1 | 127 ms · 1 | 100 ms · 1 | 12.2 s · 1 |
| soc-pokec | 427 ms · 1 | 648 ms · 1 | 803 ms · 1 | 260 ms · 1 | too large |

Not available in Atlas (GPU), Gephi.

## Local clustering coefficient

Quality: largest difference from the reference (lower is better).

![Local clustering coefficient times](charts/clustering.png)

| Dataset | Atlas | Gephi | graph-tool | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|--:|
| facebook | 36 ms · 1.1e-16 | 169 ms · 1.1e-16 | 2 ms · 1.1e-16 | 10 ms · 0.0e+00 | 2 ms · 1.1e-16 | 1.04 s · 1.1e-16 |
| email-enron | 35 ms · 1.1e-16 | 320 ms · 1.1e-16 | 11 ms · 1.1e-16 | 13 ms · 0.0e+00 | 10 ms · 1.1e-16 | 2.33 s · 1.1e-16 |
| com-amazon | 51 ms · 1.1e-16 | 1.46 s · 1.1e-16 | 16 ms · 1.1e-16 | 67 ms · 0.0e+00 | 27 ms · 1.1e-16 | 3.08 s · 1.1e-16 |
| com-dblp | 60 ms · 1.1e-16 | 1.50 s · 1.1e-16 | 20 ms · 1.1e-16 | 78 ms · 0.0e+00 | 26 ms · 1.1e-16 | 4.15 s · 1.1e-16 |
| com-youtube | 120 ms · 1.1e-16 | 4.55 s · 1.1e-16 | 725 ms · 1.1e-16 | 268 ms · 0.0e+00 | 139 ms · 1.1e-16 | 1.8 min · 1.1e-16 |
| soc-pokec | 514 ms · 1.1e-16 | 41.8 s · 1.1e-16 | 1.96 s · 1.1e-16 | 3.34 s · 0.0e+00 | 606 ms · 1.1e-16 | too large |

Not available in Atlas (GPU).

## Louvain communities

Quality: modularity of the partition (higher is better).

![Louvain communities times](charts/louvain.png)

| Dataset | Atlas | Gephi | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|
| facebook | 37 ms · 0.8350 | 278 ms · 0.8350 | 20 ms · 0.8349 | 9 ms · 0.8349 | 332 ms · 0.8349 |
| email-enron | 62 ms · 0.6137 | 1.09 s · 0.6049 | 213 ms · 0.6114 | 36 ms · 0.6147 | 1.47 s · 0.6136 |
| com-amazon | 329 ms · 0.9265 | 26.7 s · 0.9263 | 1.93 s · 0.9264 | 231 ms · 0.9261 | 20.9 s · 0.9263 |
| com-dblp | 444 ms · 0.8209 | 24.2 s · 0.8184 | 2.92 s · 0.8208 | 309 ms · 0.8200 | 26.4 s · 0.8205 |
| com-youtube | 1.65 s · 0.7184 | 2.8 min · 0.7105 | 7.12 s · 0.7211 | 834 ms · 0.7229 | 67.4 s · 0.7198 |
| soc-pokec | 6.16 s · 0.7147 | 8.3 min · 0.6885 | 89.3 s · 0.7167 | 3.32 s · 0.7135 | too large |

Not available in Atlas (GPU), graph-tool.

- Gephi: Modularity (Louvain), randomised node order as in the UI (not seedable)
- NetworKit: PLM (parallel Louvain) without refinement

## Leiden communities

Quality: modularity of the partition (higher is better).

![Leiden communities times](charts/leiden.png)

| Dataset | Atlas | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|
| facebook | 79 ms · 0.8345 | 242 ms · 0.8357 | 29 ms · 0.8357 | 834 ms · 0.8353 |
| email-enron | 177 ms · 0.6239 | 1.61 s · 0.6192 | 76 ms · 0.6232 | 20.3 s · 0.6093 |
| com-amazon | 558 ms · 0.9249 | 15.4 s · 0.9294 | 332 ms · 0.9324 | 86.8 s · 0.9248 |
| com-dblp | 555 ms · 0.8219 | 17.6 s · 0.8255 | 351 ms · 0.8348 | 1.7 min · 0.8226 |
| com-youtube | 1.27 s · 0.7241 | 1.7 min · 0.7230 | 1.37 s · 0.7321 | DNF |
| soc-pokec | 5.89 s · 0.7160 | 5.9 min · 0.7185 | 3.81 s · 0.7184 | too large |

Not available in Atlas (GPU), Gephi, graph-tool.

- igraph: leidenalg 0.12.0, 2 iterations (its default)

## Betweenness centrality

Quality: rank correlation with exact betweenness (1 is perfect).

![Betweenness centrality times](charts/betweenness.png)

| Dataset | Atlas | Gephi | graph-tool | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|--:|
| facebook | 2.12 s · 0.832 | 23.4 s · 1.000 | 138 ms · 1.000 | 846 ms · 1.000 | 402 ms · 1.000 | 45.3 s · 1.000 |
| email-enron | 723 ms · 0.785 | DNF | 9.55 s · 1.000 | 45.2 s · 1.000 | 26.1 s · 1.000 | DNF |

Not available in Atlas (GPU).

- Atlas: sampled with an absolute error bound of 0.005 (Atlas has no exact mode)
- Gephi: Network Diameter: also computes closeness and eccentricity, as in the UI

## Layout

Quality: neighbourhood preservation (higher is better).

![Layout times](charts/layout.png)

| Dataset | Atlas | Atlas (GPU) | Gephi | graph-tool | igraph | NetworkX |
|---|--:|--:|--:|--:|--:|--:|
| facebook | 3.34 s · 0.438 | 524 ms · 0.414 | 2.21 s · 0.443 | 1.59 s · 0.396 | 9.44 s · 0.421 | 2.8 min · 0.290 |
| email-enron | 3.59 s · 0.255 | 703 ms · 0.187 | 16.1 s · 0.188 | 10.5 s · 0.131 | 42.2 s · 0.224 | DNF |
| com-amazon | 14.3 s · 0.261 | 1.72 s · 0.111 | 3.2 min · 0.111 | 56.9 s · 0.044 | 6.1 min · 0.330 | DNF |
| com-dblp | 14.9 s · 0.315 | 1.35 s · 0.094 | 3.2 min · 0.160 | 57.8 s · 0.052 | 5.5 min · 0.389 | DNF |
| com-youtube | 13.9 s · 0.077 | 1.28 s · 0.004 | DNF | 4.0 min · 0.001 | DNF | DNF |
| soc-pokec | 59.6 s · 0.011 | 3.76 s · 0.003 | DNF | 6.1 min · 0.001 | DNF | too large |

Not available in NetworKit.

- Atlas: graph NE with its defaults
- Atlas (GPU): SNAP-tFDP with its defaults, largest component on the GPU; time includes opening the bundle
- Gephi: ForceAtlas2, 500 iterations, Barnes-Hut true, scaling 2, gravity 1, 24 threads
- graph-tool: sfdp with its defaults (multilevel, runs until it converges)
- igraph: DrL with its defaults
- NetworkX: ForceAtlas2, 500 iterations

![Layouts of facebook](charts/layout-facebook.png)

![Layouts of email-enron](charts/layout-email-enron.png)

![Layouts of com-amazon](charts/layout-com-amazon.png)

![Layouts of com-dblp](charts/layout-com-dblp.png)

![Layouts of com-youtube](charts/layout-com-youtube.png)

![Layouts of soc-pokec](charts/layout-soc-pokec.png)

## Peak memory

Peak resident memory of the process for the Leiden run (or Louvain where a tool has no Leiden), including loading the graph. The Java heap of Gephi is allowed to grow to three quarters of the machine's memory, so it holds on to garbage longer than it must.

| Dataset | Atlas | Atlas (GPU) | Gephi | graph-tool | igraph | NetworKit | NetworkX |
|---|--:|--:|--:|--:|--:|--:|--:|
| facebook | 0.09 GiB | 0.06 GiB | 0.33 GiB | 0.20 GiB | 0.08 GiB | 0.13 GiB | 0.10 GiB |
| email-enron | 0.11 GiB | 0.06 GiB | 0.75 GiB | 0.21 GiB | 0.13 GiB | 0.15 GiB | 0.23 GiB |
| com-amazon | 0.24 GiB | 0.10 GiB | 3.22 GiB | 0.26 GiB | 0.40 GiB | 0.36 GiB | 1.26 GiB |
| com-dblp | 0.24 GiB | 0.12 GiB | 3.23 GiB | 0.26 GiB | 0.46 GiB | 0.35 GiB | 1.35 GiB |
| com-youtube | 0.85 GiB | 0.27 GiB | 7.98 GiB | 0.39 GiB | 1.33 GiB | 0.84 GiB | 3.30 GiB |
| soc-pokec | 3.32 GiB | 1.02 GiB | 35.81 GiB | 1.33 GiB | 5.86 GiB | 2.87 GiB |  |
