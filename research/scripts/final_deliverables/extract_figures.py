"""Crops one original figure per paper from the PDFs into Shared/paper_figures."""
import glob, os, re, sys
from pathlib import Path
import pymupdf as fitz
ROOT = Path(__file__).resolve().parents[3]; OUT = ROOT / 'FINAL_DELIVERABLES/Shared/paper_figures'; OUT.mkdir(parents=True, exist_ok=True)
# key: (member folder, file number, start of the caption, optional top limit in points)
SPEC = {
 'p1_1': ('Aayush', 1, 'Figure 4: Evolution', 0), 'p1_2': ('Aayush', 2, 'Fig. 1 Overall', 0), 'p1_3': ('Aayush', 3, 'Fig. 8 |', 0), 'p1_4': ('Aayush', 4, 'Fig. 1 |', 0), 'p1_5': ('Aayush', 5, 'Fig. 1. Mapping', 0),
 'p2_1': ('Prasad', 1, 'Figure 4. Measured', 0), 'p2_2': ('Prasad', 2, 'Figure 1. On-board', 0), 'p2_3': ('Prasad', 3, 'Fig. 3. The proposed', 0), 'p2_4': ('Prasad', 4, 'Figure 1. The overall', 0), 'p2_5': ('Prasad', 5, 'Figure 1. Overview', 0),
 'p3_1': ('Krushna', 1, 'FIGURE 2. EGT', 0), 'p3_2': ('Krushna', 2, 'Figure 9. Preset', 0), 'p3_3': ('Krushna', 3, 'Fig. 4. Mean', 0), 'p3_4': ('Krushna', 4, 'Fig. 1. HybirdRAG', 0), 'p3_5': ('Krushna', 5, 'Figure 1. Overall', 0),
 'p4_1': ('Suyash', 1, 'Fig. 1. End-to-end', 0), 'p4_2': ('Suyash', 2, 'FIGURE 1', 0), 'p4_3': ('Suyash', 3, 'Fig 1. End', 0), 'p4_4': ('Suyash', 4, 'Figure 1', 0), 'p4_5': ('Suyash', 5, 'Figure 1', 0)}
for k in sys.argv[1:] or SPEC:
    who, n, cap, topc = SPEC[k]
    f = glob.glob(str(ROOT / f'FINAL_DELIVERABLES/{who}_*/Papers/{n:02d}_*.pdf'))[0]; d = fitz.open(f); hit = None
    for pi, p in enumerate(d):
        for b in p.get_text('blocks'):
            t = re.sub(r'\s+', ' ', b[4].strip())
            if t.startswith(cap) and not re.match(re.escape(cap) + r' (illustrates|shows|presents)', t): hit = (pi, b, t); break
        if hit: break
    if not hit: print(k, 'CAPTION NOT FOUND'); continue
    pi, b, t = hit; p = d[pi]; W, H = p.rect.width, p.rect.height; cy = b[1]
    half = W / 2; col = (b[2] - b[0]) < .5 * W and (b[2] < half + 12 or b[0] > half - 12)
    x0, x1 = (25, W - 25) if not col else ((25, half + 5) if b[2] < half + 12 else (half - 5, W - 25))
    top = 40
    for bb in p.get_text('blocks'):
        s = bb[4].strip()
        if bb[3] <= cy - 1 and len(s) > 170 and bb[2] > x0 and bb[0] < x1 and s.count(' ') > 24: top = max(top, bb[3] + 2)
    top = topc or top; clip = fitz.Rect(x0, top, x1, cy - 1); U = None
    for r in [q['rect'] for q in p.get_drawings()] + [fitz.Rect(i['bbox']) for i in p.get_image_info()]:
        if r.width > .85 * W and r.height < 3: continue
        if r.intersects(clip) and r.y0 >= clip.y0 - 2 and r.y1 <= cy + 2 and r.width * r.height > 4: U = r if U is None else U | r
    if U is not None:
        E = fitz.Rect(U.x0 - 15, U.y0 - 12, U.x1 + 15, U.y1 + 15)
        for bb in p.get_text('blocks'):
            q = fitz.Rect(bb[:4])
            if q.intersects(E) and q.y1 <= cy and q.y0 >= clip.y0 - 2 and len(bb[4]) < 160: U |= q
        clip = fitz.Rect(max(U.x0 - 4, 0), max(U.y0 - 4, 0), min(U.x1 + 4, W), min(U.y1 + 4, cy - 1))
    pm = p.get_pixmap(dpi=240, clip=clip); pm.save(OUT / f'{k}.png'); print(k, 'p', pi + 1, pm.width, pm.height, '|', t[:120])
