# Copilot plan (27 Dec 2026): one conversation for chat and voice

Status: DONE on 27 Dec 2026 (approved by Prasad the same day; what differs from the plan is in section 8). Branch Beta only. No deploy, no main, no cost.

## 1. What the code looks like today (measured)
- Backend: 217 modules, 30,173 lines. The server reaches 118 modules, 16,234 lines (imports traced from `backend/server/main.py`).
- Two copilots exist. The live one is `agent/orchestrator.py` + `tools.py` (394 lines). The old one is `agent/copilot.py` (1,168 lines);
  only tests import it.
- Two document searches exist. Live: `knowledge/manual_index.py` (words only). Old: `knowledge/retrieval` and `knowledge/loaders`
  (488 lines, needs PyTorch); only the old copilot uses them.
- `agent/llm_engine.py` (424 lines): the live copilot uses its start-up and settings only, not its chat functions.
- `agent/diagnostic_agent.py` (320 lines) is loaded by the server only because `agent/__init__.py` imports it.
- `voice/` (362 lines) and `foundation/` (218 lines): only tests, or nothing, use them. The browser does the voice.
- Two copilot screens repeat the same work: `UnifiedCopilot.tsx` (821 lines) and `CopilotPanel.tsx` (326).
- The model starts each question with the engine's name only. Alerts, events, trends, controls, flight conditions, mission, glide range
  and the second opinion can never reach it. On the live server the Rotax 912 manual and both EASA certificates are missing.
- Live answers took 7.0 and 7.5 s (two questions). Word search finds a right page in the top 5 for 64 % of 33 questions; a small
  meaning-based model 79 % (difference +15 points, 95 % interval 0 to +33).

## 2. Target
```
message -> gate -> context (always) + memory + knowledge search -> streamed model call (look-up rounds only if needed, 3 calls at most)
        -> sentence check -> chat or voice                      -> measurements
```
| Module | Job | Size limit |
|---|---|---|
| `agent/context.py` | the engine now, from state, history and event log | 150 lines |
| `agent/converse.py` | one message from start to end | 200 |
| `agent/checks.py` | numbers and status of every sentence | 100 |
| `agent/providers.py` | Gemini and Ollama streaming; replaces `llm_engine.py` | 150 |
| `agent/gemini_pool.py`, `memory.py`, `guardrails.py` | kept, small changes | as now |
| `knowledge/index.py` | split, embed, search by meaning and by words; replaces `manual_index.py` | 200 |
| `server/copilot_api.py` | the endpoint, limits and counters, taken out of `api_v1.py` | 120 |
| `hooks/useCopilot.ts` | one conversation shared by both screens | 150 |
| `hooks/useVoice.ts` | listen, speak, interrupt | 150 |

`context.py`, `converse.py` and `providers.py` exist as uncommitted drafts from a trial and are reviewed against this plan first.

## 3. Rules
1. One way to do each thing. The old path is archived in the same step in which the new one passes its tests. No switch between an old and
   a new copilot: going back means the previous release (`deploy/oracle/README.md`).
2. Injected faults never reach the model (`tests/test_no_truth_leak.py`).
3. The copilot only reads. It may propose an action (start a recording, acknowledge an alert, create a work order); the operator confirms it
   with a button. It never proposes injecting a fault, moving an engine control or signing off a repair.
4. The engine loop never waits for the copilot. At most 4 answers at once.
5. Settings (limits, model, number of passages) live in `configs/llm.json`, not in code.
6. No new service: no vector database, queue or framework. Vectors are one array in memory (798 passages: 0.03 ms, 1.2 MB). The search has
   one interface, so a database can replace it later.
7. A new package needs an ARM64 wheel for Python 3.13 and a measured benefit.
8. Tests are ported when code is archived (D38), never dropped to make the suite pass.
9. Natural conversation replaces the fixed 7-section answer of D45. Steps, lists or tables only where they help. New decision entry in step 7.
10. Chat text is not written to the logs, only counts and times.

### 3.1 Agent loop
- A simple question takes 1 model call, a harder one up to 3. Hard stop on calls and on time; then it answers with what it has.
- Look-ups in one round run in parallel. Fault registry and engine limits are exact look-ups, not document search.
- The screen shows what was looked up, what was found and how long it took.

### 3.2 Knowledge search
| Stage | Choice | Tested, kept only if it helps |
|---|---|---|
| Ingestion | PDFs read once when the image is built; headers and footers removed; page numbers and file version kept | a better table reader |
| Chunking | by section; tables and procedures stay whole | small pieces for the search, the full section for the model |
| Context | each piece starts with its document and headings | |
| Index | vectors and a word index in memory, tagged by engine and document | several small embedding models |
| Query | "why?" is completed from the chat and the present diagnosis, without a model call | the agent rewrites a failed search |
| Retrieval | engine filter first | meaning, words, or both |
| Ranking | duplicates and weak matches dropped | a small re-ranking model on our server |
| Loop | look, judge, search again once, or say "not in the manuals" | |
| Grounding | every number checked; document and page shown | |

