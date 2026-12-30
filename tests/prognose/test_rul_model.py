"""D98: the interval's unit is the engine. Samples of one engine are correlated; many samples are not many engines."""
import numpy as np
import pytest

from backend.prognose.rul_model import ConformalRUL, coverage_by_engine


class Flat:
    """Stands in for the fitted trees: always predicts 100 h."""

    def predict(self, X):
        return np.full(len(X), 100.0)


def fleet(rng, n_engines, long_share=0.2):
    """Each engine has ONE error it keeps for its whole life. Long-lived engines have 60 samples and small errors, the others
    3 samples and large errors, so counting samples hears almost only the long-lived ones."""
    y, g = [], []
    for k in range(n_engines):
        long = rng.random() < long_share
        y.append(np.full(60 if long else 3, 100.0 + rng.normal(0, 2.0 if long else 20.0)))
        g.append(np.full(len(y[-1]), k))
    return np.zeros((sum(map(len, y)), 1)), np.concatenate(y), np.concatenate(g)


def model():
    m = ConformalRUL(alpha=0.05)
    m.model = Flat()
    return m


def test_coverage_per_engine_meets_the_target_and_counting_samples_does_not():
    rng = np.random.default_rng(0)
    by_engine, by_sample = [], []
    for _ in range(200):
        m = model()
        Xc, yc, gc = fleet(rng, 40)
        Xt, yt, gt = fleet(rng, 40)
        m.calibrate(Xc, yc, gc)
        by_engine.append(coverage_by_engine(m.predict(Xt), yt, gt)["one_check"])
        m.calibrate(Xc, yc, np.arange(len(yc)))                 # the old way: every sample an engine of its own
        by_sample.append(coverage_by_engine(m.predict(Xt), yt, gt)["one_check"])
    assert np.mean(by_engine) >= 0.945
    assert np.mean(by_sample) < 0.90


def test_copying_samples_does_not_narrow_the_interval():
    """Ten times the samples of the same engines is not more evidence."""
    X, y, g = fleet(np.random.default_rng(1), 30)
    a, b = model(), model()
    assert a.calibrate(X, y, g) == pytest.approx(b.calibrate(np.repeat(X, 10, 0), np.repeat(y, 10), np.repeat(g, 10)))


def test_whole_life_interval_is_wider_and_holds_for_whole_lives():
    rng, hold = np.random.default_rng(2), []
    for _ in range(200):
        def wandering(n):
            y = [100.0 + 10 * rng.normal(size=12) for _ in range(n)]
            return np.zeros((12 * n, 1)), np.concatenate(y), np.repeat(np.arange(n), 12)
        m = model()
        m.calibrate(*wandering(40))
        assert m.q_life >= m.q
        X, y, g = wandering(20)
        hold.append(coverage_by_engine(m.predict(X, whole_life=True), y, g)["whole_life"])
    assert np.mean(hold) >= 0.945


def test_too_few_engines_cannot_promise_95_percent():
    X, y, g = fleet(np.random.default_rng(3), 18)               # 95 % needs at least 19 calibration engines
    with pytest.raises(ValueError, match="19"):
        model().calibrate(X, y, g)


def test_cross_fitting_uses_every_engine_and_still_covers_new_ones():
    rng = np.random.default_rng(4)

    def wearing(n):
        X, y, g = [], [], []
        for k in range(n):
            life = rng.lognormal(6.0, 0.3)
            t = np.arange(0, life, 60.0)
            X.append(np.column_stack([t / life + rng.normal(0, 0.05, len(t)), t]))
            y.append(life - t)
            g.append(np.full(len(t), k))
        return np.vstack(X), np.concatenate(y), np.concatenate(g)

    few, all_, hold = [], [], []
    for _ in range(6):
        X, y, g = wearing(60)
        T = wearing(40)
        cal = g >= 40
        a = ConformalRUL().fit(X[~cal], y[~cal])
        a.calibrate(X[cal], y[cal], g[cal])
        b = ConformalRUL().fit_cross(X, y, g)
        assert b.engines == 60
        few.append(np.mean(a.predict(T[0]).upper - a.predict(T[0]).lower))
        all_.append(np.mean(b.predict(T[0]).upper - b.predict(T[0]).lower))
        hold.append(coverage_by_engine(b.predict(T[0]), T[1], T[2])["one_check"])
    assert np.mean(hold) >= 0.93 and np.mean(all_) < np.mean(few)


def test_the_interval_is_narrow_where_the_estimate_is_good():
    """One reading tells how well the life can be known. The width follows it, and unseen engines are still covered."""
    def engines(seed, n):
        rng = np.random.default_rng(seed)
        X, y, g = [], [], []
        for k in range(n):
            hard, life = rng.random() < 0.3, rng.uniform(300, 900)
            t = np.linspace(0, 0.9 * life, 12)
            off = rng.normal(0, 90 if hard else 10)                  # shared by the engine's samples, as in reality
            X.append(np.c_[life - t + off, np.full(12, float(hard))])
            y.append(life - t)
            g.append(np.full(12, k))
        return np.vstack(X), np.concatenate(y), np.concatenate(g)

    m = ConformalRUL(alpha=0.05).fit_cross(*engines(0, 120))
    X, y, g = engines(1, 200)
    r = m.predict(X)
    width, hard = r.upper - r.lower, X[:, 1] == 1.0
    assert coverage_by_engine(r, y, g)["one_check"] >= 0.92
    assert width[~hard].mean() < 0.5 * width[hard].mean()
