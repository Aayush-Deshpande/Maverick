# -*- coding: utf-8 -*-
"""Word documents: literature survey and seminar report per member, both combined documents and the synopsis.
python build_docx.py [survey|report|combined|synopsis]   then   python export_office.py docx <files>"""
import os, re, sys
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image
import ancontent as C
import anprose as X
from anpapers import ALSO, P as PAPERS
from anstory import S as STORY
from build_ppt import OUT, FIGS, SHOTS

FONT = "Times New Roman"; NAVY = "1F2A44"; DIAG = os.path.join(OUT, "Shared", "diagrams", "png")
CAPTION = {
 "p1_1": "Evolution of the digital twin of one UAV: calibration and updates in flight (Fig. 4", "p1_2": "Architecture of the diagnosis system (Fig. 1", "p1_3": "DeepONet with branch and trunk network (Fig. 8", "p1_4": "Learning loop, control policy and deployment on the reactor (Fig. 1",
 "p1_5": "Traditional Bloom filter and fly Bloom filter (Fig. 1", "p2_1": "Measured and predicted fuel flow on an unseen flight (Fig. 4", "p2_2": "Selection of interesting data on board (Fig. 1", "p2_3": "LSTM network with raw and smoothed input (Fig. 3", "p2_4": "Physics-guided graph network PG-STAG (Fig. 1",
 "p2_5": "Federated anomaly detection with a test on unseen flights (Fig. 1", "p3_1": "Example of a suspicious exhaust gas temperature (Fig. 2", "p3_2": "Faults made on purpose on the UAV engine (Fig. 9", "p3_3": "Accuracy on the real engine for the tested methods (Fig. 4", "p3_4": "HybridRAG framework for troubleshooting (Fig. 1",
 "p3_5": "Multi-agent system with fixed verification rules (Fig. 1", "p4_1": "Workflow from the data to the maintenance plan (Fig. 1", "p4_2": "Ensemble of Mamba networks with calibration of the range (Fig. 1", "p4_3": "Repair of the lost signal and life prediction in one framework (Fig. 1", "p4_4": "Test stand of the UAV engine with its sensors (Fig. 1", "p4_5": "Framework of the maintenance strategy (Fig. 1"}


class Cites:
    """{p1_1} or {L47} in a text becomes [n], numbered in the order of appearance."""
    def __init__(self, first=()): self.order = list(first)
    def n(self, k):
        if k not in self.order: self.order.append(k)
        return self.order.index(k) + 1
    def fmt(self, t): return re.sub(r"\{(p\d_\d|L\d+|ATSB)\}", lambda m: "[%d]" % self.n(m[1]), t)
    def text(self, k):
        if k == "ATSB": return "Australian Transport Safety Bureau, \"Engine failures and malfunctions in light aeroplanes 2009-2014,\" Research Report AR-2013-107, Canberra, 2016."
        return C.ieee(C.IDX[k] if k[0] == "p" else int(k[1:]))


# ------------------------------------------------------------------ helpers
def nb(t): return re.sub(r"(\d) (%|h\b|ms\b|MB\b|°C|kg/h)", "\\1\u00a0\\2", t)


def runs(par, text, size=None, bold=None, italic=None):
    """**bold** and <i>italic</i> inside a text"""
    for part in re.split(r"(\*\*.+?\*\*|<i>.+?</i>)", nb(text)):
        if not part: continue
        b, i = bold, italic
        if part.startswith("**"): part, b = part[2:-2], True
        elif part.startswith("<i>"): part, i = part[3:-4], True
        r = par.add_run(part); r.bold, r.italic = b, i
        if size: r.font.size = Pt(size)
    return par


def style(doc, name, base, size, bold=False, italic=False, align=None, before=0, after=6, line=1.15, keep=False):
    st = doc.styles[name] if name in [s.name for s in doc.styles] else doc.styles.add_style(name, 1)
    if base: st.base_style = doc.styles[base]
    f = st.font; f.name = FONT; f.size = Pt(size); f.bold = bold; f.italic = italic; f.color.rgb = RGBColor(0, 0, 0)
    rp = st.element.get_or_add_rPr(); rf = rp.find(qn("w:rFonts"))
    if rf is None: rf = OxmlElement("w:rFonts"); rp.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"): rf.set(qn(a), FONT)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    p = st.paragraph_format; p.space_before, p.space_after, p.line_spacing, p.keep_with_next = Pt(before), Pt(after), line, keep
    if align is not None: p.alignment = align
    return st


