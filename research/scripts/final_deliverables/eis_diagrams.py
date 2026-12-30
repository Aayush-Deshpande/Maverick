# -*- coding: utf-8 -*-
"""Diagrams of the SRS."""
import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch as BP, Ellipse, Circle, Rectangle
from build_ppt import OUT
D = os.path.join(OUT, "EIS_Submission", "diagrams"); os.makedirs(D, exist_ok=True)
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11, "savefig.dpi": 220}); N, B, P = "#1F2A44", "#2E5F8A", "#E6EEF6"
def ax(w, h, x=100, y=100): f, a = plt.subplots(figsize=(w, h)); a.set_xlim(0, x); a.set_ylim(0, y); a.axis("off"); f.subplots_adjust(0, 0, 1, 1); return f, a
def box(a, x, y, w, h, t, fc=P, c="black", b=False, fs=10.5): a.add_patch(BP((x, y), w, h, boxstyle="round,pad=0,rounding_size=1", fc=fc, ec=N, lw=1)); a.text(x + w / 2, y + h / 2, t, ha="center", va="center", color=c, fontsize=fs, fontweight="bold" if b else None)
def arr(a, x1, y1, x2, y2, t="", dx=0, dy=1.5, fs=9.5, ls="-", both=False): a.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="<|-|>" if both else "-|>", color=N, lw=1, ls=ls, shrinkA=0, shrinkB=0)); a.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, t, ha="center", va="bottom", fontsize=fs)
def save(f, n): f.savefig(os.path.join(D, n)); plt.close(f)
def actor(a, x, y, t): a.add_patch(Circle((x, y + 7), 1.7, fc="white", ec=N, lw=1.3)); [a.plot(p, q, color=N, lw=1.3) for p, q in (([x, x], [y + 5.3, y + 1.5]), ([x - 2.6, x + 2.6], [y + 4.2, y + 4.2]), ([x, x - 2], [y + 1.5, y - 1.5]), ([x, x + 2], [y + 1.5, y - 1.5]))]; a.text(x, y - 3, t, ha="center", va="top", fontsize=10.5, fontweight="bold")
def usecase():
    f, a = ax(7.2, 6.6); a.add_patch(Rectangle((24, 1), 52, 98, fc="#FAFCFE", ec=N, lw=1.3)); a.text(50, 93.5, "ANUMAAN", ha="center", fontsize=13, fontweight="bold", color=N)
    U = ["Watch engine readings and status", "View ranked causes and evidence", "Ask the AI assistant", "Plan a route and check glide range", "Start or abort a mission", "Record and replay a flight", "View remaining life and wear", "Process a work order", "Start a simulated fault", "Connect a live engine (listen only)"]; Y = [87 - i * 8.8 for i in range(10)]
    for u, y in zip(U, Y): a.add_patch(Ellipse((50, y), 46, 7.4, fc=P, ec=B, lw=1.1)); a.text(50, y, u, ha="center", va="center", fontsize=10)
    actor(a, 9, 70, "UAV operator"); actor(a, 9, 30, "Trainer"); actor(a, 91, 66, "Maintenance\nengineer"); actor(a, 91, 22, "System\nadministrator")
    for i in (0, 1, 2, 3, 4): a.plot([13, 27], [73, Y[i]], color="#8899aa", lw=.9)
    for i in (5, 8): a.plot([13, 27], [33, Y[i]], color="#8899aa", lw=.9)
    for i in (1, 2, 5, 6, 7): a.plot([87, 73], [69, Y[i]], color="#8899aa", lw=.9)
    a.plot([87, 73], [25, Y[9]], color="#8899aa", lw=.9); save(f, "use_case.png")
def dfd0():
    f, a = ax(7.2, 3.3); a.add_patch(Ellipse((50, 50), 26, 58, fc=B, ec=N)); a.text(50, 50, "0\nANUMAAN\nengine health\nmonitoring", ha="center", va="center", color="white", fontsize=11, fontweight="bold")
    box(a, 1, 68, 21, 24, "Engine source:\nsimulator, CAN\nor recording", fs=10); box(a, 1, 10, 21, 24, "UAV operator"); box(a, 78, 68, 21, 24, "Maintenance\nengineer"); box(a, 78, 10, 21, 24, "Language model\n(optional)")
    arr(a, 22, 80, 41, 72, "readings", dy=3); arr(a, 22, 28, 38, 41, "commands,\nquestions", dx=-6, dy=4); arr(a, 41, 28, 22, 16, "status, alerts, answers", dx=6, dy=-11); arr(a, 59, 72, 78, 80, "work orders,\nreports", dx=-2, dy=4); arr(a, 62, 41, 78, 28, "question, engine\npicture, passages", dx=7, dy=4); arr(a, 78, 16, 59, 28, "answer", dx=-1, dy=-13); save(f, "dfd_level0.png")
