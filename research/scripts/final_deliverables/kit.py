"""Drawing helpers for the seminar slides, taken from the layout system of our earlier seminar project."""
import os, sys, math, random, io
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "FINAL_DELIVERABLES")
FIGS = os.path.join(OUT, "Shared", "paper_figures")
ASSETS = os.path.join(OUT, "Shared", "assets")
SHOTS = os.path.join(OUT, "Shared", "app_screenshots")
SKETCH = False
SCALE = 1.16

def sc(sz, font):
    return round(sz * SCALE, 1) if (font in ("Cambria", "Georgia", "Calibri") and sz <= 13.5) else sz


def nb(t):
    """keep a number and its unit on one line"""
    import re
    return re.sub(r"(\d) (%|h\b|ms\b|MB\b|°C|kg/h)", "\\1\u00a0\\2", str(t))


TITLE_FONT = "Georgia"
BODY_FONT = "Cambria"
DIAG_FONT = "Calibri"

INK = RGBColor(0x1F, 0x1F, 0x1F)
GREY = RGBColor(0x5F, 0x63, 0x68)
NAVY = RGBColor(0x1F, 0x2A, 0x44)
HL = RGBColor(0xD9, 0x48, 0x0F)  # highlight (member focus)

PAL = {
    "blue": ("E8F0FB", "4A78B8"), "green": ("E6F4E8", "4E9A5B"), "yellow": ("FDF4DA", "C49A2C"),
    "pink": ("FBE6E6", "C0504D"), "purple": ("EFE8F8", "7A5BB5"), "grey": ("F3F3F3", "7F7F7F"),
    "orange": ("FDEBDD", "D9822B"), "white": ("FFFFFF", "7F7F7F"),
}

def rgb(h):
    return RGBColor.from_string(h)

# ----------------------------------------------------------------- primitives
_rand = random.Random(7)

def _sketch(shape, geom="roundRect"):
    if not SKETCH:
        return
    ln = shape.line._get_or_add_ln()
    ext_xml = (
        '<a:extLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:ext uri="{C807C97D-BFC1-408E-A445-0C87EB9F89A2}">'
        '<ask:lineSketchStyleProps xmlns:ask="http://schemas.microsoft.com/office/drawing/2018/sketchyshapes" sd="%d">'
        '<a:prstGeom prst="%s"><a:avLst/></a:prstGeom>'
        '<ask:type><ask:lineSketchCurved/></ask:type>'
        '</ask:lineSketchStyleProps></a:ext></a:extLst>' % (_rand.randint(100000000, 2000000000), geom))
    ln.append(etree.fromstring(ext_xml))


def tb(slide, x, y, w, h, paras, font=BODY_FONT, size=12, color=INK, align=PP_ALIGN.LEFT,
       anchor=MSO_ANCHOR.TOP, margin=0.04, spacing=1.0):
    """paras: list of str or dicts {t, size, bold, italic, color, bullet, align, font, runs}"""
    s = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = s.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, "margin_" + side, Inches(margin))
    first = True
    for p in paras:
        if isinstance(p, str):
            p = {"t": p}
        para = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        para.alignment = p.get("align", align)
        para.line_spacing = p.get("spacing", spacing)
        if p.get("space_before"):
            para.space_before = Pt(p["space_before"])
        if p.get("space_after") is not None:
            para.space_after = Pt(p["space_after"])
        runs = p.get("runs") or [(p.get("t", ""), {})]
        bullet = p.get("bullet")
        if bullet:
            runs = [(bullet + " ", {"color": p.get("bcolor", GREY)})] + list(runs)
        for txt, st in runs:
            r = para.add_run()
            r.text = nb(txt)
            f = r.font
            f.name = st.get("font", p.get("font", font))
            f.size = Pt(sc(st.get("size", p.get("size", size)), f.name))
            f.bold = st.get("bold", p.get("bold", False))
            f.italic = st.get("italic", p.get("italic", False))
            f.color.rgb = st.get("color", p.get("color", color))
    return s


def box(slide, x, y, w, h, text="", pal="blue", font=DIAG_FONT, size=11, bold=False, color=INK,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
        lw=1.25, dash=False, hl=False, paras=None, radius=0.12, sketch=True):
    fill, line = PAL[pal]
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            s.adjustments[0] = radius * min(1.0, 1.0 / max(w / max(h, 0.01), 0.01)) if w > h else radius
        except Exception:
            pass
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    s.line.color.rgb = HL if hl else rgb(line)
    s.line.width = Pt(3.0 if hl else lw)
    if dash:
        s.line.dash_style = 4  # dash
    s.shadow.inherit = False
    if sketch:
        _sketch(s, "roundRect" if shape == MSO_SHAPE.ROUNDED_RECTANGLE else ("ellipse" if shape == MSO_SHAPE.OVAL else "rect"))
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right"):
        setattr(tf, "margin_" + side, Inches(0.06))
    for side in ("top", "bottom"):
        setattr(tf, "margin_" + side, Inches(0.03))
    items = paras if paras is not None else [{"t": line_} for line_ in text.split("\n")]
    for i, p in enumerate(items):
        if isinstance(p, str):
            p = {"t": p}
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = p.get("align", align)
        r = para.add_run()
        r.text = nb(p.get("t", ""))
        r.font.name = p.get("font", font)
        r.font.size = Pt(sc(p.get("size", size if i == 0 else max(size - 1.5, 8)), r.font.name))
        r.font.bold = p.get("bold", bold if i == 0 else False)
        r.font.italic = p.get("italic", False)
        r.font.color.rgb = p.get("color", color)
    return s


