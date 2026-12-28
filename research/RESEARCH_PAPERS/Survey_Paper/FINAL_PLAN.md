# Survey paper: final plan (28 December 2026)

This file wins over HANDOFF.md, OUTLINE.md and PROTOCOL.md where they differ. One single paper, not divided between people.

## 1. Decisions
- **Title:** AI-Based Health Monitoring of Small Aircraft and UAV Engines: A Survey of Methods, AI Agents and the Evidence Behind Them
- **Main contribution:** one table that shows for every paper **what it was really tested on**, and a checklist of what a study should report.
- **Papers:** the 35 below. 2025 and 2026, older only from very reputed sources. AI, ML and agents, not engine physics.
- **Selection method, said openly:** papers were chosen by topic, year and source from OpenAlex, Crossref and earlier lists; journals checked in Scopus by ISSN. Not a systematic review, no PRISMA claim. Write "of the papers reviewed".
- **Length:** 6,000 to 8,000 words, IEEE style references, 35 core papers plus others that are read before citing.
- **ANUMAAN:** one disclosed sentence under Future Scope. Never say it was built from the 2026 papers.

## 2. Format (given by the college, keep this order and these names)
| Section | Content |
|---|---|
| 1 Title | above |
| 2 Abstract | 150 to 250 words: topic, objective, review approach, major findings with numbers, conclusion. Written last |
| 3 Keywords | UAV engine health monitoring; anomaly detection; fault diagnosis; remaining useful life; LLM agents; digital twin |
| 4 Introduction | What the topic is, why it matters, what problem, objective. Then: how papers were chosen, and how this survey differs from Wang 2026 and Di Maggio 2025 (review) |
| 5 Literature Review | 5.1 digital twins and data; 5.2 anomaly detection (drafted) with a short part on brain-inspired detection; 5.3 fault diagnosis; 5.4 AI agents and assistants; 5.5 remaining useful life |
| 6 Comparative Analysis | Big table: method, technology, advantages, limitations, **tested on**, unseen machine or flight yes/no, false alarms per hour yes/no, uncertainty yes/no. Then counts and one chart |
| 7 Research Gaps and Challenges | Each gap backed by a count from section 6 |
| 8 Future Scope | One direction per gap, and the reporting checklist |
| 9 Conclusion | Answers, and limits of this survey |
| 10 References | IEEE style, every DOI checked |

