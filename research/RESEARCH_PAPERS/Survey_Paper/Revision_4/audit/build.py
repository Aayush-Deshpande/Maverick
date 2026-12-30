# -*- coding: utf-8 -*-
"""Survey version 4 in the two-column IEEE style. python build.py"""
import json, re, html, collections
from pathlib import Path
from docx import Document
from docx.shared import Pt, Mm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from studies import S, KEY
import figs
A = Path(__file__).resolve().parent; O = A.parent; TITLE = "Digital-Twin-Enabled AI for UAV Engine Health Monitoring: A Survey of Fault Detection, Diagnosis, Prognostics and Intelligent Maintenance"
P = json.load(open(A.parents[1] / "Search_2026-12-30/picks.json", encoding="utf-8")); md = open(A.parents[1] / "Revision_3/ANUMAAN_Survey_Paper_v3.md", encoding="utf-8").read(); V3 = {"v" + a: b.strip() for a, b in re.findall(r"\[(\d+)\] (.+?)\n", md[md.index("## References"):] + "\n")}
def ref(k):
    if k in V3: return V3[k]
    p = P[KEY[k]]; ini = lambda g: " ".join("-".join(z[0] + "." for z in w.split("-") if z) for w in re.sub(r"\.", ". ", g).split() if w); fix = {"FU": "Fu"}
    au = [(ini(g) + " " + (f.title() if f.isupper() and len(f) > 1 else f)).strip() for g, f in p["authors"]]
    if k == "ChenR": au = ["J. Chen", "R. B. Randall"]
    if k == "Baoan": au = ["B. Li", "Z. Liu", "X. Li"]
    au = ", ".join(au) if len(au) <= 6 else au[0] + " et al."
    ven = html.unescape(p["venue"]); vol = p["volume"]; pg = p["page"] or p["article"]; yr = {"Kob07": 2007}.get(k, p["year"]); bits = [ven]
    if k in ("Kob03", "Zacc"): bits = ["Proceedings of ASME Turbo Expo %d" % yr]; vol = None
    if vol and not (k == "Lee95"): bits.append("vol. " + str(vol))
    if p["issue"]: bits.append("no. " + str(p["issue"]))
    if pg: bits.append(("pp. " if "-" in str(pg) and k not in ("Zacc", "Baoan") else "Art. ") + str(pg)) if k != "Baoan" else bits.append("pp. 4-813-4-817")
    return "%s, “%s”, %s, %d. https://doi.org/%s" % (au, re.sub(r"[‐‑]", "-", html.unescape(re.sub(r"<[^>]+>", "", p["title"]))), ", ".join(bits), yr, KEY[k])
def short(k):
    r = ref(k); a = r[:r.index("“")].rstrip(", "); n = [re.sub(r"^((?:\w\.[- ]?)+)", "", x).strip() for x in a.replace(" et al.", "").split(", ")]
    n = [x for x in n if x]
    return n[0] + (" et al." if "et al" in a or len(n) > 2 else " and " + n[1] if len(n) == 2 else "")
body = open(A / "body.txt", encoding="utf-8").read(); order = []
CITE = r"\[(v\d+|[A-Z][A-Za-z0-9]+)\]"
def num(k):
    if k not in order: order.append(k)
    return order.index(k) + 1
T1 = [["Survey", "Year", "Subject", "Piston engine", "UAV", "Digital twin", "Diagnosis", "Life", "LLM"]] + [[f"{n} [{k}]", y, s] + ["Yes" if x == "1" else "Part" if x == "p" else "No" for x in f] for n, k, y, s, f in [
 ("Tumer and Bajwa", "Tumer", "1999", "Health monitoring of aircraft engines", "000100"), ("Jardine et al.", "Jardine", "2006", "Condition-based maintenance of machines", "000110"), ("Tahan et al.", "Tahan", "2017", "Performance monitoring of gas turbines", "000110"), ("Fentaye et al.", "Fen19", "2019", "Gas path diagnostics", "000100"),
 ("Yang et al.", "v2", "2024", "Anomalies in UAV flight data", "010000"), ("Hedayati et al.", "v4", "2024", "Faults of satellites and UAVs", "010110"), ("Youssef et al.", "Youssef", "2024", "Diagnosis of ship diesel engines", "100100"), ("Di Maggio", "v7", "2025", "AI agents for maintenance", "00000" + "1"),
 ("Nie et al.", "v6", "2026", "From machine learning to language models", "000101"), ("Mehdipour et al.", "v5", "2026", "Twins and AI for aviation maintenance", "00100p"), ("Wang et al.", "v3", "2026", "Flight data of general aviation", "p000" + "p0")]] + [["This survey", "2026", "Complete path for UAV engines", "Yes", "Yes", "Yes", "Yes", "Yes", "Yes"]]
