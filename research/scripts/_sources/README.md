# Scopus screenshot sources

Originals that `scripts/build_verification_folders.py` copies into `research/verification/` under each paper's file name.

| Folder | What | Named by |
|---|---|---|
| journal_issn/ | scopus.com/sources searched by ISSN, one per journal (22) | journal |
| journal_title/ | scopus.com/sources searched by title, our row highlighted (22) | journal |
| paper_profile/ | the paper on an author's free Scopus profile (26 of 45) | member + number, e.g. Pra04 |

Edit nothing in `research/verification/` by hand: change these and rerun the script.
