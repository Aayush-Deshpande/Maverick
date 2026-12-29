# -*- coding: utf-8 -*-
"""Builds the four member decks, the team deck and the shared diagrams. Editable shapes, speaker notes on every slide."""
import os, sys
from kit import *
import ancontent as C
import anscript as N
from anstory import S as STORY, NOTE

BLUE, GREEN, RED = rgb("2F5597"), rgb("2E7D32"), rgb("B23A3A")
MPAL = {"M1": "blue", "M2": "yellow", "M3": "purple", "M4": "green"}
FIVE = ["blue", "green", "yellow", "pink", "purple"]

ALSO = C.ALSO


def refs_of(m):
    return [i for i in m["ids"]] + [a[0] for a in ALSO[m["key"]]]


# ---------------------------------------------------------------- diagrams
ARCH = [  # heading, module, icon, question, points. Every point was seen running in the live pipeline (Shared/Architecture_What_Runs.md)
 ("1. DIGITAL TWIN", "M1", "arch_engine", "What does healthy look like?", ["Sensor check removes bad readings", "Physics twin calculates the healthy value", "Kalman filter estimates hidden values"]),
 ("2. ANOMALY DETECTION", "M2", "arch_signal", "Is the difference unusual?", ["Mahalanobis distance, FlyHash and an autoencoder", "Checks every second, alarm if 3 of the last 5 checks are unusual", "CUSUM watches slow drift"]),
 ("3. FAULT DIAGNOSIS", "M3", "arch_diagnosis", "What is the cause?", ["Bayesian ranking of all known faults", "Checks if it is only a wrong sensor", "Second opinion from a fly-inspired memory"]),
 ("4. REMAINING LIFE", "M4", "arch_life", "How long do we have?", ["Time until a reading reaches its limit", "Boosted trees predict the remaining life", "Wear of each part"]),
 ("5. MISSION DECISION", "M4", "arch_mission", "What should we do?", ["Monte Carlo simulates the mission 4,000 times", "Airfields within glide range", "Status from GO to NO-GO, work order"])]
HEAD = rgb("0070C0")


def line_box(s, x, y, w, h, hl=False, lw=1.5):
    return box(s, x, y, w, h, "", pal="white", lw=lw, radius=0.03, hl=hl)


def arch(s, y0=1.2):
    D = "Calibri"; line = {"color": "111111"}; X = 0.35; W = 12.63
    ctr = lambda x, y, w, h, a, c: tb(s, x, y, w, h, [{"t": a, "size": 12, "bold": True, "color": HEAD, "font": D, "align": PP_ALIGN.CENTER}, {"t": c, "size": 11, "font": D, "align": PP_ALIGN.CENTER}], anchor=MSO_ANCHOR.MIDDLE)
    w3 = (W - 0.4) / 3; h1 = 0.76; g = 0.22; hb = 0.38; h = 3.0; h3 = 0.82
    for i, (a, c) in enumerate([("OUR SIMULATOR", "five piston engines, with faults we can start"), ("RECORDED FLIGHTS", "real NASA flights and our own recordings"), ("LIVE ENGINE", "through its data cable (tested with a simulated one)")]):
        x = X + i * (w3 + 0.2); line_box(s, x, y0, w3, h1); ctr(x, y0, w3, h1, a, c); arrow(s, x + w3 / 2, y0 + h1, x + w3 / 2, y0 + h1 + g, **line)
    y = y0 + h1 + g; box(s, X, y, W, hb, "Engine readings: speed, pressures, temperatures, oil, fuel, vibration, altitude, throttle", pal="grey", size=12, lw=1.0)
    y1 = y + hb + g; gx = 0.27; w = (W - 4 * gx) / 5; arrow(s, X + w / 2, y + hb, X + w / 2, y1, **line)
    for i, (t, mod, ic, ask, pts) in enumerate(ARCH):
        x = X + i * (w + gx); line_box(s, x, y1, w, h)
        tb(s, x, y1 + 0.04, w, 0.34, [{"t": t, "size": 12, "bold": True, "color": HEAD, "font": D, "align": PP_ALIGN.CENTER}])
        picture_fit(s, os.path.join(ASSETS, ic + ".png"), x + 0.55, y1 + 0.4, w - 1.1, 0.55, border=False)
        tb(s, x, y1 + 0.98, w, 0.32, [{"t": ask, "size": 11.2, "italic": True, "font": D, "color": NAVY, "align": PP_ALIGN.CENTER}])
        tb(s, x + 0.06, y1 + 1.32, w - 0.1, 1.6, [{"t": q, "size": 11, "font": D, "bullet": "\u2022", "space_before": 3} for q in pts])
        if i: arrow(s, x - gx, y1 + 0.67, x, y1 + 0.67, w=2.0, **line)
    y2 = y1 + h + g; arrow(s, X + W - w / 2, y1 + h, X + W - w / 2, y2, **line)
    box(s, X, y2, W, hb, "Server (FastAPI, WebSocket): sends the result to all screens 20 times per second", pal="grey", size=12, lw=1.0)
    y3 = y2 + hb + g; w4 = (W - 0.6) / 4
    for i, (ic, a, c, mod) in enumerate([("arch_advice", "LIVE CONSOLE", "status, readings, work orders", None), ("arch_cube", "3D ENGINE", "the affected part lights up", "M1"), ("arch_chat", "AI ASSISTANT (RAG)", "LLM with semantic search", "M3"), ("arch_mission", "MISSION AND REPLAY", "route, glide range, old flights", "M4")]):
        x = X + i * (w4 + 0.2); line_box(s, x, y3, w4, h3 - 0.1); arrow(s, x + w4 / 2, y2 + hb, x + w4 / 2, y3, **line)
        picture_fit(s, os.path.join(ASSETS, ic + ".png"), x + 0.1, y3 + 0.11, 0.55, 0.5, border=False)
        tb(s, x + 0.7, y3, w4 - 0.72, h3 - 0.1, [{"t": a, "size": 11.5, "bold": True, "color": HEAD, "font": D}, {"t": c, "size": 10.8, "font": D}], anchor=MSO_ANCHOR.MIDDLE)


