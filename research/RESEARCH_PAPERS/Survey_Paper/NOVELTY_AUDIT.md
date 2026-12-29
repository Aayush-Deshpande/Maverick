# What each paper can contribute

Research decision, 28 December 2026. Software engineering, agentic AI, ML and generative AI are the subject. UAV engine monitoring provides a concrete setting with changing data, specialist documents and consequences for wrong answers. No new engine physics, hardware or operational safety claim is needed.

## Recommendation

**Survey question.** When an AI system turns measurements into advice, which parts of that chain have researchers tested? Separate detection, diagnosis, prediction, retrieval and explanation. Compare evidence from an unseen machine with evidence from an unseen question. Count studies only where the metric applies. The contribution is an auditable comparison and a checklist, conditional on what extraction actually finds.

**Implementation question.** Can a tool-using assistant detect a claim that quotes a real value but assigns it to the wrong reading, time or engine, while still answering useful questions?

Working title: *Can a Maintenance Copilot Quote the Right Value for the Wrong Sensor? Evaluating Evidence Checks in a UAV Engine Digital Twin.*

The strongest candidate contribution is a set of paired tests on changing engine state and manuals, plus a verifier that checks what each value refers to. The primary outcome is whether fewer unsupported answers reach the user at comparable answer coverage. This is a proposal. The present system has a simpler check. Neither superiority nor priority has been established.

## Why this is a real software problem

[checks.py](../../../backend/agent/checks.py) collects allowed numbers from the current context and lookups, including permitted calculations. Its opening comment explicitly identifies a limitation. A correct number used for the wrong reading can pass. [converse.py](../../../backend/agent/converse.py) provides a fresh snapshot, history and manual evidence, supports bounded tool calls and checks streamed sentences. [Conversation tests](../../../tests/agent/test_converse.py) exercise lookup, retry, fallback and status rules. Passing those tests does not measure how often a generative model associates the right evidence with a claim.

Example test, with no invented telemetry. Select an observed snapshot with distinct temperatures for two channels in the same unit. Hold the question fixed and change which channel is requested. Both values are present. A verifier that checks only membership may accept either value. A verifier that checks the named channel should accept only the value tied to the request. Repeat with a current reading and an earlier reading. Include legitimate comparisons and conversions so that rejecting all numbers cannot win.

## Prior work and claim boundaries

The sources below are for the audit. Only IDs in the selected set belong in the survey. Publisher abstracts and preprints can identify overlap but cannot establish a performance comparison. This targeted search does not certify a first-in-field claim.