T2 = [["Step", "Rule"], ["Include", "Journal or conference paper with a DOI; monitoring, detection, diagnosis or prognosis of an engine, aircraft or UAV; AI method, data set or model that such a method needs"], ["Exclude", "Retracted papers; pumps, batteries, wind turbines, railways, structures without a twin; design or control without monitoring; no readable abstract"], ["Other fields", "Only if the study examines a question that is open for engines, such as unknown faults, waiting time or checks of LLM statements"], ["Language", "English"]]
T8 = [["Method group", "Main tasks", "Strengths", "Weaknesses", "Suitable when"],
 ["Physical model, Kalman filter", "Expected value, sensor faults", "Transparent, no fault data needed", "Needs engine model, modeling errors", "Engine data are known, few recordings exist"], ["Hybrid and learned twin", "Expected value, fault data", "Follows the individual engine", "Must be tested on unseen flights", "Healthy flights of the engine exist"],
 ["Classical machine learning", "Detection, diagnosis", "Little data, fast, simple to check", "Features chosen by hand", "Small data sets, on-board use, baseline"], ["Autoencoder, forecasting", "Detection", "Learns from healthy data only", "Can miss copied or slow faults", "Many healthy flights exist"],
 ["CNN, LSTM, Transformer", "Diagnosis, life", "Uses signal shape and history", "Many labels, weak on new engines", "Large labeled or simulated data sets"], ["Graph network", "Detection, life", "Uses relations between sensors", "Structure must be chosen", "Many related sensors"],
 ["Transfer, simulation to real", "Diagnosis", "Works with few real faults", "Loss on the real engine must be measured", "Faults can be simulated"], ["Bayesian, conformal", "Diagnosis, uncertainty", "Probabilities, intervals, unknown class", "Depends on priors and similar conditions", "A decision needs a stated confidence"], ["LLM with RAG and tools", "Assistance", "Access to manuals, readable reports", "False statements with correct numbers", "Results come from other verified methods"]]
T9 = [["Stage", "What to report", "Control", "Passed to the next stage"], ["Telemetry", "Sampling, delays, missing values", "Removed channel, delayed message", "Values marked as measured, estimated or missing"], ["Reference model", "Covered conditions, error on unseen flights", "Complete flight or engine held out", "Residual with uncertainty"], ["Detection", "False alarms per healthy hour, delay, waiting time", "Simple detector at the same alarm rate", "Start time and channels involved"], ["Diagnosis", "Fault list, origin of the labels, confidence", "Unknown fault, strongest channel removed", "Ranked causes including unknown"], ["Life prediction", "Definition of the end, unit, load, interval", "Constant guess, result per engine", "Hours under the planned load, lower bound"], ["Assistance", "Sources, tools used, share of false statements", "Outdated data, answer without LLM", "Statement linked to sensor, time and source"]]
CAP = {"TAB1": "Comparison with Existing Surveys", "TAB2": "Selection Rules", "TABA": "Reference Models and Digital Twins", "TABB": "Anomaly Detection", "TABC": "Fault Diagnosis", "TABD": "Remaining Useful Life", "TABE": "Intelligent Assistance", "TAB8": "Method Groups Compared", "TAB9": "Proposed Reporting Checklist"}
ON = {"P": "Aviation piston engine", "C": "Combustion engine", "T": "Gas turbine, real", "S": "Gas turbine, simulated", "U": "UAV or aircraft", "O": "Other field"}
FC = {"3": "Selection of the sources", "1": "Development of engine health monitoring, with sources of this survey", "4": "Taxonomy of the reviewed methods", "2": "Records on engine and aircraft health per year in our search (1,489 records in total, years before 2005 not shown)", "5": "Number of application studies by monitoring task and origin of the data", "6": "Results of the same approach under an easier and a stricter test. The scores have different meanings and can only be compared within a row"}
# numbering in order of appearance, tables included
for l in body.splitlines():
    if l.startswith("@TAB"):
        k = l[1:].strip()
        if k == "TAB1": [num(re.search(CITE, r[0])[1]) for r in T1[1:-1]]
        elif k in ("TABA", "TABB", "TABC", "TABD", "TABE"): [num(s[0]) for s in S if s[1] == k[3]]
    elif not l.startswith("@KEY"): [num(m[1]) for m in re.finditer(CITE, l)]