def division(s, cur=None, y0=1.6):
    xs = [0.35, 3.58, 6.81, 10.04]
    for i, m in enumerate(C.MEMBERS):
        on = m["key"] == cur; x = xs[i]; pal = MPAL[m["module"]]
        box(s, x, y0, 2.95, 4.3, "", pal=pal, hl=on, anchor=MSO_ANCHOR.TOP, radius=0.05)
        c = lambda q, z, **k: dict({"t": q, "size": z, "align": PP_ALIGN.CENTER}, **k)
        tb(s, x + 0.1, y0 + 0.12, 2.75, 1.45, [c(m["module"], 13.5, bold=True, font=TITLE_FONT), c(m["short"], 13.5, bold=True, font=TITLE_FONT), c(m["name"], 13.5, space_before=4)])
        tb(s, x + 0.1, y0 + 1.65, 2.75, 1.0, [c(m["ask"], 13.2, italic=True, color=NAVY)], anchor=MSO_ANCHOR.MIDDLE)
        tb(s, x + 0.1, y0 + 2.75, 2.75, 1.5, [c(m["owns"], 12.6)], anchor=MSO_ANCHOR.MIDDLE)
        if on:
            box(s, x + 0.65, y0 - 0.28, 1.65, 0.36, "my part", pal="white", size=11.5, bold=True, color=HL, lw=2.0, hl=True)
        box(s, x, y0 + 4.6, 2.95, 0.8, m["step"], pal=pal, size=13.5, bold=True, lw=1.0)
        if i < 3:
            arrow(s, x + 2.95, y0 + 5.0, xs[i + 1], y0 + 5.0)


def method(s, y0=1.45):
    w = 1.95
    for i, (a, b, pal) in enumerate(C.STEPS):
        x = 0.35 + i * 2.136
        badge(s, x + w / 2 - 0.22, y0, i + 1, pal=pal, d=0.44)
        box(s, x, y0 + 0.55, w, 1.75, "", pal=pal, paras=[{"t": a, "bold": True, "size": 13.5}] + [{"t": q, "size": 12} for q in b.split("\n")])
        if i < 5:
            arrow(s, x + w, y0 + 1.42, x + 2.136, y0 + 1.42)
    tb(s, 0.35, y0 + 2.62, 12, 0.4, [{"t": "How we keep the tests fair", "bold": True, "size": 17, "font": TITLE_FONT}])
    for i, ((a, b), ic) in enumerate(zip(C.RULES, ["lock", "check", "books"])):
        x = 0.35 + i * 4.29
        box(s, x, y0 + 3.15, 4.05, 2.4, "", pal="grey", lw=1.0, radius=0.05)
        icon(s, x + 0.1, y0 + 3.27, ic, size=22, w=0.5, h=0.45)
        tb(s, x + 0.62, y0 + 3.25, 3.4, 0.5, [{"t": a, "bold": True, "size": 13.3, "font": TITLE_FONT}], anchor=MSO_ANCHOR.MIDDLE)
        tb(s, x + 0.15, y0 + 3.85, 3.8, 1.65, [{"t": b, "size": 13.5}])


# ---------------------------------------------------------------- slides
def s_title(prs, m=None):
    s = blank(prs)
    picture_fit(s, os.path.join(ASSETS, "logo_left.png"), 0.35, 0.2, 1.3, 1.3, border=False)
    picture_fit(s, os.path.join(ASSETS, "logo_right.png"), 11.68, 0.2, 1.3, 1.3, border=False)
    c = lambda t, z, b=False: {"t": t, "size": z, "bold": b, "align": PP_ALIGN.CENTER, "font": TITLE_FONT}
    tb(s, 1.8, 0.2, 9.73, 1.6, [c("JSPM's", 14, True), c("Rajarshi Shahu College of Engineering, Tathawade, Pune", 16, True), c(C.COLLEGE_SUB, 11), c(C.DEPT, 15, True), c("Academic Year: " + C.AY, 12)])
    tb(s, 0.6, 1.85, 12.13, 0.45, [c("Seminar & Technical Communication", 18, True)])
    lines = [{"runs": [("Project Title:  ", {"bold": True}), (C.PROJECT, {})], "size": 15, "align": PP_ALIGN.CENTER, "font": TITLE_FONT, "space_after": 6}]
    if m:
        lines.append({"runs": [("Seminar Topic:  ", {"bold": True}), (m["topic"], {"color": NAVY})], "size": 15, "align": PP_ALIGN.CENTER, "font": TITLE_FONT})
        tb(s, 0.9, 2.55, 11.53, 1.55, lines)
        k = lambda a, b: {"runs": [(a, {"bold": True}), (b, {})], "size": 13, "font": TITLE_FONT, "space_after": 6}
        tb(s, 1.2, 4.25, 10, 1.3, [k("Student Name and PRN No:  ", "%s (%s)" % (m["name"], m["prn"])), k("Group No:  ", C.GROUP), k("Module:  ", "%s, %s" % (m["module"], m["short"]))])
        notes(s, "Good morning. I am %s. Our group works on ANUMAAN, a digital twin that watches the engine of a UAV. My part is %s." % (m["name"], m["short"].lower()))
    else:
        lines.append(c("Literature survey and implementation", 15))
        tb(s, 0.9, 2.55, 11.53, 1.2, lines)
        for i, q in enumerate(C.MEMBERS):
            tb(s, 0.5 + i * 3.1, 4.1, 3.03, 1.2, [c(q["name"], 13.5, True), c(q["prn"], 11.5), c(q["short"], 11.5)])
        notes(s, "Aayush: Good morning. We are Aayush, Prasad, Krushna and Suyash. We wrote a survey about AI for UAV engine health, and we also built a system based on it. It is called ANUMAAN, which means inference. We will first tell you what others did, and then what we built.")
    for i, (a, b) in enumerate([("Seminar Guide", C.GUIDE), ("Batch Coordinator", C.COORD), ("HoD", C.HOD)]):
        tb(s, 0.8 + i * 4.1, 6.3, 3.6, 0.8, [c(b, 12), {"t": a, "size": 11.5, "bold": True, "color": GREY, "align": PP_ALIGN.CENTER, "font": TITLE_FONT}])


