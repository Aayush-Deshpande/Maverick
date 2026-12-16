"""Copilot conversation memory: the last few question/answer exchanges of one conversation, given to the language
model so follow-ups ("and the oil pressure?") have context. The live tools still supply every number (grounding
unchanged); the deterministic answer does not use memory.

Design: one in-process LRU (the server is the single simulation owner, D52): key = (visitor session, conversation
id), value = deque(maxlen=turns). O(1) per request, bounded by max_conversations x turns x answer_chars, no disk.
Kept server-side so a client cannot hand the model a forged history. Settings: configs/llm.json "memory"."""
from __future__ import annotations

import json
import threading
from collections import OrderedDict, deque
from pathlib import Path
from typing import Deque, Hashable, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[2]


class ConversationMemory:
    def __init__(self, turns: int, max_conversations: int, answer_chars: int) -> None:
        self.turns, self.max_conversations, self.answer_chars = turns, max_conversations, answer_chars
        self._store: "OrderedDict[Hashable, Deque[Tuple[str, str]]]" = OrderedDict()
        self._lock = threading.Lock()

    def history(self, key: Hashable) -> List[Tuple[str, str]]:
        with self._lock:
            d = self._store.get(key)
            if d is None:
                return []
            self._store.move_to_end(key)
            return list(d)

    def add(self, key: Hashable, question: str, answer_text: str) -> None:
        with self._lock:
            d = self._store.get(key)
            if d is None:
                d = self._store[key] = deque(maxlen=self.turns)
            self._store.move_to_end(key)
            d.append((question, answer_text[: self.answer_chars]))
            while len(self._store) > self.max_conversations:
                self._store.popitem(last=False)


_MEMORY: Optional[ConversationMemory] = None


def memory() -> ConversationMemory:
    global _MEMORY
    if _MEMORY is None:
        cfg = json.loads((ROOT / "configs" / "llm.json").read_text(encoding="utf-8"))["memory"]
        _MEMORY = ConversationMemory(int(cfg["turns"]), int(cfg["max_conversations"]), int(cfg["answer_chars"]))
    return _MEMORY
