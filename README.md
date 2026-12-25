# Gerulata Atlas

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24833882.svg)](https://doi.org/10.5281/zenodo.24833882)

[Atlas](https://gerulata.com/atlas) is a desktop app, command line and Python library for
exploring and analysing large graphs. It runs on macOS, Windows and Linux, on your own
machine.

- Download: [gerulata.com/atlas](https://gerulata.com/atlas)
- User guide: [gerulata.com/atlas/guide](https://gerulata.com/atlas/guide)
- Python: `pip install atlas-graph`
- Changes: [changelog](https://gerulata.com/atlas/changelog)

This repository holds Atlas's public issue tracker and its benchmarks. The source code of
Atlas isn't here.

## What Atlas is for

Atlas is for researchers and analysts who work with directed property graphs of up to tens
of millions of nodes: who links to, reposts, cites or pays whom. It has four parts that share
one file format and one command language:

- **a desktop app** that draws the whole graph on the GPU, from the overview down to single
  edges, linked to search, an inspector, filters, a timeline and analysis panels;
- **a command line** (`atlas-graph`) to import, analyse, lay out, render and export without a
  window;
- **Atlas Script**, which records every session and replays a view;
- **a Python package** (`atlas_graph`) that reads graphs as zero-copy Arrow arrays and
  converts to and from networkx and igraph.

It imports edge lists (SNAP, KONECT, CSV), GraphML, GEXF, GML, Pajek and node-link JSON, and
runs the standard analyses: degree, components, k-cores, PageRank, betweenness, closeness,
eigenvector and harmonic centrality, clustering, Louvain, Leiden and Infomap communities,
distances, assortativity, rich club, bow-tie, null models and more. The
[guide](https://gerulata.com/atlas/guide#references) cites the published method behind each.

## How it tries to keep you honest

- **A drawing is a map, not evidence.** Aggregates are exact directed counts, overview
  groups are labelled as spatial cells, and the status bar says what is left out. Closeness
  on screen is not proof of anything.
- **Statistics come with error bars.** Degree-preserving null models give z-scores, degree
  distributions get likelihood-ratio tests, and Leiden can be run across resolutions and
  seeds to show how stable its communities are.
- **Results are reproducible.** A seed gives the same result on any number of threads, each
  result records which method ran and with which parameters, and every view is a script you
  can replay.
- **Speed is measured in the open.** The [benchmarks](benchmarks/) below compare Atlas with
  other tools on public graphs and check every answer against an exact reference. Atlas is
  not the fastest at everything; the tables say where it isn't.

## Who makes it, and why it's free

Atlas is made by [Gerulata Technologies](https://gerulata.com), a company in Bratislava,
Slovakia, that builds tools for analysing online information environments. Its authors are
Michal Trnka and Jakub Čulík.

We built Atlas for our own work and give it away because we think it is useful to anyone who
works with graph data. It is free for any purpose, including commercial work, under the
[licence agreement](https://gerulata.com/atlas/eula).

Atlas collects nothing. It has no account, no analytics and no telemetry: your graphs stay on
your computer. The app's only network request is an optional daily check for updates; the
command line and the Python package make none. The
[privacy notice](https://gerulata.com/atlas/privacy) has the details.

## Issues

[Report a bug or ask for a feature](https://github.com/gerulata/atlas/issues/new/choose).
Search the [open issues](https://github.com/gerulata/atlas/issues) first; a thumbs-up on an
existing one helps us see what matters most.

Issues are public: don't attach data you can't share. A small graph that shows the problem
(even a synthetic one) is the most useful thing you can give us. To report a security
problem, write to us through [gerulata.com/contact](https://gerulata.com/contact) instead.

## Benchmarks

We timed Atlas, Gephi, graph-tool, igraph, NetworKit and NetworkX on public SNAP graphs.
Each [report](benchmarks/) gives the timings, quality measures, machine configuration
and raw run logs.

- [Linux · AMD Threadripper 3960X](benchmarks/results/amd-ryzen-threadripper-3960x-24-core-247gb/README.md)
  covers eight graphs up to 117 million edges. Atlas recorded the shortest median time in
  63 of 64 comparisons. This run used **1.5.0-dev+4e5f944** on 5–6 December 2026.
  The graph algorithms are unchanged in 1.5.0. The release includes dependency updates.
- [macOS · Apple M2 Ultra](benchmarks/results/apple-m2-ultra-64gb/README.md)
  covers six graphs up to 22 million edges with **1.4.0**. This earlier build includes
  bundle and result writes in the timed calls and uses sampled betweenness.

[Explore the comparison](https://gerulata.com/atlas#proof) or read the
[methodology](benchmarks/METHODOLOGY.md). The benchmark code is available under the
[MIT licence](benchmarks/LICENSE). Pull requests with better settings for any tool are welcome.

## Citing Atlas

If Atlas helps your research, please cite it. GitHub's **Cite this repository** button (from
[`CITATION.cff`](CITATION.cff)) gives the reference in APA and BibTeX:

```bibtex
@software{atlas,
  author  = {Trnka, Michal and Čulík, Jakub},
  title   = {Gerulata Atlas},
  version = {1.5.0},
  year    = {2026},
  publisher = {Gerulata Technologies},
  doi     = {10.5281/zenodo.24833882},
  url     = {https://gerulata.com/atlas}
}
```

The [project DOI](https://doi.org/10.5281/zenodo.24833882) resolves to the latest archived
version. To cite a specific release, choose that version on Zenodo.