def s_index(prs, items, say):
    s = blank(prs); title(s, "Index")
    half = (len(items) + 1) // 2
    for i, it in enumerate(items):
        col, row = divmod(i, half); x = 1.3 + col * 5.9; y = 1.6 + row * 1.1
        badge(s, x, y, i + 1, pal=(FIVE + ["orange"])[i % 6], d=0.58, size=13.5)
        tb(s, x + 0.8, y, 5.0, 0.58, [{"t": it, "size": 19}], anchor=MSO_ANCHOR.MIDDLE)
    notes(s, say)


def s_intro(prs):
    s = blank(prs); title(s, "Introduction", "Why the engines of long-endurance UAVs need predictive health monitoring")
    for i, (a, b, ic) in enumerate(C.INTRO):
        y = 1.5 + i * 1.44; box(s, 0.35, y, 5.9, 1.3, "", pal=FIVE[i], lw=1.0, radius=0.06); icon(s, 0.5, y + 0.35, ic, size=28)
        tb(s, 1.2, y, 5.0, 1.3, [{"t": a, "size": 16, "bold": True, "font": TITLE_FONT}, {"t": b, "size": 13.2, "space_before": 2}], anchor=MSO_ANCHOR.MIDDLE)
    px, py, pw, ph = picture_fit(s, os.path.join(SHOTS, "engine_912.png"), 6.5, 1.5, 6.48, 4.95)
    tb(s, 6.5, py + ph + 0.08, 6.48, 0.75, [{"t": "The Rotax 912 iS Sport, a piston engine for light aircraft and UAVs, as a 3D model in our application.", "size": 12, "italic": True, "color": GREY, "align": PP_ALIGN.CENTER}])
    notes(s, "Think about driving a car. If the engine makes a strange sound, you notice it. A UAV flies for many hours and nobody is on board to notice. The usual system warns only when a limit is crossed, and then it can be too late. So somebody or something has to watch the engine all the time.")


def s_problem(prs):
    s = blank(prs); title(s, "The Problem in One Flight", "One example that we use in the whole presentation: a UAV climbs, and its engine gets hotter")
    for i, (a, b, pal, ic) in enumerate(C.STORY):
        x = 0.35 + i * 2.136; ibox(s, x, 1.5, 1.95, 2.15, ic, a, b, pal, isize=24, hsize=13.3, ssize=12)
        if i < 5: arrow(s, x + 1.95, 2.57, x + 2.136, 2.57)
    tb(s, 0.35, 3.95, 12, 0.4, [{"t": "Why this is hard", "size": 17, "bold": True, "font": TITLE_FONT}])
    for i, (a, b, pal, ic) in enumerate(C.WHY):
        x = 0.35 + i * 3.21; box(s, x, 4.5, 3.0, 2.55, "", pal=pal, lw=1.0, radius=0.05); icon(s, x + 0.1, 4.62, ic, size=22)
        tb(s, x + 0.7, 4.62, 2.28, 0.6, [{"t": a, "size": 13.4, "bold": True, "font": TITLE_FONT}], anchor=MSO_ANCHOR.MIDDLE)
        tb(s, x + 0.12, 5.32, 2.78, 1.7, [{"t": b, "size": 13.4}])
    notes(s, "Here is our example. A UAV is climbing and one temperature rises. It is still below the limit, so there is no alarm. Is it just the climb? Is the sensor broken? Is it a real fault? And how much time is left? Please remember this temperature. Every paper and every part of our system answers one of these questions.")


def s_idea(prs):
    s = blank(prs); title(s, "Our Idea: ANUMAAN", "A web application that compares the real engine with a healthy digital copy. The name is Hindi for inference")
    n = len(C.IDEA); g = 0.3; w = (12.63 - g * (n - 1)) / n
    for i, (ic, a, c) in enumerate(C.IDEA):
        x = 0.35 + i * (w + g); box(s, x, 1.5, w, 2.5, "", pal=FIVE[i], lw=1.25, radius=0.05); icon(s, x, 1.62, ic, size=32, w=w, h=0.7)
        tb(s, x + 0.06, 2.38, w - 0.12, 1.6, [{"t": a, "size": 16, "bold": True, "font": TITLE_FONT, "align": PP_ALIGN.CENTER}, {"t": c, "size": 13, "align": PP_ALIGN.CENTER, "space_before": 3}])
        if i: arrow(s, x - g, 2.75, x, 2.75, w=2.0)
    for i, (a, c, pal) in enumerate(C.IDEA_EX):
        x = 0.35 + i * 6.42; box(s, x, 4.35, 6.21, 2.7, "", pal=pal, lw=1.0, radius=0.05)
        tb(s, x + 0.2, 4.4, 5.8, 2.6, [{"t": a, "size": 17, "bold": True, "font": TITLE_FONT}, {"t": c, "size": 17, "space_before": 6}], anchor=MSO_ANCHOR.MIDDLE)
    notes(s, "ANUMAAN is a Hindi word and means inference: you conclude something you cannot see from something you can measure. Next to the real engine we run a digital twin, a computer model of the same engine in perfect health. Both get the same altitude, the same throttle and the same weather. If the real engine gets hot in a climb, the twin gets hot too, and everything is fine. If only the real engine gets hot, something is wrong. Then the AI looks for the cause and tells the operator what to do. Today the engines are simulated, and there are five types.")


