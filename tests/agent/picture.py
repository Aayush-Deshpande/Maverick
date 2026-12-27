"""A state message, its engine config and a scripted model for the copilot tests."""
STATE = {
    "engine_id": "e1", "engine_state": "RUNNING", "evidence_class": "SIMULATION", "sim_time_s": 1200.0,
    "status": {"level": "NO-GO", "reasons": [{"code": "LIMIT", "text": "oil_p 0.6 bar below 0.8 bar"}]},
    "alerts": [{"level": "NO-GO", "title": "oil_p below minimum", "acknowledged": False}],
    "readings": {"oil_p": {"value": 0.6, "unit": "bar", "quality": "OK"}, "rpm": {"value": 5400.0, "unit": "rpm", "quality": "OK"},
                 "cht[2]": {"value": None, "unit": "C", "quality": "FROZEN"}},
    "residuals": {"oil_p": -6.1, "rpm": 0.4},
    "hypotheses": [{"fault_id": "F23", "name": "OIL_PRESSURE_LOSS", "posterior": 0.82, "severity": 0.9, "supporting": [{"channel": "oil_p", "z": -6.1}]},
                   {"fault_id": "F26", "name": "BEARING_WEAR", "posterior": 0.18, "supporting": []}],
    "second_opinion": {"familiar": True, "agrees": True, "matches": [{"name": "OIL_PRESSURE_LOSS"}]},
    "levers": {"throttle": 71}, "environment": {"altitude_ft": 9100}, "timing": {"kind": "IGNITION", "value_btdc": 23},
    "prognostics": {"rul": {"rul_h": 40.0, "rul_lower_h": 10.0, "rul_upper_h": 72.0}, "life_use": [{"part": "bearings", "rate": 6.5}],
                    "time_to_limit": [{"channel": "oil_p", "limit": 0.8, "time_to_limit_s": 240.0, "low_s": 180.0, "high_s": 330.0}]},
    "reliability": {"no_limit_probability": 0.31}, "mission": {"name": "Ladakh patrol", "phase": "LOITER"},
    "glide": {"still_air_range_km": 37.0, "time_aloft_min": 17.2, "reachable_count": 1, "recommended_diversion": {"name": "Leh"}},
    "maintenance": [{"id": "WO-1", "title": "Oil pump inspection", "status": "OPEN"}, {"id": "WO-0", "title": "old", "status": "SIGNED_OFF"}],
    "link": {"state": "LIVE"},
    "active_faults": [{"fault_id": "F31", "source": "console-injection"}],          # truth: must never reach the copilot
    "events_since": [{"type": "FAULT_INJECTED", "text": "console-injection"}],
}
CONFIG = {"display_name": "Test Engine", "limits": {"oil_p": {"warning_low": 0.8, "warning_high": 7.0, "normal": [2.0, 5.0]}}}
FAULT = {"id": "F23", "name": "OIL_PRESSURE_LOSS", "ata_chapter": "79", "physics_explanation": "Pump capacity falls, so oil pressure drops.",
         "mitigation_inflight": {"text": "Reduce power; land as soon as possible."}, "maintenance_action": {"text": "Inspect the oil pump."}}


class Trends:
    names = ["oil_p", "rpm"]
    samples = [(t, None, (4.0 - 0.0028 * t, 5400.0)) for t in range(0, 1201, 10)]


class Runtime:
    trends = Trends()
    events = [{"t": 600.0, "kind": "FAULT_INJECTED", "level": "INFORMATION", "title": "console-injection"},
              {"t": 900.0, "kind": "STATUS", "level": "CAUTION", "title": "oil_p leaves its normal band"}]


def faults(fault_id):
    return FAULT if fault_id == "F23" else None


class Scripted:
    """A model that answers with the given parts, one list per call, and remembers what it was sent."""
    name = "scripted"
    model = "scripted-1"
    usage = None

    def __init__(self, *calls):
        self.calls, self.seen = list(calls), []

    def stream(self, system, turns, tools):
        self.seen.append({"system": system, "turns": turns, "tools": [t["name"] for t in tools]})
        for part in self.calls[len(self.seen) - 1]:
            if isinstance(part, Exception):
                raise part
            yield {"text": part} if isinstance(part, str) else {"tool_calls": [part]}
