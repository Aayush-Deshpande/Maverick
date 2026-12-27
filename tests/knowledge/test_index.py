"""The document search (D120): the index in data/knowledge fits its documents, and finds the right pages."""
import json

import pytest

from backend.knowledge.index import CONFIG, DATA, PASSAGES, ROOT, knowledge
from scripts.knowledge.build_index import fingerprint

DOCS = {d["id"]: d for d in json.loads(CONFIG.read_text(encoding="utf-8"))["documents"]}
STORED = json.loads((DATA / PASSAGES).read_text(encoding="utf-8"))
REBUILD = "out of date: run python scripts/knowledge/build_index.py and commit data/knowledge"


@pytest.mark.parametrize("doc", list(DOCS))
def test_the_index_is_up_to_date(doc):
    if not (ROOT / DOCS[doc]["path"]).exists():
        pytest.skip("this document is only on the developer's computer (docs/reference/SOURCES.txt)")
    assert STORED["sources"][doc] == fingerprint(DOCS[doc]), REBUILD


def test_every_passage_has_a_vector_and_a_place():
    k = knowledge()
    assert len(k.passages) == len(k._vectors) > 500 and {p["doc"] for p in k.passages} == set(DOCS), REBUILD
    assert all(p["page"] >= 1 for p in k.passages)


def test_a_manual_that_may_not_be_published_gives_places_only():
    closed = [d for d, x in DOCS.items() if not x["text"]]
    assert closed and not any("text" in p for p in STORED["passages"] if p["doc"] in closed)
    hit = knowledge().search("oil pressure below minimum during flight", "rotax_912is")[0]
    assert hit["page"] == 53 and "Oil pressure below minimum" in hit["section"] and "only its place" in hit["text"]


def test_only_documents_of_this_engine_are_searched():
    for engine in ("rotax_914", "austro_ae300"):
        allowed = {d["name"] for d in DOCS.values() if d["engines"] == "ALL" or engine in d["engines"]}
        assert {h["document"] for h in knowledge().search("oil temperature limits", engine, 50)} <= allowed


def test_nothing_is_found_for_an_unrelated_question():
    assert knowledge().search("who won the cricket match yesterday", "rotax_912is") == [] and knowledge().search("  ") == []


def test_search_quality_does_not_get_worse():
    """Measured 27 Dec 2026: 0.85 of all 99 questions; the search it replaced found 0.52."""
    items = json.loads((ROOT / "configs" / "knowledge" / "retrieval_eval.json").read_text(encoding="utf-8"))["questions"]
    found = [any(p["doc"] == q["doc"] and p["page"] in q["pages"] for _, p in knowledge().ranked(q["question"], q["engine"])[:5]) for q in items]
    assert sum(found) / len(found) >= 0.80


def test_the_model_is_loaded_once_when_two_requests_arrive_together(monkeypatch):
    import threading
    import time

    from backend.knowledge import index
    made = []
    monkeypatch.setattr(index, "_knowledge", None)
    monkeypatch.setattr(index, "Knowledge", lambda: (time.sleep(0.2), made.append(1), object())[2])
    threads = [threading.Thread(target=index.knowledge) for _ in range(4)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert len(made) == 1
