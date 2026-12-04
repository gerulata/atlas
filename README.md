# Atlas

[Atlas](https://gerulata.com/atlas) is a desktop app, command line and Python library for
exploring and analysing large graphs, from Gerulata. It runs on macOS, Windows and Linux.

- Download: [gerulata.com/atlas](https://gerulata.com/atlas)
- User guide: [gerulata.com/atlas/guide](https://gerulata.com/atlas/guide)
- Python: `pip install atlas-graph`

This repository holds Atlas's public issue tracker and its benchmarks. The source code of
Atlas isn't here.

## Issues

[Report a bug or ask for a feature](https://github.com/gerulata/atlas/issues/new/choose).
Search the [open issues](https://github.com/gerulata/atlas/issues) first; a thumbs-up on an
existing one helps us see what matters most.

Issues are public: don't attach data you can't share. A small graph that shows the problem
(even a synthetic one) is the most useful thing you can give us. To report a security
problem, write to us through [gerulata.com/contact](https://gerulata.com/contact) instead.

## Benchmarks

[`benchmarks/`](benchmarks/) compares Atlas with Gephi, graph-tool, igraph, NetworKit and
NetworkX on public graphs of up to 117 million edges, and scores every answer against an
exact reference. Everything is pinned, so you can run it yourself. Results:
[Apple M2 Ultra](benchmarks/results/apple-m2-ultra-64gb/README.md).