def s_division(prs, m=None):
    s = blank(prs); title(s, "Team and Division of Work", "Each of us covers one step, from the sensor reading to the decision")
    division(s, m["key"] if m else None)
    notes(s, "We split the work along the way a reading takes through our system. Aayush: what is normal? Prasad: is something wrong? Krushna: what is the cause? Suyash: how long do we have, and what do we do?" + (" I will now explain my part, %s." % m["short"].lower() if m else ""))


def s_matrix(prs, m):
    s = blank(prs); title(s, "Literature Survey", "My five papers at a glance, all from journals indexed in Scopus")
    rows = [["", "Paper", "Authors and journal", "What they did", "What they found", "Weak point"]]
    for i, k in enumerate(m["papers"]):
        p = C.P[k]; t = p["title"]
        rows.append([str(i + 1), "%s [%d]" % (t if len(t) < 95 else t[:t.rfind(" ", 0, 92)] + " ...", i + 1), "%s\n%s" % (p["cite"], p["journal"].replace("Proceedings of the National Academy of Sciences", "PNAS").replace("Engineering Applications of Artificial Intelligence", "Eng. Appl. of AI")), p["method"][0], p["results"][0], p["limits"][0]])
    table(s, 0.35, 1.4, 12.63, rows, [0.35, 2.6, 1.7, 2.8, 2.7, 2.1], size=12, head_size=12.5, row_h=0.96)
    notes(s, "This table is only an overview. I will explain each paper on its own slide, so please do not read it all.")


def flow(s, items, x, y, w, pal, loop=None, big=False):
    n = len(items); g = 0.24; bw = (w - g * (n - 1)) / n; h = 2.75 if big else 1.78
    for i, (ic, a, b) in enumerate(items):
        bx = x + i * (bw + g); top = y + (0.35 if big else 0.08)
        box(s, bx, y, bw, h, "", pal="white" if i < n - 1 else pal, lw=1.25, radius=0.06)
        icon(s, bx, top, ic, size=32 if big else 22, w=bw, h=0.7 if big else 0.45)
        tb(s, bx + 0.02, top + (0.78 if big else 0.47), bw - 0.04, h - 1.15 if big else h - 0.57, [{"t": a, "size": 12.2 if big else 11.6, "bold": True, "font": DIAG_FONT, "align": PP_ALIGN.CENTER}, {"t": b, "size": 11.4 if big else 10.6, "font": DIAG_FONT, "color": GREY, "align": PP_ALIGN.CENTER}])
        if i: arrow(s, bx - g, y + h / 2, bx, y + h / 2)
    if loop:
        a, b = x + w - bw / 2, x + bw / 2 + (bw + g)
        poly_arrow(s, [(a, y + h), (a, y + h + 0.32), (b, y + h + 0.32), (b, y + h)], dash=True)
        tb(s, b, y + h + 0.34, a - b, 0.32, [{"t": loop, "size": 11.2, "italic": True, "color": GREY, "font": DIAG_FONT, "align": PP_ALIGN.CENTER}])


def bars(s, spec, x, y, w, note=""):
    head, rows, top = spec; lw = 2.05; n = len(rows); h = 0.43 if n < 3 else 0.31; g = 0.09 if n < 3 else 0.05
    tb(s, x, y, w, 0.34, [{"t": head, "size": 12.4, "bold": True}])
    for i, (a, v, lab) in enumerate(rows):
        yy = y + 0.4 + i * (h + g); bw = max(0.04, (w - lw - 0.95) * v / top)
        tb(s, x, yy, lw - 0.08, h, [{"t": a, "size": 11.8 if len(a) < 22 else 10.8, "align": PP_ALIGN.RIGHT}], anchor=MSO_ANCHOR.MIDDLE)
        q = box(s, x + lw, yy + 0.03, bw, h - 0.06, "", pal="blue", shape=MSO_SHAPE.RECTANGLE, lw=0.5); q.fill.fore_color.rgb = rgb("9DB7D5" if i == 0 else "2F5F93")
        tb(s, x + lw + bw + 0.05, yy, 0.95, h, [{"t": lab, "size": 13, "bold": True, "color": NAVY}], anchor=MSO_ANCHOR.MIDDLE)
    tb(s, x, y + 0.44 + n * (h + g), w, 0.34, [{"t": note, "size": 12, "italic": True, "color": GREY}])


