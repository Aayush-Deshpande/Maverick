"""Boot the server like the Render image and sample memory until /ready (or timeout).

Usage: <python> scripts/verify/boot_probe.py <python-of-render-like-venv> <port> <timeout_s>
(Render-like venv: D:/AI/venvs/render313, Python 3.13 + requirements-server.txt only.)
"""
import os
import subprocess
import sys
import time
import urllib.request
import psutil
import tempfile
py, port, limit = sys.argv[1], sys.argv[2], float(sys.argv[3])
env = dict(os.environ, PYTHONUTF8="1", ANUMAAN_LLM_PROVIDER="none", ANUMAAN_VAR_DIR=tempfile.mkdtemp(prefix="anuvar_"))
p = subprocess.Popen([py, "-m", "uvicorn", "backend.server.main:app", "--port", port], env=env,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
proc, t0, peak, ready_at = psutil.Process(p.pid), time.time(), 0, None
try:
    while time.time() - t0 < limit:
        time.sleep(3)
        try:
            rss = proc.memory_info().rss + sum(c.memory_info().rss for c in proc.children(recursive=True))
        except psutil.Error:
            print("process exited"); break
        peak = max(peak, rss)
        try:
            code = urllib.request.urlopen(f"http://127.0.0.1:{port}/ready", timeout=2).status
        except Exception as e:
            code = getattr(e, "code", None)
        if code == 200 and ready_at is None:
            ready_at = time.time() - t0
            settle = time.time()
        if ready_at is not None and time.time() - settle > 20:
            break
    print(f"ready_after_s={ready_at} peak_MB={peak/2**20:.0f} final_MB={rss/2**20:.0f} threads={proc.num_threads()}")
finally:
    for c in proc.children(recursive=True): c.kill()
    p.kill()
