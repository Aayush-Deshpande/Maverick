# -*- coding: utf-8 -*-
import csv, collections, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch as BP
from studies import S
A = Path(__file__).resolve().parent; F = A.parent / "FIGURES"; SR = A.parents[1] / "Search_2026-12-30"
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 400})
NAVY, BLUE, MID, PALE, AMB = "#1F2A44", "#2E5F8A", "#7FA6C9", "#E6EEF6", "#C9772B"
def ax0(w, h, x=100, y=100): f, a = plt.subplots(figsize=(w, h)); a.set_xlim(0, x); a.set_ylim(0, y); a.axis("off"); f.subplots_adjust(0, 0, 1, 1); return f, a
def box(a, x, y, w, h, t, fc=PALE, tc="black", fs=8, b=False, ec=NAVY): a.add_patch(BP((x, y), w, h, boxstyle="round,pad=0,rounding_size=.8", fc=fc, ec=ec, lw=.7)); a.text(x + w / 2, y + h / 2, t, ha="center", va="center", color=tc, fontsize=fs, fontweight="bold" if b else None, linespacing=1.12)
def arrow(a, x1, y1, x2, y2): a.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="-|>", lw=.8, color=NAVY, mutation_scale=8, shrinkA=0, shrinkB=0))
def save(f, n): f.savefig(F / n); plt.close(f)
def flow():
    f, a = ax0(3.4, 3.05)
    st = ["6,355 records\n16 queries, OpenAlex and Crossref", "5,370 unique records", "1,845 records\ntitle names a monitoring task", "1,489 records\nengine or aircraft health", "245 titles read in five topic groups", "43 sources added"]
    out = ["985 duplicates", "147 unusable entries,\n3,378 other topics", "356 other aircraft parts", "Ranked below the\ncitation cut of the group", "Off topic, no abstract,\nor covered by a better source"]
    ys = [88, 74, 57.5, 43, 28.5, 14]; hs = [10, 7, 10, 8.5, 7, 7]
    for i, t in enumerate(st): box(a, 1, ys[i], 52, hs[i], t, fs=7.2, b=False)
    for i, t in enumerate(out):
        arrow(a, 27, ys[i], 27, ys[i + 1] + hs[i + 1]); ym = (ys[i] + ys[i + 1] + hs[i + 1]) / 2; a.plot([27, 57], [ym, ym], lw=.6, color=NAVY); a.text(58, ym, t, fontsize=6.8, va="center")
    box(a, 58, 14, 41, 7, "60 sources kept from the\nearlier project collection", fs=7); box(a, 14, 1, 72, 7.5, "103 sources, 81 application studies", BLUE, "white", 8.5, True); arrow(a, 27, 14, 27, 8.5); arrow(a, 78, 14, 78, 8.5); save(f, "Fig3.png")