def s_paper(prs, m, k, n, total=None):
    """Problem, how they solved it (own simple drawing), what came out, why it is relevant for us, what we took."""
    p = C.P[k]; q = STORY[k]; s = blank(prs); ref = m["papers"].index(k) + 1
    tb(s, 0.4, 0.12, 8, 0.32, [{"t": "Paper %d of 5   |   %s" % (n, p["kind"]), "size": 12, "color": GREY}])
    L = len(p["title"])
    tb(s, 0.4, 0.38, 12.55, 0.6, [{"t": p["title"], "size": 21 if L < 78 else (17.5 if L < 100 else 14.5), "bold": True, "font": TITLE_FONT}], anchor=MSO_ANCHOR.MIDDLE)
    tb(s, 0.4, 0.95, 12.55, 0.3, [{"t": "%s   |   %s   |   doi: %s   [%d]" % (p["cite"], p["journal"], p["doi"], ref), "size": 10.5, "color": GREY}])
    rule(s, 1.29)
    H = lambda t, c: {"t": t, "size": 14, "bold": True, "font": TITLE_FONT, "color": c}
    tb(s, 0.4, 1.36, 12.55, 0.42, [{"runs": [("The problem:  ", {"bold": True, "color": rgb("C0504D")}), (p["problem"], {})], "size": 13.2}], anchor=MSO_ANCHOR.MIDDLE)
    # left: drawing and proof, right: the story
    LW = 7.0; pal = MPAL[m["module"]]
    big = not (q["bars"] or q["photo"])
    flow(s, q["flow"], 0.4, 2.35 if big else 1.98, LW, pal, q["loop"], big)
    if q["bars"]:
        bars(s, q["bars"], 0.4, 3.88, LW, NOTE[k])
    elif q["photo"]:
        px, py, pw, ph = picture_fit(s, os.path.join(FIGS, q["photo"] + ".png"), 0.4, 3.86, LW, 1.62)
        tb(s, px, py + ph - 0.02, pw + 1, 0.26, [{"t": "Photo from the paper [%d]" % ref, "size": 9, "italic": True, "color": GREY}])
    X = 7.7; W = 5.25; N = len(q["how"] + q["found"] + q["catch"]); z = 13.2 if N < 400 else (12.7 if N < 470 else (12.2 if N < 550 else 11.6))
    tb(s, X, 1.9, W, 3.85, [H("Central idea", BLUE), {"t": q["how"], "size": z, "space_before": 2}, dict(H("What came out", GREEN), space_before=6), {"t": q["found"], "size": z, "space_before": 2},
                            {"runs": [("Weak point: ", {"bold": True, "color": RED}), (q["catch"], {})], "size": z, "space_before": 5}])
    for x, w, head, txt, pl, c in [(0.4, 5.35, "Why it is relevant for us", q["why"], "yellow", rgb("8A6A10")), (5.9, 7.05, "What we took from it", q["took"], "green", GREEN)]:
        box(s, x, 5.82, w, 1.45, "", pal=pl, lw=1.25, radius=0.05)
        tb(s, x + 0.14, 5.84, w - 0.28, 1.41, [H(head, c), {"t": txt, "size": 14.5 if len(txt) < (150 if w < 6 else 215) else 13.6, "space_before": 2}], anchor=MSO_ANCHOR.MIDDLE)
    notes(s, p["say"] + "\n\nWhy it is relevant for us: " + q["why"] + "\n\nWhat we took: " + q["took"] + "\n\nIf somebody asks how it was tested: " + p["setup"])


def s_compare(prs, m):
    s = blank(prs); title(s, "Comparing the Five Papers", "The method, the data, the result, and what we took from each")
    table(s, 0.35, 1.45, 12.63, C.COMPARE[m["key"]], [2.1, 2.6, 2.3, 2.6, 2.4], size=13.5, head_size=13.5, row_h=1.0)
    notes(s, "If you remember only one column, take the last one. It shows what each paper gave to our project.")


def s_also(prs, m):
    s = blank(prs); title(s, "We Also Used", "Three more papers, and what each one gave us")
    for i, (q, a, what, took) in enumerate(ALSO[m["key"]]):
        y = 1.42 + i * 1.95; pal = FIVE[i]
        box(s, 0.35, y, 12.63, 1.82, "", pal=pal, lw=1.0, radius=0.05); badge(s, 0.5, y + 0.12, i + 6, pal=pal, d=0.48, size=12)
        tb(s, 1.12, y + 0.05, 11.7, 0.62, [{"runs": [(a, {"bold": True, "font": TITLE_FONT})], "size": 13.5}, {"t": C.F.M[q]["title"], "size": 10.5, "italic": True, "color": GREY}])
        tb(s, 1.12, y + 0.7, 6.5, 1.1, [{"t": "What it is", "size": 11, "bold": True, "color": BLUE}, {"t": what, "size": 12.8}])
        tb(s, 7.85, y + 0.7, 5.0, 1.1, [{"t": "What we took from it", "size": 11, "bold": True, "color": GREEN}, {"t": took, "size": 12.8}])
    notes(s, "Say it quickly, one after the other: we also used this paper, this is what they did, and this is what we took. " + " ".join("%s. %s %s" % (a, w, k) for _, a, w, k in ALSO[m["key"]]))


