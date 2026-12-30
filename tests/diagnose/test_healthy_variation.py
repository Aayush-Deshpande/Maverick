"""The isolator knows how a healthy engine differs from its twin from flight to flight (NASA ACES, 30 Dec 2026): a pattern that
healthy flights show too is no evidence for a fault, and a real fault pattern is still named."""
import numpy as np
import pytest

from backend.diagnose.isolator import BayesianIsolator
from backend.detect.detector import healthy_covariance

ENGINE = "rotax_914"
CH = [f"cht_{i}" for i in range(1, 5)] + [f"egt_{i}" for i in range(1, 5)] + ["oil_p", "oil_t", "fuel_flow", "map_kpa", "rpm", "coolant_t"]


@pytest.fixture(scope="module")
def healthy():
    """Five-minute means of healthy flights: the four exhausts move together by 3 sigma, the four heads by 2."""
    rng = np.random.default_rng(0)
    out = []
    for _ in range(12):
        z = np.zeros(len(CH))
        z[4:8] += rng.normal(0, 3.0)
        z[:4] += rng.normal(0, 2.0)
        z[8:] += rng.normal(0, 0.8, 6)
        out.append(np.tile(z, (1500, 1)) + rng.normal(0, 0.5, (1500, len(CH))))
    return out


def first(iso, z):
    iso.reset()
    iso.update(z)
    return iso.posterior()[0]


def test_healthy_flight_to_flight_change_is_not_named_as_a_fault(healthy):
    plain, aware = BayesianIsolator(ENGINE, CH), BayesianIsolator(ENGINE, CH, healthy_covariance(healthy, 300))
    named = [[h.kind != "NOMINAL" and h.posterior >= 0.7 for h in (first(iso, f[:300].mean(0)) for f in healthy)] for iso in (plain, aware)]
    assert sum(named[0]) >= 4                                   # without the record many healthy days get a confident fault name
    assert sum(named[1]) <= 1


def test_faults_on_real_days_get_far_fewer_confident_wrong_names(healthy):
    """Fault patterns on top of the healthy difference of each flight, which is how a fault reaches the isolator."""
    plain, aware = BayesianIsolator(ENGINE, CH), BayesianIsolator(ENGINE, CH, healthy_covariance(healthy, 300))
    patterns = {h[0]: h[4] for h in reversed(plain.hyp) if h[1] == "PROCESS" and h[2] in (None, 1)}
    right, wrong = [0, 0], [0, 0]
    for f in healthy:
        for fid, m in patterns.items():
            for i, iso in enumerate((plain, aware)):
                h = first(iso, f[:300].mean(0) + m)
                right[i] += h.fault_id == fid
                wrong[i] += h.fault_id not in (fid, None) and h.posterior >= 0.7
    assert right[1] >= 0.95 * right[0] and wrong[1] <= 0.6 * wrong[0], (right, wrong)


def test_without_a_record_nothing_changes():
    z = np.random.default_rng(1).normal(0, 4, len(CH))
    a, b = BayesianIsolator(ENGINE, CH), BayesianIsolator(ENGINE, CH, None)
    assert [h.to_dict() for h in (a.update(z), a.posterior())[1]] == [h.to_dict() for h in (b.update(z), b.posterior())[1]]
