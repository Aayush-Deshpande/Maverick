"""
End-to-End Acceptance Test for the Canonical Digital Twin Pipeline.
DRDO / iDEX Problem Statement ID: 26054.

Verifies the complete unbroken live pipeline:
- Sensor Sanity & Shielding
- High-Rate Vibration Order DSP
- Thermofluid UKF State Observer & Unsensored Virtual Sensors
- Statistical Residual Detection
- Digital Twin Validity & 3-Way Fault Attribution
- ASTM E1049 Rainflow Fatigue Damage & Finite Conformal RUL Intervals
- Weibull-Markov Mission Reliability & UAV Glide Polar Reachability
- EngineService & REST/WebSocket Telemetry Serialization
"""

import math

from backend.core.frame import Q_SHIELDED
from backend.runtime.engine_runtime import EngineRuntime


def test_canonical_runtime_pipeline_end_to_end():
    """Verify that every single stage in EngineRuntime executes and outputs valid contracts."""
    runtime = EngineRuntime("rotax_912is", seed=42, warmup_ticks=400)
    runtime.calibrate()

    # Step runtime for 25 ticks
    ticks = []
    for _ in range(25):
        t = runtime.tick()
        ticks.append(t)

    assert len(ticks) == 25
    last_tick = ticks[-1]
    f = last_tick.frame

    # 1. Vibration Order DSP
    assert f.vibration_orders is not None
    assert "1X" in f.vibration_orders
    assert set(f.vibration_orders) == set(runtime.source.last.vibration)      # exactly what the accelerometer measures
    assert f.vibration_orders["1X"] > 0.0

    # 2. Synthesized Virtual Sensors
    assert f.virtual_sensors is not None
    assert "P_max_bar" in f.virtual_sensors
    assert "TIT_degC" in f.virtual_sensors
    assert "h_min_um" in f.virtual_sensors
    assert "P_ind_kw" in f.virtual_sensors
    assert f.virtual_sensors["P_max_bar"] > 20.0
    assert f.virtual_sensors["TIT_degC"] is None          # the 912 has no turbine: NO DATA

    # 3. Thermofluid UKF State Observer
    assert last_tick.ukf is not None
    assert "nis" in last_tick.ukf
    assert "params" in last_tick.ukf
    assert len(last_tick.ukf["params"]) > 0

    # 4. Twin Validity Monitor & 3-Way Attribution
    assert last_tick.validity is not None
    assert "verdict" in last_tick.validity
    assert "attribution" in last_tick.validity
    assert last_tick.validity["attribution"] in ["NOMINAL", "MODEL_DRIFT", "ENGINE_FAULT", "SENSOR_FAULT"]

    # 5. Damage Accumulation & Conformal RUL Intervals
    assert last_tick.prognostics is not None
    parts = {p["part"]: p for p in last_tick.prognostics["life_use"]}                  # D97: every cylinder on its own
    assert {"oil", *(f"cylinder_head_{i + 1}" for i in range(len(f.cht)))} <= set(parts)

    # D38 port (M4-03, Prasad Q13 20 Nov): the fleet-trained conformal RUL replaces the sine-calibrated placeholder.
    # With a trained model it must give a finite interval around its point; without one, an honest UNAVAILABLE.
    rul = last_tick.prognostics["rul"]
    if rul["status"] == "OK":
        low, point, high = rul["rul_lower_h"], rul["rul_h"], rul["rul_upper_h"]
        assert math.isfinite(low) and math.isfinite(high)
        assert low <= point <= high
    else:
        assert rul["status"] == "UNAVAILABLE" and rul["reason"]

    # 6. Mission Reliability & Glide Polar Reachability
    assert last_tick.reliability is not None
    assert 0.0 <= last_tick.reliability["no_limit_probability"] <= 1.0
    r = last_tick.reliability                                                 # a published rate or no figure, always with its basis
    assert r["mission_reliability_basis"] and (r["mission_reliability"] is None or 0.0 < r["mission_reliability_low"] < r["mission_reliability"] < 1.0)

    assert last_tick.glide is not None
    assert "glide_ratio" in last_tick.glide
    assert "still_air_range_km" in last_tick.glide
    assert "reachable_airfields" in last_tick.glide
    assert len(last_tick.glide["reachable_airfields"]) >= 5


def test_sensor_fault_shielding_and_attribution():
    """Verify that sensor faults trigger shielding and 3-way attribution."""
    runtime = EngineRuntime("rotax_912is", seed=42, warmup_ticks=400)
    runtime.calibrate()

    # Establish baseline tick before injection
    runtime.tick()

    # Inject sensor bias on CHT_1
    runtime.set_sensor_fault("bias", "cht_1", offset=45.0)

    # First tick right after unphysical jump: rate spike detected
    t_spike = runtime.tick()
    assert (t_spike.frame.quality.get("cht_1", 0) & Q_SHIELDED != 0) or ("CHT_1" in t_spike.sanity.get("failed_channels", []))

    for _ in range(15):
        t = runtime.tick()

    # Twin validity attribution should recognize anomaly
    assert t.validity["attribution"] in ["SENSOR_FAULT", "MODEL_DRIFT", "ENGINE_FAULT"]


# test_engine_service_unified_state_serialization: ported to tests/api/test_v1_ports.py in Phase 3 (D38), the legacy service is archived.


def test_multi_engine_agnostic_pipeline():
    """Verify canonical pipeline operates across diverse multi-engine architectures."""
    engines = ["rotax_914", "rotax_915is", "austro_ae300", "vrde_jayem_2_2l"]
    for eng_id in engines:
        rt = EngineRuntime(eng_id, seed=10, warmup_ticks=400)
        rt.calibrate()
        tick = rt.tick()
        assert tick.frame.vibration_orders is not None
        assert tick.frame.virtual_sensors is not None
        assert tick.validity is not None
        assert tick.glide is not None
