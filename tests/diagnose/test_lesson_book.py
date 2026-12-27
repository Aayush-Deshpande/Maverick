"""D118: what the fault memory learned from signed-off repairs survives a restart, on the operators' own installation only."""
import json

import numpy as np
import pytest

import backend.diagnose.lesson_book as lesson_book
from backend.diagnose.fly_memory import FlyMemory
from backend.diagnose.isolator import BayesianIsolator
from backend.diagnose.lesson_book import LessonBook
from backend.evaluation.tail import calibrated
from backend.runtime.engine_runtime import EngineRuntime
from backend.runtime.sessions import clone_runtime

ENGINE = "rotax_912is"
KEY = ("NEW", "PROCESS", None, None)


@pytest.fixture(scope="module")
def isolator():
    _, det = calibrated(ENGINE, 1001)
    return BayesianIsolator(ENGINE, det.cal.channel_names())


def pattern(n, seed=2):
    return np.random.default_rng(seed).normal(size=n)


def test_a_new_memory_knows_what_the_old_one_learned(isolator, tmp_path):
    z = pattern(len(isolator.channels))
    old, book = FlyMemory(isolator), LessonBook(tmp_path / "e.json")
    old.learn(KEY, z)
    book.add(KEY, z, isolator.channels)
    new = FlyMemory(isolator)
    assert new.recall(z)[0]["fault_id"] != "NEW"
    assert LessonBook(tmp_path / "e.json").teach(new, isolator.channels) == 1
    assert new.learned == 1 and new.recall(z)[0] == old.recall(z)[0]


def test_a_missing_reading_stays_missing(isolator, tmp_path):
    z = pattern(len(isolator.channels))
    z[0] = np.nan
    LessonBook(tmp_path / "e.json").add(KEY, z, isolator.channels)
    assert json.loads((tmp_path / "e.json").read_text(encoding="utf-8"))["lessons"][0]["z"][0] is None
    m = FlyMemory(isolator)
    LessonBook(tmp_path / "e.json").teach(m, isolator.channels)
    assert m.recall(z)[0]["fault_id"] == "NEW"


def test_lessons_of_other_channels_are_left_out(isolator, tmp_path):
    book = LessonBook(tmp_path / "e.json")
    book.add(KEY, [1.0, 2.0], ["a", "b"])
    m = FlyMemory(isolator)
    assert book.teach(m, isolator.channels) == 0 and m.learned == 0


def test_the_book_stays_small_and_keeps_the_newest(tmp_path, monkeypatch):
    monkeypatch.setattr(lesson_book, "KEEP", 3)
    book = LessonBook(tmp_path / "e.json")
    for i in range(5):
        book.add((f"F{i}", "PROCESS", None, None), [float(i)], ["a"])
    assert [x["key"][0] for x in LessonBook(tmp_path / "e.json").lessons] == ["F2", "F3", "F4"]


def test_an_unreadable_book_is_kept_aside(tmp_path):
    (tmp_path / "e.json").write_text("{broken", encoding="utf-8")
    assert LessonBook(tmp_path / "e.json").lessons == []
    assert (tmp_path / "e.unreadable.json").read_text(encoding="utf-8") == "{broken"


def test_an_engine_calibrated_later_still_gets_its_lessons(tmp_path):
    """A live engine (D104) learns what is normal only after start-up; its memory is built then."""
    probe = EngineRuntime(ENGINE, seed=1001, warmup_ticks=600)
    probe.calibrate()
    z = pattern(len(probe.isolator.channels))
    LessonBook(tmp_path / "e.json").add(KEY, z, probe.isolator.channels)
    rt = EngineRuntime(ENGINE, seed=1001, warmup_ticks=600)
    assert rt.keep_lessons(LessonBook(tmp_path / "e.json")) == 0
    rt.calibrate()
    assert rt.fly_memory.learned == 1 and rt.fly_memory.recall(z)[0]["fault_id"] == "NEW"


def test_a_signed_off_repair_is_written_down_but_not_a_visitors(tmp_path):
    rt = EngineRuntime(ENGINE, seed=1001, warmup_ticks=600)
    rt.calibrate()
    rt.keep_lessons(LessonBook(tmp_path / "e.json"))
    z = pattern(len(rt.isolator.channels))
    visitor = clone_runtime(rt, None)
    visitor._cases["F23"] = (("F23", "PROCESS", None, None), z)
    visitor.complete_repair("F23")
    assert visitor.fly_memory.learned == 1 and not (tmp_path / "e.json").exists()
    rt._cases["F23"] = (("F23", "PROCESS", None, None), z)
    rt.complete_repair("F23")
    assert [x["key"][0] for x in LessonBook(tmp_path / "e.json").lessons] == ["F23"]
