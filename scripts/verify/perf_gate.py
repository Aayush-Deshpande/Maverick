"""Phase 9 performance gate: runs the three probes on the Render-like venv and checks them against the budgets of
docs/plan/COMPLETION_PLAN_2026-12-16.md (Render free tier: 512 MB RAM, 0.1 CPU; D81). Writes
docs/verification/perf_<date>.md and exits 1 if any budget is missed. Run on an otherwise idle machine.

Usage: python scripts/verify/perf_gate.py [render-like python] [port]
"""
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.argv[1] if len(sys.argv) > 1 else "D:/AI/venvs/render313/Scripts/python.exe"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8765
BUDGET = {"ready_s": 30.0, "mb_1": 230.0, "mb_3": 320.0, "p95_ms": 10.0, "rate_hz": 15.0, "dropped": 0}


def run(args, timeout=900):
    return subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True, timeout=timeout).stdout


def main():
    got = {}
    out = run(["scripts/verify/boot_probe.py", PY, str(PORT), "240"])
    m = re.search(r"ready_after_s=([\d.]+) peak_MB=(\d+)", out)
    got["ready_s"], got["boot_peak_mb"] = (float(m[1]), float(m[2])) if m else (None, None)
    out = run(["scripts/verify/session_probe.py", str(PORT + 1)])
    rows = {int(r[0]): float(r[1]) for r in re.findall(r"^\| (\d+) \| ([\d.]+) \|", out, re.M)}
    got["mb_1"], got["mb_3"], got["mb_5"] = rows.get(1), rows.get(3), rows.get(5)
    out = run(["scripts/verify/latency_probe.py", str(PORT + 2), "30"])
    m = re.search(r"\(([\d.]+)/s\), dropped (\d+)", out)
    got["rate_hz"], got["dropped"] = (float(m[1]), int(m[2])) if m else (None, None)
    m = re.search(r"p95 ([\d.]+)", out)
    got["p95_ms"] = float(m[1]) if m else None
    checks = [("Boot to /ready (s)", "ready_s", "<="), ("Memory, 1 visitor (MB)", "mb_1", "<="),
              ("Memory, 3 visitors = max_sessions (MB)", "mb_3", "<="), ("Latency build->screen p95 (ms)", "p95_ms", "<="),
              ("Focus-engine messages/s", "rate_hz", ">="), ("Dropped messages", "dropped", "<=")]
    lines = [f"# Performance gate ({dt.date.today()})", "",
             f"Render-like venv `{PY}`; probes boot_probe, session_probe, latency_probe. Budgets: completion plan.", "",
             "| Measure | Budget | Measured | Pass |", "|---|---|---|---|"]
    ok_all = True
    for label, k, op in checks:
        v, b = got.get(k), BUDGET[k]
        ok = v is not None and (v <= b if op == "<=" else v >= b)
        ok_all &= ok
        lines.append(f"| {label} | {op} {b} | {'NO DATA' if v is None else v} | {'yes' if ok else 'NO'} |")
    lines.append("")
    lines.append(f"Boot peak memory: {got.get('boot_peak_mb')} MB. 5 visitors (above max_sessions, refused in session "
                 f"mode; information only): {got.get('mb_5')} MB. Render free tier: 512 MB.")
    out_p = ROOT / "docs" / "verification" / f"perf_{dt.date.today()}.md"
    out_p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
