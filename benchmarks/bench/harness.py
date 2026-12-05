"""Run the matrix of (dataset, task, tool, repeat), each in a fresh process.

Every run is a new process, so no tool benefits from a warm cache of another run, and the
peak resident memory reported by ``wait4`` is that run's alone. Each run appends one JSON line
to ``results/<machine>/runs.jsonl``; a run already recorded there is not repeated, so an
interrupted benchmark resumes where it stopped.
"""

from __future__ import annotations

import json
import os
import shutil
import signal
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from . import datasets, quality
from .runners.common import TASKS
from .tools import TOOLS

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"

# Exact betweenness is O(nm): only on graphs up to this many nodes.
BETWEENNESS_MAX_NODES = 40_000


@dataclass
class Plan:
    datasets: list
    tools: list
    tasks: list
    repeats: int = 3
    # The time ceiling of one run, loading included: a run still going is stopped and
    # reported as not finished.
    timeout: float = 600.0
    # A run slower than this is not repeated: its spread is small next to its length.
    repeat_below: float = 60.0
    out: Path = field(default_factory=lambda: ROOT / "results" / "local")
    layout_iterations: int | None = None


def _rss_bytes(ru_maxrss: int) -> int:
    return ru_maxrss if sys.platform == "darwin" else ru_maxrss * 1024


def _peak_rss_linux(pid: int) -> int:
    """A running process's peak resident memory on Linux (``VmHWM``), or 0.

    ``wait4`` is no use for this on Linux: a process started by another takes over the
    starter's peak at ``exec``, so every run would report at least the harness's memory."""
    try:
        with open(f"/proc/{pid}/status") as f:
            for line in f:
                if line.startswith("VmHWM:"):
                    return int(line.split()[1]) * 1024
    except (OSError, ValueError):
        pass
    return 0


