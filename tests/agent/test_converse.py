"""The conversation (D120): checked sentences, look-ups, buttons, memory and what happens when the model fails."""
import pytest

from backend.agent.backup import backup_answer
from backend.agent.checks import allowed_numbers, contradicts, is_grounded
from backend.agent.context import snapshot
from backend.agent.converse import MAX_CALLS, converse
from backend.agent.gemini_pool import GeminiUnavailable
from backend.agent.lookups import TOOLS, Lookups
from tests.agent.picture import CONFIG, FAULT, STATE, Runtime, Scripted, Trends, faults

LIVE = snapshot(STATE, CONFIG, Runtime(), None, faults)
PAGE = {"document": "Operators Manual X", "edition": "Ed. 2", "page": 53, "section": "4.9) Oil pressure", "score": 0.6, "text": "Oil pressure below minimum: reduce power"}


def lookups(search=lambda q: [PAGE]):
    return Lookups("e1", search, lambda e: {"engine_id": e, "status": {"level": "GO"}}, lambda: [FAULT], Trends())


def talk(model, message="why?", **kw):
    events = list(converse(message, LIVE, model, tools=TOOLS, call=lookups(), backup=lambda: "from the data", **kw))
    return "".join(e["text"] for e in events if e["type"] == "text"), events[-1], events


# ---- checks ----
def test_numbers_must_be_in_the_data_and_the_status_is_never_contradicted():
    text, done, _ = talk(Scripted(["The engine is fine. Oil pressure is 0.6 bar. ", "The pump lost 43 % of its flow. About 40 hours left."]))
    assert "0.6 bar" in text and "40 hours" in text and "43" not in text and "fine" not in text
    assert done["held_back"] == 2 and done["by"] == "scripted"


@pytest.mark.parametrize("sentence,ok", [
    ("It fell by 3.4 bar.", True), ("It is 82 % likely.", True), ("It fell by 2.9 bar.", False), ("About thirty-seven kilometres.", True),
    ("About sixty-three kilometres.", False), ("See 4.9.1 for that.", True), ("2. Check the oil level.", True), ("At 9,100 feet.", True)])
def test_what_counts_as_known(sentence, ok):
    live = {"readings": {"Oil pressure": {"now": 0.6}}, "earlier": {"60 min ago": {"Oil pressure": 4.0}}, "p": 0.82, "km": 37, "ft": 9100}
    assert is_grounded(sentence, allowed_numbers(live)) is ok


def test_european_decimals_are_the_same_number():
    allowed = allowed_numbers({}, "Compression ratio 10,5:1, displacement 1,352 cm3")
    assert is_grounded("Compression ratio 10.5, displacement 1352.", allowed) and not is_grounded("Ratio 105.", allowed)


def test_a_grade_or_standard_must_be_in_the_data():
    """Found 27 Dec 2026: asked for the oil of an engine whose manual it cannot read, the model named one from memory."""
    text, done, _ = talk(Scripted(["Use API/ACE-SF motorcycle oil. "], ["The manual covers it on page 53."]), documents=[{**PAGE, "text": "(cannot read)"}])
    assert "ACE" not in text and done["held_back"] == 1 and "page 53" in text
    text, done, _ = talk(Scripted(["Use oil with API class SG. The status is NO-GO, so check the EGT."]), documents=[{**PAGE, "text": "API classification SG or higher"}])
    assert "SG" in text and "EGT" in text and done["held_back"] == 0


def test_healthy_claims():
    assert contradicts("Everything is fine.", "NO-GO") and contradicts("Nothing's wrong.", "CAUTION")
    assert not contradicts("Everything is fine.", "GO") and not contradicts("The engine is not okay.", "NO-GO")


# ---- the loop ----
def test_a_simple_question_costs_one_call():
    text, done, _ = talk(Scripted(["Because the pump is weak."]))
    assert (text, done["model_calls"], done["notice"], done["incomplete"]) == ("Because the pump is weak.", 1, None, False)


def test_it_looks_something_up_and_names_the_page():
    model = Scripted([{"name": "search_documents", "args": {"query": "low oil pressure"}}], ["Reduce power, see the manual, page 53."])
    text, done, events = talk(model)
    assert {"type": "working", "on": ["search_documents"]} in events and "Oil pressure below minimum: reduce power" in model.seen[1]["turns"][-1]["text"]
    assert done["looked_up"] == ["search_documents"] and [s["page"] for s in done["sources"]] == [53] and done["model_calls"] == 2


def test_the_number_of_calls_is_bounded_and_the_last_one_has_no_tools():
    model = Scripted(*[[{"name": "search_documents", "args": {"query": "x"}}]] * MAX_CALLS)
    text, done, _ = talk(model)
    assert len(model.seen) == MAX_CALLS and model.seen[-1]["tools"] == [] and text == "from the data" and done["by"] == "data"


