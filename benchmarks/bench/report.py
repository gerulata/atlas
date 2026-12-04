"""Turn ``runs.jsonl`` into ``README.md``, ``summary.csv`` and charts in the results folder.

Times are medians over the repeats. Charts are small multiples: one panel per dataset, one
row per tool, the time on a log scale; Atlas is the highlighted dot, so no legend is needed.
"""

from __future__ import annotations

import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path

import numpy as np

from . import datasets, quality
from .runners.common import TASKS
from .tools import TOOLS

ROOT = Path(__file__).resolve().parent.parent

TASK_TITLES = {
    "load": "Load the edge list",
    "wcc": "Connected components",
    "pagerank": "PageRank",
    "kcore": "k-core decomposition",
    "clustering": "Local clustering coefficient",
    "louvain": "Louvain communities",
    "leiden": "Leiden communities",
    "betweenness": "Betweenness centrality",
    "layout": "Layout",
}

QUALITY = {
    "wcc": ("exact", "{:.0f}", "1 = same components as the reference"),
    "kcore": ("exact", "{:.0f}", "1 = same core numbers as the reference"),
    "pagerank": ("l1", "{:.1e}", "L1 distance from the exact PageRank (lower is better)"),
    "clustering": ("max_error", "{:.1e}", "largest difference from the reference (lower is better)"),
    "louvain": ("modularity", "{:.4f}", "modularity of the partition (higher is better)"),
    "leiden": ("modularity", "{:.4f}", "modularity of the partition (higher is better)"),
    "betweenness": ("spearman", "{:.3f}", "rank correlation with exact betweenness (1 is perfect)"),
    "layout": ("np", "{:.3f}", "neighbourhood preservation (higher is better)"),
}

# Light surface and text inks; Atlas takes categorical slot 1, the others recede.
SURFACE, INK, INK2, GRID = "#ffffff", "#191919", "#666666", "#e6e6e6"
ACCENT, MUTED = "#257de0", "#9c9c9c"
CATEGORICAL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]


def load_runs(out: Path) -> list[dict]:
    return [json.loads(l) for l in (out / "runs.jsonl").read_text().splitlines() if l.strip()]


def summarise(runs: list[dict], ceiling: float) -> dict:
    """(dataset, task, tool) → status, median time, spread, median peak memory, quality.

    A run that took longer than the ceiling counts as not finished ("dnf"), as does a tool
    the harness didn't run because it hadn't finished the task on a smaller graph.
    """
    groups = defaultdict(list)
    for r in runs:
        groups[(r["dataset"], r["task"], r["tool"])].append(r)
    out = {}
    for key, rs in groups.items():
        ok = [r for r in rs if r["status"] == "ok" and r.get("wall_s", 0) <= ceiling]
        task = key[1]
        if ok:
            times = [r["load_s"] if task == "load" else r["task_s"] for r in ok]
            q = defaultdict(list)
            for r in ok:
                for k, v in (r.get("quality") or {}).items():
                    if isinstance(v, (int, float)) and np.isfinite(v):
                        q[k].append(v)
            out[key] = {
                "status": "ok",
                "time": statistics.median(times),
                "min": min(times),
                "max": max(times),
                "n": len(times),
                "load": statistics.median(r.get("load_s", float("nan")) for r in ok),
                "rss": statistics.median(r["peak_rss"] for r in ok),
                "quality": {k: statistics.median(v) for k, v in q.items()},
                "notes": ok[0].get("notes", []),
                "version": ok[0].get("version"),
            }
        else:
            r = rs[0]
            status = r["status"]
            reason = r.get("reason", r.get("error", ""))[-300:]
            if status == "timeout" or status == "ok" or (status == "skipped" and ("finish" in reason or "timed out" in reason)):
                status = "dnf"
            out[key] = {"status": status, "wall": r.get("wall_s"), "reason": reason}
    return out


def fmt_time(s: float) -> str:
    if s < 0.001:
        return "<1 ms"
    if s < 1:
        return f"{s * 1000:.0f} ms"
    if s < 100:
        return f"{s:.2f} s" if s < 10 else f"{s:.1f} s"
    if s < 3600:
        return f"{s / 60:.1f} min"
    return f"{s / 3600:.1f} h"


def cell(entry: dict | None, task: str) -> str:
    if entry is None:
        return ""
    st = entry["status"]
    if st == "unsupported":
        return "n/a"
    if st == "dnf":
        return "DNF"
    if st == "skipped":
        return "too large"
    if st != "ok":
        return st
    text = fmt_time(entry["time"])
    if task in QUALITY:
        k, f, _ = QUALITY[task]
        v = entry["quality"].get(k)
        if v is not None:
            text += f" · {f.format(v)}"
    return text