def arrow(slide, x1, y1, x2, y2, color="555555", w=1.5, dash=False, head=True):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(w)
    if dash:
        c.line.dash_style = 4
    if head:
        ln = c.line._get_or_add_ln()
        ln.append(etree.fromstring('<a:tailEnd xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" type="triangle" w="med" len="med"/>'))
    return c


def poly_arrow(slide, pts, **kw):
    for i in range(len(pts) - 1):
        arrow(slide, *pts[i], *pts[i + 1], head=(i == len(pts) - 2), **kw)


def badge(slide, x, y, n, pal="blue", d=0.42, size=12):
    s = box(slide, x, y, d, d, str(n), pal=pal, shape=MSO_SHAPE.OVAL, font=TITLE_FONT, size=size, bold=True)
    tf = s.text_frame
    tf.word_wrap = False
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, "margin_" + side, 0)
    return s


def rule(slide, y, x1=0.45, x2=12.88, color="BFBFBF", w=1.0):
    arrow(slide, x1, y, x2, y, color=color, w=w, head=False)


def title(slide, t, sub=None, y=0.22):
    tb(slide, 0.4, y, 12.53, 0.62, [{"t": t, "size": 30, "bold": True, "font": TITLE_FONT, "align": PP_ALIGN.CENTER}])
    if sub:
        tb(slide, 0.6, y + 0.62, 12.13, 0.36, [{"t": sub, "size": 13, "italic": True, "color": GREY, "align": PP_ALIGN.CENTER}])
    rule(slide, y + (1.02 if sub else 0.8))


def picture_fit(slide, path, x, y, w, h, border=True, top=False):
    im = Image.open(path)
    iw, ih = im.size
    ar = iw / ih
    if w / h > ar:
        ph = h; pw = h * ar
    else:
        pw = w; ph = w / ar
    px = x + (w - pw) / 2
    py = y if top else y + (h - ph) / 2
    pic = slide.shapes.add_picture(path, Inches(px), Inches(py), Inches(pw), Inches(ph))
    if border:
        pic.line.color.rgb = rgb("BFBFBF")
        pic.line.width = Pt(0.75)
    return px, py, pw, ph


def table(slide, x, y, w, rows, colw, size=10, head_size=10.5, row_h=0.36, head_fill="1F2A44", zebra=True):
    nr, nc = len(rows), len(rows[0])
    gt = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    t = gt.table
    tblPr = gt._element.graphic.graphicData.tbl.tblPr
    # drop default style banding look
    tblPr.set("bandRow", "0"); tblPr.set("firstRow", "1")
    tot = sum(colw)
    for i, cw in enumerate(colw):
        t.columns[i].width = Inches(w * cw / tot)
    for r in range(nr):
        t.rows[r].height = Inches(row_h if r else min(row_h, 0.55))
        for c in range(nc):
            cell = t.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.06)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = rgb(head_fill)
            else:
                cell.fill.fore_color.rgb = rgb("F5F7FA" if (zebra and r % 2 == 0) else "FFFFFF")
            tf = cell.text_frame
            tf.word_wrap = True
            val = rows[r][c]
            para = tf.paragraphs[0]
            run = para.add_run()
            run.text = nb(val)
            run.font.name = BODY_FONT
            run.font.size = Pt(sc(head_size if r == 0 else size, BODY_FONT))
            run.font.bold = (r == 0) or (c == 0)
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if r == 0 else INK
    return gt


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text

ICON_FONT = "Segoe MDL2 Assets"


IC = dict(laptop=0xE7F8, card=0xE8C7, gear=0xE713, mail=0xE715, globe=0xE774, doc=0xE8A5, lock=0xE72E, shield=0xEA18,
          warn=0xE7BA, search=0xE721, people=0xE716, user=0xE77B, robot=0xE99A, code=0xE943, cal=0xE787, check=0xE73E,
          cross=0xE711, bulb=0xEA80, books=0xE8F1, chart=0xE9D9, db=0xE968, report=0xE9F9, gauge=0xEC4A, layers=0xE81E,
          cycle=0xE895, key=0xE8D7, file=0xE7C3, question=0xE9CE, puzzle=0xEA86, list=0xE8FD, cube=0xF158, area=0xE9D2,
          wrench=0xE90F, bank=0xE825, devices=0xE703, gears=0xE9F5, news=0xE8A1, power=0xE7E8, plane=0xE709, clock=0xE823, flag=0xE7C1, chat=0xE8BD)


def icon(s, x, y, name, size=26, color=None, w=0.6, h=0.6):
    tb(s, x, y, w, h, [{"t": chr(IC[name]), "size": size, "font": ICON_FONT, "color": color or NAVY, "align": PP_ALIGN.CENTER}],
       margin=0, anchor=MSO_ANCHOR.MIDDLE)


def ibox(s, x, y, w, h, ic, head, sub, pal, hl=False, isize=20, hsize=11, ssize=9.5):
    """diagram box with an icon on top"""
    box(s, x, y, w, h, "", pal=pal, hl=hl, paras=[{"t": chr(IC[ic]), "font": ICON_FONT, "size": isize, "color": NAVY},
                                                  {"t": head, "bold": True, "size": hsize}] +
        ([{"t": l, "size": ssize} for l in sub.split("\n")] if sub else []))


def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])
