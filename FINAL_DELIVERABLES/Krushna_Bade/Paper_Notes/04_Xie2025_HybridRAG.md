# Paper 4: An open-book exam for the language model

**An intelligent guided troubleshooting method for aircraft based on HybirdRAG.** ("Hybird" is a typing mistake in the original title.) X. Xie and others, *Scientific Reports* (Nature portfolio), vol. 15, 2025. DOI 10.1038/s41598-025-02643-2. Indexed in Scopus.

## In one minute

A language model (LLM) can invent facts. In aircraft repair that is dangerous. HybridRAG gives the LLM an open-book exam: before it answers, it searches the repair documents in three ways, by vectors, by keywords and in a knowledge graph. The hallucination rate falls from 35 % with normal vector RAG to 17 %. Better, but not good enough to trust it alone.

## Terms you need

| Term | Meaning |
|---|---|
| Hallucination | The model says something false that sounds right |
| RAG | Retrieval-augmented generation: retrieve passages, put them into the prompt, generate the answer from them |
| Embedding, vector | A dense vector for a text, trained so that texts with similar meaning have a high cosine similarity |
| Vector search | Nearest neighbours in the embedding space. Good for meaning, weak for exact codes |
| BM25 | Classic ranking by keywords: term frequency × inverse document frequency, with a correction for the length of the text. Good for exact codes like ECAM 501 |
| Knowledge graph | A network of facts: *fuel pump failure* → causes → *low pressure* → triggers → *warning 501* |
| Triple | One fact in the graph: thing, relation, thing |
| Reranking | A cross-encoder reads question and passage **together** and gives a relevance score. More exact than comparing two embeddings, but slower, so it only sorts the top candidates |

## The problem

Vector search finds similar texts but no chain of causes. Keyword search finds exact codes but no meaning. A graph knows causes but has no detailed instructions. Each one alone is not enough.

## How it works, step by step

1. **Build the graph:** a network reads the documents and collects facts about faults, causes and parts. Data: 1,000 repair records and 20 MB of manuals of a UAV.
2. **A question comes in**, for example "the engine does not start".
3. **Three searches at the same time:**
   - vector search: similar cases,
   - BM25: exact words and codes,
   - graph search: follow the chain fault → cause → part. An agent looks deeper if the result is not enough.
4. **Reranking:** sort everything, keep the best 10.
5. **Answer:** the LLM writes the answer only from these texts, step by step.

## The results, and what the numbers mean

100 real troubleshooting questions:

| Method | Quality of the answer (F1) | Hallucination rate | Time per question |
|---|---|---|---|
| Vector RAG | 77 % | **35 %** | 33 s |
| Graph RAG | 80 % | 24 % | 34 s |
| **HybridRAG** | **85 %** | **17 %** | 41 s |

**What does 35 % mean exactly?** Another LLM acted as a judge. It compared each answer with the right one and gave a score between 0 (nothing invented) and 1 (all invented). 35 % is the average. So it does not mean exactly 35 wrong answers.

82 of the 100 questions were about faults that were not in the documents. There it was still good (15 % hallucination).

## Deeper: how it works technically

- **Building the graph:** a BERT-based tagger (an improved CasRel) extracts triples such as ⟨fuel pump, isPartOf, fuel system⟩ from the text. Schema: 5 entity types, 8 relations, 18 attributes.
- **Graph search:** starts at the entities of the question and expands to depth 3. A planner agent goes deeper if the result is not enough, at most 5 rounds.
- **Reranker:** cross-encoder, input [CLS] question [SEP] passage [SEP], one score per pair. Top 10 go into the prompt.
- **LLM:** Qwen2-72B on four RTX 3090.
- **F1 here** is token overlap between the generated and the correct answer, as in question answering benchmarks.
- **No significance test** was done. The authors say so.

## Weak points

- 17 % is still too much for aircraft repair.
- An LLM as judge can also make mistakes.
- It needs strong hardware: four big graphics cards.
- No test with real technicians.

## Our slide, part by part

- **Drawing:** question from the technician → three searches (vector, keyword, graph) → best passages after reranking → language model uses only these → answer with a source.
- **Chart:** 35 % against 17 %. Lower is better.
- **Key words:** RAG, embedding, reranking. For engineers you can use them directly.

**You can say:** "Everybody has seen ChatGPT invent something. When you repair an aircraft, that is dangerous. This paper gives the model an open-book exam. Before it answers, it does a vector search, a keyword search and a search in a knowledge graph of faults and causes. The hallucination rate falls from 35 to 17 percent. That is much better, but you still cannot trust it blindly. And this leads me to the next paper."

## What it has to do with ANUMAAN

| | HybridRAG | Our assistant |
|---|---|---|
| Search | vector, keyword, graph | semantic (vector) search in 900 passages |
| Live data | no | yes: the engine state at this moment is always in the prompt |
| Reranking | yes | no. We tested it: more than one second per question on our small server |
| Who decides | the LLM guides the technician | fixed rules decide, the LLM explains |
| Safety | none after the answer | every number in the answer is checked against the data |

## Questions that may come

1. **Why don't you use a knowledge graph?** Our fault list already contains cause, effect and repair for all 44 faults. The assistant gets this directly.
2. **What is the difference between RAG and fine-tuning?** Fine-tuning changes the model. RAG only gives it texts to read. New documents work at once.
3. **Which embedding model do you use?** all-MiniLM-L6-v2 with 384 numbers per text. It runs on the server's own processor.
4. **Why no vector database?** 900 passages are few. Comparing with all takes less than a millisecond.
5. **Can your assistant hallucinate?** Yes, in words. But a number that is not in the data is not shown, and it cannot change the diagnosis.

## If you remember only one sentence

Search first, then answer: this cuts hallucinations in half, but it does not remove them.