def new(margin=2.0, line=1.15, size=11.5):
    d = Document(); s = d.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(margin); s.top_margin = s.bottom_margin = Cm(max(1.8, margin - .2))
    style(d, "Normal", None, size, align=AL.JUSTIFY, line=line); style(d, "Heading 1", None, 15, True, before=16, after=8, keep=True, align=AL.LEFT)
    style(d, "Heading 2", None, 13, True, before=10, after=5, keep=True, align=AL.LEFT); style(d, "Heading 3", None, 12, True, before=8, after=3, keep=True, align=AL.LEFT)
    style(d, "FigCaption", "Normal", 10, italic=True, align=AL.CENTER, before=2, after=8); style(d, "TabCaption", "Normal", 10, True, True, align=AL.CENTER, before=8, after=4, keep=True)
    style(d, "Front", "Normal", 14, True, align=AL.CENTER, after=10, keep=True)
    for n in (1, 2):
        st = d.styles.add_style("TOC %d" % n, 1, True); st.base_style = d.styles["Normal"]; st.paragraph_format.space_after = Pt(3); st.paragraph_format.line_spacing = 1.1; st.paragraph_format.left_indent = Cm(.5 * (n - 1))
    return d


def para(d, t, **k): return runs(d.add_paragraph(), t, **k)
def center(d, t, size=12, bold=False, before=0, after=4, italic=False):
    p = d.add_paragraph(); p.alignment = AL.CENTER; p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(before), Pt(after); return runs(p, t, size, bold, italic)


def bullets(d, items, sym="\u2022"):
    for i, t in enumerate(items, 1):
        p = d.add_paragraph(); f = p.paragraph_format; f.left_indent, f.first_line_indent, f.space_after = Cm(1.0), Cm(-0.5), Pt(3)
        f.tab_stops.add_tab_stop(Cm(1.0)); runs(p, (("%d." % i) if sym == "1" else sym) + "\t" + t)


def shade(cell, color):
    e = OxmlElement("w:shd"); e.set(qn("w:val"), "clear"); e.set(qn("w:color"), "auto"); e.set(qn("w:fill"), color); cell._tc.get_or_add_tcPr().append(e)


def table(d, rows, widths, size=9.5, boldfirst=False):
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.style = "Table Grid"; t.autofit = False
    for r, row in enumerate(rows):
        stay = r < len(rows) - 1 and (len(rows) <= 9 or r == 0)  # small tables stay on one page
        tr = t.rows[r]._tr.get_or_add_trPr(); e = OxmlElement("w:cantSplit"); tr.append(e)
        if r == 0: e = OxmlElement("w:tblHeader"); tr.append(e)
        for c, v in enumerate(row):
            cell = t.cell(r, c); cell.width = Cm(widths[c]); p = cell.paragraphs[0]; p.alignment = AL.LEFT; p.paragraph_format.space_after = Pt(2); p.paragraph_format.space_before = Pt(2); p.paragraph_format.line_spacing = 1.0; p.paragraph_format.keep_with_next = stay
            runs(p, str(v), size, True if r == 0 or (boldfirst and c == 0) else None)
            if r == 0:
                shade(cell, NAVY)
                for q in p.runs: q.font.color.rgb = RGBColor(255, 255, 255)
            elif r % 2 == 0: shade(cell, "F5F7FA")
    q = d.add_paragraph(); q.paragraph_format.space_after = Pt(4); q.paragraph_format.line_spacing = .7
    return t


def figure(d, path, w, h, caption):
    im = Image.open(path); ar = im.width / im.height; w = min(w, h * ar)
    p = d.add_paragraph(); p.alignment = AL.CENTER; p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(2); p.paragraph_format.space_before = Pt(4)
    p.add_run().add_picture(path, width=Cm(w)); q = d.add_paragraph(style="FigCaption"); runs(q, caption)


def brk(d): d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
def h(d, t, l=1, new_page=False):
    p = d.add_heading(level=l); p.paragraph_format.page_break_before = new_page; runs(p, t); return p


