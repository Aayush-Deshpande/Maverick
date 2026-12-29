# Revision report, version 3 | 29 December 2026

[Word](ANUMAAN_Survey_Paper_v3.docx) · [PDF](ANUMAAN_Survey_Paper_v3.pdf) · [Text](ANUMAAN_Survey_Paper_v3.md) · [Register](Literature_Register.md) · [Supplement](ANUMAAN_Survey_Supplementary_S1.docx)

## Structure and flow
- One question runs through the paper: how can raw UAV engine telemetry become reliable health information and useful maintenance support? One example runs with it, an exhaust temperature that rises during a climb.
- Each stage opens with what the previous stage left unanswered and closes with what it cannot answer itself. Order: telemetry, twin, detection, diagnosis, prognosis, decision, interface and assistant, trust in the whole chain.
- Telemetry and the twin share one section, because the residual joins them. Interfaces and language models share another. Sections compare studies by approach and no longer list them one by one.
- The abstract contains no result numbers. The centre is machine learning and deep learning. Language models are the last stage.
- Four tables and ten figures on 25 pages, all A4 portrait. The research questions are part of Figure 1. The study-by-study table is Supplementary Table S1, and Table III summarizes it by stage. Table text is at least 9 pt and figure text about 8 pt or larger. New: the evidence map (Figure 2), simulated faults to a real engine (Figure 6), one model under two tests (Figure 7), easier against harder tests (Figure 10).
- The reporting checklist was kept and extended by a column for what each stage hands over to the next.

## What is new in this survey
1. An evidence map of 46 application studies by stage and by distance from a real UAV engine. Four use a small aviation piston engine on a test stand, and two of these name a UAV engine.
2. A comparison of nine studies under an easier and a harder condition. Figure 10 shows the seven with scores between zero and one.
3. A checklist with a hand-over column.

A web search on 29 December found no survey with the same path and focus. That is not proof of priority, and the paper does not claim to be the first.

## Sources changed
- Added from the project library: Karhinen 2026, Upadrashta 2025, Heddoub 2026, Jiang 2026, Xue 2025, Nie 2026, and the virtual fly of Janelia and Google DeepMind (Nature 2025).
- Removed: Qi et al. (IEEE). Only its abstract was available, and Prasad had asked on 28 December to leave it out.
- Documented search on 29 December: 8 queries, OpenAlex and Crossref, 1,600 records, 1,440 unique, 934 with a monitoring task in the title, 111 titles read, 6 papers added. Queries and records: ../Search_2026-12-29. Together with papers from the project library, 19 sources are new.
- Now 64 sources: 46 application studies, 6 reviews, 11 general methods or background papers, 1 mission-abort study. Three were read as abstracts only (the mission-abort study and two reviews), and the paper says so.
- FlyHash is credited to Dasgupta and colleagues. The DeepMind work is about movement and is cited as context. A genetic algorithm is mentioned only for the study of Aslan and Altinors. The ANUMAAN code contains none.

## How ANUMAAN is described
Checked against the code on Beta, commit 6fbdbc6.

| Capability | State | In the paper |
|---|---|---|
| Common data record without a field for the injected fault | Connected | Section 3.1 |
| Input from simulator, bus or recorded flight | Connected | Section 1.3 |
| Model of the healthy engine and residuals | Connected | Section 1.3 |
| Fly-inspired detector with magnitude information | Connected | Section 4.3 |
| Bayesian ranking, fly memory as advice only | Connected | Section 5.3 |
| Time to a limit, mission outlook, remaining life, fleet reliability | Connected, life model trained on simulated wear | Section 1.3, without results |
| Assistant that reads the state and checks values, not meanings | Connected | Sections 7.3 and 10.1 |
| On-board analysis, federated learning, MAVLink, crank-angle analysis | Prototype code, not connected | Not claimed |
| Connection to a physical UAV engine | Does not exist | Stated in Section 1.3 |

No ANUMAAN result is used as evidence.

## Facts corrected
- Sezgin: the failures were induced on purpose on a small fixed-wing UAV. They are not wear or faults of a piston engine. An earlier draft of version 3 presented the 23 engine failures as closer to our case than they are. The data set describes an aircraft with an electric motor, according to a secondary source.
- Özcan: the constant guess (about 57 flights) beats the model (about 85) in the strict test.
- Mudasir: false alarms on healthy windows rise from 3.6% to 34.3%.
- Phoulady: one trained annotator, no separate test set. The same model reaches 0.933 by time point and 0.689 by event.
- Li: the reported accuracy cannot come from one pass over the described 25 test samples. The paper says so.
- Wei: claims about Sections 7.7 to 7.9 and Table 6 of the published article were removed. Only the manuscript version could be read.
- Jiang: the title names a UAV engine, the experiments use the turbofan benchmark. The paper says so.

## Checks
Numbers taken from papers were looked up in the text of the cited PDF. Every number in Sections 3 to 9 was looked up again for the final version. All 61 DOIs are registered, and all 64 links lead to the page of the publisher or the paper. The Springer and Nature site, including its home page, did not answer at the time of the last test, so its 11 pages should be opened once more before submission. Word and PDF text agree.

## Not verified
- Published versions of Wei et al. and Heddoub et al.
- Full text of the mission-abort study. The paper states that only the abstract was read
- Hedayati et al.: read in part online, used for scope only
- Scopus indexing of individual articles
- Author order, contact email, funding, conflicts, target journal and its rules on AI-assisted text
- Review by a supervisor and by an independent reader