def chart(task: str, summary: dict, ds_names: list[str], tools: list[str], dest: Path) -> bool:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = [d for d in ds_names if any(summary.get((d, task, t), {}).get("status") == "ok" for t in tools)]
    rows = [t for t in tools if any(summary.get((d, task, t), {}).get("status") not in (None, "unsupported") for d in names)]
    if not names or not rows:
        return False
    plt.rcParams.update({"font.family": "sans-serif", "font.size": 9, "text.color": INK,
                         "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK})
    fig, axes = plt.subplots(1, len(names), figsize=(2.3 * len(names) + 1.2, 0.34 * len(rows) + 1.1),
                             sharey=True, facecolor=SURFACE, squeeze=False)
    for ax, d in zip(axes[0], names):
        ax.set_facecolor(SURFACE)
        vals = [summary.get((d, task, t), {}) for t in rows]
        ok = [v["time"] for v in vals if v.get("status") == "ok"]
        lo, hi = max(min(ok) / 3, 1e-4), max(ok) * 3
        for i, (t, v) in enumerate(zip(rows, vals)):
            y = len(rows) - 1 - i
            color = ACCENT if t.startswith("atlas") else MUTED
            if v.get("status") == "ok":
                if v["n"] > 1 and v["max"] > v["min"] * 1.02:
                    ax.plot([v["min"], v["max"]], [y, y], color=color, lw=2, alpha=0.35, solid_capstyle="round")
                ax.plot(v["time"], y, "o", ms=6, color=color, mec=SURFACE, mew=1.5, zorder=3)
            elif v.get("status") in ("dnf", "skipped", "error"):
                label = {"dnf": "did not finish", "skipped": "too large", "error": "failed"}[v["status"]]
                ax.text(lo * 1.15, y, label, va="center", ha="left", fontsize=8, color=INK2)
            elif v.get("status") == "unsupported":
                ax.text(lo * 1.15, y, "n/a", va="center", ha="left", fontsize=8, color=INK2)
        ax.set_xscale("log")
        ax.set_xlim(lo, hi)
        ax.set_ylim(-0.6, len(rows) - 0.4)
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([TOOLS[t].label for t in reversed(rows)])
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(axis="y", length=0)
        m = datasets.meta(d)
        ax.set_title(f"{d}\n{m['nodes']:,} nodes · {m['edges']:,} edges", fontsize=8.5, color=INK, loc="left")
        ax.set_xlabel("seconds (log)")
    fig.suptitle(f"{TASK_TITLES[task]}\nmedian time; faint bar: range over repeats", x=0.01, ha="left",
                 fontsize=10, color=INK)
    fig.tight_layout()
    fig.savefig(dest, dpi=160, facecolor=SURFACE)
    plt.close(fig)
    return True


def layout_gallery(name: str, tools: list[str], work: Path, dest: Path) -> bool:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    found = [(t, work / "runs" / name / t / "layout" / "r0" / "positions.f64") for t in tools]
    found = [(t, p) for t, p in found if p.exists()]
    if not found:
        return False
    comm = quality.reference(name, "leiden")
    sizes = np.bincount(comm)
    top = np.argsort(-sizes)[: len(CATEGORICAL)]
    colors = np.full(len(comm), "#d0d0d0", dtype=object)
    for slot, c in enumerate(top):
        colors[comm == c] = CATEGORICAL[slot]
    order = np.argsort([c != "#d0d0d0" for c in colors], kind="stable")  # coloured on top
    n = len(comm)
    ms = max(0.05, min(3.0, 8000 / n))
    fig, axes = plt.subplots(1, len(found), figsize=(3.0 * len(found), 3.4), facecolor=SURFACE, squeeze=False)
    for ax, (t, p) in zip(axes[0], found):
        pos = np.fromfile(p, dtype="<f8").reshape(-1, 2)
        ax.scatter(pos[order, 0], pos[order, 1], s=ms, c=list(colors[order]), linewidths=0, rasterized=True)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(TOOLS[t].label, fontsize=9.5, color=INK)
    fig.suptitle(f"{name}: layouts coloured by the eight largest reference Leiden communities (others grey)",
                 x=0.01, ha="left", fontsize=9.5, color=INK)
    fig.tight_layout()
    fig.savefig(dest, dpi=150, facecolor=SURFACE)
    plt.close(fig)
    return True


def write(out: Path) -> None:
    runs = load_runs(out)
    plan = json.loads((out / "plan.json").read_text()) if (out / "plan.json").exists() else {}
    ceiling = plan.get("ceiling_s", 600.0)
    summary = summarise(runs, ceiling)
    envd = json.loads((out / "environment.json").read_text())
    ds_names = sorted({r["dataset"] for r in runs}, key=lambda d: datasets.meta(d)["edges"])
    tools = [t for t in TOOLS if any(r["tool"] == t for r in runs)]
    tasks = [t for t in TASKS if any(r["task"] == t for r in runs)]
    charts = out / "charts"
    charts.mkdir(exist_ok=True)

    with open(out / "summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "task", "tool", "status", "median_s", "min_s", "max_s", "repeats", "peak_rss_bytes", "quality"])
        for (d, task, tool), e in sorted(summary.items()):
            w.writerow([d, task, tool, e["status"], e.get("time", ""), e.get("min", ""), e.get("max", ""),
                        e.get("n", ""), e.get("rss", ""), json.dumps(e.get("quality", {}))])

    v = envd["versions"]
    L = [
        f"# Results: {envd['cpu']}, {envd['memory_gib']:.0f} GB",
        "",
        f"- {envd['os']}; {envd['logical_cpus']} logical CPUs; GPU {envd['gpu']}",
        "- " + ", ".join(f"{TOOLS[t].label} {v.get(t, '?')}" for t in tools),
        f"- leidenalg {v.get('leidenalg')}, Python {v.get('python')}, {v.get('java', 'no Java')}",
        f"- benchmark commit `{envd.get('benchmark_commit') or 'uncommitted'}`",
        "",
        "Each cell is the median time of the task alone (without loading the graph) over the "
        "repeats, then a quality score where the task has one. **n/a**: the tool has no such "
        f"algorithm. **DNF**: did not finish within the time ceiling of {fmt_time(ceiling)} "
        "per run, loading included (a tool that didn't finish a task on a smaller graph isn't "
        "run on the larger ones, and is DNF there too). **too large**: not attempted (NetworkX "
        "above 5 million edges). See [METHODOLOGY.md](../../METHODOLOGY.md) for what each task "
        "runs in each tool and how quality is scored.",
        "",
        "| Dataset | Nodes | Edges |",
        "|---|--:|--:|",
    ]
    for d in ds_names:
        m = datasets.meta(d)
        L.append(f"| {d} | {m['nodes']:,} | {m['edges']:,} |")
    missing = [d for d in datasets.DATASETS if d not in ds_names]
    if missing:
        L.append("")
        L.append(f"Not run on this machine yet: {', '.join(missing)}.")
    L.append("")
    for task in tasks:
        L.append(f"## {TASK_TITLES[task]}")
        L.append("")
        if task in QUALITY:
            L.append(f"Quality: {QUALITY[task][2]}.")
            L.append("")
        cols = [t for t in tools if any(summary.get((d, task, t), {}).get("status") not in (None, "unsupported") for d in ds_names)]
        if chart(task, summary, ds_names, cols, charts / f"{task}.png"):
            L.append(f"![{TASK_TITLES[task]} times](charts/{task}.png)")
            L.append("")
        L.append("| Dataset | " + " | ".join(TOOLS[t].label for t in cols) + " |")
        L.append("|---|" + "--:|" * len(cols))
        for d in ds_names:
            if not any((d, task, t) in summary for t in cols):
                continue
            L.append(f"| {d} | " + " | ".join(cell(summary.get((d, task, t)), task) for t in cols) + " |")
        missing = [TOOLS[t].label for t in tools if t not in cols]
        if missing:
            L.append("")
            L.append(f"Not available in {', '.join(missing)}.")
        notes = {}
        for t in cols:
            for d in ds_names:
                e = summary.get((d, task, t))
                if e and e.get("notes"):
                    notes[t] = "; ".join(e["notes"])
                    break
        if notes:
            L.append("")
            for t, n in notes.items():
                L.append(f"- {TOOLS[t].label}: {n}")
        L.append("")
        if task == "layout":
            for d in ds_names:
                if layout_gallery(d, tools, ROOT / "work", charts / f"layout-{d}.png"):
                    L.append(f"![Layouts of {d}](charts/layout-{d}.png)")
                    L.append("")

    L.append("## Peak memory")
    L.append("")
    L.append("Peak resident memory of the process for the Leiden run (or Louvain where a tool has no "
             "Leiden), including loading the graph. The Java heap of Gephi is allowed to grow to "
             "three quarters of the machine's memory, so it holds on to garbage longer than it must.")
    L.append("")
    L.append("| Dataset | " + " | ".join(TOOLS[t].label for t in tools) + " |")
    L.append("|---|" + "--:|" * len(tools))
    for d in ds_names:
        cells = []
        for t in tools:
            e = summary.get((d, "leiden", t))
            if not e or e["status"] != "ok":
                e = summary.get((d, "louvain", t))
            if not e or e["status"] != "ok":
                e = summary.get((d, "load", t))
            cells.append(f"{e['rss'] / 2**30:.2f} GiB" if e and e["status"] == "ok" else "")
        L.append(f"| {d} | " + " | ".join(cells) + " |")
    L.append("")
    (out / "README.md").write_text("\n".join(L))
    print(f"wrote {out / 'README.md'}")
