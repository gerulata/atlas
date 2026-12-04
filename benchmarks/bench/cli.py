"""bench: download the data, run the benchmark, write the report.

    bench data --tier small+          download and canonicalise the datasets
    bench run --tier small+           run every tool on every task (resumes)
    bench report                      write results/<machine>/README.md and the charts
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import datasets, env, harness
from .runners.common import TASKS
from .tools import TOOLS

ROOT = Path(__file__).resolve().parent.parent


def _datasets(a) -> list:
    if a.datasets:
        return [datasets.DATASETS[n] for n in a.datasets.split(",")]
    return datasets.in_tier(a.tier)


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="bench", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def selection(s):
        s.add_argument("--tier", default="small+", help="small, medium or large; small+ etc. include smaller tiers")
        s.add_argument("--datasets", help="comma-separated dataset names instead of a tier")

    d = sub.add_parser("data", help="download and canonicalise datasets")
    selection(d)

    r = sub.add_parser("run", help="run the benchmark")
    selection(r)
    r.add_argument("--tools", default=",".join(TOOLS), help=f"comma-separated: {', '.join(TOOLS)}")
    r.add_argument("--tasks", default=",".join(TASKS), help=f"comma-separated: {', '.join(TASKS)}")
    r.add_argument("--repeats", type=int, default=3)
    r.add_argument("--timeout", type=float, default=600,
                   help="time ceiling of one run in seconds, loading included (default 600)")
    r.add_argument("--layout-iterations", type=int, help="ForceAtlas2 iterations (Gephi, NetworkX; default 500)")
    r.add_argument("--out", type=Path, help="results folder (default results/<machine>)")

    rep = sub.add_parser("report", help="write the report from recorded runs")
    rep.add_argument("--out", type=Path, help="results folder (default results/<machine>)")

    sub.add_parser("env", help="print the machine and tool versions")

    a = p.parse_args(argv)
    if a.cmd == "data":
        for ds in _datasets(a):
            datasets.prepare(ds)
            m = datasets.meta(ds.name)
            print(f"{ds.name:<16} {m['nodes']:>12,} nodes {m['edges']:>14,} edges  {m['source_sha256']}")
    elif a.cmd == "env":
        print(json.dumps(env.describe(), indent=2))
    elif a.cmd == "run":
        out = a.out or ROOT / "results" / env.machine_slug()
        tools = a.tools.split(",")
        for t in tools:
            if t not in TOOLS:
                sys.exit(f"unknown tool {t}")
            if not TOOLS[t].available():
                print(f"{t} is not installed (tools/fetch.sh): skipped", file=sys.stderr)
        out.mkdir(parents=True, exist_ok=True)
        (out / "environment.json").write_text(json.dumps(env.describe(), indent=2) + "\n")
        harness.execute(
            harness.Plan(
                datasets=_datasets(a),
                tools=tools,
                tasks=a.tasks.split(","),
                repeats=a.repeats,
                timeout=a.timeout,
                out=out,
                layout_iterations=a.layout_iterations,
            )
        )
    elif a.cmd == "report":
        from . import report

        report.write(a.out or ROOT / "results" / env.machine_slug())


if __name__ == "__main__":
    main()
