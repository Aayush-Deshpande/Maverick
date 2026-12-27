# Search in the manuals: how the method was chosen (27 Dec 2026, D120)

What was measured: the share of questions for which a passage from a right page is among the first five results ("recall@5"), with the
engine filter on. 99 questions in the words of an operator were written, with the pages that answer them, before any method was scored.
40 were drawn at random and kept aside; the choices below were made on the other 59. Data: `configs/knowledge/retrieval_eval.json`.
Seven documents, 896 passages. By chance: 0.08.

| Method (59 questions) | recall@5 | MRR | Decision |
|---|---|---|---|
| Before: pieces of 900 characters, word search (TF-IDF) | 0.53 | 0.39 | replaced |
| Cut along sections, better PDF reader, word search | 0.69 | 0.51 | cutting kept |
| the same, BM25 with word stems | 0.76 | 0.57 | |
| the same, meaning: all-MiniLM-L6-v2 | 0.88 | 0.70 | **kept** |
| meaning: bge-small / arctic-embed-xs / e5-small-v2 | 0.85 / 0.85 / 0.85 | 0.70 / 0.67 / 0.70 | no better |
| meaning: potion-base-8M / potion-retrieval-32M (no neural network at run time) | 0.69 / 0.73 | 0.49 / 0.53 | worse |
| MiniLM mixed with BM25 (rank fusion / weighted) | 0.81 / 0.85 | 0.72 / 0.70 | no better |
| MiniLM, then a re-ranking model (L2 / L6) on 15 passages | 0.81 / 0.93 | 0.73 / 0.80 | too slow: 0.4 / 1.1 s per question on the PC |
| Passages of 400 / 600 / 800 / 1200 characters, MiniLM | 0.85 / 0.83 / 0.85 / 0.88 | | 1200 |
| the same with the document's name in every passage | 0.88 / 0.85 / 0.88 / 0.90 | | name kept |

With 59 questions, differences below about 0.1 are within chance. Where methods were equal, the simpler one was taken.

**Final result (8-bit MiniLM, as in the server):** 0.88 (95 % range 0.80 to 0.95) on the 59, and **0.80 (0.68 to 0.93) on the 40 kept aside**,
where the old search reached 0.50. Five of the 40 are about our own documentation, which the old search did not hold; without
them it reached 0.57. One search takes 3 to 6 ms on one processor core of the PC; index and model take 82 MB.

**When nothing fits.** 16 questions have no answer in any document. A minimum score of 0.3 keeps every real question but stops only about
half of these, so the language model has to judge the rest; it is told to say that something is not in the documents.

Repeat: `python scripts/knowledge/evaluate.py` and `--held-back`. A test fails when recall@5 over all 99 falls below 0.80.