def field(p, code, hint="Update field"):
    for typ in ("begin", None, "separate", "t", "end"):
        r = p.add_run()
        if typ is None: e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = code
        elif typ == "t": r.text = hint; continue
        else: e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), typ)
        r._r.append(e)


def footer(sec, left="Department of CSBS", first=True):
    sec.different_first_page_header_footer = first; p = sec.footer.paragraphs[0]; p.text = ""; p.alignment = AL.LEFT
    runs(p, left + "\t\t", 9.5); field(p, "PAGE", "1")
    for r in p.runs: r.font.size = Pt(9.5)


def borders(sec, kind="double"):
    e = OxmlElement("w:pgBorders"); e.set(qn("w:offsetFrom"), "page")
    for side in ("top", "left", "bottom", "right"):
        b = OxmlElement("w:" + side)
        for k, v in (("val", kind), ("sz", "6"), ("space", "24"), ("color", "000000")): b.set(qn("w:" + k), v)
        e.append(b)
    pr = sec._sectPr; ref = pr.find(qn("w:pgNumType")) or pr.find(qn("w:cols")); ref.addprevious(e) if ref is not None else pr.append(e)


def toc(d, code): p = d.add_paragraph(); p.alignment = AL.LEFT; field(p, code, "Right-click and update the field")


def references(d, ct, heading="References", new_page=True, size=10.5, gap=5):
    h(d, heading, 1, new_page)
    for i, k in enumerate(ct.order, 1):
        p = d.add_paragraph(); f = p.paragraph_format; f.left_indent, f.first_line_indent, f.space_after, f.line_spacing = Cm(1.0), Cm(-1.0), Pt(gap), 1.0; p.alignment = AL.LEFT
        f.tab_stops.add_tab_stop(Cm(1.0)); runs(p, "[%d]\t%s" % (i, ct.text(k)), size)


def lead(d, a, t): para(d, "**%s** %s" % (a, t))


# ------------------------------------------------------------------ parts
def banner(d, w=16.5):
    p = d.add_paragraph(); p.alignment = AL.CENTER; p.add_run().add_picture(os.path.join(OUT, "Shared", "rscoe_logo.png"), width=Cm(w))


def cover_survey(d, topic, who, kind="Literature Survey"):
    banner(d); center(d, "Department of CSBS", 14, True, 34, 18); center(d, kind, 14, True, 0, 10); center(d, "On", 12, after=10); center(d, topic, 15, True, 0, 26); center(d, "Submitted by", 12, after=8)
    for n, r in who: center(d, n, 13, True, 0, 0); center(d, "(%s)" % r, 11.5, True, 0, 8)
    center(d, "Under the Guidance of", 12, before=22, after=6); center(d, C.GUIDE, 13, True, 0, 24); center(d, "For Fulfillment of", 12, after=6); center(d, "Third Year Seminar (2023 Pattern)", 13, True, 0, 6); center(d, "Academic Year " + C.AY, 12); brk(d)


def paper(d, ct, k, num, fig=True):
    p, q = PAPERS[k], STORY[k]; h(d, "%s %s (%s) [%d]" % (num, p["title"], p["cite"], ct.n(k)), 2)
    para(d, "<i>%s. DOI: %s. Indexed in Scopus.</i>" % (p["venue"], p["doi"]), size=10)
    lead(d, "Problem:", p["problem"]); lead(d, "Central idea:", q["how"]); para(d, "**How it works:**").paragraph_format.keep_with_next = True; bullets(d, p["method"])
    if fig: figure(d, os.path.join(FIGS, k + ".png"), 13.5, 6.6, "%s of %s [%d], reproduced)" % (CAPTION[k], p["cite"], ct.n(k)))
    lead(d, "Evaluation setup:", p["setup"]); para(d, "**Results:**").paragraph_format.keep_with_next = True; bullets(d, p["results"])
    para(d, "**Strengths and weaknesses:**").paragraph_format.keep_with_next = True
    n = max(len(p["good"]), len(p["weak"])); g, w = p["good"] + [""] * n, p["weak"] + [""] * n
    table(d, [["Strengths", "Weaknesses"]] + [[g[i], w[i]] for i in range(n)], [7.6, 7.6], 10)
    lead(d, "Limits:", " ".join(p["limits"])); lead(d, "Relevance for ANUMAAN:", q["why"]); lead(d, "What ANUMAAN takes from this paper:", q["took"]);