Not used: vector database, GraphRAG (the fault registry already links fault, cause, parts and repair), several model-made versions of a
question, paid ranking.

About 100 questions: 60 for the choices, 40 held back for the final score. One change at a time, in the order chunking, embedding, query,
combining, re-ranking. First test (33 questions, right page in the top 5): meaning alone 0.79, words today 0.64, mixed 0.64. So combining is
not assumed to be better.

### 3.3 Limits (targets, not yet measured unless stated)
First words under 1.5 s; under 4,000 input tokens per message; search under 50 ms; under 300 MB extra memory; 10 messages per minute per
visitor; a daily limit for the whole site (kept low until the free Gemini quota is known); at most 4 answers at once.

### 3.4 When something fails
| Failure | What the visitor gets |
|---|---|
| one Gemini key exhausted | the next key answers |
| all keys resting, or Gemini down | an answer from live data and the fault registry, with a plain notice |
| answer stops half way | the finished sentences, marked as incomplete |
| a sentence has a number or status that is not in the data | the sentence is held back |
| nothing found in the manuals | "not in the manuals" |
| visitor closes the page or interrupts | the call is cancelled |
| limit reached | a plain message saying when to try again |

## 4. Steps
| # | Step | Done when |
|---|---|---|
| 1 | Finish and commit the open work. Private simulations stay switched off unless the browser tests pass with the Oracle settings | backend, frontend and browser tests green |
| 2 | Context + conversation + checks + providers | every row of "always sent" is tested; 1 call for a simple question, 3 at most; spoken answers write numbers as digits so that they are checked |
| 3 | Knowledge search as in 3.2. Adds the EASA certificates and our docs pages; the 912 manual gives page references only | better than today's search on the 40 held-back questions; limits of 3.3 measured |
| 4 | One shared chat and voice hook; both screens use it; natural voice; interrupting; spoken status changes | checked in a real browser, desktop and phone |
| 5 | Limits of 3.3, failures of 3.4, counters | every row of 3.4 tested; works with Gemini off |
| 6 | 100 questions and 30 conversations on all five engines | no wrong status, no invented number |
| 7 | Archive the replaced code, docs, decision entries, commit | section 5 is empty; imports traced again |

Each step is its own commit.

## 5. Code that goes to `archive_tracked/` in step 7 (or earlier, with its replacement)
| Code | Lines | Replaced by |
|---|---|---|
| `agent/copilot.py` | 1,168 | `converse.py` |
| `agent/orchestrator.py`, `agent/tools.py` | 394 | `converse.py`, `context.py` |
| `agent/llm_engine.py` | 424 | `providers.py` |
| `knowledge/retrieval/`, `knowledge/loaders/`, `knowledge/manual_index.py` | 594 | `knowledge/index.py` |
| `voice/` | 362 | the browser |
| `foundation/` | 218 | nothing uses it |
| `agent/diagnostic_agent.py` | 320 | fault registry; first check `ml/detection_pipeline.py`, which imports it |

About 3,480 lines out, about 1,000 in. The other unused backend modules (about 10,000 lines: `ml`, `evaluation`, `telemetry`,
`reliability`, `graph` and others) are NOT part of this plan. Some are research or test tools. They need their own list and Prasad's OK.

## 6. Quality checks at every commit
- `ruff`, `tsc`, `eslint`; full backend suite in parallel parts; timing test alone; Vitest; Playwright.
- `/code-review` on the diff. No function over about 50 lines, no copied block, comments say why and not what.
- Speed of the 20x loop and memory measured before and after.

## 7. Open points
- Free Gemini quota per day, per project and not per key: read it at https://aistudio.google.com/rate-limit (Prasad). Also whether the 4 keys
  belong to different projects. One third-party guide says 500 requests per project; not confirmed by Google.
- Free-tier messages may be used by Google to improve its products: fine for simulated data, not for real DRDO data (use Ollama there).
- Copyright: the two Rotax 914 manuals are already in the public repository.

## 8. What came out differently
- First words within 1.5 s: not reached. Google's free tier alone needs 1 to 4 s.
- Look-ups are not run in parallel: they take milliseconds.
- `agent/diagnostic_agent.py` stays: `ml/detection_pipeline.py` uses it.
- The index is made beforehand and stored in the repository, so the image build reads no PDFs. The offered actions are recording and acknowledging;
  work orders already open by themselves.
- A natural voice in the browser (Kokoro) needs 5 to 11 s per sentence: left out. The best voice of the browser is used.
- 99 search questions instead of 100, and 87 messages in 30 conversations.
