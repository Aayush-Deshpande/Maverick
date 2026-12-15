"""Measure private simulations per visitor (Phase 4): boot the server like the Render image with
ANUMAAN_ISOLATION=session, then for N = 1, 3, 5 visitors keep N WebSockets open (each its own session, subscribed to
the fleet like the web app) and record process memory, CPU cores used and the message rate each visitor receives
for its focus engine. Output: a markdown table on stdout (copied into docs/verification/sessions_<date>.md).

Usage: <python-of-render-like-venv> scripts/verify/session_probe.py <port> [seconds_per_step]
(Render-like venv: D:/AI/venvs/render313, Python 3.13 + requirements-server.txt + psutil + websockets.)
"""
import asyncio
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
import uuid

import psutil
from websockets.asyncio.client import connect

port = sys.argv[1]
step_s = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
base = f"http://127.0.0.1:{port}"
env = dict(os.environ, PYTHONUTF8="1", ANUMAAN_LLM_PROVIDER="none", ANUMAAN_ISOLATION="session",
           ANUMAAN_MAX_SESSIONS="5", ANUMAAN_VAR_DIR=tempfile.mkdtemp(prefix="anuvar_"))
server = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.server.main:app", "--port", port], env=env,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
proc = psutil.Process(server.pid)


def rss_mb() -> float:
    return (proc.memory_info().rss + sum(c.memory_info().rss for c in proc.children(recursive=True))) / 1e6


async def visitor(stop: asyncio.Event, counts: dict) -> None:
    sid = uuid.uuid4().hex
    async with connect(f"ws://127.0.0.1:{port}/ws/v1?session={sid}", max_size=None) as ws:
        await ws.send(json.dumps({"subscribe": "fleet"}))
        focus = None
        while not stop.is_set():
            try:
                m = json.loads(await asyncio.wait_for(ws.recv(), timeout=1.0))
            except asyncio.TimeoutError:
                continue
            if m.get("type") == "focus":
                focus = m["engine_id"]
            elif m.get("engine_id") == focus and "seq" in m:
                counts[sid] = counts.get(sid, 0) + 1


async def step(n: int) -> dict:
    stop, counts = asyncio.Event(), {}
    tasks = [asyncio.create_task(visitor(stop, counts)) for _ in range(n)]
    await asyncio.sleep(5.0)                             # clone + first ticks
    counts.clear()
    procs = [proc] + proc.children(recursive=True)        # the venv launcher on Windows runs the server as a child
    for p in procs:
        p.cpu_percent(None)
    peak, t0 = 0.0, time.time()
    while time.time() - t0 < step_s:
        await asyncio.sleep(1.0)
        peak = max(peak, rss_mb())
    cores = sum(p.cpu_percent(None) for p in procs) / 100.0
    rates = [c / step_s for c in counts.values()]
    stop.set()
    await asyncio.gather(*tasks, return_exceptions=True)
    return {"n": n, "peak_mb": round(peak), "cores": round(cores, 2),
            "focus_hz_min": round(min(rates), 1) if rates else 0.0, "focus_hz_mean": round(sum(rates) / len(rates), 1) if rates else 0.0}


async def main() -> None:
    t0 = time.time()
    while time.time() - t0 < 240:
        try:
            if urllib.request.urlopen(base + "/ready", timeout=2).status == 200:
                break
        except Exception:
            pass
        await asyncio.sleep(2)
    idle = round(rss_mb())
    print(f"ready after {time.time() - t0:.1f} s, {idle} MB with no visitor")
    print("| visitors | peak MB | CPU cores used | focus-engine messages/s per visitor (min / mean) |")
    print("|---|---|---|---|")
    for n in (1, 3, 5):
        r = await step(n)
        print(f"| {r['n']} | {r['peak_mb']} | {r['cores']} | {r['focus_hz_min']} / {r['focus_hz_mean']} |")


try:
    asyncio.run(main())
finally:
    server.terminate()
