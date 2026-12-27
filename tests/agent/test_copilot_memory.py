"""Copilot conversation memory: the last configs/llm.json memory.turns exchanges of ONE conversation (visitor + conversation id).
Other conversations never see them, and the store is bounded. That they reach the model: test_converse.py."""
from backend.agent.memory import ConversationMemory
from backend.agent.providers import settings

TURNS = settings()["memory"]["turns"]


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
