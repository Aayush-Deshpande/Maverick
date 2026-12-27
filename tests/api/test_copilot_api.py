"""POST /api/v1/copilot/chat (D120): streaming, limits, separate conversations, and what happens when a page is closed."""
import asyncio
import json
import logging
import threading

import pytest
from fastapi.testclient import TestClient

import backend.server.api_v1 as api_v1
from backend.agent import memory as memory_module
from backend.runtime.hub import RuntimeHub
from backend.server import copilot_api
from backend.server.main import app
from backend.server.security import RateLimiter
from tests.agent.picture import Scripted

E, OTHER = "rotax_912is", "rotax_914"


@pytest.fixture(scope="module")
def client():
    hub = RuntimeHub(engines=[E, OTHER])
    hub.calibrate_all(parallel=False)
    hub.tick_all(force_all=True)
    api_v1._services = api_v1.Services(hub)
    with TestClient(app) as c:
        c.hub = hub
        yield c
    api_v1._services = None


@pytest.fixture(autouse=True)
def fresh(monkeypatch):
    for name in ("PER_MINUTE", "PER_DAY", "ADDRESS_PER_MINUTE", "MODEL_CALLS"):
        monkeypatch.setattr(copilot_api, name, RateLimiter(1000, 60.0))
    monkeypatch.setattr(memory_module, "_MEMORY", None)


def model(monkeypatch, *calls):
    m = Scripted(*calls)
    monkeypatch.setattr(copilot_api, "provider", lambda: m)
    return m


def say(client, message="how is it?", chat="c1", visitor="visitor-one", engine=E, **kw):
    return client.post("/api/v1/copilot/chat", json={"engine_id": engine, "message": message, "conversation_id": chat, **kw},
                       headers={"X-ANUMAAN-Session": visitor})


def events(reply):
    return [json.loads(x[6:]) for x in reply.text.splitlines() if x.startswith("data: ")]


def test_an_answer_is_streamed_as_events(client, monkeypatch):
    model(monkeypatch, ["All good. ", "The status is GO."])
    r = say(client)
    assert r.headers["content-type"].startswith("text/event-stream")
    got = events(r)
    assert [e["type"] for e in got] == ["text", "text", "done"] and got[-1]["by"] == "scripted"
    assert "error" not in got[-1] and "held" not in got[-1]


def test_a_conversation_is_remembered_and_belongs_to_one_visitor(client, monkeypatch):
    m = model(monkeypatch, *[["Fine."]] * 4)
    say(client, "first question")
    say(client, "second question")
    say(client, "same chat id, other visitor", visitor="visitor-two")
    say(client, "other chat", chat="c2")
    assert [len(s["turns"]) for s in m.seen] == [1, 3, 1, 1] and m.seen[1]["turns"][0]["text"] == "first question"


def test_it_can_look_at_another_engine(client, monkeypatch):
    m = model(monkeypatch, [{"name": "other_engine", "args": {"engine_id": OTHER}}], ["Both are fine."])
    client.hub.tick_all(force_all=True)
    say(client, "compare with the 914")
    sent = m.seen[1]["turns"][-1]["text"]
    assert f'"engine_id":"{OTHER}"' in sent and "Manifold pressure" in sent


def test_a_short_question_is_searched_for_with_and_without_the_conversation():
    """"Can I use normal aircraft engine oil?" lost its page when the question before it was mixed in."""
    look = copilot_api._first_look
    before, live = [("How long can I run the starter motor at once?", "10 seconds")], {"diagnosis": "none"}
    assert look("Can I use normal aircraft engine oil?", live, before, OTHER)[0]["page"] == 32
    ill = {"diagnosis": [{"name": "OIL_PRESSURE_LOSS"}]}
    assert any("Oil pressure" in h["section"] for h in look("what does the manual say?", ill, [("is it safe?", "no")], E))


def test_limits_are_told_in_plain_words(client, monkeypatch):
    model(monkeypatch, *[["Fine."]] * 9)
    monkeypatch.setattr(copilot_api, "PER_MINUTE", RateLimiter(2, 60.0))
    assert [say(client).status_code for _ in range(3)] == [200, 200, 429] and say(client, visitor="visitor-two").status_code == 200
    monkeypatch.setattr(copilot_api, "PER_MINUTE", RateLimiter(100, 60.0))
    monkeypatch.setattr(copilot_api, "PER_DAY", RateLimiter(1, 86400.0))
    assert say(client).status_code == 200 and "back tomorrow" in say(client).json()["detail"]["message"]


def test_changing_the_visitor_id_does_not_get_round_the_limit(client, monkeypatch):
    model(monkeypatch, *[["Fine."]] * 9)
    monkeypatch.setattr(copilot_api, "ADDRESS_PER_MINUTE", RateLimiter(3, 60.0))
    assert [say(client, visitor=f"visitor-{i:03d}").status_code for i in range(4)] == [200, 200, 200, 429]


def test_the_copilot_goes_on_when_the_sites_share_of_the_model_is_used_up(client, monkeypatch):
    m = model(monkeypatch, ["Fine."])
    monkeypatch.setattr(copilot_api, "MODEL_CALLS", RateLimiter(1, 86400.0))
    say(client)
    done = events(say(client, "what is going on?"))[-1]
    assert len(m.seen) == 1 and done["by"] == "data" and "status is" in done["text"] and done["notice"]["code"] == "quota"


def test_when_everyone_asks_at_once_the_rest_is_answered_without_the_model(client, monkeypatch):
    m = model(monkeypatch, ["Fine."])
    monkeypatch.setattr(copilot_api, "WRITING", threading.BoundedSemaphore(1))
    monkeypatch.setitem(copilot_api.LIMITS, "wait_s", 0.05)
    copilot_api.WRITING.acquire()
    done = events(say(client))[-1]
    copilot_api.WRITING.release()
    assert m.seen == [] and done["notice"]["code"] == "busy"
    say(client)
    assert copilot_api.WRITING.acquire(blocking=False)                  # given back after the answer


def test_closing_the_page_stops_the_model():
    stopped = []

    def answer():
        try:
            while True:
                yield {"type": "text", "text": "more. "}
        finally:
            stopped.append(True)

    async def read_two_and_leave():
        stream = copilot_api._events(answer())
        await anext(stream)
        await anext(stream)
        await stream.aclose()
    asyncio.run(read_two_and_leave())
    assert stopped == [True]


def test_a_crash_is_an_event_not_a_broken_stream(client, monkeypatch):
    monkeypatch.setattr(copilot_api, "converse", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    got = events(say(client))
    assert got == [{"type": "failed"}]
    assert copilot_api.WRITING.acquire(blocking=False)
    copilot_api.WRITING.release()


def test_what_is_said_is_not_written_to_the_log(client, monkeypatch, caplog):
    model(monkeypatch, ["The secret answer."])
    with caplog.at_level(logging.DEBUG):
        say(client, "a secret question")
    assert "answer by scripted" in caplog.text and "secret" not in caplog.text


def test_wrong_requests(client):
    assert say(client, engine="no_such_engine").status_code == 404
    assert say(client, "x" * 501).status_code == 422 and say(client, "").status_code == 422 and say(client, chat="../x").status_code == 422


def test_status_shows_the_documents_and_counts(client, monkeypatch):
    model(monkeypatch, ["Fine."])
    say(client)
    s = client.get("/api/v1/copilot/status").json()
    assert s["passages"] > 500 and s["since_start"]["messages"] >= 1 and any(not d["full_text"] for d in s["documents"])