def dfd1():
    f, a = ax(7.2, 4.4); X = [1, 22, 43, 64, 85]; W = 14; T = ["1\nCompare\nwith the\ntwin", "2\nDetect\nanomalies", "3\nDiagnose\nthe fault", "4\nPredict\ntime and\nlife", "5\nDecide\nstatus"]
    for x, t in zip(X, T): box(a, x, 54, W, 24, t, B, "white", True, 10.5)
    for i, t in enumerate(["residuals", "alarm", "causes", "time left"]): arr(a, X[i] + W, 66, X[i + 1], 66); a.text(X[i] + W + 3.5, 80, t, ha="center", fontsize=9.5)
    box(a, 1, 89, 24, 8, "Engine readings", fs=10); arr(a, 8, 89, 8, 78); box(a, 75, 89, 24, 8, "Operator, workshop", fs=10); arr(a, 92, 78, 92, 89)
    def store(x, w, t): a.plot([x, x + w], [36, 36], color=N, lw=1.2); a.plot([x, x + w], [27, 27], color=N, lw=1.2); a.plot([x, x], [27, 36], color=N, lw=1.2); a.text(x + w / 2, 31.5, t, ha="center", va="center", fontsize=10)
    store(1, 28, "D1  Engine configuration"); store(37, 26, "D2  Fault registry"); store(71, 28, "D3  Recordings, orders")
    arr(a, 8, 36, 8, 54); arr(a, 27, 36, 29, 54); arr(a, 50, 36, 50, 54); arr(a, 92, 54, 92, 36, both=True); box(a, 18, 6, 64, 10, "6  Server: one state message to all screens, 20 times per second", fs=10.5); a.plot([84, 84, 82], [54, 11, 11], alpha=0); a.annotate("", (82, 11), (86.5, 54), arrowprops=dict(arrowstyle="-|>", color=N, lw=1, connectionstyle="angle,angleA=0,angleB=90,rad=0")); save(f, "dfd_level1.png")
def seq():
    f, a = ax(7.2, 5.4); L = ["Operator", "Web page", "Server", "Engine runtime", "Assistant"]; X = [9, 29, 50, 71, 91]
    for x, t in zip(X, L): box(a, x - 8.5, 92, 17, 6.5, t, B, "white", True, 10); a.plot([x, x], [3, 92], color="#99a", lw=1, ls=(0, (4, 3)))
    M = [(0, 1, "open the console"), (1, 2, "connect WebSocket"), (3, 2, "state, 20 times per second"), (2, 1, "readings, status"), (0, 1, "start fault F20 (training)"), (1, 2, "POST /faults"), (2, 3, "change the engine model"), (3, 3, "detect, diagnose, predict"), (3, 2, "cause, time to limit, status"), (2, 1, "ADVISORY, then CAUTION"), (0, 1, "What should I do?"), (1, 2, "POST /copilot/chat"), (2, 4, "live engine picture"), (4, 2, "checked answer"), (2, 1, "answer as a stream")]
    for i, (s, t, m) in enumerate(M):
        y = 86 - i * 5.6
        if s == t: a.plot([X[s], X[s] + 5, X[s] + 5], [y, y, y - 2.6], color=N, lw=1); arr(a, X[s] + 5, y - 2.6, X[s], y - 2.6); a.text(X[s] + 6, y - 1.3, m, va="center", fontsize=9.3)
        else: arr(a, X[s], y, X[t], y, m, dy=.5, fs=9.3)
    save(f, "sequence.png")
def deploy():
    f, a = ax(7.2, 3.1); box(a, 1, 34, 20, 34, "Browser\nReact, Three.js", fs=10.5); box(a, 33, 66, 24, 24, "Web hosting\n(static files)", fs=10.5); a.add_patch(Rectangle((66, 40), 33, 56, fc="#FAFCFE", ec=N, lw=1.2)); a.text(82.5, 90, "Main server (ARM, Docker)", ha="center", fontsize=10.5, fontweight="bold"); box(a, 69, 68, 27, 14, "Caddy (HTTPS)", fs=10); box(a, 69, 46, 27, 16, "FastAPI application\nPython", B, "white", fs=10); arr(a, 82.5, 68, 82.5, 62)
    box(a, 66, 6, 33, 20, "Backup server\n(same container image)", fs=10.5); arr(a, 21, 60, 33, 76, "page", dx=-2); arr(a, 21, 52, 69, 74, "WebSocket, REST", dx=-2, dy=-12); arr(a, 21, 42, 66, 17, "if the main server fails", dy=-16, ls="--"); save(f, "deployment.png")
def states():
    f, a = ax(7.2, 2.3); X = [2, 27, 52, 77]; T = ["GO", "ADVISORY", "CAUTION", "NO-GO"]; C = ["#DDEFE3", "#DCEBF7", "#FBEBCB", "#F7D9D9"]
    for x, t, c in zip(X, T, C): box(a, x, 42, 20, 26, t, c, b=True, fs=12)
    for i, t in enumerate(["fault suspected", "limit near or\ncause confirmed", "limit crossed"]): arr(a, X[i] + 20, 60, X[i + 1], 60, t, dy=14, fs=9.2)
    for i in range(2): arr(a, X[i + 1], 49, X[i] + 20, 49, "", fs=9)
    a.text(37, 24, "cause gone: back to a lower level", ha="center", fontsize=9.5); a.annotate("", (12, 42), (87, 42), arrowprops=dict(arrowstyle="-|>", color=N, lw=1, connectionstyle="arc3,rad=-0.22")); a.text(56, 3, "NO-GO ends only when the cause is gone and the operator has confirmed it", ha="center", fontsize=9.5); save(f, "status_states.png")
if __name__ == "__main__": usecase(); dfd0(); dfd1(); seq(); deploy(); states()
