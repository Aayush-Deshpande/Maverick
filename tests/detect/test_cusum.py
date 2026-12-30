"""M3-02 two-sided CUSUM on residual z-scores: slow drifts that never cross a one-frame threshold are caught."""
import numpy as np

from backend.detect.cusum import H_MIN, TwoSidedCusum, drift_allowance, flight_drift_level, flight_slices
from backend.detect.detector import conformal_threshold

K = 0.5
N_CH = 13


def nominal(rng, n):
    return rng.normal(size=(n, N_CH))


def test_threshold_from_nominal_and_low_false_alarms():
    rng = np.random.default_rng(0)
    c = TwoSidedCusum(N_CH, K)
    h = conformal_threshold(c.run(nominal(rng, 2000)), 0.01)
    fresh = c.run(nominal(np.random.default_rng(1), 2000))
    assert np.mean(fresh > h) < 0.05


def test_sustained_one_sigma_shift_is_caught_quickly():
    rng = np.random.default_rng(2)
    c = TwoSidedCusum(N_CH, K)
    h = conformal_threshold(c.run(nominal(rng, 2000)), 0.01)
    z = nominal(np.random.default_rng(3), 200)
    z[:, 4] += 1.0                                                  # one channel, +1 sigma, never alone beyond ~3.5
    stats = c.run(z)
    first = int(np.argmax(stats > h))
    assert stats.max() > h and first < 60


def test_slow_drift_below_any_one_frame_threshold_accumulates():
    rng = np.random.default_rng(4)
    c = TwoSidedCusum(N_CH, K)
    h = conformal_threshold(c.run(nominal(rng, 2000)), 0.01)
    z = nominal(np.random.default_rng(5), 600)
    z[:, 7] -= np.linspace(0.0, 1.2, 600)                           # creeping cooling-type drift, downward
    assert c.run(z).max() > h
    c.reset()
    for row in z:
        c.update(row)
    name, val = c.top([f"ch{i}" for i in range(N_CH)], 1)[0]
    assert name == "ch7" and val < 0                                # the drifting channel, signed down


def test_shielded_channel_adds_nothing():
    c = TwoSidedCusum(3, K)
    for _ in range(100):
        stat = c.update(np.array([0.0, 0.0, 0.0]))
    assert stat == 0.0


def wandering(rng, n, amp):
    """Healthy residual of a real engine: white noise plus a slow wander over tens of minutes, both ways."""
    knots = np.arange(0, n + 1200, 1200)
    slow = np.column_stack([np.interp(np.arange(n), knots, rng.uniform(-amp, amp, len(knots))) for _ in range(N_CH)])
    return 0.6 * rng.normal(size=(n, N_CH)) + slow


def test_healthy_wander_is_learned_and_a_larger_slow_drift_is_still_found():
    """NASA ACES (Dec 2026): with the textbook allowance the drift alarm was on for over 60 % of healthy flight."""
    k = drift_allowance(wandering(np.random.default_rng(0), 36000, 0.8), K)
    assert (k > K).all()
    c = TwoSidedCusum(N_CH, k)
    h = max(conformal_threshold(c.run(wandering(np.random.default_rng(1), 14400, 0.8)), 0.01), H_MIN)
    fresh = wandering(np.random.default_rng(2), 14400, 0.8)
    assert np.mean(c.run(fresh) > h) < 0.01
    old = TwoSidedCusum(N_CH, K)
    assert np.mean(old.run(fresh) > h) > 0.5                        # what the textbook allowance does on the same data
    fresh[7200:, 3] += np.linspace(0, 5.0, 7200)                    # a real fault: 5 sigma over two hours
    s = c.run(fresh) > h
    assert s[7200:].any() and np.argmax(s[7200:]) < 5400


def test_a_short_record_keeps_the_textbook_allowance():
    assert np.all(drift_allowance(nominal(np.random.default_rng(0), 600), K) == K)


def test_the_alarm_clears_soon_after_the_shift_ends():
    c = TwoSidedCusum(N_CH, K, cap=20.0)
    for _ in range(5000):
        c.update(np.full(N_CH, 3.0))
    n = 0
    while c.update(np.zeros(N_CH)) > 10.0:
        n += 1
    assert n <= 20                                                  # (cap - threshold) / k frames, not hours


def test_sampling_rate_does_not_change_the_statistic():
    a, b = TwoSidedCusum(1, K), TwoSidedCusum(1, K)
    for _ in range(60):
        sa = a.update(np.array([1.5]))
    for _ in range(20):
        sb = b.update(np.array([1.5]), dt=3.0)
    assert abs(sa - sb) < 1e-9


def test_one_event_in_the_record_does_not_switch_the_drift_alarm_off():
    """NASA ACES day 087/088: one block with collapsed exhaust and coolant raised the allowance to 10.5 while the residual is
    clipped at 10, so the drift alarm could never fire for those readings."""
    Z = wandering(np.random.default_rng(0), 36000, 0.8)
    clean = drift_allowance(Z, K)
    Z[12000:12400, 4] = -10.0
    assert np.allclose(drift_allowance(Z, K), clean, atol=0.35) and drift_allowance(Z, K)[4] < 3.0


def separate_flights(rng, n_flights, seconds, day_sigma):
    """Healthy flights of one engine: each day has its own small offset per reading (weather, fuel, sensor warm-up)."""
    return [rng.normal(size=(seconds, N_CH)) + rng.normal(0, day_sigma, N_CH) for _ in range(n_flights)]


def test_the_allowance_comes_from_flights_the_model_has_not_seen():
    """NASA ACES (30 Dec 2026): the end of the last flights says little about the next day; unseen flights differ by several sigma."""
    flights = separate_flights(np.random.default_rng(0), 12, 7200, 1.0)
    k, h = flight_drift_level(flights, K, 1.0, per_hour=0.1, alpha=0.01)
    assert (k > K).all() and h >= H_MIN
    fresh = separate_flights(np.random.default_rng(1), 10, 7200, 1.0)
    on = np.mean([np.mean(TwoSidedCusum(N_CH, k, cap=2 * h).run(z) > h) for z in fresh])
    old_k = drift_allowance(flights[-1], K)                         # one flight only, as before
    old_h = max(conformal_threshold(TwoSidedCusum(N_CH, old_k).run(flights[-1]), 0.01), H_MIN)
    old = np.mean([np.mean(TwoSidedCusum(N_CH, old_k, cap=2 * old_h).run(z) > old_h) for z in fresh])
    assert old > 0.3 and on < old / 3
    z = separate_flights(np.random.default_rng(2), 1, 7200, 0.3)[0]
    z[3600:, 3] += np.minimum(np.arange(3600) / 1800, 1.0) * 6.0    # a slow change of 6 sigma over half an hour is still found
    assert (TwoSidedCusum(N_CH, k, cap=2 * h).run(z) > h)[3600:].any()


def test_flights_are_separated_by_long_gaps_only():
    t = np.r_[np.arange(0, 600), np.arange(700, 1300), 90000 + np.arange(0, 500)]       # a short dropout is not a new flight
    assert flight_slices(t) == [(0, 1200), (1200, 1700)]
