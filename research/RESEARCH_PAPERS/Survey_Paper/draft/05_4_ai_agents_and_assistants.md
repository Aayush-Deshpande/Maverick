# 5.4 AI agents and assistants (first draft)

> Draft of 28 December 2026. Source details are in rows AGT-1 to AGT-9 of [charting.csv](../charting.csv). PDF checks and IEEE reference numbers are pending.

A maintenance assistant may tell a technician that a vibration peak points to a bearing fault. The technician can check the reported frequency against the spectrum. Does that frequency match the suspected fault? The studies reviewed here test different parts of this decision.

**Where the answer comes from.** A large language model can search documents before it answers. Lewis et al. (2020) call this retrieval-augmented generation (RAG). An agent can also choose what to do next after seeing a result, as in ReAct (Yao et al., 2023). Both papers explain methods used in maintenance assistants. Their own tests cover general language tasks and, for ReAct, interactive tasks such as shopping.

Xie et al. (2025) use UAV fault records and manuals to guide a technician through a problem. Adding keyword search and links between related facts to vector search raised the answer F1 score from 76.59 % to 84.83 % (Table 1). The score measures how closely the words in an answer match a reference answer. Even the test on new faults (Table 2) asks about cases missing from the records. It leaves open whether the assistant can find a fault from readings on another aircraft.

Zhu et al. (2026) ask when a manual alone can answer a question. A handbook can explain what a bearing fault looks like. To say what is happening to a particular bearing, the assistant may also need its vibration history. The system chose the correct source or combination of sources, or rejected an unrelated question, in 97.9 % of 140 questions (Tables 4 and 7). For questions needing both sources, the best search method returned the reference passage first in 60 % of cases (Table 10). This second test left out the routing step. A correct choice of sources still left room for a search error.

**What the agent adds.** Di Maggio (2025) reviews the risks of letting an assistant make maintenance decisions. His later demonstration (Di Maggio, 2026) shows how a technician can repeat a bearing analysis using the saved signal, settings and plots. It gives no comparison of diagnostic accuracy. Maione et al. (2026) separate the jobs differently. A detector runs continuously on ship data and the language model calls tools when an alarm or a question arrives. The detector found all four injected faults, with delays from 8 to 1,206 minutes (Table 4). The study leaves open whether the crew would make better decisions with the assistant.

Fahim et al. (2026) tested what happens when the agents are taken out. On 220 bearing cases covering familiar operating conditions and real damage, the agents and rules together located the fault with an accuracy of 0.673. The rules alone reached 0.664. The difference was not statistically significant (Section 5.1, Table 5). The authors also held out whole bearings. At a speed absent from training, accuracy fell to 0.433 across that group (Sections 4.2 and 5.3, Figure 5).

**Can the explanation be trusted?** In the same study, the tools supported about 95 to 100 % of the values quoted across systems (Section 5.2, Figure 4). Yet 79 of 100 sampled reports from the multi-agent system contained a statement that contradicted the tools. For example, the reports claimed a frequency match in 115 statements. In 78 of them, no listed peak matched (Section 5.2, Table 7).

Galitsky and Rybalov (2026) check whether the evidence supports a proposed cause or whether a rival explanation undermines it. Their method scored an F1 of 0.72 for detecting misleading explanations on 500 synthetic process-control scenarios (Section 8.1, Table 9). Whether it would catch the errors in the bearing reports remains open.

For a UAV engine, a useful test would give technicians the same flight records with and without the assistant. It would score the fault they identify and check each reason they give against the readings and the manual. None of the studies reviewed here makes that comparison on a small aircraft piston engine.