def further(d, ct, m, num):
    h(d, "%s Further Papers" % num, 2); para(d, "Three more papers were used for this step.")
    for q, a, what, took in ALSO[m["key"]]:
        lead(d, "%s [%d]." % (a, ct.n("L%d" % q)), "<i>%s.</i>" % C.F.M[q]["title"].rstrip(".")); lead(d, "What it is:", what); lead(d, "What we took:", took)


def compare(d, m): table(d, C.COMPARE[m["key"]], [3.1, 3.6, 3.4, 3.6, 3.3], 9.5, True)
def division(d): table(d, [["Module", "Member", "Step", "Parts of the system"]] + [[m["module"], m["name"], m["short"], m["owns"]] for m in C.MEMBERS], [1.7, 3.4, 4.2, 7.6], 10)
def gaps(d, m): bullets(d, ["**%s.** %s" % g for g in X.GAPS[m["key"]]])


# ------------------------------------------------------------------ literature surveys
def survey(m):
    d = new(); footer(d.sections[0]); cover_survey(d, m["topic"], [(m["name"], m["prn"])]); ct = Cites(m["papers"] + ["L%d" % a[0] for a in ALSO[m["key"]]])
    h(d, "1. Introduction and Problem Statement"); [para(d, ct.fmt(t)) for t in X.BACKGROUND]; lead(d, "Problem statement:", X.PROBLEM); [para(d, t) for t in X.PROJECT]
    h(d, "2. Objectives and Scope (%s: %s)" % (m["module"], m["short"])); lead(d, "Guiding question:", "<i>%s</i>" % m["ask"]); para(d, "**Objectives of this survey:**"); bullets(d, X.OBJ[m["key"]]); lead(d, "Selection of the papers:", X.SELECTION)
    runs(d.add_paragraph(style="TabCaption"), "Table 1: Division of the literature and of the system"); division(d)
    h(d, "3. Review of the Papers"); para(d, "Each paper is described in the same order: the problem, the central idea, the method, the evaluation, strengths and weaknesses, and its use for ANUMAAN.")
    for i, k in enumerate(m["papers"], 1):
        paper(d, ct, k, "3.%d" % i)
    further(d, ct, m, "3.6")
    h(d, "4. Comparison and Synthesis"); runs(d.add_paragraph(style="TabCaption"), "Table 2: Comparison of the five papers"); compare(d, m); [para(d, ct.fmt(t)) for t in X.SYNTH[m["key"]]]
    h(d, "5. Research Gaps"); gaps(d, m)
    h(d, "6. Conclusion"); [para(d, ct.fmt(t)) for t in X.CONCL[m["key"]]]; references(d, ct); save(d, m["name"].replace(" ", "_"), "Literature_Survey_" + m["name"].replace(" ", "_"))


def combined_survey():
    d = new(); footer(d.sections[0]); cover_survey(d, C.PROJECT, [(m["name"], m["prn"]) for m in C.MEMBERS], "Combined Literature Survey of 20 Papers"); ct = Cites()
    p = d.add_paragraph(style="Front"); runs(p, "Contents"); toc(d, 'TOC \\o "1-2" \\h \\z'); h(d, "1. Introduction and Problem Statement", 1, True); [para(d, ct.fmt(t)) for t in X.BACKGROUND]; lead(d, "Problem statement:", X.PROBLEM); [para(d, t) for t in X.PROJECT]; lead(d, "Selection of the papers:", X.SELECTION)
    runs(d.add_paragraph(style="TabCaption"), "Table 1: Division of the literature and of the system"); division(d)
    for j, m in enumerate(C.MEMBERS, 2):
        h(d, "%d. %s" % (j, m["short"]), 1, True); lead(d, "Guiding question:", "<i>%s</i>" % m["ask"]); lead(d, "Reviewed by:", "%s (%s)" % (m["name"], m["prn"]))
        for i, k in enumerate(m["papers"], 1): paper(d, ct, k, "%d.%d" % (j, i))
        further(d, ct, m, "%d.6" % j); h(d, "%d.7 Comparison and Synthesis" % j, 2); runs(d.add_paragraph(style="TabCaption"), "Table %d: Comparison of the papers on %s" % (j, m["short"])); compare(d, m); [para(d, ct.fmt(t)) for t in X.SYNTH[m["key"]]]
    h(d, "6. Findings Across All 20 Papers", 1, True); bullets(d, ["**%s.** %s" % (a, ct.fmt(b)) for a, b in X.FINDINGS]); h(d, "7. Research Gaps")
    for m in C.MEMBERS: h(d, m["short"], 3); gaps(d, m)
    lead(d, "Gap of the whole chain:", C.GAP); h(d, "8. Conclusion"); [para(d, ct.fmt(t)) for t in X.TEAM_CONCL]; references(d, ct); save(d, "", "Combined_Literature_Survey_All_20_Papers")


