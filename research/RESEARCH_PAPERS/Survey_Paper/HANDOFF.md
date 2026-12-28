# Survey paper: continue here (any AI tool)

State on 28 December 2026. Branch `research`, folder `D:\Programming\PS054`.

## Goal
**One single survey paper** on AI health monitoring of small piston and UAV engines. It is not divided between people: no member names, no "module 1 to 4". The main contribution is the question **"what was it tested on?"**

## Rules
- Work only in `research/`. Commit finished pieces on branch `research` with a plain message. Never push, never touch `main`, `Beta` or `render-old`, never deploy.
- No AI attribution in commits. No em dashes. Never delete files.
- Never invent a paper, DOI or number. Every number names its table or section in the PDF. If something is not in the paper, write "no".
- The 28 papers were chosen, not found by a systematic search. Write "of the papers reviewed", never "of the field". Do not claim PRISMA.
- Simple English. Results of our own system are not part of the survey, except one disclosed sentence under future scope.

## Which papers (Prasad, 28 December)
- Years 2025 and 2026. Older only if from a very reputed source (Google, DeepMind, Meta, NASA, MIT, Nature, Science, PNAS). This drops Shen 2024 (two papers), Bi 2024, Khattak 2024 and Li 2024.
- Each paper must relate to a part of ANUMAAN. Never write that ANUMAAN was built from a paper unless the code or a decision says so: most 2026 papers were found after the system was built. Say "similar to" or "supports".

## Files
| File | What |
|---|---|
| `OUTLINE.md` | Sections and what goes in each |
| `PROTOCOL.md` | Research questions (3), meaning of the charting fields (8) |
| `charting.csv` | One row per paper. Rows DET-1 to DET-5 and DET-7 are done and show the format |
| `draft/05_2_anomaly_detection.md` | Section 5.2, first draft, shows the style |
| `../../docs/PAPER_VERDICTS.md` | What each paper is good for, from abstracts and searched passages only: correct it when the text says otherwise |
| `NEW_PAPERS_2026-12-28.md` | 34 AI and ML papers with ISSN, DOI, Scopus link and author profile |
| `../../papers/FINAL_PICKS.md` | The first 28 papers with DOIs |
| `D:\Programming\PS054\var\survey_text\` | Plain text of the PDFs (local, not in Git) |

The PDFs are in `research/papers/`. Folder names there are only storage. Text file names: `A` = folder Aayush_Deshpande, `P` = Prasad_Bhalerao, `K` = Krushna_Bade, `S` = Suyash_Deshmukh, followed by the file number; `X` = Extra_Credible_Sources. Example: `K01.txt` is `Krushna_Bade/01_...pdf`.

## What is left, in this order
0. **Paper choice (Prasad, 28 December): every paper must be in Scopus, and the focus is AI, ML and agents, not engine physics.** The 34 papers in `NEW_PAPERS_2026-12-28.md` are checked (journal by ISSN, screenshots in `research/verification/`). Read 19 and Di Maggio 2025 (`K09.txt`) first: they are the closest existing reviews (14 was dropped, no free copy), and our survey must say what it adds. Then 01, 02, 05, 13, 17, 18, 21, 23, 24. Replace the weakest of the old 28 with them. ReAct (ICLR) and the NASA paper (ASME conference) are conference papers and not checked in Scopus: use them only as background, not in the comparison table; check the journals of the other older papers from leading labs by ISSN. Save the open PDFs to `research/papers/Survey_Papers/` with the same file name as the screenshots.
1. **5.3 Diagnosis, explanation, AI assistants:** K01, K02, K03, K04, K05, XD1, XD4. Row ids DIA-1 onwards.
2. **5.4 Remaining life, uncertainty, reliability:** S01, S02, S06, S10, S11, XC3, XE1. Row ids RUL-1 onwards. S06, S11 and S10 are the recommended replacements for S03, S04 and S05 (reasons in PAPER_VERDICTS.md).
3. **5.1 Digital twins and data pipelines:** A01, A02, A03, A04, A05, XC1, XC2. Row ids TWIN-1 onwards.
4. **Brain-inspired detection**, a short part at the end of 5.2 (about 200 to 300 words): Dasgupta 2018 (`XA1.txt`, row DET-6) as the main paper, supported by FlyHash 2017 (A2), Costi 2025 (A5, fly connectome as a reservoir for time series), conn2res 2024 (A6) and, if useful, Ram and Sinha (A3, merging fly memories across a fleet). PDFs in `research/papers/Extra_Credible_Sources/`; read before citing. Say what each was tested on, and whether any used machine data. Do not claim it beats standard methods. Leave out A7 and A8 (fly movement, wiring map).
5. **Section 6**, comparison and evidence counts, only from `charting.csv`.
6. **Sections 7 and 8**, gaps and future scope, each gap backed by a count.
7. Introduction with a short review method, conclusion, then abstract, keywords and title.
8. References in IEEE style with DOIs checked, AI-use statement, Word file in the college format.

## How to chart a paper cheaply
Do not load whole files. For each text file: `grep -n` the headings, then read the abstract, the data and test setup, the result tables, the limitations and the conclusion. Always look for:
- real or simulated data, and whether faults were natural, made on purpose or injected in software
- whether the test used another machine or flight than the training
- how the threshold was set, and false alarms per hour (usually missing)
- numbers in the results that are worse than the abstract. Example: DET-4 promises 5 % false alarms, section 4.4 shows 34.3 %

Commit after each section (its rows and its draft together), then update the list above and "Resume here" in `research/PROGRESS.md`.
