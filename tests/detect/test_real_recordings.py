"""What a real engine sends that our simulator never did (found with NASA ACES flights, 26 Dec 2026): rounded readings that
stand still in steady flight, no vibration sensor, and altitudes above the tropopause."""
import copy
import math

import pytest

from backend.detect.sensor_fdi import SensorFDI
from backend.runtime.engine_runtime import EngineRuntime
from backend.sources import PlantSource

ENGINE = "rotax_914"
STEP = {"cht": 1.0, "egt": 4.0, "oil_t": 1.0, "coolant_t": 1.0, "oil_p": 0.1, "fuel_flow": 0.5, "map_kpa": 1.0, "rpm": 30.0, "fuel_p": 0.05, "bus_v": 0.2,
        "gearbox_t": 1.0, "batt_i": 0.5}


def rounded(frame):
    """The same reading as a coarse recorder stores it: smoothed and rounded, so steady flight gives repeated values."""
    f = copy.deepcopy(frame)
    for name, q in STEP.items():
        v = getattr(f, name)
        if isinstance(v, list):
            setattr(f, name, [round(x / q) * q for x in v])
        elif v is not None:
            setattr(f, name, round(v / q) * q)
    return f


def flight(n, seed=4, quiet=True):
    """Healthy flight with steady legs of five minutes; the plant's own sensor noise is taken out before rounding."""
    src = PlantSource(ENGINE, seed=seed)
    if quiet:
        src.sensors.sigma = lambda channel, value: 0.0
    for i in range(n):
        f, _ = src.step(1.0, throttle_pct=(60, 85, 70)[(i // 300) % 3], altitude_ft=8000, oat_c=5)
        yield rounded(f)


@pytest.fixture(scope="module")
def recorded():
    return list(flight(3600))


def test_steady_rounded_readings_are_not_called_broken(recorded):
    fdi = SensorFDI(ENGINE)
    fdi.learn(recorded[:1800])
    bad = [v for f in recorded[1800:] for v in fdi.validate(copy.deepcopy(f)).verdicts]
    assert not bad, {(v.channel, v.fault) for v in bad}


def test_without_a_healthy_record_the_strict_check_still_applies(recorded):
    fdi = SensorFDI(ENGINE)
    assert any(v.fault == "FROZEN" for f in recorded[:400] for v in fdi.validate(copy.deepcopy(f)).verdicts)


@pytest.fixture(scope="module")
def calibrated_on_record(recorded):
    rt = EngineRuntime(ENGINE, seed=0)
    rt.calibrate_from(recorded[:1800])
    return rt


@pytest.mark.parametrize("channel,within_s,why", [("coolant_t", 900, "longest on this engine"), ("fuel_flow", 900, "longest on this engine"),
                                                  ("rpm", 320, "expected value went")])
def test_a_really_stuck_sensor_is_found(recorded, calibrated_on_record, channel, within_s, why):
    """A sensor sticks in steady flight. It is found when it has stood still for far longer than on healthy flights, or
    sooner: when the engine changes, the twin's expected value moves (the next five-minute leg) and the reading does not."""
    rt, stuck, seen = copy.deepcopy(calibrated_on_record.detector), None, None
    fdi = copy.deepcopy(calibrated_on_record.sensor_fdi)
    for i, f in enumerate(copy.deepcopy(recorded[1800:3000])):
        if i >= 60:
            stuck = getattr(f, channel) if stuck is None else stuck
            setattr(f, channel, stuck)
        r = fdi.validate(f)
        rt.score(f, shielded_channels=r.quarantined)
        fdi.expect(rt.cal)
        assert set(r.quarantined) <= {channel}, (i, r.quarantined)
        if r.verdicts and seen is None:
            seen, detail = i, r.verdicts[0].detail
    assert seen is not None and seen - 60 <= within_s and why in detail, (seen, detail)


def test_a_missing_accelerometer_gives_no_vibration():
    rt = EngineRuntime(ENGINE, seed=0, warmup_ticks=400)
    rt.calibrate()
    f, _ = rt.source.step(1.0, throttle_pct=70, altitude_ft=5000, oat_c=10)
    f.vibration_orders = {}
    assert rt.ingest(f).frame.vibration_orders == {}


def test_published_vibration_is_exactly_what_the_source_measured():
    rt = EngineRuntime(ENGINE, seed=0, warmup_ticks=400)
    rt.calibrate()
    f, _ = rt.source.step(1.0, throttle_pct=70, altitude_ft=5000, oat_c=10)
    sent = dict(f.vibration_orders)
    assert sent and rt.ingest(f).frame.vibration_orders == sent


@pytest.mark.parametrize("alt_ft", [35000, 36089, 36200, 45000, 60000])
def test_the_whole_pipeline_runs_through_the_tropopause(alt_ft):
    rt = EngineRuntime(ENGINE, seed=0, warmup_ticks=400)
    rt.calibrate()
    for _ in range(8):
        f, _ = rt.source.step(1.0, throttle_pct=70, altitude_ft=8000, oat_c=5)
        f.alt = float(alt_ft)
        t = rt.ingest(f)
    assert t.glide and math.isfinite(t.glide["still_air_range_km"]) and t.detection is not None


def test_an_impossible_altitude_is_no_evidence_not_a_crash():
    rt = EngineRuntime(ENGINE, seed=0, warmup_ticks=400)
    rt.calibrate()
    for _ in range(8):
        f, _ = rt.source.step(1.0, throttle_pct=70, altitude_ft=8000, oat_c=5)
        f.alt = 90000.0
        t = rt.ingest(f)
    assert t.glide is None
    assert all(z == 0.0 for z, c in zip(t.detection.z_raw, t.detection.channel_names) if c.startswith(("cht", "egt", "map")))
