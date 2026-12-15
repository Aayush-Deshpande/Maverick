import { describe, expect, it } from 'vitest';
import type { StateMessage } from '../api/state';
import { healthFromZ, subsystemHealth, v1ToTactical, type TacticalConfig } from './v1ToTactical';

const cfg: TacticalConfig = {
  subsystems: {
    propulsion: { channels: ['map_kpa', 'rpm'] },
    fuel_system: { channels: ['fuel_flow', 'rail_p'] },
    electrical: { channels: ['bus_v'] },
    thermal: { channels: ['oil_t'], prefixes: ['cht_'] },
    mechanical: { channels: [], prefixes: ['vib_'] },
  },
  health_curve: { points: [[0, 1], [2.8, 0.92], [5, 0.75], [12, 0.1]], floor: 0.1 },
  hypothesis_posterior_min: 0.7,
};

const r = (value: number | null, unit = '') => ({ value, unit });

function message(over: Partial<StateMessage> = {}): StateMessage {
  return {
    engine_id: 'engine_a', seq: 1, sim_time_s: 10, wall_time_iso: '2026-12-15T00:00:00.000Z',
    status: { level: 'GO', reasons: [] },
    readings: { rpm: r(5000), oil_p: r(3.1), 'cht[1]': r(101), 'cht[2]': r(null), 'egt[1]': r(780), 'egt[2]': r(790) },
    environment: { altitude_ft: 12000, oat_c: -9, tas_kt: 80 },
    levers: { throttle: 75 },
    residuals: { cht_1: 0.5, oil_t: 3.9, rpm: -1.0 },
    ...over,
  };
}

describe('v1ToTactical', () => {
  it('maps readings and leaves channels the message does not carry null (never a default)', () => {
    const s = v1ToTactical(message(), cfg);
    expect(s.telemetry.ENGINE_RPM).toBe(5000);
    expect(s.telemetry.CHT_1).toBe(101);
    expect(s.telemetry.CHT_2).toBeNull();               // sensor reported no value
    expect(s.telemetry.CHT_3).toBeNull();               // two-cylinder message: no third cylinder
    expect(s.telemetry.TPS).toBe(75);
    expect(s.telemetry.ALTITUDE_FT).toBe(12000);
    expect(s.telemetry.FUEL_FLOW).toBeNull();
    expect(s.telemetry.THEATER).toBeNull();
    expect(s.telemetry.FADEC_ACTIVE_LANE).toBeNull();
    expect(s.analytics.rul_p50_hours).toBeNull();
    expect(s.analytics.residuals.d_CHT_1).toBe(0.5);
  });

  it('diagnosis is the top hypothesis only once it reaches the status posterior', () => {
    const weak = v1ToTactical(message({ hypotheses: [{ fault_id: 'F23', name: 'Oil pump wear', posterior: 0.5 }] }), cfg);
    expect(weak.analytics.diagnosed_fault_code).toBeNull();
    const sure = v1ToTactical(message({ hypotheses: [{ fault_id: 'F23', name: 'Oil pump wear', posterior: 0.9 }] }), cfg);
    expect(sure.analytics.diagnosed_fault_code).toBe('F23');
    expect(sure.analytics.diagnosed_confidence).toBe(0.9);
    expect(v1ToTactical(message({ hypotheses: [{ fault_id: 'F23', name: 'x', posterior: 0.9 }] }), null)
      .analytics.diagnosed_fault_code).toBeNull();      // no config yet: no diagnosis claimed
  });

  it('diagnosis never comes from the injected-fault list', () => {
    const s = v1ToTactical(message({ active_faults: [{ fault_id: 'F23', name: 'Oil pump wear', kind: 'PHYSICAL', ramp_s: 1,
      severity: 1, simulated: true, source: 'api', t0_s: 0, uuid: 'u' }] }), cfg);
    expect(s.analytics.diagnosed_fault_code).toBeNull();
    expect(s.active_commanded_fault_name).toBe('Oil pump wear');
  });

  it('subsystem health follows the worst residual; no channel -> null', () => {
    const h = subsystemHealth({ cht_1: 0.5, oil_t: 3.9, rpm: -1.0 }, cfg);
    expect(h.thermal).toBeCloseTo(healthFromZ(3.9, cfg.health_curve));
    expect(h.propulsion).toBeCloseTo(healthFromZ(1.0, cfg.health_curve));
    expect(h.electrical).toBeNull();
    expect(healthFromZ(20, cfg.health_curve)).toBe(0.1);
    const s = v1ToTactical(message(), cfg);
    expect(s.analytics.health_index).toBe(Math.min(h.thermal as number, h.propulsion as number));
    expect(v1ToTactical(message({ residuals: {} }), cfg).analytics.health_index).toBeNull();
  });

  it('RUL only when the model reports OK', () => {
    const ok = v1ToTactical(message({ prognostics: { rul: { status: 'OK', rul_h: 300, rul_lower_h: 250, rul_upper_h: 360 } } }), cfg);
    expect([ok.analytics.rul_p10_hours, ok.analytics.rul_p50_hours, ok.analytics.rul_p90_hours]).toEqual([250, 300, 360]);
    const na = v1ToTactical(message({ prognostics: { rul: { status: 'UNAVAILABLE' } } }), cfg);
    expect(na.analytics.rul_p50_hours).toBeNull();
  });
});
