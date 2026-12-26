import numpy as np
import lab_test as F
import time
from backend.diagnose.isolator import BayesianIsolator
from backend.diagnose.fly_memory import FlyMemory
O=F.O; dev=F.load(O,1000)
def go(rows,label,th=None,hide=False):
    I={};n=b1=f1=f3=both=ag=agr=0;sim=[];hid=[];S=[0,0,0]
    for e,f,ch,q,names in rows:
        if e not in I: i=BayesianIsolator(e,names); I[e]=(i,FlyMemory(i))
        i,m=I[e]; proc=ch is None
        if proc: n+=1
        else: S[0]+=1
        if not q: continue
        z,C,t=q[-1]; i.reset(); i.zbar=z; h=[x.to_dict() for x in i.posterior(C,t=t) if x.fault_id]; k=(f if proc else ch.replace("[","_").replace("]",""))
        nm=lambda x: x["fault_id"] if x["kind"]=="PROCESS" else x["channel"]
        r=m.recall(z); B=nm(h[0])==k if h else False; Y=nm(r[0])==k
        if proc: b1+=B; f1+=Y; f3+=any(nm(x)==k for x in r) 
        else: S[1]+=B; S[2]+=Y
        op=m.opinion(z,h[0] if h else None)
        if proc and op["agrees"]: ag+=1; agr+=B
        sim.append(r[0]["similarity"]); keep=m.memory; m.memory={a:v for a,v in keep.items() if not (a[0]==f if proc else (a[3] or "").split("\0")[0]==k)}; hid.append(m.recall(z)[0]["similarity"]); m.memory=keep
    sim,hid=np.array(sim),np.array(hid); th=th or float(np.quantile(sim,.1))
    print(f"{label}: engine n {n} bayes {b1} fly {f1} (top3 {f3}) agree {ag} right {agr} | sensor n {S[0]} bayes {S[1]} fly {S[2]} | known kept {np.mean(sim>=th):.0%}, hidden admitted {np.mean(hid<th):.0%}"); return th
th=go(dev,"dev tail 1000"); print("threshold",round(th,3))
for d,s,l in((f"{O}/sev100",2001,"strong"),(f"{O}/sev50",2002,"half"),(f"{O}/opB",2003,"other condition")): go(F.load(d,s),l,th)
i=BayesianIsolator("rotax_912is",F.load(O,0)[0][4]); m=FlyMemory(i); z=np.random.default_rng(0).normal(size=len(i.channels)); t=time.perf_counter(); [m.opinion(z,None) for _ in range(200)]; print("ms per opinion",round((time.perf_counter()-t)*5,2),"memories",len(m.memory))
