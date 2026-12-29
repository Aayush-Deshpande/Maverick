# Survey version 3 | 29 December 2026

**This is the maintained version.** Prasad asked for a paper focused on machine learning and deep learning, told as a story: what the authors wanted, the idea they tried, the pipeline, the result and the weak point. Title unchanged. Generative AI is one supporting section. The engine is only the application. Version 2 is kept unchanged in ../Revision_2.

## Files
- Word and PDF: ANUMAAN_Survey_Paper_v3 (also copied to the project root)
- Text to edit: audit/body.txt. It uses library numbers (file numbers in ../PapersPDF), never manuscript citation numbers
- Rebuild, from audit/: figures.py, build.py, export.py (needs Word), check.py, finish.py. finish.py stops if a different copy is already in the project root. Delete that copy first

## What changed from version 2
- Sections 3 to 7 rewritten paper by paper around model, data, test and result
- Table VII and Figure 4: eight studies under an easier and a harder test. Table VIII: simple against complex models
- Corrected: ALFA has 23 engine failures among 36 failed flights. The null model beats LightGBM in Özcan's time-ordered test. False alarms in Mudasir rise from 3.6% to 34.3%. Phoulady used one trained annotator and no separate test set
- Wei et al. is now described from the local manuscript only. Claims about Sections 7.7 to 7.9 of the published version were removed

## Checked
Every quoted number was looked up in the text of the cited PDF, He et al. on the publisher page. 36 DOI references match the saved Crossref records. Word and PDF text agree.

## Open
- Wei et al., published version: compare its numbers with the manuscript before submission
- Full text of the mission-abort study and of Qi et al. (abstracts only)
- Author order, contact email, target journal, rules on AI-assisted text, conference papers in the reference list
- Read the paper as a team. A supervisor has not reviewed it
