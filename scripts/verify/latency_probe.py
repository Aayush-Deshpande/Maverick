"""UX-05: state-message latency to a client (p50 / p95), Render-like boot.

Boots the server (shared mode), opens one /ws/v1 client subscribed to the focus engine and, for every state message,
records arrival time minus the message's wall_time_iso (the moment the server built it from the newest tick). The
tick-to-build delay is bounded by the broadcaster poll period (api_v1.BROADCAST_POLL_S) and is reported with it.
Same machine for server and client, so the clocks agree.

Usage: <python> scripts/verify/latency_probe.py <port> [seconds]
"""
import asyncio
import datetime as dt
import json
import os
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from backend.server.api_v1 import BROADCAST_POLL_S  # noqa: E402

from websockets.asyncio.client import connect

port = sys.argv[1]
seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 30.0
env = dict(os.environ, PYTHONUTF8="1", ANUMAAN_LLM_PROVIDER="none", ANUMAAN_ISOLATION="shared",
           ANUMAAN_VAR_DIR=tempfile.mkdtemp(prefix="anuvar_"))
server = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.server.main:app", "--port", port], env=env,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


async def main() -> None:
    t0 = time.time()
    while time.time() - t0 < 240:
        try:
            if urllib.request.urlopen(f"http://127.0.0.1:{port}/ready", timeout=2).status == 200:
                break
        except Exception:
            pass
        await asyncio.sleep(2)
    lat, seqs = [], []
    async with connect(f"ws://127.0.0.1:{port}/ws/v1", max_size=None) as ws:
        focus = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/api/v1/focus").read())["engine_id"]
        await ws.send(json.dumps({"subscribe": focus}))
        end = time.time() + seconds
        while time.time() < end:
            m = json.loads(await ws.recv())
            if "seq" in m and "wall_time_iso" in m:
                built = dt.datetime.fromisoformat(m["wall_time_iso"]).timestamp()
                lat.append((time.time() - built) * 1000.0)
                seqs.append(m["seq"])
    lat = lat[20:]                                       # skip the subscribe snapshot burst
    q = statistics.quantiles(lat, n=100)
    gaps = sum(b - a - 1 for a, b in zip(seqs, seqs[1:]) if b > a + 1)
    print(f"engine {focus}: {len(lat)} messages in {seconds:.0f} s ({len(lat) / seconds:.1f}/s), dropped {gaps}")
    print(f"build -> screen latency ms: p50 {q[49]:.1f}, p95 {q[94]:.1f}, max {max(lat):.1f}")
    print(f"tick -> build: at most one broadcaster poll ({BROADCAST_POLL_S * 1000:.0f} ms)")


try:
    asyncio.run(main())
finally:
    server.terminate()
