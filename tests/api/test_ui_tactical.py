"""Phase 2: the Tactical GCS reads its display config from the API, so the diagnosis threshold and the lever bounds are
the server's own values, never copies written in the frontend."""
import json
from pathlib import Path

from backend.server.api_v1 import LeverRequest, v1_ui_tactical

ROOT = Path(__file__).resolve().parents[2]


def test_tactical_config_uses_the_status_posterior_and_lever_validation():
    cfg = v1_ui_tactical()
    status = json.loads((ROOT / "configs" / "status.json").read_text(encoding="utf-8"))
    assert cfg["hypothesis_posterior_min"] == status["hypothesis_posterior_min"]["value"]
    assert set(cfg["lever_ranges"]) == set(LeverRequest.model_fields)
    lo, hi = cfg["lever_ranges"]["altitude_ft"]
    LeverRequest(altitude_ft=lo)
    LeverRequest(altitude_ft=hi)                          # the advertised bounds are accepted ...
    for bad in (lo - 1, hi + 1):                         # ... and the endpoint rejects anything beyond them
        try:
            LeverRequest(altitude_ft=bad)
        except ValueError:
            continue
        raise AssertionError(f"altitude {bad} accepted outside the advertised range")


def test_subsystem_health_curve_is_monotonic_and_labelled():
    cfg = v1_ui_tactical()
    pts = cfg["health_curve"]["points"]
    assert all(a[0] < b[0] and a[1] >= b[1] for a, b in zip(pts, pts[1:]))   # more residual, less health
    assert cfg["health_curve"]["status"] == "ASSUMED" and cfg["health_curve"]["ref"]
    assert set(cfg["subsystems"]) == {"propulsion", "fuel_system", "electrical", "thermal", "mechanical"}