N = {k: i for i, k in enumerate(order, 1)}; cite = lambda t: re.sub(r"(\d) %", "\\1\u00a0%", re.sub(CITE, lambda m: "[%d]" % N[m[1]], t))
figs.flow(); figs.tax(); figs.timeline(); figs.years(); figs.evidence(); figs.hard(N)
# ------------------------------------------------------------------ document
d = Document(); FONT = "Times New Roman"
def sty(n, size, bold=False, ital=False, al=AL.JUSTIFY, before=0, after=0, line=1.0, keep=False, ind=0):
    s = d.styles[n] if n in [x.name for x in d.styles] else d.styles.add_style(n, 1); f = s.font; f.name = FONT; f.size = Pt(size); f.bold = bold; f.italic = ital; f.color.rgb = RGBColor(0, 0, 0); rf = s.element.get_or_add_rPr().get_or_add_rFonts()
    for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"): rf.attrib.pop(qn("w:" + a), None)
    rf.set(qn("w:eastAsia"), FONT); p = s.paragraph_format; p.alignment = al; p.space_before, p.space_after, p.line_spacing, p.keep_with_next, p.first_line_indent = Pt(before), Pt(after), line, keep, Mm(ind); return s
sty("Normal", 10, after=0, ind=3.5); sty("First", 10); sty("Title", 24, al=AL.CENTER, after=8); sty("Heading 1", 10, al=AL.CENTER, before=9, after=4, keep=True); sty("Heading 2", 10, ital=True, al=AL.LEFT, before=6, after=3, keep=True); sty("Abs", 9, True, after=5); sty("Center", 10, al=AL.CENTER)
sty("TabCap", 8, al=AL.CENTER, before=6, after=3, keep=True); sty("FigCap", 8, before=2, after=7); sty("Cell", 8, al=AL.LEFT, before=.5, after=.5); sty("Ref", 8, al=AL.LEFT, after=.6); sty("Item", 10, after=1); sty("Eq", 10, ital=True, al=AL.CENTER, before=4, after=4)
for b in d.styles["Title"].element.pPr.findall(qn("w:pBdr")): d.styles["Title"].element.pPr.remove(b)
def page(s): s.page_width, s.page_height = Mm(210), Mm(297); s.top_margin = Mm(19); s.bottom_margin = Mm(20); s.left_margin = s.right_margin = Mm(14.3); s.footer_distance = Mm(9)
cur = 1
def cols(n):
    global cur
    if cur == n: return
    pr = d.sections[-1]._sectPr; c = pr.find(qn("w:cols")); c.set(qn("w:num"), str(cur)); c.set(qn("w:space"), "340"); s = d.add_section(WD_SECTION.CONTINUOUS); page(s); cur = n
    c = s._sectPr.find(qn("w:cols")); c.set(qn("w:num"), str(n)); c.set(qn("w:space"), "340")
page(d.sections[0]); fp = d.sections[0].footer.paragraphs[0]; fp.style = "Center"; fp.paragraph_format.first_line_indent = 0; e = OxmlElement("w:fldSimple"); e.set(qn("w:instr"), "PAGE"); fp._p.append(e)
def hyper(p, text, anchor=None, url=None, italic=False):
    h = OxmlElement("w:hyperlink")
    if anchor: h.set(qn("w:anchor"), anchor)
    else: h.set(qn("r:id"), d.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True))
    r = p.add_run(text); r.italic = italic; h.append(r._r); p._p.append(h); return r
def rich(p, t, bold=None):
    """text with [n] linked to entry n of the reference list"""
    for x in re.split(r"(\[\d+\])", t):
        if re.fullmatch(r"\[\d+\]", x): hyper(p, x, anchor="ref" + x[1:-1]).bold = bold
        elif x: p.add_run(x).bold = bold
    return p
def para(t, st="Normal"): return rich(d.add_paragraph(style=st), cite(t))
def caps(q, t):
    for i, w in enumerate(t.split(" ")): r = q.add_run((" " if i else "") + w); r.font.small_caps = True
