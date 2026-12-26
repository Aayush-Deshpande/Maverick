"""The live engine link (D104): another program is the engine, the application only listens."""
import math

import pytest

pytest.importorskip("can")
pytest.importorskip("cantools")

from fastapi import FastAPI                                             # noqa: E402
from fastapi.testclient import TestClient                               # noqa: E402

import backend.server.api_v1 as api_v1                                  # noqa: E402
from backend.physics.engine_config import available_engines             # noqa: E402
from backend.runtime.hub import RuntimeHub, load_runtime_settings       # noqa: E402
from backend.runtime.live_runtime import EngineOwnsControls, LiveEngineRuntime   # noqa: E402
from backend.server.state_builder import build_state                    # noqa: E402
from backend.sources.live_link import LiveCodec, LiveLink               # noqa: E402
from scripts.live.engine_side import EngineSide                         # noqa: E402

SETTINGS = load_runtime_settings()
ENGINE = "rotax_912is"


class Wall:
    t = 0.0

    def __call__(self):
        return self.t


class Rig:
    """The engine program and the application joined by a wire that can lose messages; no network needed."""

    def __init__(self, engine=ENGINE, warmup=424, seed=1101):
        self.wall, self.lose = Wall(), lambda n, i: False
        self.link = LiveLink(engine, 4, "LIVE-TEST", SETTINGS["live_link"], bus=object(), wall=self.wall)
        self.rt = LiveEngineRuntime(engine, seed=0, warmup_ticks=warmup, settings=SETTINGS, link=self.link)
        self.rt.ready = True
        self.side = EngineSide(engine, seed, self._send)

    def _send(self, arb_id, data):
        if not self.lose(self.side.n, arb_id):
            self.link.on_message(arb_id, data)

    def second(self):
        self.side.step()
        self.wall.t += 0.05
        return self.rt.tick()

    def run(self, n):
        return [self.second() for _ in range(n)]

    def learn(self):
        while self.rt.detector is None:
            self.second()
            if self.rt._fitting is not None:
                self.rt._fitting.join()
                assert self.rt.learn_error is None, self.rt.learn_error


@pytest.mark.parametrize("engine", available_engines())
def test_every_reading_crosses_the_bus_within_its_resolution(engine):
    codec, side = LiveCodec(), EngineSide(engine, 1101, lambda *_: None)
    frame = side.step()
    out, name, simulated = codec.decode({m.name: d for m, d in codec.encode(frame, 3, simulated=True)}, 4, "T")
    assert (name, simulated, out.engine_state) == (engine, True, frame.engine_state)
    for s in codec.sigs:
        head, _, key = s.path.partition(".")
        pick = lambda f: getattr(f, head) if not key else (getattr(f, head).get(key) if isinstance(getattr(f, head), dict) else  # noqa: E731
                                                          (getattr(f, head)[int(key)] if len(getattr(f, head)) > int(key) else None))
        before, after = pick(frame), pick(out)
        if before is None:
            assert after is None, s.path
        else:
            low = 0.0 if s.path.startswith("vibration") and before < 0 else before     # an amplitude is never sent below zero
            assert after == pytest.approx(low, abs=s.signal.scale / 2 + 1e-9), s.path


@pytest.fixture(scope="module")
def learned():
    rig = Rig()
    assert rig.rt.link_state()["state"] == "WAITING"
    first = rig.second()
    assert first.link["state"] == "LEARNING" and first.detection is None and first.status["level"] == "GO"
    rig.learn()
    rig.side.runup_left = 0
    rig.run(200)
    return rig


def test_it_learns_a_healthy_engine_and_then_names_a_fault_it_was_never_told(learned):
    healthy = learned.run(120)
    assert healthy[-1].link["state"] == "LIVE"
    assert sum(t.detection.confirmed for t in healthy) == 0 and {t.status["level"] for t in healthy} == {"GO"}
    learned.side.command("fault F23 1.0")
    after = learned.run(120)
    assert after[-1].hypotheses[0]["fault_id"] == "F23" and after[-1].status["level"] in ("CAUTION", "NO-GO")
    assert after[-1].truth.active_faults == [] and learned.rt.injected == []       # nothing here knew about it


def test_the_engines_clock_is_used_and_two_frames_at_once_are_both_seen(learned):
    before = learned.rt._tick_count
    learned.side.step()
    f = learned.side.step()
    tick = learned.rt.tick()
    assert learned.rt._tick_count == before + 2 and tick.frame.t == pytest.approx(f.t, abs=0.01)


