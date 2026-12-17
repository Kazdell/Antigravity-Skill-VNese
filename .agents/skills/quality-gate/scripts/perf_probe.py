#!/usr/bin/env python3
"""
perf_probe.py - read-only process / footprint probe (stdlib only).
  --pid N | --process-name NAME [--sample-secs 5]   sample an existing process (never kills it)
  --exe PATH --launch [--args "..."] [--sample-secs 6]  launch isolated copy, sample, terminate ONLY that PID
  --footprint DIR [--ignore target,node_modules,cache,.git]
  --selftest
Output: one JSON object on stdout.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import shlex
import subprocess
import sys
import tempfile
import time
from typing import Any

IS_WIN = os.name == "nt"
PS_SNAPSHOT = (
    "$ErrorActionPreference='SilentlyContinue';"
    "$p=Get-Process -Id {pid};"
    "if($p){{$c=if($p.TotalProcessorTime){{$p.TotalProcessorTime.TotalMilliseconds}}else{{0}};"
    "@{{ws=$p.WorkingSet64;priv=$p.PrivateMemorySize64;th=$p.Threads.Count;h=$p.HandleCount;cpu=$c;name=$p.ProcessName}}"
    "|ConvertTo-Json -Compress}}"
)
PS_FIND = "(Get-Process -Name '{name}' -ErrorAction SilentlyContinue | Select-Object -First 1).Id"
PS_WEBVIEW = "@(Get-Process -Name msedgewebview2 -ErrorAction SilentlyContinue).Count"


def _ps(script: str) -> str:
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
            capture_output=True, text=True, timeout=30, check=False,
        )
        return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _posix_snapshot(pid: int) -> dict[str, Any] | None:
    try:
        status = pathlib.Path(f"/proc/{pid}/status").read_text(encoding="utf-8", errors="replace")
        stat = pathlib.Path(f"/proc/{pid}/stat").read_text(encoding="utf-8", errors="replace")
        info = {}
        for line in status.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                info[k] = v.strip()
        fields = stat.rsplit(")", 1)[1].split()
        ticks = int(fields[11]) + int(fields[12])
        hz = os.sysconf("SC_CLK_TCK")
        rss = int(info.get("VmRSS", "0 kB").split()[0]) * 1024
        vms = int(info.get("VmSize", "0 kB").split()[0]) * 1024
        handles = len(os.listdir(f"/proc/{pid}/fd"))
        return {"ws": rss, "priv": vms, "th": int(info.get("Threads", "0")), "h": handles,
                "cpu": ticks * 1000.0 / hz, "name": info.get("Name", "")}
    except (OSError, ValueError, IndexError):
        return None


def snapshot(pid: int) -> dict[str, Any] | None:
    if IS_WIN:
        raw = _ps(PS_SNAPSHOT.format(pid=int(pid)))
        try:
            return json.loads(raw) if raw else None
        except ValueError:
            return None
    return _posix_snapshot(pid)


def count_webview() -> int:
    if IS_WIN:
        raw = _ps(PS_WEBVIEW)
        return int(raw) if raw.isdigit() else 0
    return 0


def find_pid(name: str) -> int | None:
    safe = "".join(ch for ch in name.removesuffix(".exe") if ch.isalnum() or ch in "-_. ")
    if IS_WIN:
        raw = _ps(PS_FIND.format(name=safe))
        return int(raw) if raw.isdigit() else None
    for p in pathlib.Path("/proc").iterdir():
        if p.name.isdigit():
            try:
                if (p / "comm").read_text(encoding="utf-8").strip() == safe:
                    return int(p.name)
            except OSError:
                continue
    return None


def _mb(b: float) -> float:
    return round(float(b) / 1048576.0, 1)


def sample_pid(pid: int, secs: float) -> dict[str, Any]:
    t0 = time.perf_counter()
    first = snapshot(pid)
    if first is None:
        return {"pid": pid, "error": "process not found"}
    time.sleep(max(0.5, secs))
    last = snapshot(pid)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    if last is None:
        return {"pid": pid, "error": "process exited during sampling"}
    delta = max(0.0, float(last["cpu"]) - float(first["cpu"]))
    return {
        "pid": pid,
        "name": last.get("name", ""),
        "ws_mb": _mb(last["ws"]),
        "priv_mb": _mb(last["priv"]),
        "threads": int(last["th"]),
        "handles": int(last["h"]),
        "sample_secs": round(elapsed_ms / 1000.0, 2),
        "cpu_delta_ms": round(delta, 1),
        "idle_cpu_core_pct": round(delta / elapsed_ms * 100.0, 2),
        "child_webview_procs": count_webview(),
    }


def launch_probe(exe: str, args: str, secs: float) -> dict[str, Any]:
    path = pathlib.Path(exe)
    if not path.is_file():
        return {"error": f"exe not found: {exe}"}
    cmd = [str(path)] + (shlex.split(args, posix=not IS_WIN) if args else [])
    proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    samples: list[dict[str, Any]] = []
    first_cpu: float | None = None
    t_start = time.perf_counter()
    last_cpu = 0.0
    try:
        for t in range(1, max(1, int(secs)) + 1):
            while time.perf_counter() - t_start < t:
                time.sleep(0.05)
            if proc.poll() is not None:
                samples.append({"t": t, "error": "exited", "returncode": proc.returncode})
                break
            snap = snapshot(proc.pid)
            if snap is None:
                continue
            if first_cpu is None:
                first_cpu = float(snap["cpu"])
                first_t = time.perf_counter()
            last_cpu = float(snap["cpu"])
            samples.append({"t": t, "ws_mb": _mb(snap["ws"]), "priv_mb": _mb(snap["priv"]),
                            "threads": int(snap["th"]), "handles": int(snap["h"])})
        window_ms = (time.perf_counter() - first_t) * 1000.0 if first_cpu is not None else 0.0
        idle = round(max(0.0, last_cpu - (first_cpu or 0.0)) / window_ms * 100.0, 2) if window_ms > 500 else None
        webview = count_webview()
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)
    return {
        "pid": proc.pid,
        "binary_mb": _mb(path.stat().st_size),
        "samples": samples,
        "idle_cpu_core_pct": idle,
        "child_webview_procs": webview,
        "still_running": proc.poll() is None,
    }


def footprint(root: str, ignore: set[str]) -> dict[str, Any]:
    base = pathlib.Path(root)
    if not base.is_dir():
        return {"error": f"not a directory: {root}"}
    total = 0
    count = 0
    sizes: list[tuple[int, str]] = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d.lower() not in ignore]
        for fn in filenames:
            fp = os.path.join(dirpath, fn)
            try:
                sz = os.path.getsize(fp)
            except OSError:
                continue
            total += sz
            count += 1
            sizes.append((sz, fp))
    sizes.sort(reverse=True)
    return {
        "root": str(base),
        "total_files": count,
        "total_mb": _mb(total),
        "top_files": [{"path": os.path.relpath(p, base), "mb": _mb(s)} for s, p in sizes[:12]],
    }


def run_selftest() -> int:
    me = sample_pid(os.getpid(), 1.0)
    assert "error" not in me, me
    for k in ("pid", "ws_mb", "priv_mb", "threads", "handles", "idle_cpu_core_pct", "child_webview_procs"):
        assert k in me, k
    assert me["ws_mb"] > 0 and me["threads"] >= 1, me
    with tempfile.TemporaryDirectory() as td:
        root = pathlib.Path(td)
        (root / "a.bin").write_bytes(b"x" * 2048)
        (root / "target").mkdir()
        (root / "target" / "big.bin").write_bytes(b"y" * 4096)
        (root / "sub").mkdir()
        (root / "sub" / "b.txt").write_text("hi", encoding="utf-8")
        fp = footprint(td, {"target", "node_modules", "cache", ".git"})
    assert fp["total_files"] == 2 and fp["top_files"][0]["path"] == "a.bin", fp
    assert set(fp) >= {"total_files", "total_mb", "top_files"}
    print(json.dumps({"selftest": "ok", "sample": me, "footprint": fp}, ensure_ascii=False))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Read-only process/footprint probe (stdlib only).")
    ap.add_argument("--pid", type=int)
    ap.add_argument("--process-name", type=str)
    ap.add_argument("--sample-secs", type=float, default=None)
    ap.add_argument("--exe", type=str)
    ap.add_argument("--launch", action="store_true")
    ap.add_argument("--args", type=str, default="")
    ap.add_argument("--footprint", type=str)
    ap.add_argument("--ignore", type=str, default="target,node_modules,cache,.git")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()

    if a.selftest:
        return run_selftest()
    out: dict[str, Any] = {}
    if a.footprint:
        ignore = {s.strip().lower() for s in a.ignore.split(",") if s.strip()}
        out["footprint"] = footprint(a.footprint, ignore)
    if a.exe:
        if not a.launch:
            ap.error("--exe requires --launch")
        out["launch"] = launch_probe(a.exe, a.args, a.sample_secs if a.sample_secs is not None else 6.0)
    pid = a.pid
    if pid is None and a.process_name:
        pid = find_pid(a.process_name)
        if pid is None:
            out["process"] = {"error": f"process not found: {a.process_name}"}
    if pid is not None:
        out["process"] = sample_pid(pid, a.sample_secs if a.sample_secs is not None else 5.0)
    if not out:
        ap.error("nothing to do: use --pid/--process-name, --exe --launch, --footprint or --selftest")
    print(json.dumps(out, ensure_ascii=False))
    return 1 if any(isinstance(v, dict) and "error" in v for v in out.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