## 3. The 35 papers
Text files are in `D:\Programming\PS054\var\survey_text\`. "PDF missing" means it must be saved by hand to `research/papers/Survey_Papers/`.

| Topic | Paper | DOI | Text |
|---|---|---|---|
| 5.1 | Papacharalampopoulos 2026 | 10.3390/pr14142298 | A01 |
| 5.1 | Kim 2025 | 10.3390/electronics14152938 | A04 |
| 5.1 | Jang 2026 | 10.3390/electronics15102108 | A05 |
| 5.1 | Kapteyn 2021 (MIT) | 10.1038/s43588-021-00069-0 | XC1 |
| 5.1 | Degrave 2022 (DeepMind, Nature) | 10.1038/s41586-021-04301-9 | XC2 |
| 5.2 | Grigore-Muler 2026 | 10.3390/technologies14120794 | P01 |
| 5.2 | Erdem 2026 | 10.3390/aerospace13121156 | P02 |
| 5.2 | Mudasir 2026 | 10.1080/09540091.2026.2707826 | P04 |
| 5.2 | Nogueira 2026 | 10.3390/s26123896 | P05 |
| 5.2 | Reis 2025 | 10.3390/s25164944 | A02 |
| 5.2 | Sezgin 2026 | 10.3390/s26206376 | N24 |
| 5.2 | Heddoub 2026 | 10.1016/j.jprocont.2026.103701 | N23 (author version, text read from page images: check numbers in the PDF) |
| 5.2 | Simon 2014 (NASA) | 10.1115/gt2014-27172 | XB1 |
| 5.2 | Dasgupta 2018 (PNAS) | 10.1073/pnas.1814448115 | XA1 |
| 5.2 | Dasgupta 2017 (Science) | 10.1126/science.aam9868 | XA2 |
| 5.3 | Wei 2026 | 10.1016/j.cja.2026.104600 | N17 (preprint; the final version adds NGAFID data, check it) |
| 5.3 | Phoulady 2026 | 10.1109/access.2026.3715214 | N18 |
| 5.3 | Wang 2026 (review) | 10.3390/electronics15235502 | N19 |
| 5.3 | Yuan 2026 | 10.1038/s41598-026-36883-7 | K02 |
| 5.3 | Karhinen 2026 | 10.1016/j.engappai.2025.113342 | PDF missing |
| 5.3 | Upadrashta 2025 | 10.3390/info17010016 | N22 |
| 5.3 | Rudin 2019 (Nature Machine Intelligence) | 10.1038/s42256-019-0048-x | XD4 |
| 5.4 | Fahim 2026 | 10.3390/info17121197 | N01 |
| 5.4 | Maione 2026 | 10.1016/j.oceaneng.2026.127078 | N02 |
| 5.4 | Xie 2025 | 10.1038/s41598-025-02643-2 | N03 |
| 5.4 | Galitsky 2026 | 10.3390/pr14020322 | N05 |
| 5.4 | Zhu 2026 | 10.3390/app16189247 | K04 |
| 5.4 | Di Maggio 2026 | 10.3390/app16062812 | K05 |
| 5.4 | Di Maggio 2025 (review of LLM agents for maintenance; replaces Qi 2026, which has no free copy) | 10.3390/app152111515 | K09 |
| 5.4 | Yao 2023, ReAct (Google) | arXiv 2210.03629 | XD1 |
| 5.4 | Lewis 2020, RAG (Meta) | arXiv 2005.11401 | XD2 |
| 5.5 | Ozcan 2025 | 10.1038/s41598-025-23473-2 | S01 |
| 5.5 | Diao 2026 | 10.3390/s26072249 | S02 |
| 5.5 | Lang 2026 | 10.1109/access.2026.3751338 | S06 |
| 5.5 | Tang 2026 | 10.1371/journal.pone.0347312 | S11 |

The journals of the 27 papers from 2025 and 2026 are confirmed in Scopus. The 8 older ones are not checked; ReAct, RAG and Simon are conference papers.

## 4. Facts already found in the texts (find the exact table before using)
- Fahim: 79 % of the agent reports contained a statement contradicted by the tool outputs, although 95 to 100 % of quoted values were correct. The system matched a rules-only pipeline (0.673 against 0.664), so the rules gave the accuracy, not the agents.
- Sezgin: **reports false alarms per hour**: 66.0 at 87.2 % detection, 8.17 at 82.8 %. Whole flights held out. So never write that no paper gives false alarms per hour.
- Ozcan: RMSE 6.62 on FD001 with the official split, but in its own time-ordered test R2 is negative (LightGBM -27.51 on FD001). The authors say the models then lose against a constant.
- Upadrashta: two years of healthy data from a real ship engine; faults introduced on the engine, 1.3 % of the data, two fouling faults only.
- Lang: coverage is over windows, not per engine; the authors name this as a limit.
- Jang: a replayed normal message cannot be told from a normal one.
- Galitsky: 500 synthetic scenarios. Zhu: 140 questions made for the paper. Di Maggio: proof of concept.
- Wang (review): 1,246 records, 83 screened, one reviewer; 13 empirical studies in the core. It covers whole-aircraft degradation, not engines, agents or remaining life in depth.
- Mudasir, Erdem, Nogueira, Grigore-Muler, Simon: see `charting.csv`.

**Pattern to test in section 6:** the result drops when the test becomes harder (Mudasir 0.999 to 0.877, Erdem error 1.7 to 2.4 times larger, Ozcan, Fahim on unseen settings).

## 5. What makes a survey pass
| Rule | Source | How we meet it |
|---|---|---|
| Fresh conclusions from many recent papers, not summaries | IEEE Access, submission guidelines | The "tested on" table and its counts |
| Classify the literature, develop a perspective, evaluate trends | ACM Computing Surveys, author guidelines (long survey) | Classes by task, method and evidence |
| Avoid the six common reasons for rejection: weak motivation, weak concept, poor design, flawed method, too little new knowledge, poor writing | Kembro et al. 2025, 10.1108/ijpdlm-03-2025-0125 (abstract read) | Check the draft against each |
| Readable for people outside the specialty, few equations | IEEE Communications Surveys and Tutorials, guidelines | Simple English |
| A review that calls itself systematic must follow PRISMA | MDPI, article types | We do not call it systematic |

## 6. Order of work
1. Chart the papers that have text, one topic at a time, into `charting.csv` (add the columns advantages and limitations if missing), and draft that section in `draft/`. Order: 5.4, 5.3, 5.5, 5.1, then finish 5.2.
2. Add the papers with missing PDFs when they arrive. Never write about them from the abstract alone.
3. Section 6 from the table, then 7, 8, 4, 9, then abstract, keywords, title.
4. Check every number against its PDF. Mock review with `.claude/skills/academic-paper-reviewer/SKILL.md`. Then the Word file `Survey_Paper.docx` in the college format, with an AI-use statement.
Commit after every section and tick it here:
- [ ] 5.4 - [ ] 5.3 - [ ] 5.5 - [ ] 5.1 - [ ] 5.2 finished - [ ] 6 - [ ] 7 and 8 - [ ] 4 and 9 - [ ] abstract - [ ] number check - [ ] mock review - [ ] Word file
