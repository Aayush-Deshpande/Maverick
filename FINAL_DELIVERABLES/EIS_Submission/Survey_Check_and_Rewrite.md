# Survey paper: plagiarism, AI text and what to do before 9 January

## 1. Plagiarism (similarity)

Own check on 30 December 2026: the text of version 4 was compared with 149 available sources (full papers and abstracts). **22 of about 6,200 words, 0.35 %, are part of an identical sequence of 7 words.** All of them are fixed terms such as "long short-term memory (LSTM) network".

Two more searches on the same day looked for our sentences in papers we never used:

| Search | Version 4 | Version 3 |
|---|---|---|
| Exact phrases of 8 words in Europe PMC full texts | 31 of 1,091 phrases also occur elsewhere | 81 of 2,183 |
| Phrases of 8 words in OpenAlex full texts on engines, faults, UAVs and AI | 703 phrases, matches in 12 of 15 groups with loose matching, in 3 with strict matching | 1,093 phrases, loose matching only |

The matches we could trace are ordinary wording such as "Scopus and Web of Science were not searched", mostly in unrelated papers (medicine, biology). The strict search of version 4 left two groups with 21 and 8 papers whose phrase was not traced, because the free searches of the day were used up. No paper was found that shares a passage with ours. As a control, copied sentences were searched the same way and found at once.

A free web checker (Prepostseo) showed 0 % for a 115-word sample of version 4 and 100 % for a copied abstract. It then asked for a human check, so the whole paper was not run through it.

This is not the official report. A service such as Turnitin compares with far more texts. Many Indian institutions use the UGC levels, where [up to 10 % similarity has no penalty](https://casrai.org/guides/ugc-india-anti-plagiarism-regulations-2018).

- [ ] Get the official report from the college library or the guide.
- [ ] Exclude the references from the report. Their similarity is normal.
- [ ] **Our own GitHub repository is public and contains the survey.** If the report finds our own text there, show the guide that it is our repository, or make it private before the check.

## 2. AI text

The text was drafted with AI support, and the paper says so in the Declarations. A detector may therefore mark it. The result cannot be predicted.

- Turnitin shows [no number below 20 %](https://helpcenter.turnitin.com/hc/en-us/articles/46245332050317-Why-is-the-AI-Writing-Detection-report-score-showing-as), because such values are unreliable.
- The score alone [does not prove misconduct](https://help.turnitin.com/ai-writing-detection.htm).
- We do not use tools that hide AI text ("humanizers"). They do not make the work ours, and they can change facts.

**Ask the guide:** *"Which rule applies to AI support? Is there a limit for the AI score? Is a statement in the paper enough?"*

**What makes the paper ours:** each member rewrites one part from the facts, not from the present sentences.

## 3. Who rewrites what

How: read the section and its sources. Close the text. Write the points below in your own words. Then compare the numbers and the reference numbers with the original.

| Member | Sections | Facts that must stay |
|---|---|---|
| Aayush | V Reference models and digital twins, IV Taxonomy | Residual = measured minus expected. Filter bank needs one filter per fault. A twin belongs to one engine. F1 0.961 / 0.955 / 0.914 (Wei). 48.0 against 115.1 kg/h (Erdem) |
| Prasad | VI Anomaly detection, I Introduction | Needs only healthy data. Alarms 66 to 8 per hour with 0.5 s waiting (Sezgin). 3.6 to 34.3 % in unseen healthy operation (Mudasir). F1 0.994 to 0.855 (Yan) |
| Krushna | VII Fault diagnosis, IX Intelligent assistance | Few recorded faults. 58, 92, 100 % with one real fault (Karhinen). True cause first in 82 % (Yuan). 79 of 100 reports with a false statement (Fahim) |
| Suyash | VIII Remaining useful life, XI Open problems | 18 of 21 studies simulated. 5 against 85 flights, constant guess 57 (Özcan). 80 % intervals covered 59 % (Diao). One engine, 82 hours (He) |
| All | Abstract, X Comparison, XII Conclusion | 103 sources, 81 studies, 6 with an aviation piston engine. Nine of nine stricter tests gave weaker results |

Text to edit: the Word file. If a number is unclear, look it up in the paper itself, not in our notes.

## 4. Check before the submission

- [ ] Each member can explain each table and every number of the own section.
- [ ] The studies with † were read as abstracts only. Read at least the ones in your own section.
- [ ] The statement on AI support describes what was really done after the rewriting.
- [ ] Page numbers of reference [74] checked.
- [ ] Funding and conflicts of interest filled in.
- [ ] The guide has read the paper.
