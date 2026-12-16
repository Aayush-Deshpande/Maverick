"""Copilot conversation memory: the last configs/llm.json memory.turns exchanges of ONE conversation (visitor session +
conversation id) go to the model before the new question; other conversations never see them; the store is bounded."""
import json
from pathlib import Path

from backend.agent.memory import ConversationMemory
from backend.agent.orchestrator import answer

ROOT = Path(__file__).resolve().parents[2]
TURNS = json.loads((ROOT / "configs" / "llm.json").read_text(encoding="utf-8"))["memory"]["turns"]


def test_keeps_the_last_turns_per_conversation_only():
    mem = ConversationMemory(turns=TURNS, max_conversations=2, answer_chars=50)
    for i in range(TURNS + 3):
        mem.add(("s1", "c1"), f"q{i}", f"a{i}" * 40)
    h = mem.history(("s1", "c1"))
    assert [q for q, _ in h] == [f"q{i}" for i in range(3, TURNS + 3)]
    assert all(len(a) <= 50 for _, a in h)
    assert mem.history(("s2", "c1")) == [] and mem.history(("s1", "c2")) == []   # another visitor / chat sees nothing
    mem.add(("s2", "c1"), "x", "y")
    mem.add(("s3", "c1"), "x", "y")                       # over max_conversations: the oldest conversation goes
    assert mem.history(("s1", "c1")) == []


class _Recorder:
    name = "recorder"

    def __init__(self):
        self.seen = None

    def step(self, messages, tools):
        self.seen = messages
        return {"content": "", "tool_calls": []}


class _Tools:
    def schemas(self):
        return []

    def call(self, name, args):
        return {"status": {"level": "GO"}} if name == "get_engine_state" else {}


def test_history_reaches_the_model_before_the_new_question(monkeypatch):
    import backend.agent.orchestrator as orch
    monkeypatch.setattr(orch, "template_answer", lambda tools, e, r: {k: "-" for k, _ in orch.SECTIONS})
    monkeypatch.setattr(orch, "sources_for", lambda r, t, e: [])
    p = _Recorder()
    answer(_Tools(), "eng", "and the oil pressure?", p, history=[("what is wrong?", "low oil pressure")])
    roles = [(m["role"], m["content"]) for m in p.seen[1:]]
    assert roles == [("user", "what is wrong?"), ("assistant", "low oil pressure"), ("user", "and the oil pressure?")]
