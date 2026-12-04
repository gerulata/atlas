"""Atlas's GPU layout, through the ``atlas-graph`` command line (tools/fetch.sh fetches 1.4.0).

The Python module lays graphs out on the CPU only; the command line runs SNAP-tFDP's largest
component on the GPU. ``load_s`` is ``atlas-graph import`` of the TSV edge list, the way a
user would start.
"""

import os
import subprocess
import time
from pathlib import Path

import numpy as np
import atlas_graph as atlas

import common

CLI = Path(os.environ.get("ATLAS_CLI", Path(__file__).resolve().parents[2] / ".cache/atlas/atlas-graph"))


def version() -> str:
    try:
        return subprocess.run([CLI, "--version"], capture_output=True, text=True, check=True).stdout.split()[1]
    except (OSError, subprocess.CalledProcessError, IndexError):
        return "unavailable"


def cli(*args):
    subprocess.run([CLI, *map(str, args)], check=True, stdout=subprocess.DEVNULL)


def main():
    run = common.Run("atlas-gpu", version())
    a = run.a
    if a.task not in ("load", "layout") or not CLI.exists():
        run.result["status"] = "unsupported"
        run.finish()
        return
    bundle = a.out / "graph.atlas"
    t = time.perf_counter()
    cli("import", a.data / "edges.tsv", "--out", bundle, "--undirected", "--no-header", "--force")
    run.result["load_s"] = time.perf_counter() - t
    if a.task == "layout":
        t = time.perf_counter()
        cli("layout", bundle, "--algorithm", "snap-tfdp", "--gpu", "--seed", a.seed, "--slot", "gpu")
        run.result["task_s"] = time.perf_counter() - t
        with atlas.open(bundle) as b:
            ids = np.asarray(b.node_ids().to_numpy(zero_copy_only=False), dtype=np.int64)
            pos = b.positions("gpu").flatten().to_numpy(zero_copy_only=False).reshape(-1, 2)
        ordered = np.empty_like(pos, dtype=np.float64)
        ordered[ids] = pos
        run.save("positions", ordered)
        run.note("SNAP-tFDP with its defaults, largest component on the GPU; time includes opening the bundle")
    run.result["status"] = "ok"
    run.finish()


if __name__ == "__main__":
    main()