def s_statement(prs):
    s = blank(prs); title(s, "Problem Statement", "Defence Research and Development Organisation (DRDO)   |   Smart India Hackathon 2026   |   ID 26054")
    q = box(s, 0.35, 1.45, 12.63, 1.25, C.PS_TITLE, size=19, bold=True, font=TITLE_FONT, color=RGBColor(255, 255, 255), radius=0.05); q.fill.fore_color.rgb = NAVY; q.line.color.rgb = NAVY
    for i, (a, b, ic, pal) in enumerate(C.PS):
        x = 0.35 + i * 4.29; box(s, x, 2.9, 4.05, 2.6, "", pal=pal, lw=1.0, radius=0.05); icon(s, x + 0.1, 3.0, ic, size=24, w=0.55, h=0.5)
        tb(s, x + 0.7, 3.0, 3.32, 0.5, [{"t": a, "size": 15, "bold": True, "font": TITLE_FONT}], anchor=MSO_ANCHOR.MIDDLE); tb(s, x + 0.15, 3.55, 3.8, 1.92, [{"t": b, "size": 16}])
    for i, (a, b, ic) in enumerate(C.PS_MUST):
        x = 0.35 + i * 2.136; box(s, x, 5.7, 1.95, 1.4, "", pal="blue", lw=1.0, radius=0.05); icon(s, x, 5.76, ic, size=20, w=1.95, h=0.4)
        tb(s, x + 0.04, 6.16, 1.87, 0.92, [{"t": a, "size": 13.5, "bold": True, "font": TITLE_FONT, "align": PP_ALIGN.CENTER}, {"t": b, "size": 11, "align": PP_ALIGN.CENTER}])
    notes(s, "This is an official problem statement from DRDO. MALE means medium altitude, long endurance: these aircraft stay in the air for many hours. If the piston engine fails, the mission is lost, and maybe the aircraft too. " + " ".join(b for _, b, *_ in C.PS) + " The six boxes at the bottom are what the system must be able to do.")


def s_objectives(prs):
    s = blank(prs); title(s, "Objectives and Scope", "What we wanted to reach with ANUMAAN, and where we stop")
    for i, (a, b, ic) in enumerate(C.OBJECTIVES):
        x = 0.35 + i * 3.21; box(s, x, 1.5, 3.0, 2.3, "", pal=FIVE[i], lw=1.0, radius=0.05); icon(s, x + 0.08, 1.65, ic, size=24, w=0.6, h=0.55)
        tb(s, x + 0.7, 1.6, 2.28, 0.65, [{"t": a, "size": 13.5, "bold": True, "font": TITLE_FONT}], anchor=MSO_ANCHOR.MIDDLE); tb(s, x + 0.14, 2.45, 2.75, 1.3, [{"t": b, "size": 17}])
    for x, pal, h, it, ic in [(0.35, "green", "What ANUMAAN covers", C.SCOPE_IN, "check"), (6.78, "pink", "What it does not cover", C.SCOPE_OUT, "cross")]:
        box(s, x, 4.1, 6.2, 2.95, "", pal=pal, radius=0.05); icon(s, x + 0.1, 4.2, ic, size=20, w=0.5, h=0.5)
        tb(s, x + 0.65, 4.2, 5.4, 0.5, [{"t": h, "size": 17, "bold": True, "font": TITLE_FONT}], anchor=MSO_ANCHOR.MIDDLE); tb(s, x + 0.18, 4.8, 5.95, 2.2, [{"t": t, "size": 17.5, "bullet": "\u2022", "space_before": 6} for t in it])
    notes(s, "We cover five engines, from the sensor reading to the advice. We do not control the engine, and we have not yet connected a physical one. Say this before they ask.")


def s_method(prs):
    s = blank(prs); title(s, "How We Built It", "The order in which we worked"); method(s)
    notes(s, "First we read. Then we built engines in software, because real engines with faults are not available to us. Then the healthy twin, the AI on top, and the application. The three rules are important. The AI never sees which fault was started. If it could, all results would be worthless.")


def s_arch(prs, m=None):
    s = blank(prs); title(s, "System Architecture", "ANUMAAN engine health and mission loop, as it runs today", y=0.06); arch(s)
    notes(s, "Read this from top to bottom. On top is where the data comes from: our simulator, recorded flights, or an engine connected by its data cable, the CAN bus. All of them deliver the same kind of readings. In the middle are the five steps of the AI. What does healthy look like? Is the difference unusual? What is the cause? How long do we have? What should we do? The server sends the result to all screens 20 times per second. We checked this diagram against the running program, so everything on it really runs.")


def s_part(prs, m, prefix=""):
    s = blank(prs); title(s, ("My Part: " if not prefix else prefix) + m["short"], "The methods we built, in the order in which they run")
    for i, (a, b) in enumerate(m["build"]):
        y = 1.45 + i * 0.98; box(s, 0.35, y, 5.75, 0.86, "", pal=MPAL[m["module"]], lw=1.0, radius=0.06); badge(s, 0.45, y + 0.21, i + 1, pal="white", d=0.44, size=12)
        tb(s, 1.0, y, 5.08, 0.86, [{"runs": [(a + ":  ", {"bold": True}), (b, {})], "size": 12.8}], anchor=MSO_ANCHOR.MIDDLE)
        if i < 4: arrow(s, 3.15, y + 0.86, 3.15, y + 0.98, w=1.25)
    box(s, 0.35, 6.4, 12.63, 0.75, m["out"], pal="orange", size=16, bold=True, font=BODY_FONT)
    shot, cap = {"aayush": ("5_3d_engine", "The 3D twin in our app. We started a fault in the simulator, and the affected parts light up."),
                 "prasad": ("2_detector_and_cause", "The detector in our app during a loss of coolant. Each bar is one method. A value above 1 means unusual."),
                 "krushna": ("1_status_and_assistant", "The app names the cause, and the assistant answers a question about it."),
                 "suyash": (None, "Our app after a loss of coolant: time until the limit, remaining life, mission outlook and work order.")}[m["key"]]
    if shot:
        px, py, pw, ph = picture_fit(s, os.path.join(SHOTS, shot + ".png"), 6.35, 1.45, 6.63, 4.2)
    else:
        picture_fit(s, os.path.join(SHOTS, "4a_time_left.png"), 6.35, 1.42, 6.63, 3.0); px, py, pw, ph = picture_fit(s, os.path.join(SHOTS, "4b_work_order.png"), 6.67, 4.5, 6.0, 1.26)
    tb(s, 6.35, py + ph + 0.04, 6.63, 0.55, [{"t": cap, "size": 11, "italic": True, "color": GREY, "align": PP_ALIGN.CENTER}])
    notes(s, " ".join("%s %s" % t for t in m["build"]) + "\n\nThe picture is a real screenshot of our running application with a simulated engine.")


