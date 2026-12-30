# Survey version 4, 30 December 2026

Made after a professor called version 3 "completely wrong". The exact words are not known yet. Version 3 is unchanged in ../Revision_3.

| Version 3 | Version 4 |
|---|---|
| Story of an operator and a climbing UAV | Neutral survey style |
| Study table only in the supplement | Five comparison tables with all 81 studies in the paper |
| Figure with research questions | Taxonomy tree with 5 branches and 24 method groups |
| 8 queries, first 100 records, from 2020 | 16 queries, up to 200 records each, all years, written rules, flow chart |
| 64 sources, 46 application studies | 103 sources, 81 application studies |
| 3 IEEE sources, little history | More IEEE sources, history from 1973, timeline |
| ANUMAAN mentioned six times | Not mentioned |
| One column, 25 pages | Two columns in IEEE style, 14 pages, IEEE font sizes |

Removed as off topic: fusion reactor control, walking fly, vehicle bus attacks, general time series models.

References: IEEE style, built from the official Crossref records. All 100 DOIs lead to the publisher, names in the text match the entries. In the PDF, a number leads to its entry and a title to the official page. DOIs are listed in Study_Table_v4.csv and the Markdown file. Check again with audit/check_refs.py.

## Open before submission
- 37 new studies and 4 new reviews were read as abstracts only (studies marked with a dagger). Of Jardine et al. only the bibliographic record was available, and the paper says so. Read the full texts of the important ones first: Chen and Randall 2015, Kobayashi and Simon 2003, Pourbabaee 2016, Gu 2022, Fentaye 2021, Baoan 2009.
- The selection was made with AI support. One team member should check it, at least the 245 titles.
- Funding and conflicts of interest in the Declarations.
- The template of the journal or the college.
- The seminar slides follow the older source list. Two seminar papers (Degrave, Vaxenburg) are no longer in the survey.

Rebuild in audit/: `python build.py`, then export_office.py docx. Data: studies.py. Text: body.txt. Search: ../Search_2026-12-30.
