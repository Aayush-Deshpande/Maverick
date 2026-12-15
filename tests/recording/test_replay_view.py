"""UX-02: the Mission Replay scrubber reads a v1 recording. Markers come from the recorded decision timeline (status
changes, the FIRST confirmed detection, diagnoses); dials are the recorded readings at the scrubbed time, never
interpolated or invented."""
import json

from backend.recording.recorder import list_recordings
from backend.recording.replay_view import frame_at, manifest, summary
from backend.runtime.engine_runtime import EngineRuntime


def test_markers_and_frames_come_from_the_recording(tmp_path):
    rt = EngineRuntime("rotax_912is", seed=31, warmup_ticks=400)
    rt.calibrate()
    meta = rt.start_recording(root=tmp_path)
    ticks = []
    for i in range(240):
        if i == 40:
            rt.inject_fault("F23", severity=1.0, ramp_sec=20)
        t = rt.tick()
        ticks.append(t)
        rt.recorder.add_state(json.dumps({"seq": i}))
    rt.stop_recording()
    d = tmp_path / meta["sortie_id"]

    m = manifest(d)
    t0 = ticks[0].frame.t
    assert m["has_telemetry"] and abs(m["total_duration_sec"] - (ticks[-1].frame.t - t0)) < 1e-6
    kinds = [e["event_type"] for e in m["event_markers"]]
    assert kinds.count("DETECTION") == 1                                   # only the FIRST confirmed detection
    first = next(e for e in m["event_markers"] if e["event_type"] == "DETECTION")
    first_tick = next(t for t in ticks if t.detection and t.detection.confirmed)
    assert abs(first["mission_elapsed_sec"] - (first_tick.frame.t - t0)) < 1e-6
    assert first["mission_elapsed_sec"] > 0                                # after the injection, not at the start
    assert "STATUS" in kinds and "DIAGNOSIS" in kinds
    assert any("F23" in e["title"] for e in m["event_markers"] if e["event_type"] == "DIAGNOSIS")

    k = 120                                                                # a dial is the recorded reading itself
    f = frame_at(d, ticks[k].frame.t - t0)
    assert f["ENGINE_RPM"] == ticks[k].frame.rpm and f["OIL_PRESS_BAR"] == ticks[k].frame.oil_p
    assert f["CHT_C"] == max(ticks[k].frame.cht)
    assert f["AGL_M"] is None and f["AIRSPEED_KIAS"] is None             # not measured: null, never a number

    row = summary(list_recordings(tmp_path)[0])
    assert row["mission_id"] == meta["sortie_id"] and row["status"] == "COMPLETE" and row["has_telemetry"]