def s_demo(prs):
    D = [("One Fault in Our Application", "We started a loss of coolant in a simulated Rotax 912. We did not tell the system", [
            ("The engine in 3D", "The parts that belong to the fault light up, here the cooling of the cylinder heads.", ["5_3d_engine"]),
            ("What the AI found", "All three detectors are above their limit, and coolant loss is first on the list of causes.", ["2_detector_and_cause"])],
          "This is our example again, now in our own system. We started a coolant loss in the simulator. The system does not know that. It sees that the cylinder heads get hotter than those of the healthy twin. It raises an alarm and puts coolant loss first. On the left you see the parts in 3D. If there is internet, show it live now: %s. The live view runs about 20 times faster than real time, so nobody has to wait." % C.SITE),
         ("One Fault in Our Application (continued)", "What the operator and the workshop see. Try it: " + C.SITE, [
            ("Status and assistant", "The status changes to CAUTION. The assistant explains the fault and says what to do.", ["1_status_and_assistant"]),
            ("Time left and work order", "The temperature limit is about 51 minutes away. A work order is ready for the workshop.", ["4a_time_left", "4b_work_order"])],
          "Now the operator. The status is caution. They can ask the assistant in normal language, and it says: reduce power and land. On the right you see how long it takes until the limit, how long the engine would live after the repair, and that the planned 18 hour mission cannot be finished without reaching a limit. The workshop already has a work order.")]
    for k, (a, b, cols, say) in enumerate(D):
        s = blank(prs); title(s, a, b)
        for i, (h, c, shots) in enumerate(cols):
            x = 0.35 + i * 6.42; badge(s, x, 1.47, k * 2 + i + 1, pal="orange", d=0.44, size=12)
            tb(s, x + 0.52, 1.4, 5.7, 1.0, [{"t": h, "size": 15.5, "bold": True, "font": TITLE_FONT}, {"t": c, "size": 12.4}])
            y = 2.55
            for f, hh in zip(shots, [4.55] if len(shots) == 1 else [3.15, 1.32]):
                px, py, pw, ph = picture_fit(s, os.path.join(SHOTS, f + ".png"), x, y, 6.21, hh, top=True); y = py + ph + 0.1
        notes(s, say)


def s_results(prs):
    s = blank(prs); title(s, "Results", "Four questions we tested, and where we tested them")
    for i, (q, a, on, pal, ic) in enumerate(C.RESULTS):
        x = 0.35 + (i % 2) * 6.42; y = 1.45 + (i // 2) * 2.88
        box(s, x, y, 6.21, 2.7, "", pal=pal, lw=1.25, radius=0.05); icon(s, x + 0.12, y + 0.12, ic, size=24, w=0.55, h=0.5)
        tb(s, x + 0.75, y + 0.1, 5.4, 0.52, [{"t": q, "size": 16.5, "bold": True, "font": TITLE_FONT}], anchor=MSO_ANCHOR.MIDDLE)
        tb(s, x + 0.18, y + 0.66, 5.9, 1.65, [{"t": a, "size": 17}])
        tb(s, x + 0.18, y + 2.32, 5.9, 0.34, [{"runs": [("Tested on: ", {"bold": True}), (on, {})], "size": 11.5, "color": GREY}])
    notes(s, " ".join("%s %s" % (q, a) for q, a, *_ in C.RESULTS))


def s_feas(prs):
    s = blank(prs); title(s, "Feasibility and Tech Stack", "Free tools, a normal browser and one small server")
    for i, (a, it, ic, pal) in enumerate(C.FEAS):
        x = 0.35 + i * 4.29; box(s, x, 1.45, 4.05, 2.35, "", pal=pal, radius=0.05); icon(s, x + 0.12, 1.53, ic, size=26, w=0.75, h=0.65)
        tb(s, x + 0.9, 1.53, 3.05, 0.65, [{"t": a, "size": 16, "bold": True, "font": TITLE_FONT}], anchor=MSO_ANCHOR.MIDDLE); tb(s, x + 0.2, 2.25, 3.75, 1.45, [{"t": t, "size": 13.3, "bullet": "•", "space_before": 4} for t in it])
    tb(s, 0.35, 4.02, 8, 0.4, [{"t": "What it is built with", "size": 15, "bold": True, "font": TITLE_FONT}])
    for i, (a, it, ic) in enumerate(C.TECH):
        x = 0.35 + i * 3.21; box(s, x, 4.55, 3.0, 2.5, "", pal="grey", lw=1.0, radius=0.05); icon(s, x + 0.08, 4.65, ic, size=20, w=0.55, h=0.5)
        tb(s, x + 0.65, 4.65, 2.3, 0.5, [{"t": a, "size": 14, "bold": True, "font": TITLE_FONT}], anchor=MSO_ANCHOR.MIDDLE); tb(s, x + 0.15, 5.25, 2.8, 1.75, [{"t": t, "size": 13.3, "bullet": "•", "space_before": 4} for t in it])
    notes(s, "Everything is open source and runs on a free server. It needs about 200 megabytes of memory. For a new engine we add a data file, the program stays the same.")


def s_limits(prs):
    s = blank(prs); title(s, "Limits and Next Steps", "What is still missing, and what we want to do about it")
    for x, pal, h, it, ic in [(0.35, "pink", "Limits today", C.LIMITS, "warn"), (6.78, "green", "Next steps", C.NEXT, "flag")]:
        box(s, x, 1.5, 6.2, 5.55, "", pal=pal, radius=0.04); icon(s, x + 0.12, 1.65, ic, size=26, w=0.6, h=0.55)
        tb(s, x + 0.78, 1.65, 5.3, 0.55, [{"t": h, "size": 19, "bold": True, "font": TITLE_FONT}], anchor=MSO_ANCHOR.MIDDLE); tb(s, x + 0.2, 2.35, 5.8, 4.6, [{"t": t, "size": 21, "bullet": "\u2022", "space_before": 18} for t in it])
    notes(s, "We say our limits openly. The most important one: no real UAV engine is connected yet. The first thing we need is healthy flights of one real engine, so that the twin can learn it.")


def s_concl(prs, m):
    s = blank(prs); title(s, "Conclusion", "What we learned from the papers, and what we built together")
    for i, (h, ic, pal, txt) in enumerate(C.END):
        y = 1.48 + i * 1.14; box(s, 0.35, y, 12.63, 1.02, "", pal="white", lw=1.0, radius=0.04); box(s, 0.35, y, 3.15, 1.02, "", pal=pal, lw=1.0, radius=0.04)
        icon(s, 0.45, y + 0.21, ic, size=24, w=0.6, h=0.6); tb(s, 1.08, y, 2.38, 1.02, [{"t": h, "size": 15.5, "bold": True, "font": TITLE_FONT}], anchor=MSO_ANCHOR.MIDDLE)
        tb(s, 3.65, y, 9.25, 1.02, [{"t": txt, "size": 16}], anchor=MSO_ANCHOR.MIDDLE)
    notes(s, " ".join(r[3] for r in C.END) + "\n\nHand over to the next speaker: " + m["hand"])


def s_refs(prs, ids, per=8):
    for c in range(0, len(ids), per):
        s = blank(prs); title(s, "References" if c == 0 else "References (continued)"); paras = []
        for j, i in enumerate(ids[c:c + per]):
            runs = [("[%d]  " % (c + j + 1), {"bold": True})]
            for q, part in enumerate(re_split(C.ieee(i))):
                runs.append((part, {"italic": bool(q % 2)}))
            paras.append({"runs": runs, "size": 11.8 if per < 10 else 10.4, "space_after": 6 if per < 10 else 4})
        tb(s, 0.55, 1.2, 12.3, 6.1, paras)
        notes(s, "Numbers follow the order in this presentation. The survey paper has its own numbering.")


def re_split(t):
    import re
    return re.split(r"</?i>", t)


def new():
    prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5); return prs


