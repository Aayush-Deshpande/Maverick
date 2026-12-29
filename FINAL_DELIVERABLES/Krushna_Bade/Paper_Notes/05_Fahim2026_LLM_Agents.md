# Paper 5: The AI report sounds right, but is it true?

**Bearing Fault Diagnosis with Tool-Augmented LLM Agents: A Rule-Verified Multi-Agent System for Collaborative Manufacturing.** M. M. U. Fahim and others (University of Texas at El Paso), *Information* (MDPI), vol. 17, 2026. DOI 10.3390/info17121197. Indexed in Scopus.

## In one minute

Several LLM agents work together to find faults in bearings. They can call real analysis tools, and fixed rules check every fault they claim. Then the authors do something rare: they check if the written reports are **true**. Result: the agents are hardly better than the simple rules alone (67 against 66 %). Nearly every number in the reports is right, and still 79 of 100 reports contain a false statement.

## Terms you need

| Term | Meaning |
|---|---|
| Bearing | A ring with small balls that lets a shaft turn easily. Outer ring, inner ring, balls |
| Characteristic frequency | If the outer ring is damaged, each ball hits the damage. That gives a knock at a known rhythm. Every kind of damage has its own rhythm |
| Agent | LLM in a loop: it plans, calls tools, reads the result and decides the next step (ReAct pattern) |
| Multi-agent system | Several agents with different roles that work together or argue |
| Rule | Fixed logic written by a person. Always gives the same result |
| Escalation | Unclear cases go to a person |
| Grounded | Supported by the data |
| Location accuracy | How often the right damaged part was named |
| AUROC | 0.5 is guessing, 1 is perfect |

## The problem

LLM agents write convincing reports. But two questions are rarely tested: are they better than a simple method, and is what they write true?

## How it works, step by step

1. **Data:** vibration of 33 bearings from two public data sets. 360 test cases.
2. **Seven tools** for the agents, for example: calculate the spectrum, find the rhythm of a fault, ask a neural network.
3. **Five agents:** signal analyst, machine learning specialist, verifier, maintenance planner and coordinator, who writes the report. All use the same LLM (Qwen3 with 8 billion parameters).
4. **Two investigate separately** and claim a fault.
5. **The rule checks:** is the rhythm of this fault strong enough in the signal? If not, the claim is rejected.
6. **If things do not fit together,** a technician gets the case.
7. **Principle:** rules decide, LLMs explain, people solve unclear cases.
8. **Truth check:** a program compares the statements in 100 reports with the tool results. Two experts checked the checker.

## The results, and what the numbers mean

| System | Right place found |
|---|---|
| Rules alone, no LLM | **66.4 %** |
| Rules plus agents | **67.3 %** (not significantly better) |
| Agents without the rule (on a part of the cases) | 33 % instead of 59 % |

So the rules do the work, not the agents.

**The reports:**

- 95 to 100 % of the quoted **numbers** were right.
- But 79 of 100 reports had at least one **false statement**.
- **How is that possible?** The number is right, the meaning is wrong. Example from the paper: the report quotes a value of 7.88 correctly and calls it high. But healthy bearings on this machine have 15.6.
- The LLM was just as sure when it was wrong (0.94) as when it was right (0.95). Its confidence is worthless.
- One case took 11 minutes with the agents and 1 second with the rules.

## Deeper: how it works technically

- **The verification rule:** for each fault frequency and its 2nd and 3rd harmonic, take the log₂ ratio of the peak to the surrounding noise in the envelope spectrum and add them up. Fault accepted if the score is at least 3.9. This threshold is the 95th percentile of healthy data.
- **Agents:** Qwen3-8B, five role prompts, JSON tool calls, up to two debate rounds. 20,000 tokens and 7.7 tool calls per case.
- **Ablation:** without the rule the accuracy fell from 0.592 to 0.333. Without the debate or without one of the investigators it hardly changed.
- **LLM as verifier:** when an LLM had to apply the same explicit rule, it disagreed with the rule in about one of four cases.
- **Statement check:** statements that repeat one tool result were 96 to 97 % right. Statements that **interpret** were mostly wrong: 68 % of the claimed frequency matches and 90 % of the "high kurtosis" claims.
- **Confidence** predicted errors with AUROC 0.53, so practically not at all.

## Weak points

- Bearings and not engines.
- One small open LLM. A bigger model may write better.
- No test with real technicians.

## Our slide, part by part

- **Drawing:** vibration of a bearing → LLM agents call real tools → fixed rules check the fault → report: is it true? → technician for unclear cases.
- **Chart:** 66 % rules alone, 67 % rules plus AI agents. The bars are almost equal. **That is the message.**
- "79 of 100 reports" stands in the text. Say it slowly, it surprises everybody.

**You can say:** "For me this is the most surprising paper. The AI agents wrote nice reports, and nearly every number was right. Still, 79 out of 100 reports contained a false statement. For example, the report quotes a value correctly and calls it high, although it is normal for this machine. And the simple rules alone were just as good at finding the fault. So we made a clear decision: in our system the AI may explain, but it may not decide."

## What it has to do with ANUMAAN

- **Same principle:** statistics and fixed rules find the fault. The LLM only explains.
- **What we took:** before a sentence is shown, its numbers are compared with the live data. If a number is not there, the sentence is not shown. A sentence that calls the engine healthy during a CAUTION is also stopped.
- **Honest limit, and exactly this paper shows it:** our check compares numbers and not meanings. "7.88 is high" would pass. That is why the diagnosis, status and repair advice never come from the LLM.

## Questions that may come

1. **Is your assistant an agent?** A small one. It can call functions, for example to look up the history of a reading. It can only read and can never control the engine.
2. **Why not let the LLM decide?** It does not know when it is wrong, and the simple rules are just as good and always give the same answer.
3. **What is the use of the LLM then?** It turns numbers into words, answers follow-up questions and finds the right page in the manual.
4. **Would GPT-5 or Gemini be better?** Maybe better words. But the paper shows that a right number does not guarantee a true sentence.
5. **What is a multi-agent system?** Several LLMs with different roles. Here it gave no real advantage.

## If you remember only one sentence

An AI report can quote every number correctly and still be wrong, so rules should decide and the AI should explain.