def test_a_slow_answer_gets_no_further_lookups():
    model, now = Scripted([{"name": "search_documents", "args": {"query": "x"}}], ["Done."]), iter([0.0, 0.0, 99.0, 99.0])
    talk(model, clock=lambda: next(now))
    assert model.seen[1]["tools"] == []


def test_an_answer_that_was_held_back_is_tried_once_more():
    model = Scripted(["It lost 43 % of its flow."], ["The pump is weak."])
    text, done, _ = talk(model)
    assert text == "The pump is weak." and "43 %" in model.seen[1]["turns"][-1]["text"] and done["looked_up"] == []


def test_a_button_is_offered_and_nothing_is_done():
    model = Scripted([{"name": "propose_action", "args": {"action": "start_recording"}}], ["Press the button to start it."])
    text, done, events = talk(model, "record this")
    assert {"type": "action", "action": "start_recording", "label": "Start recording"} in events and model.seen[1]["tools"] == []


def test_a_tool_call_written_as_text_is_not_shown():
    text, _, _ = talk(Scripted(['Here you go.\npropose_action(action="start_recording")']))
    assert text.strip() == "Here you go."


def test_the_conversation_reaches_the_model_before_the_new_message():
    model = Scripted(["It is at 0.6 bar."])
    talk(model, "and the oil pressure?", history=[("what is wrong?", "low oil pressure")])
    turns = model.seen[0]["turns"]
    assert [(t["role"], t["text"]) for t in turns[:-1]] == [("user", "what is wrong?"), ("assistant", "low oil pressure")]
    assert turns[-1]["text"].endswith("OPERATOR: and the oil pressure?")


def test_spoken_answers_have_their_own_instructions():
    typed, spoken = Scripted(["Yes."]), Scripted(["Yes."])
    talk(typed)
    talk(spoken, spoken=True)
    assert "spoken conversation" in spoken.seen[0]["system"] and "spoken conversation" not in typed.seen[0]["system"]


# ---- failures ----
def test_no_connection_gives_an_answer_from_the_data_and_plain_words():
    text, done, _ = talk(Scripted([ConnectionError("ollama not running")]))
    assert text == "from the data" and "ollama not running" in done["error"] and "ollama" not in done["notice"]["text"]


def test_it_says_when_the_model_is_back():
    _, done, _ = talk(Scripted([GeminiUnavailable("quota", 1000.0)]))
    assert done["notice"]["code"] == "quota" and done["notice"]["retry_at"] == 1000.0


def test_an_answer_that_breaks_off_keeps_its_sentences_and_says_so():
    text, done, _ = talk(Scripted(["The pump is weak. And the", TimeoutError("cut")]))
    assert text == "The pump is weak." and done["incomplete"] and done["by"] == "scripted"


def test_without_a_model_there_is_no_apology():
    text, done, _ = talk(None)
    assert text == "from the data" and done["notice"] is None and done["model_calls"] == 0


# ---- look-ups ----
def test_lookups_tell_the_model_what_went_wrong():
    look = lookups(lambda q: [])
    assert look("search_documents", {"query": "tyres"})["passages"] == [] and "no tool" in look("inject_fault", {})["error"]
    assert "error" in look("fault_information", {"fault": "battery loss"})                   # a loose match would be another fault
    assert look("fault_information", {"fault": "oil pressure loss"})["ata_chapter"] == "79" and "error" in look("other_engine", {"wrong": 1})
    assert "error" in look("propose_action", {"action": "stop_engine"}) and "error" in look("reading_history", {"reading": "tyre", "minutes": 5})


def test_reading_history_ends_with_the_newest_value():
    points = lookups()("reading_history", {"reading": "oil pressure", "minutes": 10})["minutes_ago_and_value"]
    assert points[-1][0] == 0 and points[0][1] > points[-1][1] and 5 <= len(points) <= 14


# ---- the answer without a model ----
@pytest.mark.parametrize("question,expected", [
    ("What is going on?", "NO-GO"), ("Why is this happening?", "Pump capacity falls"), ("What should I do now?", "land as soon as possible"),
    ("How do I repair it?", "Inspect the oil pump"), ("How much time do I have?", "4 min"), ("Where can I land if the engine stops?", "Leh"),
    ("What changed in the last minutes?", "normal band"), ("How high is the oil pressure?", "0.6 bar"), ("write me a poem about cricket", "I can tell you about")])
def test_backup_answers_what_was_asked(question, expected):
    assert expected in backup_answer(question, LIVE)


def test_backup_explains_how_the_system_works_from_our_documentation():
    assert "page 53" in backup_answer("How do you detect a fault?", LIVE, [{**PAGE, "score": 0.4}])


def test_backup_quotes_the_manual_when_the_question_is_about_it():
    assert "page 53" in backup_answer("what does the manual say about oil grades", LIVE, [{**PAGE, "score": 0.7}])
