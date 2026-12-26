import type { Timing } from '../api/state';
import { efficiencyHistory, type EfficiencyPoint } from '../utils/efficiencyTrend';
import { NO_DATA, num } from '../utils/format';

const W = 480;
const H = 120;
const PAD = { left: 44, right: 8, top: 10, bottom: 20 };
const S_PER_MIN = 60;
const MIN_SPAN = 2;                       // percentage points: noise on a steady engine must not fill the chart

/** Joined runs of measured points; a gap (no value) breaks the line. */
function runs(points: readonly EfficiencyPoint[]): { t: number; v: number }[][] {
  const out: { t: number; v: number }[][] = [[]];
  for (const p of points) {
    if (p.eff == null) out.push([]);
    else out[out.length - 1].push({ t: p.t, v: p.eff * 100 });
  }
  return out.filter((r) => r.length > 1);
}

/** Thermal efficiency over the last simulated hour (indicated, estimate). */
export function EfficiencyTrend({ engineId }: { engineId: string }) {
  const lines = runs(efficiencyHistory(engineId));
  const all = lines.flat();
  if (!all.length) return <p className="text-xs text-slate-500">Collecting efficiency readings</p>;
  const mid = (Math.min(...all.map((p) => p.v)) + Math.max(...all.map((p) => p.v))) / 2;
  const span = Math.max(MIN_SPAN, Math.max(...all.map((p) => p.v)) - Math.min(...all.map((p) => p.v)));
  const [lo, hi] = [mid - span * 0.6, mid + span * 0.6];
  const t0 = all[0].t;
  const t1 = all[all.length - 1].t;
  const x = (t: number) => PAD.left + ((t - t0) / Math.max(t1 - t0, 1)) * (W - PAD.left - PAD.right);
  const y = (v: number) => PAD.top + ((hi - v) / (hi - lo)) * (H - PAD.top - PAD.bottom);
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full max-w-xl text-slate-300" role="img" data-testid="efficiency-trend"
      aria-label={`Thermal efficiency over the last ${Math.round((t1 - t0) / S_PER_MIN)} simulated minutes, now ${num(all[all.length - 1].v, 1)} percent`}>
      {[lo, mid, hi].map((v) => (
        <g key={v}>
          <line x1={PAD.left} x2={W - PAD.right} y1={y(v)} y2={y(v)} stroke="currentColor" strokeOpacity={0.2} />
          <text x={PAD.left - 6} y={y(v) + 4} fontSize={11} fill="currentColor" textAnchor="end">{v.toFixed(1)} %</text>
        </g>
      ))}
      {lines.map((r) => <polyline key={r[0].t} points={r.map((p) => `${x(p.t).toFixed(1)},${y(p.v).toFixed(1)}`).join(' ')}
        fill="none" stroke="currentColor" strokeWidth={2} className="text-accent" />)}
      <text x={PAD.left} y={H - 5} fontSize={11} fill="currentColor">{Math.round((t1 - t0) / S_PER_MIN)} min ago</text>
      <text x={W - PAD.right} y={H - 5} fontSize={11} fill="currentColor" textAnchor="end">now (simulated time)</text>
    </svg>
  );
}

/** Ignition or injection timing the engine control unit reports, beside the engine's nominal value. */
export function TimingReadout({ timing }: { timing: Timing | null | undefined }) {
  const v = timing?.value_btdc;
  const n = timing?.nominal_btdc;
  const diff = v != null && n != null ? v - n : null;
  return (
    <div data-testid="timing">
      <div className="text-xs text-slate-400">{timing?.kind === 'INJECTION' ? 'Injection timing' : 'Ignition timing'} (from the engine control unit)</div>
      <div className="mt-1 text-lg font-mono tabular-nums text-white">{v == null ? NO_DATA : `${num(v, 1)}° before top centre`}</div>
      <div className="text-xs text-slate-500">
        {n == null ? 'No nominal value published for this engine'
          : `Nominal ${num(n, 1)}°${diff == null ? '' : Math.abs(diff) < 0.05 ? ', on nominal' : `, ${num(Math.abs(diff), 1)}° ${diff < 0 ? 'later' : 'earlier'}`}`}
      </div>
    </div>
  );
}
