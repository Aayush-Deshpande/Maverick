# Revision report, version 3 | 29 December 2026

[Word](ANUMAAN_Survey_Paper_v3.docx) · [PDF](ANUMAAN_Survey_Paper_v3.pdf) · [Text](ANUMAAN_Survey_Paper_v3.md) · [Register](Literature_Register.md) · [Evidence matrix](ANUMAAN_Literature_Evidence_Matrix_v3.csv)

## Structure and flow
- One question runs through the paper: how can raw UAV engine telemetry become reliable health information and useful maintenance support? One example runs with it, an exhaust temperature that rises during a climb.
- Each stage opens with what the previous stage left unanswered and closes with what it cannot answer itself. Order: telemetry, twin, detection, diagnosis, prognosis, decision, interface and assistant, trust in the whole chain.
- Telemetry and the twin share one section, because the residual joins them. Interfaces and language models share another. Sections compare studies by approach and no longer list them one by one.
- The abstract contains no result numbers. The centre is machine learning and deep learning. Language models are the last stage.
- Seven tables: reviews, research questions, evidence groups, four planning quantities, easier against harder tests, one integrated comparison, checklist. The former Tables V to IX were merged. The checklist was kept.
- Seven figures. Figure 1 is a new research taxonomy. The figures on missing readings, persistence, forecasts and claim checks were kept and redrawn. FlyHash and the test comparison are new.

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
- Source counts: 30 core papers (29 read in relevant sections, one abstract) and nine supporting sources make 39 references. All are cited.

## Checks
Numbers taken from papers were looked up in the text of the cited PDF. He et al. was checked in the full PDF, now number 29 in PapersPDF. 36 DOI references match the saved Crossref records. Word and PDF text agree. The three conference references were not checked against Crossref.

## Not verified
- Published version of Wei et al. [14]
- Full text of the mission-abort study [13] and of Qi et al. [4]. The paper states that only abstracts were used
- Hedayati et al. [3]: used for scope only, full reading not established
- Scopus indexing of individual articles
- Author order, contact email, funding, conflicts, target journal and its rules on AI-assisted text
- Review by a supervisor and by an independent reader
