"""The twin-validity statistics are calculated on arrays. They must equal the plain definition, written out here."""
import numpy as np
import pytest

from backend.twin.validity import TwinValidityMonitor

CH = ["cht_1", "cht_2", "oil_t"]
SIGMA = {"cht_1": 1.0, "cht_2": 2.0, "oil_t": 0.5}


def plain_autocorrelation(x, lag):
    n, mean = len(x), sum(x) / len(x)
    var = sum((v - mean) ** 2 for v in x)
    return 0.0 if var <= 0 or n <= lag + 2 else sum((x[i] - mean) * (x[i + lag] - mean) for i in range(n - lag)) / var


@pytest.mark.parametrize("n", [0, 5, 29, 30, 31, 200, 900])                 # 900: longer than the window of 600
@pytest.mark.parametrize("kind", ["noise", "wandering", "constant", "biased"])
def test_statistics_equal_the_plain_definition(n, kind):
    rng = np.random.default_rng(1000 + n)
    m = TwinValidityMonitor(CH, expected_sigma=SIGMA)
    noise = rng.normal(size=(n, 3)) * [1.0, 2.0, 0.5]
    rows = {"noise": noise, "wandering": np.cumsum(noise, axis=0), "constant": np.ones((n, 3)), "biased": noise + 3.0}[kind]
    for row in rows:
        m.update(dict(zip(CH, map(float, row))))
    kept = [list(map(float, c)) for c in rows[-600:].T]
    long = [x for x in kept if len(x) >= 30]
    worst = max((abs(plain_autocorrelation(x, lag)) for x in long for lag in (1, 2, 5, 10)), default=0.0)
    assert m._whiteness()[1] == pytest.approx(worst, abs=1e-9)
    want = [c for c, x in zip(CH, kept) if len(x) >= 30
            and abs(sum(x) / len(x)) > max(0.5 * SIGMA[c], 2.0 * SIGMA[c] / len(x) ** 0.5)]
    assert m._biased_channels() == want
    nis = [sum((v / SIGMA[c]) ** 2 for c, v in zip(CH, row)) for row in rows[-600:]]
    assert m._mean_nis()[0] == pytest.approx(sum(nis) / len(nis) if nis else 0.0)


def test_a_channel_that_stops_reporting_keeps_its_own_history():
    m = TwinValidityMonitor(CH, expected_sigma=SIGMA)
    for i in range(50):
        m.update({"cht_1": 0.1 * (-1) ** i, "cht_2": None if i > 9 else 1.0})
    assert [len(m._residuals[c]) for c in CH] == [50, 10, 0]
    assert m._mean_nis()[1] == 2
