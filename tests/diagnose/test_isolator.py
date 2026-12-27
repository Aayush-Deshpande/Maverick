"""M3-05 Bayesian isolation: the closed-form severity marginal is right, a quiet residual stays NOMINAL, a one-channel
offset is a SENSOR hypothesis while a coupled pattern is the PROCESS fault (with its cylinder), and on the plant the
injected fault leads the posterior (calibrated signatures from seeds 11/12, test tail seed 1001: disjoint, D17)."""
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.integrate import quad

from backend.diagnose.directive import directive
from backend.diagnose.isolator import BayesianIsolator, _log_marginal
from backend.evaluation.tail import calibrated
from backend.status.evaluator import load_status_config

ENGINE = "rotax_912is"


def test_severity_marginal_matches_numerical_integration():
    rng = np.random.default_rng(0)
    z, m, var = rng.normal(size=6), rng.normal(size=6), 0.7
    ll, s_hat = _log_marginal(z, m, var, 0.0, 1.5)
    # same constants dropped as in the closed form: exp(-0.5 |z - s m|^2 / var), uniform prior on [0, 1.5]
    num, _ = quad(lambda s: np.exp(-0.5 * np.sum((z - s * m) ** 2) / var) / 1.5, 0.0, 1.5)
    assert ll == pytest.approx(np.log(num), rel=1e-6)
    assert 0.0 <= s_hat <= 1.5


def _isolator():
    names = [f"cht_{i}" for i in range(1, 5)] + [f"egt_{i}" for i in range(1, 5)] + ["oil_p", "oil_t", "fuel_flow", "map_kpa", "rpm"]
    return BayesianIsolator(ENGINE, names), names


def test_quiet_residual_is_nominal_and_offsets_are_typed():
    iso, names = _isolator()
    iso.update(np.random.default_rng(1).normal(0.0, 0.3, len(names)))
    assert iso.posterior()[0].kind == "NOMINAL"
    iso.reset()
    z = np.zeros(len(names))
    z[names.index("cht_3")] = 6.0                       # one sender reads high, nothing coupled moves
    for _ in range(30):
        iso.update(z)
    top = iso.posterior()[0]
    assert top.kind == "SENSOR" and top.channel == "cht_3"


def test_process_signature_with_location_is_recovered():
    iso, names = _isolator()
    fid, kind, cyl, ch, m, _p = next(h for h in iso.hyp if h[0] == "F01" and h[2] == 3)
    for _ in range(30):
        iso.update(0.4 * m)                              # misfire on cylinder 3 at 40 % of the calibrated size
    top = iso.posterior()[0]
    assert (top.fault_id, top.cylinder, top.kind) == ("F01", 3, "PROCESS")
    assert top.severity == pytest.approx(0.4, abs=0.05)
    d = directive([h.to_dict() for h in iso.posterior()])
    assert d["fault_id"] == "F01" and "3" in d["maintenance_action"]["text"] and d["ata_chapter"]


@pytest.mark.parametrize("fault_id,cylinder,channel,expect", [
    ("F01", 3, None, ("F01", 3, None)),
    ("S02", None, "cht[2]", ("S02", None, "cht_2")),
    ("F13", None, None, ("F13", None, None)),
])
def test_injected_fault_leads_on_the_plant(fault_id, cylinder, channel, expect):
    src, det = calibrated(ENGINE, 1001)
    iso = BayesianIsolator(ENGINE, det.cal.channel_names())
    op = (70.0, 7000.0, 15.0)
    for _ in range(200):
        f, _ = src.step(1.0, throttle_pct=op[0], altitude_ft=op[1], oat_c=op[2])
        iso.update(det.score(f).z_raw)
    src.apply(SimpleNamespace(fault_id=fault_id, cylinder=cylinder, channel=channel, severity=0.8, ramp_s=60.0,
                              t0_s=src.now()))
    for _ in range(300):
        f, _ = src.step(1.0, throttle_pct=op[0], altitude_ft=op[1], oat_c=op[2])
        iso.update(det.score(f).z_raw)
    top = iso.posterior(det.cal.sensor_coupling(f))[0]
    assert (top.fault_id, top.cylinder, top.channel) == expect, top
    assert top.posterior > 0.5


def _offset_run(iso, names, offset_at, seconds=180.0, dt=0.25):
    """Feed one channel's offset over time (no coupling); the posterior is read at the runtime's cadence."""
    top = None
    for k in range(int(seconds / dt) + 1):
        t = k * dt
        z = np.zeros(len(names))
        z[names.index("oil_t")] = offset_at(t)
        iso.update(z)
        top = iso.posterior(t=t)[0]
    return top