| Proposed claim | Closest evidence | Decision |
|---|---|---|
| A twin combining flight data, AI diagnosis and LLM reports | [Wei, Sections 7.7 to 7.9](https://www.sciencedirect.com/science/article/pii/S1000936126005388) already combines these and assesses real-data augmentation. | Describe the architecture as infrastructure. Drop any claim to be first to combine the components. |
| An agent that reads a twin and searches manuals | [Zhu, Tables 7 to 10](https://doi.org/10.3390/app16189247) separates routing, database and document tasks. [Xie, Tables 1 and 2](https://doi.org/10.1038/s41598-025-02643-2) covers UAV troubleshooting. | Retain as baselines. Ask whether the answer updates correctly when the same question is repeated after state changes. |
| Deterministic tools make an agent trustworthy | [Di Maggio, Sections 5 and 6](https://doi.org/10.3390/app16062812) demonstrates repeatable analyses. [Fahim, Sections 5.1 and 5.2](https://doi.org/10.3390/info17121197) already tests rule-only accuracy and contradictions against tools. | Never claim that checking values or adding rules is new. Compare the current check with a claim-specific check and a deterministic answer. |
| General hallucination mitigation in maintenance | [Lu, publisher abstract](https://doi.org/10.1016/j.ipm.2026.104762) covers aviation maintenance. [Galitsky and Rybalov, Section 8](https://doi.org/10.3390/pr14020322) tests competing explanations. [Luo, preprint](https://arxiv.org/abs/2612.13230) investigates tracking evidence during diagnosis. | Narrow the question to wrong associations across live snapshots, tool results and manuals. Obtain the full Lu article before a submission-level originality claim. |
| Numerical fact checking, citations or changing evidence as a new idea | [TabVer](https://aclanthology.org/2024.tacl-1.89/) addresses numerical claims over tables. [ALCE](https://aclanthology.org/2023.emnlp-main.398/) evaluates citations. [Time-series QA preprint](https://arxiv.org/abs/2610.05686) tests sensitivity to input evidence. | The opportunity lies in testing these failures together in multi-turn maintenance conversations, with answer coverage and latency measured. Generic verification and sensitivity tests already exist. |
| Model agreement as a novel trust signal | [Baddou et al.](https://www.mdpi.com/1424-8220/26/16/5239) use disagreement and confidence for escalation. [Shen et al., publisher record](https://doi.org/10.1016/j.engappai.2024.109159) already study cross-domain piston diagnosis. | Secondary ML experiment only. Compare with confidence at an equal referral rate and allow the simpler rule to win. |
| A better fly-inspired detector | [Dasgupta et al.](https://doi.org/10.1073/pnas.1814448115) establish novelty memory. [FlyNN](https://fl-icml.github.io/2021/papers/FL-ICML21_paper_23.pdf) already uses per-class memory. Our [detector experiment, Final test](../../experiments/fly_detector/README.md) improves the original implementation but fails to beat nearest neighbour. | Keep the magnitude ablation as a possible engineering result. Do not claim a superior detector or introduce a second main thesis. |
| RUL, displays, CAN or physics as primary novelty | [Life-model notes](../../docs/HOW_ANUMAAN_DECIDES.md), [N-CMAPSS](https://doi.org/10.3390/data6010005) and [Wu](https://doi.org/10.1007/s40747-025-02027-z) explain the evidence boundary. | Use model estimates as inputs to software tests. Do not infer verified service life, airworthiness or live integration. |

## Implementation study to run after the survey

**Proposed change.** Each generated factual claim points to its supporting tool output or document passage. Check the asset, channel, observation time, unit and value together. For a manual claim, verify document applicability and passage support. Distinguish an observation, a limit and a diagnosis. Give the assistant a way to request clarification or decline. Save both the original output and the delivered answer. No implementation changes were made during this audit.

**Cases.** Build paired questions on recorded snapshots. Change only the requested channel, time, active engine, evidence availability or manual applicability. Include ambiguous references, outdated conversational context, unavailable tools, unsupported causal assertions and contradictory evidence. Include unchanged answers as controls when an irrelevant reading changes. Keep edited stress cases separate from unmodified replay. Use actual snapshots or declared simulation. Never expose injected fault IDs or privileged model state to the assistant.

**Comparisons.** Run the same eligible questions and evidence budget through each condition. Record model version, prompt, decoding, retrieval settings, tool limits and test split before evaluation.

| Condition | What the comparison isolates |
|---|---|
| Deterministic lookup and response template | Whether language generation helps on questions that a direct lookup can answer |
| Model with snapshot and retrieved text, no interactive lookup | Value of additional tool use |
| Tool agent without post-generation checks, offline only | Errors produced before filtering |
| Current agent with existing checks | Value of today's guardrails |
| Same agent with the proposed claim checks | Incremental benefit of matching each fact to its source |

Replay identical raw answers through both verifiers first. Then run the full conversation separately to capture retries, refusals and fallback. Include an evidence-removal control and an irrelevant-evidence control. Report results separately on lookup, explanation and insufficient-evidence cases.

**Scoring.** The primary measure is the fraction of answered questions containing a contradicted or unsupported factual claim, at matched coverage of answerable questions. Also report the fraction of all questions answered incorrectly, correct answers blocked, appropriate refusals, unsupported causal claims, citation support, correct tool selection, response time and retry cost. Show raw counts and confidence intervals grouped by flight or scenario. Separate missing evidence from a fact contradicted by a reading. A truthful statement of an incorrect upstream diagnosis can be faithful to its source yet operationally wrong. Score those outcomes separately.

**Validation.** Freeze a split by flight or scenario family before prompt tuning. Keep paired variants together. Hold out engines where the data permit. Use independent labels for the expected answer and source, with blinded human review of ambiguous claims and recorded disagreements. Do not use the verifier being evaluated to produce its own answer key. Repeat stochastic calls across seeds where supported, disclose nondeterminism otherwise, and compare models when available. Use the same provider across conditions. No paid model calls have been made.

**Decision rule.** If the new check only lowers errors by refusing more questions, report that trade-off. If templates win on lookups, retain them as the baseline and test whether generation helps on explanations. If the current check already catches the proposed cases, publish no unsupported claim of incremental benefit. A well-documented failure analysis remains useful.

## Existing evidence and what it cannot show

| Evidence | Legitimate use | Boundary |
|---|---|---|
| [Simulation and fault memory, Results 1 to 3](../../experiments/fly_memory/README.md) | Generate repeatable scenarios and compare agreement with confidence. | Agreement gains vary by severity. The methods share observations and can agree on a mistake. |
| [NASA ACES, evaluation tables](../../experiments/aces_app/README.md) | REAL_FLIGHT. Replay observed readings and test time references and alarm burden. | Different analysis periods and calibration rules confound the before/after comparison. Previously inspected flights are development evidence. No confirmed UAV diagnostic accuracy follows. |
| [Marine diesel, Sections B to D](../../experiments/real_faults/README.md) | PUBLIC_PROXY. Direct comparison of confidence, agreement and drift effects under other loads. | These are marine faults. Keep this evidence separate from aircraft outcomes. |
| [Agent tests](../../../tests/agent/test_converse.py) | Establish which software behaviours already have regression coverage. | No real-model prevalence estimate, operator study or flight-safety claim. |

## Allocation and next action

The survey owns the cross-paper taxonomy, evidence counts and reporting checklist. The implementation paper owns ANUMAAN's design, original test cases, verifier, baselines, ablations and results. Cite prior methods wherever necessary. Do not publish the same original table or experimental result as a contribution of both papers.

Begin the survey with the selected 5.4 studies. During extraction record whether each study scores tool selection, source retrieval, numerical attribution, interpretation, refusal and the effect of changing evidence. If a study already supplies the proposed controlled comparison, revise the implementation claim before building it.