def run_once(tool: str, data: Path, task: str, out: Path, timeout: float, seed: int, layout_iterations) -> dict:
    """One process: returns its result line plus wall time, peak RSS and status."""
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    cmd = [*TOOLS[tool].command, "--data", str(data), "--task", task, "--out", str(out), "--seed", str(seed)]
    if layout_iterations and task == "layout":
        cmd += ["--layout-iterations", str(layout_iterations)]
    env = dict(os.environ, PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1")
    stdout, stderr = out / "stdout.txt", out / "stderr.txt"
    start = time.perf_counter()
    with open(stdout, "wb") as so, open(stderr, "wb") as se:
        pid = os.posix_spawn(cmd[0], cmd, env, file_actions=[
            (os.POSIX_SPAWN_DUP2, so.fileno(), 1),
            (os.POSIX_SPAWN_DUP2, se.fileno(), 2),
        ], setpgroup=0)
        status, rusage, timed_out = None, None, False
        # On Linux the runner's own peak, read while it runs in case it stops without
        # reporting it (it reports the final value itself).
        seen = 0
        while True:
            if sys.platform == "linux":
                seen = max(seen, _peak_rss_linux(pid))
            wpid, status, rusage = os.wait4(pid, os.WNOHANG)
            if wpid:
                break
            if time.perf_counter() - start > timeout:
                timed_out = True
                os.killpg(pid, signal.SIGKILL)
                _, status, rusage = os.wait4(pid, 0)
                break
            time.sleep(0.02)
    wall = time.perf_counter() - start
    peak = seen if sys.platform == "linux" else _rss_bytes(rusage.ru_maxrss)
    record = {"wall_s": wall, "peak_rss": peak}
    if timed_out:
        record["status"] = "timeout"
        return record
    lines = [l for l in stdout.read_text().splitlines() if l.startswith("{")]
    if os.waitstatus_to_exitcode(status) != 0 or not lines:
        record["status"] = "error"
        record["error"] = stderr.read_text()[-2000:]
        return record
    result = json.loads(lines[-1])
    kids = result.pop("children_peak_rss", 0)
    own = result.pop("own_peak_rss", 0)
    record["peak_rss"] = max(record["peak_rss"], own, kids)
    record.update(result)
    return record


def finished(r: dict, ceiling: float) -> bool:
    """Ran to the end within the ceiling (runs recorded under a longer ceiling are held to this one)."""
    return r["status"] == "ok" and r.get("wall_s", 0) <= ceiling


def done(path: Path) -> dict:
    seen = {}
    if path.exists():
        for line in path.read_text().splitlines():
            r = json.loads(line)
            seen[(r["dataset"], r["task"], r["tool"], r["repeat"])] = r
    return seen


def execute(plan: Plan) -> None:
    plan.out.mkdir(parents=True, exist_ok=True)
    log = plan.out / "runs.jsonl"
    seen = done(log)
    # A tool that timed out on a task skips that task on the larger datasets that follow.
    gave_up: dict = {}
    for r in seen.values():
        if r["status"] == "timeout" or (r["status"] == "ok" and not finished(r, plan.timeout)):
            gave_up.setdefault((r["tool"], r["task"]), r["dataset"])
    (plan.out / "plan.json").write_text(json.dumps({"ceiling_s": plan.timeout, "repeats": plan.repeats,
                                                     "repeat_below_s": plan.repeat_below}, indent=2) + "\n")
    ordered = sorted(plan.datasets, key=lambda d: d.edges)
    for d in ordered:
        data = datasets.prepare(d)
        for task in [t for t in TASKS if t in plan.tasks]:
            if task == "betweenness" and d.nodes > BETWEENNESS_MAX_NODES:
                continue
            for tool in plan.tools:
                if not TOOLS[tool].available():
                    continue
                for rep in range(plan.repeats):
                    key = (d.name, task, tool, rep)
                    if key in seen:
                        prev = seen[key]
                        if not finished(prev, plan.timeout) or prev.get("task_s", prev.get("load_s", 0)) > plan.repeat_below:
                            break
                        continue
                    limit = TOOLS[tool].max_edges
                    if limit and d.edges > limit:
                        rec = {"status": "skipped", "reason": f"not attempted above {limit:,} edges"}
                    elif (tool, task) in gave_up and gave_up[(tool, task)] != d.name:
                        rec = {"status": "skipped", "reason": f"did not finish on {gave_up[(tool, task)]}"}
                    else:
                        out = WORK / "runs" / d.name / tool / task / f"r{rep}"
                        rec = run_once(tool, data, task, out, plan.timeout, seed=1 + rep,
                                       layout_iterations=plan.layout_iterations)
                        if rec["status"] == "ok" and task != "load":
                            rec["quality"] = quality.score(d.name, task, out)
                        if rec["status"] == "timeout":
                            gave_up[(tool, task)] = d.name
                        _tidy(out, keep=(task == "layout" and rep == 0))
                    rec.update({"dataset": d.name, "task": task, "tool": tool, "repeat": rep})
                    rec.setdefault("tool", tool)
                    with open(log, "a") as f:
                        f.write(json.dumps(rec) + "\n")
                    _say(rec)
                    if rec["status"] != "ok":
                        break
                    if rec.get("task_s", rec.get("load_s", 0)) > plan.repeat_below:
                        break


def _tidy(out: Path, keep: bool) -> None:
    """Keep the logs; keep positions of the first layout run for the report's drawings."""
    if not out.exists():
        return
    for p in out.iterdir():
        if p.name in ("stdout.txt", "stderr.txt") or (keep and p.name == "positions.f64"):
            continue
        shutil.rmtree(p) if p.is_dir() else p.unlink()


def _say(r: dict) -> None:
    t = r.get("task_s", r.get("load_s"))
    q = r.get("quality") or {}
    qs = " ".join(f"{k}={v:.4g}" for k, v in q.items() if isinstance(v, float))
    mem = f"{r['peak_rss'] / 2**30:.2f} GiB" if "peak_rss" in r else ""
    when = f"{t:.3f} s" if t is not None else ""
    print(f"{r['dataset']:<16} {r['task']:<12} {r['tool']:<11} #{r['repeat']} {r['status']:<8} {when:>11} {mem:>10} {qs}",
          file=sys.stderr, flush=True)