def test_a_growing_sensor_offset_is_a_drift_and_a_held_one_is_a_bias():
    """S03 vs S02 by time behaviour: a drift keeps growing at a steady rate; a bias ramps in and holds. The
    residual pattern (one channel) is the same, so only the trend can tell them apart."""
    iso, names = _isolator()
    drift = _offset_run(iso, names, lambda t: 0.3 * t)                         # linear growth
    assert drift.kind == "SENSOR" and drift.channel == "oil_t" and drift.fault_id == "S03", drift
    iso, names = _isolator()
    bias = _offset_run(iso, names, lambda t: 20.0)                              # step, then held
    assert bias.kind == "SENSOR" and bias.fault_id == "S02", bias
    iso, names = _isolator()
    ramped = _offset_run(iso, names, lambda t: 40.0 * min(max(t - 20.0, 0.0) / 30.0, 1.0))  # registry 30 s ramp
    assert ramped.fault_id == "S02", ramped


def test_a_held_oil_pressure_loss_stays_diagnosed_after_the_oil_heats_up():
    """Found in the 17 Dec UI walkthrough: on the 914, F23 led for about 15 sim minutes and then, as the oil
    temperature kept rising toward its new steady state, the lead went to F26 (bearing wear). A held fault keeps
    its diagnosis: the signature covers the settled consequence, not only the first minutes."""
    engine = "rotax_914"
    src, det = calibrated(engine, 1001)
    iso = BayesianIsolator(engine, det.cal.channel_names())
    op = (75.0, 5000.0, 20.0)
    for _ in range(200):
        f, _ = src.step(1.0, throttle_pct=op[0], altitude_ft=op[1], oat_c=op[2])
        iso.update(det.score(f).z_raw)
    src.apply(SimpleNamespace(fault_id="F23", cylinder=None, channel=None, severity=0.8, ramp_s=5.0, t0_s=src.now()))
    leads = []
    for k in range(1800):
        f, _ = src.step(1.0, throttle_pct=op[0], altitude_ft=op[1], oat_c=op[2])
        iso.update(det.score(f).z_raw)
        if f.engine_state != "RUNNING":                       # without oil it seizes; a stopped engine is not diagnosed (D102)
            break
        if k >= 120 and k % 60 == 0:
            leads.append(iso.posterior(det.cal.sensor_coupling(f))[0].fault_id)
    assert set(leads) == {"F23"} and len(leads) >= 10, leads


def _leads(engine, fault_id, channel=None, cylinder=None, severity=1.0):
    src, det = calibrated(engine, 1001)
    iso = BayesianIsolator(engine, det.cal.channel_names())
    op = (60.0, 9000.0, 10.0)
    out = []
    for k in range(240):
        if k == 40:
            src.apply(SimpleNamespace(fault_id=fault_id, cylinder=cylinder, channel=channel, severity=severity, ramp_s=10.0,
                                      t0_s=src.now()))
        f, _ = src.step(1.0, throttle_pct=op[0], altitude_ft=op[1], oat_c=op[2])
        iso.update(det.score(f).z_raw)
        if k >= 60:
            out.append(iso.posterior(det.cal.sensor_coupling(f), t=f.t)[0])
    return out


@pytest.mark.parametrize("channel", ["egt[1]", "egt[3]"])
@pytest.mark.parametrize("fault_id", ["S02", "S03"])
def test_one_bad_exhaust_sensor_never_grounds_the_engine(fault_id, channel):
    """Found in the 25 Dec browser run: a strongly biased exhaust sensor on the 912 was called F07 injector stuck open,
    which is NO-GO at once. A hazard needs a second reading that agrees (D91)."""
    leads = _leads("rotax_912is", fault_id, channel=channel)
    confident = load_status_config()["hypothesis_posterior_min"]["value"]          # what the status evaluator acts on
    assert not [h for h in leads if h.fault_id == "F07" and h.posterior >= confident]


@pytest.mark.parametrize("engine", ["rotax_912is", "rotax_915is", "austro_ae300", "vrde_jayem_2_2l"])
@pytest.mark.parametrize("severity", [0.6, 1.0])
def test_a_real_stuck_open_injector_is_still_called(engine, severity):
    late = _leads(engine, "F07", cylinder=2, severity=severity)[60:]
    assert sum(h.fault_id == "F07" and h.cylinder == 2 for h in late) >= 0.9 * len(late), [h.fault_id for h in late[::20]]
