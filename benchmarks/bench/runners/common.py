"""What every Python runner shares: arguments, the canonical edge list and the output protocol.

A runner is started in a fresh process for one (dataset, task) pair::

    python run_<tool>.py --data data/<name> --task <task> --out <dir> --seed 1

It builds the tool's graph from ``edges.bin`` (timed as ``load_s``), runs the task (timed as
``task_s``) and prints one JSON line on stdout. Per-node results go to ``<dir>`` as raw arrays
(``<name>.f64``, ``<name>.i64``; positions as ``positions.f64`` of shape n×2), which the
harness scores the same way for every tool. Anything else a runner prints goes to stderr.

This module only uses numpy, so it also runs in the graph-tool environment.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

TASKS = ["load", "wcc", "pagerank", "kcore", "clustering", "louvain", "leiden", "betweenness", "layout"]


class Unsupported(Exception):
    """The tool has no implementation of the task."""


def args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--task", choices=TASKS, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--layout-iterations", type=int, default=None)
    return p.parse_args()


def edges(data: Path) -> tuple[int, np.ndarray]:
    meta = json.loads((data / "meta.json").read_text())
    pairs = np.fromfile(data / "edges.bin", dtype="<i8").reshape(-1, 2)
    return meta["nodes"], pairs


class Run:
    """Collects timings and outputs, and prints the result line when the runner ends."""

    def __init__(self, tool: str, version: str):
        self.a = args()
        self.a.out.mkdir(parents=True, exist_ok=True)
        self.result: dict = {"tool": tool, "version": version, "task": self.a.task, "stats": {}}

    def timed(self, key: str, fn, *fa, **fk):
        t = time.perf_counter()
        value = fn(*fa, **fk)
        self.result[key] = time.perf_counter() - t
        return value

    def stat(self, **kv) -> None:
        self.result["stats"].update({k: (float(v) if v is not None else None) for k, v in kv.items()})

    def note(self, text: str) -> None:
        self.result.setdefault("notes", []).append(text)

    def save(self, name: str, values) -> None:
        arr = np.asarray(values)
        if arr.dtype.kind in "iub":
            arr.astype("<i8").tofile(self.a.out / f"{name}.i64")
        else:
            arr.astype("<f8").tofile(self.a.out / f"{name}.f64")

    def finish(self) -> None:
        # Peak memory of the processes this runner started (the Atlas command line); the
        # harness sees only the runner's own.
        import resource

        kids = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        if kids:
            self.result["children_peak_rss"] = kids if sys.platform == "darwin" else kids * 1024
        own = _peak_rss_linux()
        if own:
            self.result["own_peak_rss"] = own
        print(json.dumps(self.result), flush=True)


def _peak_rss_linux() -> int:
    """This process's peak resident memory on Linux (``VmHWM``), or 0 elsewhere.

    The harness cannot get it from ``wait4`` there: a process takes over its starter's peak
    at ``exec``, so every run would report at least the harness's own memory."""
    try:
        with open("/proc/self/status") as f:
            lines = list(f)
        for line in lines:
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) * 1024
    except OSError:
        pass
    return 0


def main(tool: str, version: str, load, tasks: dict) -> None:
    """Load the graph, run the task, print the result line.

    ``load(n, pairs, run)`` returns the tool's graph. ``tasks[name](graph, run)`` runs one task
    and saves its outputs; a task missing from ``tasks`` is unsupported.
    """
    run = Run(tool, version)
    task = run.a.task
    if task != "load" and task not in tasks:
        run.result["status"] = "unsupported"
        run.finish()
        return
    n, pairs = edges(run.a.data)
    graph = run.timed("load_s", load, n, pairs, run)
    del pairs
    if task != "load":
        run.timed("task_s", tasks[task], graph, run)
    run.result["status"] = "ok"
    run.finish()


def membership_from_sets(n: int, communities) -> np.ndarray:
    out = np.full(n, -1, dtype=np.int64)
    for i, members in enumerate(communities):
        out[np.fromiter(members, dtype=np.int64)] = i
    return out


if __name__ == "__main__":
    sys.exit("run one of the run_<tool>.py runners")
