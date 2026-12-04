"""Describe the machine and the software versions, for the record next to the results."""

from __future__ import annotations

import json
import os
import platform
import re
import subprocess
import sys
from pathlib import Path

from .tools import CACHE, TOOLS

ROOT = Path(__file__).resolve().parent.parent


def _run(*cmd) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def cpu() -> str:
    if sys.platform == "darwin":
        return _run("sysctl", "-n", "machdep.cpu.brand_string")
    for line in Path("/proc/cpuinfo").read_text().splitlines():
        if line.startswith("model name"):
            return line.split(":", 1)[1].strip()
    return platform.processor()


def memory_bytes() -> int:
    return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")


def gpu() -> str:
    if sys.platform == "darwin":
        out = _run("system_profiler", "SPDisplaysDataType")
        names = re.findall(r"Chipset Model: (.+)", out)
        cores = re.findall(r"Total Number of Cores: (\d+)", out)
        return ", ".join(f"{n} ({c} cores)" if c else n for n, c in zip(names, cores + [""] * len(names)))
    return _run("nvidia-smi", "--query-gpu=name", "--format=csv,noheader") or "unknown"


def os_name() -> str:
    if sys.platform == "darwin":
        return f"macOS {platform.mac_ver()[0]}"
    try:
        info = dict(l.split("=", 1) for l in Path("/etc/os-release").read_text().splitlines() if "=" in l)
        return info.get("PRETTY_NAME", "Linux").strip('"') + f" (kernel {platform.release()})"
    except OSError:
        return platform.platform()


def machine_slug() -> str:
    """A name for the results folder that describes the hardware, not the host."""
    name = re.sub(r"\(.*?\)|CPU|@.*|Processor", "", cpu()).strip()
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return f"{slug}-{round(memory_bytes() / 2**30)}gb"


def versions() -> dict:
    out = {}
    for name in TOOLS:
        if not TOOLS[name].available():
            continue
        data = ROOT / "data" / "facebook"
        if name == "gephi":
            out[name] = "0.11.4 (toolkit)"
            continue
        cmd = [*TOOLS[name].command, "--data", str(data), "--task", "load", "--out", str(ROOT / "work" / "version" / name)]
        try:
            line = subprocess.run(cmd, capture_output=True, text=True, timeout=600).stdout.strip().splitlines()[-1]
            out[name] = json.loads(line)["version"]
        except (OSError, subprocess.SubprocessError, IndexError, ValueError, KeyError):
            out[name] = "unknown"
    if (CACHE / "jdk/bin/java").exists():
        out["java"] = _run(str(CACHE / "jdk/bin/java"), "-version") or subprocess.run(
            [str(CACHE / "jdk/bin/java"), "-version"], capture_output=True, text=True
        ).stderr.splitlines()[0]
    import leidenalg

    out["leidenalg"] = leidenalg.__version__
    out["python"] = platform.python_version()
    return out


def describe() -> dict:
    return {
        "machine": machine_slug(),
        "os": os_name(),
        "cpu": cpu(),
        "logical_cpus": os.cpu_count(),
        "memory_gib": round(memory_bytes() / 2**30, 1),
        "gpu": gpu(),
        "versions": versions(),
        "benchmark_commit": _run("git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"),
    }