# ------------------------------------------------------------------ reports
def cover_report(d, kind, topic, who):
    center(d, kind, 18, True, 24, 6); center(d, "ON", 13, True, 0, 14); center(d, topic, 18, True, 0, 26); center(d, "BY", 13, True, 0, 40 if len(who) == 1 else 14)
    for n, r in who: center(d, n, 14, True, 0, 0); center(d, "PRN: " + r, 12, True, 0, 10)
    center(d, "Third Year B. TECH", 14, True, 50 if len(who) == 1 else 18, 6); center(d, "ACADEMIC YEAR: " + C.AY, 12, True, 0, 6); center(d, "DEPARTMENT OF CSBS", 14, True, 0, 16)
    p = d.add_paragraph(); p.alignment = AL.CENTER; p.add_run().add_picture(os.path.join(OUT, "Shared", "assets", "logo_right.png"), width=Cm(3)); center(d, "JSPM's", 13, True, 10, 0); center(d, "RAJARSHI SHAHU COLLEGE OF ENGINEERING, TATHAWADE, PUNE 411033", 12, True)


def front(d, title, page=True): p = d.add_paragraph(style="Front"); p.paragraph_format.page_break_before = page; runs(p, title)


def signs(d):
    t = d.add_table(rows=2, cols=3); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, (a, b) in enumerate([(C.GUIDE, "Seminar Guide"), (C.HOD, "H. O. D. CSBS"), (C.DIRECTOR, "Director, R.S.C.O.E. Pune")]):
        for r, v in enumerate((a, b)):
            p = t.cell(r, c).paragraphs[0]; p.alignment = AL.CENTER; runs(p, v, 11, r == 0)


