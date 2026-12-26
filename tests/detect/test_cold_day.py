"""A healthy engine is not reported on a cold day (found 27 Dec 2026: every calibration point was on a warmer day than standard, and
the AE300 was in alarm 67 % of the time in air colder than standard)."""
import pytest

from backend.evaluation.tail import calibrated
from backend.runtime.engine_runtime import _WARM_SCHEDULE
from backend.sim.atmosphere import isa_temperature_c

ENGINES = ("austro_ae300", "rotax_912is", "rotax_914", "rotax_915is", "vrde_jayem_2_2l")


def test_the_calibration_covers_cold_and_hot_days_at_low_and_high_altitude():
    dev = [(alt, oat - isa_temperature_c(alt)) for _, alt, oat in _WARM_SCHEDULE]
    for part in ([d for a, d in dev if a <= 9000], [d for a, d in dev if a > 9000]):
        assert min(part) <= -10 and max(part) >= 5


@pytest.mark.parametrize("engine", ENGINES)
def test_a_healthy_engine_raises_no_alarm_on_a_cold_day(engine):
    src, det = calibrated(engine, 1001)
    alarm = n = 0
    for lever, alt, dev in ((71.0, 5200.0, -13.0), (91.0, 4700.0, -4.0), (52.0, 6000.0, -9.0)):
        for _ in range(300):
            f, _ = src.step(1.0, throttle_pct=lever, altitude_ft=alt, oat_c=isa_temperature_c(alt) + dev)
            alarm += det.score(f).confirmed
            n += 1
    assert alarm / n <= 0.01, f"{alarm} of {n} s in alarm"


@pytest.mark.parametrize("engine,seed", [("austro_ae300", 1002), ("austro_ae300", 1003), ("vrde_jayem_2_2l", 1004)])
def test_a_diesels_own_breathing_is_learned_and_a_healthy_one_reads_as_expected(engine, seed):
    """Full-load fuel is limited by the injectors in cold air and by the air in warm air. Where that changes depends on the tail's
    breathing: assumed nominal, a healthy AE300 (1002) read 3 to 4 noise widths hot at cruise and was named F11."""
    src, det = calibrated(engine, seed)
    egt = [i for i, n in enumerate(det.cal.channel_names()) if n.startswith("egt_")]
    for lever, alt, dev in ((70.0, 8000.0, 11.0), (70.0, 4000.0, -10.0)):
        z = []
        for k in range(300):
            f, _ = src.step(1.0, throttle_pct=lever, altitude_ft=alt, oat_c=isa_temperature_c(alt) + dev)
            z.append(det.score(f).z_raw[egt].mean())
        assert abs(sum(z[150:]) / 150) < 1.5
