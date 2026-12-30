# -*- coding: utf-8 -*-
"""README files of the deliverables and the allocation of the papers. Run after build_folder.py."""
import os
import ancontent as C
from anpapers import P, ALSO
from build_ppt import OUT


def w(path, t): open(os.path.join(OUT, path), "w", encoding="utf-8").write(t); assert "\u2014" not in t


for m in C.MEMBERS:
    nm = m["name"].replace(" ", "_"); d = os.path.join(OUT, nm); notes = sorted(os.listdir(os.path.join(d, "Paper_Notes")))
    t = "# %s: seminar pack\n\n| | |\n|---|---|\n| PRN | %s |\n| Module | %s %s |\n| Seminar topic | %s |\n| Project | %s |\n| Seminar guide | %s |\n\n**My question:** %s\n\n**My part of the system:** %s.\n\n" % (m["name"], m["prn"], m["module"], m["short"], m["topic"], C.PROJECT, C.GUIDE, m["ask"], m["owns"].rstrip("."))
    t += "## Files\n\n| File | What it is for |\n|---|---|\n| [Slide_Guide_%s.md](Slide_Guide_%s.md) | **Start here.** What to say on each of the 26 slides |\n| [Seminar_Presentation_%s.pptx](Seminar_Presentation_%s.pptx) ([PDF](Seminar_Presentation_%s.pdf)) | The slides, with speaker notes |\n" % ((nm,) * 5)
    t += "| [Paper_Notes](Paper_Notes) | Study notes for each paper, from the idea to the technical details |\n| [Literature_Survey.docx](../Literature_Survey.docx) ([PDF](../Literature_Survey.pdf)) | Our survey paper, the same for all four |\n| [Seminar_Report_%s.docx](Seminar_Report_%s.docx) ([PDF](Seminar_Report_%s.pdf)) | Seminar report in the college format |\n" % ((nm,) * 3)
    t += "| [Figures](Figures), [Diagrams](Diagrams) | Original figures of the papers, own diagrams |\n| [Scopus_Verification](Scopus_Verification) | Proof that each journal is indexed in Scopus |\n| [References.md](References.md) | References in IEEE style |\n| Papers | PDFs of the five papers, only on the computer, not in Git |\n\n"
    t += "## My five papers\n\n| # | Paper | What we took from it | Notes |\n|---|---|---|---|\n" + "".join("| %d | %s, *%s* | %s | [notes](Paper_Notes/%s) |\n" % (i, P[k]["cite"], P[k]["title"], C.COMPARE[m["key"]][i][-1], notes[i - 1]) for i, k in enumerate(m["papers"], 1))
    t += "\n**Further papers:** " + ", ".join(a for _, a, *_ in ALSO[m["key"]]) + " ([notes](Paper_Notes/06_Further_Papers.md))\n\nBasics, architecture and typical questions: [Study guide](../Shared/Study_Guide/00_Start_Here.md)\n"
    w(nm + "/README.md", t)

t = "# ANUMAAN seminar deliverables\n\n**%s.** %s, JSPM's RSCOE, academic year %s. Seminar guide: %s.\n\n**New here? Open [Shared/Study_Guide/00_Start_Here.md](Shared/Study_Guide/00_Start_Here.md).**\n\n## Members\n\n| Member | Module | Slides | Slide guide | Report |\n|---|---|---|---|---|\n" % (C.PROJECT, C.DEPT, C.AY, C.GUIDE)
for m in C.MEMBERS:
    nm = m["name"].replace(" ", "_"); t += "| [%s](%s/README.md) | %s %s | [PPTX](%s/Seminar_Presentation_%s.pptx) | [guide](%s/Slide_Guide_%s.md) | [DOCX](%s/Seminar_Report_%s.docx) |\n" % (m["name"], nm, m["module"], m["short"], nm, nm, nm, nm, nm, nm)
t += """
Every PPTX and DOCX has a PDF beside it.

## Shared

| File | Purpose |
|---|---|
| [Literature_Survey.docx](Literature_Survey.docx) ([PDF](Literature_Survey.pdf), [supplement S1](Literature_Survey_Supplement_S1.docx)) | **The literature survey: our survey paper, one for the whole team** |
| [Literature_Survey_v4.docx](Literature_Survey_v4.docx) ([PDF](Literature_Survey_v4.pdf)) | New version in classic survey format: taxonomy, comparison tables, two columns |
| [Publishing the survey paper](../research/RESEARCH_PAPERS/Survey_Paper/PUBLISHING_NEXT_STEPS.md) | What is left to do, which journals, checklist |
| [Combined_Project_Report_All_20_Papers.docx](Combined_Project_Report_All_20_Papers.docx) | Project report of the team |
| [EIS_Submission](EIS_Submission/README.md) | **College schedule January to March 2027**: SRS, one-page report, workbook, conference plan, survey check |
| [Shared/Synopsis_ANUMAAN.docx](Shared/Synopsis_ANUMAAN.docx) | Synopsis |
| [Shared/Study_Guide](Shared/Study_Guide/00_Start_Here.md) | Basics, architecture explained, questions and answers |
| [Shared/diagrams](Shared/diagrams) | Editable diagrams and pictures of them |
| [Shared/Architecture_What_Runs.md](Shared/Architecture_What_Runs.md) | Proof of what really runs in the program |
| [Shared/Research_Allocation.md](Shared/Research_Allocation.md) | Who presents which paper |
| [Shared/Master_References.md](Shared/Master_References.md), [Paper_Inventory.md](Shared/Paper_Inventory.md), [Paper_Ranking_All_64.xlsx](Shared/Paper_Ranking_All_64.xlsx) | All 64 references of the survey paper and their ranking |

## Not in Git

The PDFs of the papers (over 400 MB) belong to their publishers. They are only on the computer, in `papers/` and `<Member>/Papers/`. Every main paper has study notes and a DOI.

## Rebuild

In `research/scripts/final_deliverables/`: `build_ppt.py`, `build_guides.py`, `build_docx.py` (reports and synopsis), `build_readmes.py`, then `export_office.py pptx <files>` and `export_office.py docx <files>`, `export_diagrams.py`. Texts: `ancontent.py`, `anpapers.py`, `anstory.py`, `anscript.py`, `anprose.py`. The study notes and the study guide are written by hand. `Literature_Survey.*` is a copy of `research/RESEARCH_PAPERS/Survey_Paper/Revision_3/ANUMAAN_Survey_Paper_v3.*`: change it there and copy it again.
"""
w("README.md", t)
t = "# Who presents which paper\n\n20 main papers with one slide each and 12 further papers in one sentence each.\n"
for m in C.MEMBERS:
    t += "\n## %s %s: %s\n\n**Question:** %s\n\n| # | Paper | What it shows | What we took |\n|---|---|---|---|\n" % (m["module"], m["short"], m["name"], m["ask"]) + "".join("| %d | %s, *%s* | %s | %s |\n" % (i, P[k]["cite"], P[k]["title"], P[k]["results"][0], C.COMPARE[m["key"]][i][-1]) for i, k in enumerate(m["papers"], 1)) + "\nFurther: " + "; ".join("%s, *%s*" % (a, C.F.M[q]["title"]) for q, a, *_ in ALSO[m["key"]]) + "\n"
w("Shared/Research_Allocation.md", t); print("ok")
