"""One recorded demonstration run (SIMULATION): Rotax 914, unseen tail, radiator blockage in cruise. Every number on docs page 22 comes from here."""
import os
import sys
import tempfile
import warnings
from pathlib import Path

os.environ['ANUMAAN_VAR_DIR'] = tempfile.mkdtemp()
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
warnings.filterwarnings('ignore')
from backend.runtime.engine_runtime import EngineRuntime
rt=EngineRuntime('rotax_914',seed=1003); rt.calibrate(); rt.set_levers(throttle_pct=75,altitude_ft=12000,oat_c=5)
for _ in range(900): t=rt.tick()
r=t.reliability; print("survival",r["mission_reliability"],r["mission_reliability_low"],r["mission_reliability_high"])
def show(tag,t,i):
    f=t.frame; e=dict(zip(rt.detector.cal.channel_names(),rt.detector.cal.last_pred)); h=[(x['fault_id'],x['name'],round(x['posterior'],2),x.get('severity')) for x in t.hypotheses[:2]]; r=t.reliability
    print(f"{tag} t+{i}s cht {[round(c,1) for c in f.cht]} exp {e['cht_1']:.1f} coolant {f.coolant_t:.1f} exp {e['coolant_t']:.1f} conf {t.detection.confirmed} drift {t.detection.drift['alarm']} top {[(a,round(b,1)) for a,b in t.detection.top_channels]} hyp {h} status {t.status['level']} {[x['text'] for x in t.status['reasons']][:2]} ttl {[(x['channel'],round(x['time_to_limit_s']/60,1),round(x['low_s']/60,1),round(x['high_s']/60,1)) for x in t.prognostics['time_to_limit']]} nolimit {r['no_limit_probability']} first {r['limiting_component']} parts {[p['part'] for p in r['stressed_parts']]} life {[(p['part'],p['rate']) for p in t.prognostics['life_use'][:3]]} second {t.second_opinion and (t.second_opinion.get('agrees'),t.second_opinion.get('familiar'))} glide {t.glide['still_air_range_km']} {t.glide['reachable_count']}",flush=True)
show('healthy',t,0); rt.inject_fault('F21',severity=0.7,ramp_sec=600); seen=set(); lvl=None; n=0
for i in range(1,2401):
    t=rt.tick(); lead=t.hypotheses[0]['fault_id'] if t.hypotheses else None; post=t.hypotheses[0]['posterior'] if t.hypotheses else 0
    ev=[('first confirmed alarm',t.detection.confirmed),('first drift alarm',t.detection.drift['alarm']),('F21 leads',lead=='F21'),('F21 confident',lead=='F21' and post>=.7),('trend',bool(t.prognostics['time_to_limit'])),('no-limit below 50 %',t.reliability['no_limit_probability']<.5),('caution',t.status['level']=='CAUTION'),('nogo',t.status['level']=='NO-GO')]
    for k,v in ev:
        if v and k not in seen: seen.add(k); show(k,t,i)
    if i in (300,600,1200,1800,2400): show('at',t,i)
