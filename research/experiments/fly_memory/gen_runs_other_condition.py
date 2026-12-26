import sys; import pickle; import warnings; import logging; warnings.filterwarnings("ignore"); logging.disable(50); sys.path.insert(0,"D:/Programming/PS054-beta")
from backend.runtime.engine_runtime import EngineRuntime
from backend.sim.source import registry
e,seed,part=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); out=[]
def fresh():
    rt=EngineRuntime(e,seed=seed,warmup_ticks=900); rt.calibrate(); [rt.tick(1.0) for _ in range(60)]; return rt
base=EngineRuntime(e,seed=seed,warmup_ticks=600); chans=None
jobs=[]
for s in registry().applicable(base.cfg):
    if s.kind!="SENSOR": jobs.append((s.id,None))
base.calibrate()
rd=[]
from backend.status.evaluator import frame_readings
f=base.source.step(1.0,throttle_pct=60,altitude_ft=9000,oat_c=10)[0]
names=[n for n,v in frame_readings(f).items() if v is not None and not n.startswith("vib")]
jobs+=[(k,c) for k in ("S02",) for c in names]
for fid,ch in jobs[part::4]:
    try:
        rt=EngineRuntime(e,seed=seed,warmup_ticks=600); rt.calibrate()
        lv=[float(q) for q in sys.argv[6].split(',')]; rt.levers.set_targets(throttle_pct=lv[0],altitude_ft=lv[1],oat_c=lv[2],snap=True)
        for _ in range(400): rt.tick(1.0)
        rec=[]; o=rt.isolator.posterior; up=rt.isolator.update; z=[None]
        rt.isolator.update=lambda v: (z.__setitem__(0,list(v)),up(v))[1]
        if ch is None: rt.source.inject_fault(fid,cylinder=2,severity=float(sys.argv[5]),ramp_sec=30)
        else: rt.source.inject_fault(fid,channel=ch,severity=0.6,ramp_sec=10)
        for i in range(150):
            z[0]=None; t=rt.tick(1.0); d=t.detection
            alarm=bool(d and (d.confirmed or (d.drift or {}).get("alarm") or (d.novelty or {}).get("alarm")))
            rec.append((t.frame.t,z[0],alarm,rt.detector.cal.sensor_coupling(t.frame)))
        out.append((fid,ch,rec,rt.detector.cal.channel_names()))
    except Exception as x: print(e,fid,ch,type(x).__name__,str(x)[:90])
pickle.dump(out,open(f"{sys.argv[4]}/{e}_{seed}_{part}.pkl","wb")); print(e,seed,part,len(out))