def script(m):
    """Speaker notes for the 26 slides of one deck, in order."""
    fill = lambda k: N.COMMON[k][0].format(name=m["name"], part=m["short"].replace("Digital Twin and Fly-Inspired AI", "the digital twin and the fly-inspired AI").replace("Anomaly Detection", "anomaly detection").replace("Fault Diagnosis and AI Assistant", "fault diagnosis and the AI assistant").replace("Remaining Life and Decision", "remaining life and the decision"))
    out = [fill(k) for k in N.ORDER[0]]
    out += ["\n\n".join("%s: %s" % (h.split(" (")[0].upper(), x) for h, x in zip(N.PARTS, N.PAPER[k])) for k in m["papers"]]
    for k in N.ORDER[1]:
        x = N.PART[m["key"]][0] if k == "part" else fill(k)
        if k == "also":
            x += " " + " ".join("%s. %s What we took: %s" % (a, w, q) for _, a, w, q in ALSO[m["key"]])
        if k == "concl":
            x += "\n\nIF YOU HAND OVER TO THE NEXT SPEAKER: " + m["hand"]
        out.append(x)
    assert len(out) == 26
    return out


def member(m):
    prs = new(); s_title(prs, m)
    s_index(prs, ["The Problem and Our Idea", "Team and Division of Work", "Literature Survey: Five Papers", "Comparison and Further Papers", "Problem Statement and Objectives", "How We Built It", "System Architecture", "My Part and an Example", "Results, Feasibility and Limits", "Conclusion and References"],
            "I start with the problem and our team, then my five papers, and then what we built.")
    s_intro(prs); s_problem(prs); s_idea(prs); s_division(prs, m); s_matrix(prs, m)
    for n, k in enumerate(m["papers"], 1): s_paper(prs, m, k, n)
    s_compare(prs, m); s_also(prs, m); s_statement(prs); s_objectives(prs); s_method(prs); s_arch(prs, m); s_part(prs, m); s_demo(prs); s_results(prs); s_feas(prs); s_limits(prs); s_concl(prs, m); s_refs(prs, refs_of(m))
    for s, text in zip(prs.slides, script(m)):
        notes(s, text)
    nm = m["name"].replace(" ", "_"); p = os.path.join(OUT, nm, "Seminar_Presentation_%s.pptx" % nm); prs.save(p); print(p, len(prs.slides))


def diagrams():
    prs = new()
    s = blank(prs); title(s, "System Architecture", "ANUMAAN engine health and mission loop, as it runs today", y=0.06); arch(s)
    s = blank(prs); title(s, "How We Built It", "From reading papers to a running system"); method(s)
    s = blank(prs); title(s, "Division of Work", "Each of us covers one step, from the sensor reading to the decision"); division(s)
    prs.save(os.path.join(OUT, "Shared", "diagrams", "ANUMAAN_Shared_Diagrams.pptx"))


if __name__ == "__main__":
    diagrams(); which = sys.argv[1:]
    for m in C.MEMBERS:
        if not which or m["key"] in which: member(m)
