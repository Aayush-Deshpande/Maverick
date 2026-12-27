"""Search over the manuals and our own documentation by meaning (D120).

Everything it needs is in data/knowledge/, made beforehand by scripts/knowledge/build_index.py: the passages, one vector per
passage, and a small language model that turns a question into such a vector on the CPU (all-MiniLM-L6-v2, 8-bit, Apache-2.0).
The best passages are those whose vectors point the same way as the question's. All passages are compared, which takes far
less than a millisecond, so no vector database is needed; search() is the only thing the rest of the code knows about.
How the method was chosen, with numbers: docs/verification/knowledge_search_2026-12-27.md.
"""
from __future__ import annotations

import json
import threading
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "configs" / "knowledge" / "manuals.json"
DATA = ROOT / "data" / "knowledge"
MODEL, TOKENIZER, PASSAGES, VECTORS = "minilm-l6-v2.int8.onnx", "tokenizer.json", "passages.json", "vectors.npy"
MAX_TOKENS = 256                 # what the model was made for; longer text is cut


class Encoder:
    """Text -> vectors of length 1. One thread: the engine loop shares the processor."""

    def __init__(self, folder: Path = DATA) -> None:
        import onnxruntime
        from tokenizers import Tokenizer
        options = onnxruntime.SessionOptions()
        options.intra_op_num_threads = options.inter_op_num_threads = 1
        self._session = onnxruntime.InferenceSession(str(folder / MODEL), options, providers=["CPUExecutionProvider"])
        self._tokenizer = Tokenizer.from_file(str(folder / TOKENIZER))

    def __call__(self, text: str) -> np.ndarray:
        ids = self._tokenizer.encode(text).ids                 # [start] words [end]
        if len(ids) > MAX_TOKENS:
            ids = ids[:MAX_TOKENS - 1] + ids[-1:]
        tokens = np.array([ids], np.int64)
        out = self._session.run(None, {"input_ids": tokens, "attention_mask": np.ones_like(tokens), "token_type_ids": np.zeros_like(tokens)})[0][0]
        mean = out.mean(axis=0)                             # no padding, so every token counts
        return mean / np.linalg.norm(mean)


class Knowledge:
    def __init__(self, folder: Path = DATA, config: Path = CONFIG) -> None:
        cfg = json.loads(config.read_text(encoding="utf-8"))
        self.top, self.min_score = int(cfg["search"]["passages"]), float(cfg["search"]["min_score"])
        self.documents = {d["id"]: d for d in cfg["documents"]}
        self.passages: List[Dict[str, Any]] = json.loads((folder / PASSAGES).read_text(encoding="utf-8"))["passages"]
        self._vectors = np.load(folder / VECTORS).astype(np.float32)
        self._of_document = np.array([p["doc"] for p in self.passages])
        self.encode = lru_cache(maxsize=256)(Encoder(folder))      # the same question again costs nothing

    def ranked(self, question: str, engine_id: Optional[str] = None) -> List[Tuple[float, Dict[str, Any]]]:
        """Every passage that applies to the engine, best first."""
        allowed = [d for d, x in self.documents.items() if engine_id is None or x["engines"] == "ALL" or engine_id in x["engines"]]
        rows = np.flatnonzero(np.isin(self._of_document, allowed))
        scores = self._vectors[rows] @ self.encode(question)
        return [(float(scores[i]), self.passages[rows[i]]) for i in np.argsort(-scores)]

    def search(self, question: str, engine_id: Optional[str] = None, top: Optional[int] = None) -> List[Dict[str, Any]]:
        """The best passages, or an empty list when nothing in the documents is about the question."""
        if not question.strip():
            return []
        hits = [(s, p) for s, p in self.ranked(question, engine_id)[: top or self.top] if s >= self.min_score]
        return [self._hit(s, p) for s, p in hits]

    def _hit(self, score: float, p: Dict[str, Any]) -> Dict[str, Any]:
        d = self.documents[p["doc"]]
        return {"document": d["name"], "edition": d["edition"], "page": p["page"], "section": p["heading"], "score": round(score, 2),
                "text": p.get("text") or "(YOU CANNOT READ THIS PASSAGE: only its place is known. Tell the operator the section and page; do not say what it contains, and do not name it as the source of a value)"}


_knowledge: Optional[Knowledge] = None
_lock = threading.Lock()


def knowledge() -> Knowledge:
    global _knowledge
    if _knowledge is None:
        with _lock:                                         # two first questions must not both load the model
            if _knowledge is None:
                _knowledge = Knowledge()
    return _knowledge
