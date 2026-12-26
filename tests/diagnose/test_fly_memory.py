"""D92: the fly-inspired fault memory recognises a fault at any size, admits an unknown one, learns from one example without
disturbing the others, and never changes what the rest of the app decides."""
import copy

import numpy as np
import pytest

from backend.diagnose.fly_memory import FlyMemory
from backend.diagnose.isolator import BayesianIsolator
from backend.evaluation.tail import calibrated
from backend.physics.engine_config import available_engines
from backend.runtime.engine_runtime import EngineRuntime

ENGINE = "rotax_912is"


@pytest.fixture(scope="module")
def memory():
    _, det = calibrated(ENGINE, 1001)
    return FlyMemory(BayesianIsolator(ENGINE, det.cal.channel_names()))



def test_the_size_of_a_deviation_does_not_change_its_tag(memory):
    z = np.random.default_rng(1).normal(size=memory.wiring.shape[1] // 2)
    assert np.array_equal(memory.tag(z), memory.tag(7.5 * z)) and memory.tag(z).sum() == memory.active
    assert not memory.tag(np.zeros_like(z)).any() and memory.recall(np.zeros_like(z)) == []


def test_random_patterns_are_mostly_called_unfamiliar(memory):
    """Measured 26 Dec: 6 to 10 % of random patterns pass as familiar, so the label is a hint and never a guarantee."""
    rng = np.random.default_rng(5)
    n = memory.wiring.shape[1] // 2
    assert np.mean([memory.opinion(rng.normal(size=n), None)["familiar"] for _ in range(200)]) <= 0.2


def test_one_example_teaches_a_new_fault_and_leaves_the_others_alone(memory):
    m = copy.deepcopy(memory)
    z = np.random.default_rng(2).normal(size=m.wiring.shape[1] // 2)
    assert m.recall(z)[0]["fault_id"] != "NEW"
    before = {k: v.copy() for k, v in m.memory.items()}
    m.learn(("NEW", "PROCESS", None, None), z)
    noisy = 3.0 * z + 0.05 * np.random.default_rng(3).normal(size=len(z))
    after = m.opinion(noisy, {"fault_id": "NEW", "kind": "PROCESS", "channel": None})
    assert after["matches"][0]["fault_id"] == "NEW" and after["familiar"] and after["agrees"] and after["learned_examples"] == 1
    assert all(np.array_equal(m.memory[k], v) for k, v in before.items())


@pytest.mark.parametrize("engine", available_engines())
def test_every_fault_the_isolator_knows_has_a_memory(engine):
    _, det = calibrated(engine, 1001)
    iso = BayesianIsolator(engine, det.cal.channel_names())
    keys = {k[0:3] for k in FlyMemory(iso).memory if k[1] == "PROCESS"}
    assert keys == {(h[0], h[1], h[2]) for h in iso.hyp if h[1] == "PROCESS" and np.any(h[4])}


def _fly(with_memory):
    rt = EngineRuntime(ENGINE, seed=1001, warmup_ticks=600)
    rt.calibrate()
    if not with_memory:
        rt.fly_memory = None
    rt.source.inject_fault("F21", severity=1.0, ramp_sec=20)
    out, opinions = [], []
    for _ in range(160):
        t = rt.tick(1.0)
        out.append((t.hypotheses, t.status["level"], [r["code"] for r in t.status["reasons"]], bool(t.detection and t.detection.confirmed)))
        opinions.append(t.second_opinion)
    return rt, out, opinions


def test_advice_never_changes_the_decision_and_a_signed_off_repair_is_learned():
    rt, with_it, opinions = _fly(True)
    _, without, none = _fly(False)
    assert with_it == without and none == [None] * len(none)
    assert opinions[0] is None and opinions[-1]["matches"][0]["fault_id"] == "F21" and opinions[-1]["agrees"]
    for (hyps, *_), opinion in zip(with_it, opinions):                 # silent while "nothing is wrong" leads
        assert opinion is None or hyps[0]["fault_id"]
    rt.complete_repair("F21")
    assert rt.fly_memory.learned == 1 and rt._second_opinion is None
    rt.complete_repair("F21")                                          # nothing new was diagnosed: nothing to learn
    rt.complete_repair(None)
    assert rt.fly_memory.learned == 1
