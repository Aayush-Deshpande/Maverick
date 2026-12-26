"""The state message reports the MEASURED speed (D80). Seen on an ARM server on 26 Dec 2026: 22-28x shown, 18-20x real."""
import random

import pytest

from backend.server.speed import SpeedMeter


def run(meter, steps, dt_of):
    wall = sim = 0.0
    for k in range(steps):
        wall += dt_of(k)
        sim += 1.0
        meter.update(sim, wall)
    return wall, sim


def test_uneven_ticks_do_not_raise_the_reported_speed():
    """20 ticks/s on average, but bunched: 10 ms and 90 ms in turn. Averaging 1/interval would say 55x."""
    m = SpeedMeter()
    run(m, 400, lambda k: 0.01 if k % 2 else 0.09)
    assert m.time_scale == pytest.approx(20.0, rel=0.03) and m.rate_hz == pytest.approx(20.0, rel=0.03)


def test_random_jitter_and_a_stall():
    rng, m = random.Random(0), SpeedMeter()
    wall, sim = run(m, 200, lambda k: rng.expovariate(20.0))
    span = m.window_s
    assert m.time_scale == pytest.approx(sim / wall, rel=0.35)
    m2 = SpeedMeter()
    run(m2, 100, lambda k: 0.05)
    m2.update(101.0, 5.0 + 2.0)                                   # the server hung for two seconds
    assert m2.time_scale < 20.0 * (span - 1.5) / span + 1.0


def test_it_follows_a_real_change_within_the_window():
    m, wall, sim = SpeedMeter(), 0.0, 0.0
    for dt in [0.05] * 200 + [0.1] * 200:
        wall += dt
        sim += 1.0
        m.update(sim, wall)
    assert m.time_scale == pytest.approx(10.0, rel=0.02)


def test_nothing_is_claimed_before_there_is_something_to_measure():
    m = SpeedMeter()
    m.update(1.0, 0.0)
    assert m.time_scale is None and m.rate_hz is None


def test_a_reset_clock_starts_over():
    m = SpeedMeter()
    run(m, 100, lambda k: 0.05)
    m.update(1.0, 5.05)
    m.update(2.0, 5.10)
    assert m.time_scale == pytest.approx(20.0, rel=0.05)