def tax():
    f, a = ax0(7.0, 2.45, 200, 100); box(a, 55, 90, 90, 8.5, "AI methods for UAV engine health monitoring", NAVY, "white", 10, True)
    col = [("Reference models\nand digital twins", [("Physical model", "gas path analysis, observer"), ("Kalman filter", "single, bank, hybrid"), ("Probabilistic twin", "Bayesian network"), ("Learned, hybrid twin", "regression, network, fusion"), ("Signal repair", "splines, virtual sensors")]),
           ("Anomaly\ndetection", [("Classical ML", "isolation forest, SVM"), ("Autoencoder", "dense, convolutional"), ("Forecasting", "LSTM, Transformer"), ("Graph network", "physical and causal links"), ("Alarm rule", "conformal, persistence")]),
           ("Fault\ndiagnosis", [("Classical ML", "ANN, SVM, trees"), ("Deep network", "CNN, LSTM, attention"), ("Transfer learning", "machine, load, sensor"), ("Simulation to real", "adaptation, healthy data"), ("Probabilistic", "Bayesian, conformal")]),
           ("Remaining\nuseful life", [("Recurrent network", "LSTM, bidirectional"), ("Transformer, graph", "attention, Mamba"), ("Boosted trees", "with SHAP"), ("Uncertainty", "intervals, calibration"), ("Decision", "maintenance planning")]),
           ("Intelligent\nassistance", [("RAG", "manuals and records"), ("Tool use", "analysis functions"), ("Agents", "checked by rules"), ("Verification", "claims and evidence")])]
    a.plot([20, 180], [85.5, 85.5], color=NAVY, lw=.8); a.plot([100, 100], [85.5, 90], color=NAVY, lw=.8)
    for i, (h, ls) in enumerate(col):
        x = 1.5 + i * 40; a.plot([x + 18.5] * 2, [85.5, 82], color=NAVY, lw=.8); box(a, x, 70.5, 37, 11.5, h, BLUE, "white", 9, True); a.plot([x + 1.5] * 2, [70.5, 63.5 - 13.6 * (len(ls) - 1)], color=NAVY, lw=.7)
        for j, (p, q) in enumerate(ls):
            y = 58 - 13.6 * j; a.plot([x + 1.5, x + 4], [y + 5.5] * 2, color=NAVY, lw=.7); a.add_patch(BP((x + 4, y), 33.5, 11, boxstyle="round,pad=0,rounding_size=.8", fc=PALE, ec=NAVY, lw=.6)); a.text(x + 20.7, y + 7.3, p, ha="center", va="center", fontsize=8, fontweight="bold"); a.text(x + 20.7, y + 3.1, q, ha="center", va="center", fontsize=6.9)
    save(f, "Fig4.png")
def timeline():
    ev = [("1973", "Gas path\nanalysis"), ("1992", "Robust sensor\nfault observer"), ("1995", "Ionization current\nfor misfire"), ("2003", "Bank of\nKalman filters"), ("2008", "C-MAPSS\nbenchmark"), ("2011", "Aircraft\ndigital twin"), ("2016", "LSTM for\nremaining life"), ("2019", "Denoising\nautoencoder"), ("2021", "N-CMAPSS,\nUAV twin"), ("2023", "Graph neural\nnetworks"), ("2026", "LLM agents,\nfederated UAV")]
    f, a = ax0(7.0, 1.75, 200, 100); a.plot([4, 196], [50, 50], color=NAVY, lw=2)
    for i, (y, t) in enumerate(ev):
        x = 11 + i * 17.8; up = i % 2 == 0; a.plot([x] * 2, [50, 62 if up else 38], color=NAVY, lw=.7); a.plot(x, 50, "o", ms=6, color=BLUE, mec="white"); a.text(x, 64 if up else 36, y, ha="center", va="bottom" if up else "top", fontsize=9, fontweight="bold", color=BLUE); a.text(x, 78 if up else 26, t, ha="center", va="bottom" if up else "top", fontsize=7.6, linespacing=1.05)
    a.text(48, 5, "Models of physics", ha="center", fontsize=8, style="italic", color=NAVY); a.text(115, 5, "Learning from benchmarks", ha="center", fontsize=8, style="italic", color=NAVY); a.text(178, 5, "Uncertainty and language", ha="center", fontsize=8, style="italic", color=NAVY); save(f, "Fig1.png")
def years():
    c = collections.Counter(int(r["year"] or 0) for r in csv.DictReader(open(SR / "title_pass.csv", encoding="utf-8"))); y = range(2005, 2027); f, a = plt.subplots(figsize=(3.4, 1.75)); a.bar(y, [c[i] for i in y], color=BLUE, width=.75); a.set_ylabel("Records"); a.set_xticks(range(2005, 2027, 3)); a.yaxis.grid(True, color="#ddd", lw=.5); a.set_axisbelow(True); a.spines["left"].set_visible(False); a.tick_params(length=0)
    for i in (2015, 2020, 2025, 2026): a.text(i, c[i] + 2, c[i], ha="center", fontsize=7)
    f.tight_layout(pad=.3); save(f, "Fig2.png"); return c