def report(kind, topic, who, abstract, kw, objectives, folder, name, ms):
    d = new(2.5, 1.4, 12); s = d.sections[0]; borders(s); footer(s); one = len(who) == 1; I, my, me = ("I", "my", "me") if one else ("We", "our", "us"); names = ", ".join("%s (PRN %s)" % w for w in who)
    ct = Cites([k for m in ms for k in m["papers"]]); tab = [0, 0]; fig = [0, 0]
    def cap(ch, t):
        if tab[0] != ch: tab[:] = [ch, 0]
        tab[1] += 1; runs(d.add_paragraph(style="TabCaption"), "Table %d.%d: %s" % (ch, tab[1], t)); return "Table %d.%d" % (ch, tab[1])
    def pic(ch, path, w, hh, t):
        if fig[0] != ch: fig[:] = [ch, 0]
        fig[1] += 1; figure(d, path, w, hh, "Figure %d.%d: %s" % (ch, fig[1], t))
    cover_report(d, kind, topic, who); front(d, "CERTIFICATE"); para(d, "This is to certify that the %s entitled \"%s\" submitted by %s is a bonafide work carried out by %s in partial fulfillment of the requirements for the award of the degree of B. Tech in CSBS during the academic year %s." % (kind.lower(), topic, names, "the student" if one else "the students", C.AY))
    center(d, "", 12, before=30); p = para(d, "Date:"); p.paragraph_format.space_after = Pt(70); signs(d)
    front(d, "Acknowledgement"); w = "express" 
    para(d, "%s express %s sincere gratitude to %s seminar guide, %s, Department of CSBS, for the guidance and constructive feedback during the preparation of this report." % (I, my, my, C.GUIDE)); para(d, "%s would like to thank %s, Head of the Department of CSBS, for the facilities and the supportive environment, and %s, Director, for the constant encouragement." % (I, C.HOD, C.DIRECTOR)); para(d, "Finally, %s grateful to the faculty members and staff of the Department of CSBS, to %s classmates and to %s for their help." % ("I am" if one else "we are", my, "my family" if one else "our families"))
    for n, r in who:
        for t, b in ((n, True), (r, False)): p = d.add_paragraph(); p.alignment = AL.RIGHT; p.paragraph_format.space_after = Pt(0); runs(p, t, 12, b)
    front(d, "Abstract"); para(d, abstract); lead(d, "Keywords:", kw); front(d, "INDEX"); toc(d, 'TOC \\o "1-2" \\h \\z'); front(d, "LIST OF FIGURES"); toc(d, 'TOC \\h \\z \\t "FigCaption,1"'); front(d, "LIST OF TABLES", False); toc(d, 'TOC \\h \\z \\t "TabCaption,1"')
    # 1
    h(d, "CHAPTER 1: INTRODUCTION", 1, True); h(d, "1.1 Overview of the Topic", 2); [para(d, ct.fmt(t)) for t in X.BACKGROUND]; h(d, "1.2 Problem Statement", 2); para(d, X.PROBLEM); h(d, "1.3 The Project ANUMAAN", 2); [para(d, t) for t in X.PROJECT]
    if one: para(d, "%s The question is: <i>%s</i>" % (X.FOCUS[ms[0]["key"]], ms[0]["ask"]))
    h(d, "1.4 Objectives", 2); bullets(d, objectives); cap(1, "Division of the Work"); division(d)
    # 2
    h(d, "CHAPTER 2: LITERATURE REVIEW", 1, True); para(d, X.SELECTION + " The complete literature survey of the project is our paper <i>%s</i>." % C.SURVEY)
    for j, m in enumerate(ms):
        if not one: h(d, "2.%d %s" % (j + 1, m["short"]), 2)
        cap(2, "Summary of the Literature" + ("" if one else " on " + m["short"])); table(d, [["Sr. No", "Authors and year", "Research focus", "Key findings", "Limits"]] + [[str(i), "%s [%d]" % (PAPERS[k]["cite"], ct.n(k)), PAPERS[k]["problem"], PAPERS[k]["results"][0], PAPERS[k]["limits"][0]] for i, k in enumerate(m["papers"], 1)], [1.1, 2.9, 4.6, 4.4, 3.2], 9.5)
        if one: h(d, "2.1 Synthesis of the Reviewed Work", 2)
        [para(d, ct.fmt(t)) for t in X.SYNTH[m["key"]]]
        para(d, "Three further papers were used: " + " ".join("%s [%d]: %s" % (a, ct.n("L%d" % q), w) for q, a, w, _ in ALSO[m["key"]]))
    h(d, "2.%d Research Gap" % (2 if one else 5), 2)
    if one: gaps(d, ms[0])
    else: bullets(d, ["**%s.** %s" % (a, ct.fmt(b)) for a, b in X.FINDINGS])
    lead(d, "Gap of the whole chain:", C.GAP)
    # 3
    h(d, "CHAPTER 3: TECHNOLOGY AND SYSTEM DESIGN", 1, True); h(d, "3.1 Basic Concepts", 2); conc = X.CONCEPTS[ms[0]["key"]] if one else [c for m in ms for c in X.CONCEPTS[m["key"]][:5]]; cap(3, "Concepts and Definitions"); table(d, [["Concept", "Definition"]] + [list(c) for c in conc], [4.6, 11.2], 10, True)
    h(d, "3.2 System Architecture", 2); para(d, "Figure 3.1 shows the system as it runs today. The readings come from our simulator, from recorded flights or from a live data link. Five steps run for every new set of readings, always in the same order. The server sends one state message to all screens 20 times per second."); pic(3, os.path.join(DIAG, "System_Architecture.png"), 15.8, 10, "System architecture of ANUMAAN")
    h(d, "3.3 Key Features", 2); cap(3, "Key Features of ANUMAAN"); table(d, [["Feature", "Description"]] + [list(f) for f in X.FEATURES], [4.6, 11.2], 10, True); h(d, "3.4 Components and Data Flow", 2); cap(3, "Components, Data Flow and Basis in the Literature"); table(d, [["Component", "Input", "Output", "Literature"]] + [[a, b, c, ct.fmt(e)] for a, b, c, e in X.COMPONENTS], [3.8, 4.4, 5.0, 2.6], 9.5, True)
    for j, m in enumerate(ms):
        t, ps = X.MODULE[m["key"]]; h(d, "3.%d %s" % (5 + j, t), 2)
        for x in ps:
            a, b = ct.fmt(x).split(". ", 1); lead(d, a + ".", b)
        shot, c = {"aayush": ("5_3d_engine", "3D twin with the parts affected by a coolant loss (simulated engine)"), "prasad": ("2_detector_and_cause", "Detector scores and ranked cause during a coolant loss (simulated engine)"), "krushna": ("1_status_and_assistant", "Status and answer of the assistant during a coolant loss (simulated engine)"), "suyash": ("4a_time_left", "Time to the limit, remaining life and mission outlook after a coolant loss (simulated engine)")}[m["key"]]
        pic(3, os.path.join(SHOTS, shot + ".png"), 12.5 if one else 11.5, 7 if one else 6.3, c)
    k = 5 + len(ms); h(d, "3.%d Evaluation" % k, 2); para(d, "%s gives the main results. The last column states where each result comes from. A result of the simulator is not a result of a flight." % ("Table 3.%d" % (tab[1] + 1))); cap(3, "Results of ANUMAAN"); table(d, X.EVAL, [5.4, 6.4, 4.0], 10)
    # 4-7
    h(d, "CHAPTER 4: APPLICATIONS AND USE CASES", 1, True); h(d, "4.1 Applications", 2); bullets(d, X.APPLICATIONS); h(d, "4.2 Use Cases", 2); [lead(d, a + ".", b) for a, b in X.USE_CASES]; para(d, "These use cases were run with simulated engines."); h(d, "4.3 Benefits", 2); bullets(d, X.BENEFITS)
    h(d, "CHAPTER 5: ADVANTAGES AND LIMITATIONS", 1, True); h(d, "5.1 Advantages and Limitations", 2); cap(5, "Advantages and Limitations"); table(d, [["Advantages", "Limitations"]] + [[a, b] for a, b in zip(X.ADV, X.LIM)], [7.9, 7.9], 10); h(d, "5.2 Challenges", 2); bullets(d, X.CHAL)
    h(d, "CHAPTER 6: FUTURE SCOPE"); para(d, "The following steps are planned, in this order."); cap(6, "Planned Steps"); table(d, [["Step", "Content"]] + [[a, ct.fmt(b)] for a, b in X.FUTURE], [4.2, 11.6], 10, True)
    h(d, "CHAPTER 7: CONCLUSION", 1, True); [para(d, ct.fmt(t)) for t in (X.CONCL[ms[0]["key"]] if one else X.TEAM_CONCL)]; references(d, ct, "REFERENCES"); save(d, folder, name)