def test_a_quiet_bus_withdraws_the_readings_and_says_so(learned):
    learned.wall.t += 10.0
    tick = learned.rt.tick()
    msg = build_state(tick, seq=1)
    assert msg.link.state == "STALE" and msg.link.age_s >= 10 and msg.status.level == "UNKNOWN"
    assert all(r.value is None for r in msg.readings.values())
    assert learned.second().link["state"] == "LIVE"


def test_a_lost_message_is_a_hole_not_an_old_value(learned):
    oil = learned.link.codec.db.get_message_by_name("ANU_FLUID").frame_id
    learned.lose = lambda n, i: i == oil
    incomplete = learned.link.incomplete
    tick = learned.second()
    learned.lose = lambda n, i: False
    assert tick.frame.fuel_flow is None and tick.frame.rpm is not None and learned.link.incomplete == incomplete + 1


def test_learning_leaves_out_frames_with_holes():
    rig = Rig()
    oil = rig.link.codec.db.get_message_by_name("ANU_FLUID").frame_id
    rig.lose = lambda n, i: i == oil and n % 40 == 7
    rig.learn()
    assert rig.rt.learn_error is None and rig.rt.detector.cal.n_frames < 424


def test_commands_are_refused_because_the_engine_owns_them():
    rt = Rig().rt
    for call in (lambda: rt.set_levers(throttle=50), lambda: rt.inject_fault("F23"), lambda: rt.engine_command("STOP"), rt.clear_faults,
                 lambda: rt.start_mission("x")):
        with pytest.raises(EngineOwnsControls):
            call()


def test_another_engines_frames_are_not_shown_as_this_one():
    rig = Rig()
    other = EngineSide("rotax_914", 1, rig._send)
    other.step()
    assert rig.link.take() == [] and rig.link.other_engine == 1


def test_a_sender_that_is_a_real_engine_is_labelled_so():
    rig = Rig()
    f, _ = rig.side.plant.step(1.0, 70.0, 5000.0, 10.0)
    for m, d in rig.link.codec.encode(f, 0, simulated=False):
        rig.link.on_message(m.frame_id, d)
    assert build_state(rig.rt.tick(), seq=1).evidence_class == "REAL_FLIGHT"
    rig.second()
    assert build_state(rig.rt.tick(), seq=2).evidence_class == "SIMULATION"


def test_the_link_is_off_by_default_and_the_api_refuses_commands_when_on(monkeypatch):
    monkeypatch.delenv(SETTINGS["live_link"]["engine_env"], raising=False)
    assert not any(isinstance(r, LiveEngineRuntime) for r in RuntimeHub([ENGINE], warmup_ticks=60).runtimes.values())
    monkeypatch.setenv(SETTINGS["live_link"]["engine_env"], ENGINE)
    hub = RuntimeHub([ENGINE, "rotax_914"], warmup_ticks=60)
    assert isinstance(hub.runtimes[ENGINE], LiveEngineRuntime) and hub.default_engine == ENGINE
    assert not isinstance(hub.runtimes["rotax_914"], LiveEngineRuntime)
    monkeypatch.setattr(api_v1, "_services", api_v1.Services(hub))
    from backend.server.main import engine_owns_controls
    app = FastAPI()
    app.include_router(api_v1.router)
    app.add_exception_handler(EngineOwnsControls, engine_owns_controls)
    client = TestClient(app)
    assert client.get("/api/v1/runtime/source").json()["live_engine"] == ENGINE
    r = client.post(f"/api/v1/engines/{ENGINE}/faults", json={"fault_id": "F23", "severity": 1.0})
    assert r.status_code == 409 and r.json()["detail"]["code"] == "ENGINE_OWNS_CONTROLS"
    assert client.post(f"/api/v1/engines/{ENGINE}/levers", json={"throttle_pct": 50}).status_code == 409
    assert client.post(f"/api/v1/engines/{ENGINE}/can/inject_spoof", json={"kind": "UNKNOWN_ID"}).status_code == 409
    assert client.post(f"/api/v1/engines/{ENGINE}/live/learn").status_code == 200
    assert client.post("/api/v1/engines/rotax_914/live/learn").status_code == 409


def test_an_unknown_live_engine_stops_the_server_at_start(monkeypatch):
    monkeypatch.setenv(SETTINGS["live_link"]["engine_env"], "no_such_engine")
    with pytest.raises(ValueError):
        RuntimeHub([ENGINE], warmup_ticks=60)


def test_clock_values_survive_long_running():
    assert math.isclose(LiveCodec().closing.get_signal_by_name("EngineClock").scale, 0.01)
