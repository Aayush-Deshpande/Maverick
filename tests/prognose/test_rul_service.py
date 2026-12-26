"""M4-03: the in-service RUL reports UNAVAILABLE (with the training command) when no fleet model exists, and with a
trained model it returns a point estimate inside its conformal interval from the twin's residual features."""
import numpy as np

from backend.evaluation.sim_rul import fleet, train_and_save
from backend.prognose.rul_service import RULService


def test_unavailable_without_a_model(tmp_path):
    s = RULService("rotax_912is", path=tmp_path / "none.pkl")
    s.update(0.0, np.zeros(3), True)
    assert s.latest["status"] == "UNAVAILABLE" and "sim_rul" in s.latest["reason"]


def test_trained_model_predicts_with_interval(tmp_path, monkeypatch):
    monkeypatch.setenv("ANUMAAN_VAR_DIR", str(tmp_path))
    X, y, g = fleet("rotax_912is", 6, settle_s=60)
    path = train_and_save("rotax_912is", X, y, g, alpha=0.5)      # one calibration engine cannot promise 95 %
    s = RULService("rotax_912is", path=path)
    for k in range(s.bundle["sample_every"]):
        s.update(float(k), X[0, :-1], True)
    r = s.latest
    assert r["status"] == "OK" and r["rul_lower_h"] <= r["rul_h"] <= r["rul_upper_h"]


def test_an_unrelated_fault_is_named_and_a_repair_forgets_its_residuals(tmp_path):
    s = RULService("rotax_912is", path=tmp_path / "none.pkl")
    s.bundle, s.latest = {"covers_faults": ["F26"]}, {"status": "OK"}
    hyp = lambda fid, p: {"fault_id": fid, "name": "SOME_FAULT", "kind": "PROCESS", "posterior": p}   # noqa: E731
    assert s.assumes_repair_of([hyp("F01", 0.9), hyp("F26", 0.9), hyp("F05", 0.2)], 0.7) == ["F01 some fault"]
    s.window, s.hours = [np.ones(3)], 5.0
    s.recent.append(np.ones(3))
    s.restart()
    assert s.window == [] and not s.recent and s.hours == 5.0


def test_an_app_update_replaces_an_older_copy_but_not_a_newer_local_retrain(tmp_path, monkeypatch):
    import pickle
    monkeypatch.setenv("ANUMAAN_VAR_DIR", str(tmp_path))
    tracked = RULService("rotax_912is").bundle["trained"]
    copy = tmp_path / "models" / "rul_rotax_912is.pkl"
    for local, wins in (("2000-01-01", tracked), ("2999-01-01", "2999-01-01")):
        bundle = {**pickle.loads(copy.read_bytes()), "trained": local}
        copy.write_bytes(pickle.dumps(bundle))
        assert RULService("rotax_912is").bundle["trained"] == wins


def test_interval_covers_worn_engines_whose_temperatures_have_settled():
    """The service meets settled engines. A model trained on unsettled ones covered 39 % of them at a claimed 95 %."""
    from backend.evaluation.sim_rul import trajectory
    inside = total = 0
    for engine in ("rotax_914", "vrde_jayem_2_2l"):
        X, y = trajectory(engine, 2001)                          # a tail outside the training fleet
        r = RULService(engine).bundle["model"].predict(X)
        inside += int(np.sum((y >= r.lower) & (y <= r.upper)))
        total += len(y)
    assert inside / total >= 0.85, (inside, total)