def member_report(m): nm = m["name"].replace(" ", "_"); report("SEMINAR REPORT", m["topic"], [(m["name"], m["prn"])], X.ABSTRACT[m["key"]], X.KEYWORDS[m["key"]], X.OBJ[m["key"]], nm, "Seminar_Report_" + nm, [m])
def team_report(): report("PROJECT REPORT", C.PROJECT, [(m["name"], m["prn"]) for m in C.MEMBERS], X.TEAM_ABSTRACT, "digital twin, anomaly detection, fault diagnosis, remaining useful life, UAV piston engine", ["%s. %s" % (a, b) for a, b, _ in C.OBJECTIVES], "", "Combined_Project_Report_All_20_Papers", C.MEMBERS)


# ------------------------------------------------------------------ synopsis
def synopsis(kind="seminar"):
    eis = kind == "eis"; what = "Engineering Innovation & Society-I" if eis else "Third Year Seminar (2023 Pattern)"
    d = new(2.0, 1.25, 11.5); s = d.sections[0]; borders(s, "single"); footer(s, "Department of Computer Science and Business Systems"); ct = Cites([k for m in C.MEMBERS for k in m["papers"]])
    p = s.header.paragraphs[0]; runs(p, ("EIS-I Project " if eis else "Third Year Seminar ") + C.AY, 9.5); banner(d); center(d, "Department of Computer Science and Business Systems", 14, True, 20, 12); center(d, "Synopsis", 15, True); center(d, "On", 12, True, 0, 8); center(d, C.PROJECT, 15, True, 0, 18); center(d, "Submitted by", 12, True, 0, 6)
    for m in C.MEMBERS: center(d, "%s (%s)" % (m["name"], m["prn"]), 12.5, True, 0, 3)
    center(d, "Under the Guidance of", 12, True, 18, 4); center(d, C.GUIDE, 13, True, 0, 16); center(d, "For Fulfillment of", 12, True, 0, 4); center(d, what, 13, True); center(d, "Academic Year " + C.AY + (", Semester VI" if eis else ""), 12, True)
    front(d, "Contents"); toc(d, 'TOC \\o "1-2" \\h \\z'); h(d, "Abstract", 1, True); para(d, X.TEAM_ABSTRACT.replace("This report", "This synopsis")); h(d, "Chapter 1: Introduction", 1, True)
    for t, ps in zip(("1.1 Initial Situation", "1.2 Motivation", "1.3 Limits of Present Monitoring", "1.4 Research Gap"), X.BACKGROUND): h(d, t, 2); para(d, ct.fmt(ps))
    h(d, "1.5 The Proposed System: ANUMAAN", 2); [para(d, t) for t in X.PROJECT]
    h(d, "Chapter 2: Literature Review", 1, True); para(d, X.SELECTION.replace("For this seminar", "For this project") if eis else X.SELECTION); runs(d.add_paragraph(style="TabCaption"), "Table 1: Literature review")
    table(d, [["Authors", "Title and journal", "Method", "Limitation"]] + [["%s [%d]" % (PAPERS[k]["cite"], ct.n(k)), "%s <i>(%s)</i>" % (PAPERS[k]["title"], PAPERS[k]["journal"]), PAPERS[k]["method"][0], PAPERS[k]["limits"][0]] for m in C.MEMBERS for k in m["papers"]], [3.0, 5.4, 5.2, 3.4], 9)
    h(d, "2.1 Problem Statement", 2); para(d, X.PROBLEM); h(d, "2.2 Summary of the Literature Review", 2); bullets(d, ["**%s.** %s" % (a, ct.fmt(b)) for a, b in X.FINDINGS]); para(d, C.GAP); h(d, "2.3 Objectives of the Work", 2); bullets(d, ["**%s.** %s" % (a, b) for a, b, _ in C.OBJECTIVES], "1")
    h(d, "Chapter 3: System Architecture", 1, True); h(d, "3.1 Block Diagram", 2); figure(d, os.path.join(DIAG, "System_Architecture.png"), 16.5, 10, "Figure 1: System architecture of ANUMAAN"); h(d, "3.2 Explanation of the Block Diagram", 2)
    bullets(d, ["**%s.** Input: %s. Output: %s." % (a, b[0].lower() + b[1:], c[0].lower() + c[1:]) for a, b, c, _ in X.COMPONENTS]); h(d, "3.3 Hardware and Software", 2); table(d, X.HARDWARE, [4.0, 12.6], 10, True); h(d, "3.4 Feasibility Study", 2); bullets(d, ["**%s feasibility.** %s" % f for f in X.FEASIBILITY]); h(d, "3.5 Results So Far", 2); table(d, X.EVAL, [5.6, 6.8, 4.2], 10); h(d, "3.6 Limits and Next Steps", 2); bullets(d, X.LIM); bullets(d, ["**%s.** %s" % (a, ct.fmt(b)) for a, b in X.FUTURE], "1")
    h(d, "Chapter 4: Conclusion", 1, True); [para(d, ct.fmt(t)) for t in X.TEAM_CONCL]; references(d, ct, size=9.5, gap=2); center(d, "", 12, before=14); p = d.add_paragraph(); p.alignment = AL.RIGHT; runs(p, C.GUIDE, 12, True); p = d.add_paragraph(); p.alignment = AL.RIGHT; runs(p, "(Project Guide)"); save(d, "EIS_Submission" if eis else "Shared", "Synopsis_ANUMAAN")


def save(d, folder, name):
    p = os.path.join(OUT, folder, name + ".docx"); d.core_properties.author = "Group 1, CSBS"; d.core_properties.title = name.replace("_", " "); d.save(p); print(p)


if __name__ == "__main__":
    what = sys.argv[1:] or ["report", "combined", "synopsis"]  # the literature survey is the survey paper itself; "survey" makes a review per member
    if "survey" in what: [survey(m) for m in C.MEMBERS]; combined_survey()
    if "report" in what: [member_report(m) for m in C.MEMBERS]
    if "combined" in what: team_report()
    if "synopsis" in what: synopsis()