def edge(c, **k):
    pr = c._tc.get_or_add_tcPr(); b = OxmlElement("w:tcBorders")
    for s in ("top", "bottom"):
        if s in k: x = OxmlElement("w:" + s); x.set(qn("w:val"), "single"); x.set(qn("w:sz"), str(k[s])); x.set(qn("w:color"), "000000" if k[s] > 3 else "BBBBBB"); b.append(x)
    pr.append(b)
LEG = {x: "" for x in ("TABA", "TABB", "TABC", "TABD")}
ROM = "I II III IV V VI VII VIII IX X XI XII".split(); nt = 0; nh = [0, 0]
def table(cap, rows, w, bold0=False, groups=False):
    global nt
    nt += 1; q = d.add_paragraph(style="TabCap"); q.paragraph_format.first_line_indent = 0; q.add_run("TABLE %s\n" % ROM[nt - 1]); caps(q, cap); t = d.add_table(rows=0, cols=len(rows[0])); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for j, r in enumerate(rows):
        row = t.add_row(); pr = row._tr.get_or_add_trPr(); pr.append(OxmlElement("w:cantSplit"))
        if j == 0: pr.append(OxmlElement("w:tblHeader"))
        for k, v in enumerate(r):
            c = row.cells[k]; c.width = Mm(w[k]); edge(c, **({"top": 8, "bottom": 5} if j == 0 else {"bottom": 8} if j == len(rows) - 1 else {"bottom": 2})); p = c.paragraphs[0]; p.style = "Cell"; p.paragraph_format.first_line_indent = 0; p.paragraph_format.keep_with_next = j < len(rows) - 1 and (len(rows) < 13 or j == 0); rich(p, cite(v), bold=True if j == 0 or (bold0 and k == 0) else None)
    g = d.add_paragraph(style="First"); g.paragraph_format.line_spacing = Pt(6)
def note(t):
    e = d.paragraphs[-1]; e.style = "Cell"; e.paragraph_format.first_line_indent = 0; e.paragraph_format.line_spacing = 1.0; e.paragraph_format.space_after = Pt(8); e.paragraph_format.space_before = Pt(2); e.add_run(t).italic = True
def study(g):
    r = [["Study", "Type", "Data", "Method", "Reported result", "Limitation"]]
    for s in S:
        if s[1] == g: r.append(["%s [%s]%s" % (short(s[0]), s[0], "" if s[0][0] == "v" and s[0][1].isdigit() else " †"), s[2], s[4], s[5], s[6], s[7]])
    return r
def fig(n, wide):
    q = d.add_paragraph(style="Center"); q.paragraph_format.first_line_indent = 0; q.paragraph_format.keep_with_next = True; q.paragraph_format.space_before = Pt(5); q.add_run().add_picture(str(O / "FIGURES" / f"Fig{n}.png"), width=Mm(180 if wide else 87)); c = d.add_paragraph("Fig. %s. %s." % (n, FC[n]), "FigCap"); c.paragraph_format.first_line_indent = 0; c.alignment = AL.CENTER if wide else AL.JUSTIFY
