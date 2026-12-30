# ANUMAAN seminar deliverables

**ANUMAAN: An AI-Enabled Digital Twin for UAV Engine Health Monitoring.** Department of Computer Science and Business Systems, JSPM's RSCOE, academic year 2026-27. Seminar guide: Prof. Vidyashree Kokane.

**New here? Open [Shared/Study_Guide/00_Start_Here.md](Shared/Study_Guide/00_Start_Here.md).**

## Members

| Member | Module | Slides | Slide guide | Report |
|---|---|---|---|---|
| [Aayush Deshpande](Aayush_Deshpande/README.md) | M1 Digital Twin and Fly-Inspired AI | [PPTX](Aayush_Deshpande/Seminar_Presentation_Aayush_Deshpande.pptx) | [guide](Aayush_Deshpande/Slide_Guide_Aayush_Deshpande.md) | [DOCX](Aayush_Deshpande/Seminar_Report_Aayush_Deshpande.docx) |
| [Prasad Bhalerao](Prasad_Bhalerao/README.md) | M2 Anomaly Detection | [PPTX](Prasad_Bhalerao/Seminar_Presentation_Prasad_Bhalerao.pptx) | [guide](Prasad_Bhalerao/Slide_Guide_Prasad_Bhalerao.md) | [DOCX](Prasad_Bhalerao/Seminar_Report_Prasad_Bhalerao.docx) |
| [Krushna Bade](Krushna_Bade/README.md) | M3 Fault Diagnosis and AI Assistant | [PPTX](Krushna_Bade/Seminar_Presentation_Krushna_Bade.pptx) | [guide](Krushna_Bade/Slide_Guide_Krushna_Bade.md) | [DOCX](Krushna_Bade/Seminar_Report_Krushna_Bade.docx) |
| [Suyash Deshmukh](Suyash_Deshmukh/README.md) | M4 Remaining Life and Decision | [PPTX](Suyash_Deshmukh/Seminar_Presentation_Suyash_Deshmukh.pptx) | [guide](Suyash_Deshmukh/Slide_Guide_Suyash_Deshmukh.md) | [DOCX](Suyash_Deshmukh/Seminar_Report_Suyash_Deshmukh.docx) |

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
