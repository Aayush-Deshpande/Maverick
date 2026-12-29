# -*- coding: utf-8 -*-
"""PNG of the shared diagrams without the slide title, for the Word documents and the member folders; figures of the papers per member."""
import os, re, shutil, pymupdf
from build_ppt import OUT, FIGS
import ancontent as C
src = os.path.join(OUT, "Shared", "diagrams"); png = os.path.join(src, "png"); os.makedirs(png, exist_ok=True)
d = pymupdf.open(os.path.join(src, "ANUMAAN_Shared_Diagrams.pdf"))
for i, (n, top) in enumerate([("System_Architecture", 1.13), ("How_We_Built_It", 1.36), ("Division_of_Work", 1.22)]):
    p = d[i]; k = p.rect.width / 13.333; p.get_pixmap(matrix=pymupdf.Matrix(2.6, 2.6), clip=pymupdf.Rect(0.2 * k, top * k, 13.13 * k, 7.42 * k)).save(os.path.join(png, n + ".png"))
for m in C.MEMBERS:
    b = os.path.join(OUT, m["name"].replace(" ", "_"))
    for n in ("System_Architecture", "How_We_Built_It", "Division_of_Work"): shutil.copy(os.path.join(png, n + ".png"), os.path.join(b, "Diagrams", n + ".png"))
    for i, k in enumerate(m["papers"], 1): shutil.copy(os.path.join(FIGS, k + ".png"), os.path.join(b, "Figures", "%02d_%s.png" % (i, re.sub(r"\W+", "_", C.P[k]["cite"].replace(" et al.", "")))))
print("ok")