def evidence():
    R = [("A", "Reference and twin"), ("B", "Anomaly detection"), ("C", "Fault diagnosis"), ("D", "Remaining life"), ("E", "Assistance")]; O = [("P", "Aviation\npiston"), ("C", "Other\npiston"), ("T", "Turbine,\nreal"), ("S", "Turbine,\nsimulated"), ("U", "UAV or\naircraft"), ("O", "Other\nfield")]
    n = collections.Counter((s[1], s[2]) for s in S); f, a = plt.subplots(figsize=(3.4, 2.15)); m = [[n[r, o] for o, _ in O] for r, _ in R]; cm = matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#F4F7FA", BLUE]); a.imshow(m, cmap=cm, vmin=0, vmax=18, aspect="auto")
    for i, r in enumerate(m):
        for j, v in enumerate(r): a.text(j, i, v or "0", ha="center", va="center", color="white" if v > 9 else "#999" if v == 0 else "black", fontsize=9, fontweight="bold" if v else None)
    a.set_xticks(range(6), [x for _, x in O], fontsize=7); a.set_yticks(range(5), [x for _, x in R], fontsize=7.5); a.xaxis.tick_top(); a.tick_params(length=0); [s.set_visible(False) for s in a.spines.values()]
    for k in range(1, 6): a.axvline(k - .5, color="white", lw=2)
    for k in range(1, 5): a.axhline(k - .5, color="white", lw=2)
    f.subplots_adjust(.285, .02, .99, .86); save(f, "Fig5.png")
def hard(num):
    G = [("New sessions, speeds or faults", [("Sezgin", "v27", "detected failures", .828, .711), ("Fahim et al.", "v63", "accuracy", .673, .433), ("Xie et al.", "v57", "F1", .848, .815)]), ("Unseen healthy operation", [("Mudasir et al.", "v37", "F1", .923, .877)]), ("Real instead of simulated data", [("Yan et al.", "v28", "F1", .994, .855)]), ("Added noise", [("Aslan and Altinors", "v35", "F1", .936, .067)]), ("Stricter counting", [("Phoulady", "v16", "F1", .933, .689)])]
    f, a = plt.subplots(figsize=(3.4, 3.0)); y = 0; a.set_xlim(-.78, 1.13)
    for g, rows in G:
        a.text(-.78, y, g, fontsize=7.6, fontweight="bold", va="center", color=NAVY); y -= 1
        for n, k, me, e, h in rows:
            a.text(-.75, y, f"{n} [{num[k]}], {me}", fontsize=7, va="center"); a.plot([h, e], [y, y], color="#aab", lw=1.8, zorder=1); a.plot(e, y, "o", color=BLUE, ms=5.5); a.plot(h, y, "s", color=AMB, ms=5.5)
            a.text(e + .035, y, f"{e:.2f}", fontsize=6.6, va="center"); a.text(h - .035, y, f"{h:.2f}", fontsize=6.6, va="center", ha="right"); y -= 1
        y -= .25
    a.set_ylim(y + .4, 1.9); a.plot(.12, 1.35, "o", color=BLUE, ms=5.5); a.text(.17, 1.35, "easier test", fontsize=7, va="center"); a.plot(.62, 1.35, "s", color=AMB, ms=5.5); a.text(.67, 1.35, "stricter test", fontsize=7, va="center")
    a.set_yticks([]); a.set_xticks([0, .5, 1]); a.spines["left"].set_visible(False); a.tick_params(length=2, labelsize=7); f.tight_layout(pad=.3); save(f, "Fig6.png")
if __name__ == "__main__": flow(); tax(); timeline(); evidence(); c = years(); print({k: c[k] for k in range(2010, 2027)})