d.add_paragraph(TITLE, "Title"); q = d.add_paragraph("Aayush Deshpande, Prasad Bhalerao, Krushna Bade and Suyash Deshmukh", "Center"); q.runs[0].font.size = Pt(11)
for t in ("Department of Computer Science and Business Systems", "JSPM’s Rajarshi Shahu College of Engineering, Tathawade, Pune, India"): q = d.add_paragraph(style="Center"); q.add_run(t).italic = True
q.paragraph_format.space_after = Pt(10); first = True; mdout = ["# " + TITLE]
for l in body.splitlines():
    if not l.strip(): continue
    if l.startswith("@ABS"): cols(2); q = d.add_paragraph(style="Abs"); q.add_run("Abstract: ").italic = True; q.add_run(l[5:]); mdout.append("**Abstract:** " + l[5:])
    elif l.startswith("@KEY"): q = d.add_paragraph(style="Abs"); q.add_run("Index Terms: ").italic = True; q.add_run(l[5:] + ".")
    elif l.startswith("# "): nh[0] += 1; nh[1] = 0; q = d.add_heading(level=1); caps(q, "%s. %s" % (ROM[nh[0] - 1], l[2:])); first = True; mdout.append("## %s. %s" % (ROM[nh[0] - 1], l[2:]))
    elif l.startswith("## "): nh[1] += 1; d.add_heading("%s. %s" % ("ABCDEFGHIJ"[nh[1] - 1], l[3:]), 2); mdout.append("### " + l[3:])
    elif l.startswith("- "): q = para("•\t" + l[2:], "Item"); q.paragraph_format.left_indent = Mm(6); q.paragraph_format.first_line_indent = Mm(-3); q.paragraph_format.tab_stops.add_tab_stop(Mm(6)); mdout.append(cite(l))
    elif l.startswith("@EQ"): q = d.add_paragraph(style="Eq"); q.paragraph_format.first_line_indent = 0; q.add_run(l[5:]); r = q.add_run("     (%s)" % l[3]); r.italic = False
    elif l.startswith("@FIG"): n = l[4]; w = n in "14"; cols(1 if w else 2); fig(n, w); cols(2)
    elif l.startswith("@TAB"):
        k = l[1:].strip(); wide = k != "TAB2"; cols(1 if wide else 2)
        if k == "TAB1": table(CAP[k], T1, [32, 11, 56, 15, 12, 15, 17, 10, 12])
        elif k == "TAB2": table(CAP[k], T2, [16, 71], True)
        elif k == "TAB8": table(CAP[k], T8, [33, 30, 38, 40, 40], True)
        elif k == "TAB9": table(CAP[k], T9, [25, 54, 50, 52], True)
        else: table(CAP[k] + LEG.get(k, ""), study(k[3]), [30, 10, 35, 37, 41, 28])
        if k in ("TABA", "TABB", "TABC", "TABD", "TABE"): note("Type of data. P: aviation piston engine, C: other combustion engine, T: gas turbine, real data, S: simulated gas turbine, U: UAV or aircraft, O: other field." + (" † Read as abstract." if k != "TABE" else ""))
        cols(2)
    else: para(l); mdout.append(cite(l))
d.add_heading(level=1); caps(d.paragraphs[-1], "Declarations")
para("Data availability: the search queries, all records, the screening rules and the study table are supplied as supplementary files. Use of AI tools: AI tools supported the literature search, the screening, the drafting of the text and the figures. The authors are responsible for the content. Funding and conflicts of interest: to be completed by the authors before submission.")
d.add_heading(level=1); caps(d.paragraphs[-1], "References")
import ieee
for i, k in enumerate(order, 1):
    p = d.add_paragraph("[%d]\t" % i, "Ref"); p.paragraph_format.left_indent = Mm(7.6); p.paragraph_format.first_line_indent = Mm(-7.6); p.paragraph_format.tab_stops.add_tab_stop(Mm(7.6)); L = ieee.ref(re.search(r"https?://\S+$", ref(k))[0])
    b1, b2 = OxmlElement("w:bookmarkStart"), OxmlElement("w:bookmarkEnd"); b1.set(qn("w:id"), str(i)); b1.set(qn("w:name"), "ref%d" % i); b2.set(qn("w:id"), str(i)); p._p.insert(1, b1); p._p.append(b2); u = re.search(r"https?://\S+$", ref(k))[0]
    for t, it in L:
        t = re.sub(r", doi: \S+$", ".", t); m = re.match(r"(.*?)(“.+,”)(.*)$", t, re.S); a, q, z = m.groups() if m else (t, None, "")
        if a: p.add_run(a).italic = it
        if q: hyper(p, q, url=u)
        if z: p.add_run(z).italic = it
    mdout.append("[%d] %s" % (i, "".join("*%s*" % t if it else t for t, it in L)))
cols(1); d.add_paragraph(style="Cell")  # balances the two columns of the last page
d.core_properties.title = TITLE; d.core_properties.author = "Aayush Deshpande, Prasad Bhalerao, Krushna Bade, Suyash Deshmukh"; f = O / "Survey_Paper_v4.docx"; d.save(f); open(O / "Survey_Paper_v4.md", "w", encoding="utf-8").write("\n\n".join(mdout) + "\n")
assert len(order) == 103, len(order); print(len(order), "sources", len(d.tables), "tables")
import csv
with open(O / "Study_Table_v4.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh); w.writerow(["Ref", "Study", "Branch", "Data origin", "Method group", "Data", "Method", "Reported result", "Limitation", "Read as", "Source"])
    for s in S: w.writerow([N[s[0]], short(s[0]), CAP["TAB" + s[1]], ON[s[2]], *s[3:], "full text" if re.match(r"v\d", s[0]) else "abstract", "".join(t for t, _ in ieee.ref(re.search(r"https?://\S+$", ref(s[0]))[0]))])
