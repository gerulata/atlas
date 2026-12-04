"""The tools under test: how to start each runner, and whether it is installed."""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNNERS = ROOT / "bench" / "runners"
CACHE = ROOT / ".cache"


@dataclass(frozen=True)
class Tool:
    name: str
    label: str
    command: list
    needs: list  # files that must exist
    # Larger graphs aren't attempted: the tool would need more memory than the machine has,
    # or hours per task.
    max_edges: int | None = None

    def available(self) -> bool:
        return all(Path(p).exists() for p in self.needs)


def _java_heap() -> str:
    # Gephi needs its heap set up front; give it three quarters of the machine.
    try:
        total = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    except (ValueError, OSError):
        total = 16 << 30
    return f"-Xmx{int(total * 0.75) >> 30}g"


def _py(script: str) -> list:
    return [sys.executable, str(RUNNERS / script)]


TOOLS = {
    t.name: t
    for t in [
        Tool("atlas", "Atlas", _py("run_atlas.py"), []),
        Tool("atlas-gpu", "Atlas (GPU)", _py("run_atlas_gpu.py"), [CACHE / "atlas/atlas-graph"]),
        Tool(
            "gephi",
            "Gephi",
            [
                str(CACHE / "jdk/bin/java"),
                _java_heap(),
                "-Djava.awt.headless=true",
                "-cp",
                f"{CACHE / 'gephi-toolkit.jar'}{os.pathsep}{CACHE / 'gephi-classes'}",
                "GephiBench",
            ],
            [CACHE / "jdk/bin/java", CACHE / "gephi-toolkit.jar", CACHE / "gephi-classes/GephiBench.class"],
        ),
        Tool(
            "graph-tool",
            "graph-tool",
            [str(CACHE / "graph-tool/bin/python"), str(RUNNERS / "run_graphtool.py")],
            [CACHE / "graph-tool/bin/python"],
        ),
        Tool("igraph", "igraph", _py("run_igraph.py"), []),
        Tool("networkit", "NetworKit", _py("run_networkit.py"), []),
        Tool("networkx", "NetworkX", _py("run_networkx.py"), [], max_edges=5_000_000),
    ]
}
