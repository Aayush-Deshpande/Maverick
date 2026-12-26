import numpy as np
import lab_test as F
from backend.diagnose.isolator import BayesianIsolator
from backend.diagnose.fly_memory import FlyMemory
O=F.O; nm=lambda x: x["fault_id"] if x["kind"]=="PROCESS" else x["channel"]
class NNm(FlyMemory):                                        # same lessons, cosine on the plain residual instead of fly tags
    def tag(s,z): z=np.nan_to_num(np.asarray(z,float)); return z/max(np.linalg.norm(z),1e-9)
TOT={}
for d,s,l in((O,1000,"dev 1000"),(f"{O}/sev100",2001,"strong"),(f"{O}/sev50",2002,"half"),(f"{O}/opB",2003,"other cond")):
    I={}; R=[]
    for e,f,ch,q,names in F.load(d,s):
        if e not in I: i=BayesianIsolator(e,names); I[e]=(i,FlyMemory(i),NNm(i))
        if not q: continue
        i,m,n=I[e]; z,C,t=q[-1]; i.reset(); i.zbar=z; h=[x.to_dict() for x in i.posterior(C,t=t) if x.fault_id]
        if not h: continue
        k=f if ch is None else ch.replace("[","_").replace("]",""); r=m.recall(z); g=n.recall(z)
        R.append((nm(h[0])==k,h[0]["posterior"],nm(r[0])==nm(h[0]) and r[0]["similarity"]>=.53,nm(g[0])==nm(h[0]),nm(r[0])==k,h[0]["posterior"]>=.7))
    R=np.array(R,float); K=int(R[:,2].sum()); top=np.argsort(-R[:,1],kind="stable")[:K]
    a=R[:,2]==1; c=R[:,5]==1
    print(f"{l:10s} cases {len(R)} current right {R[:,0].mean():.0%} | fly agrees {K}: right {R[a,0].mean():.0%}, disagrees: right {R[~a,0].mean():.0%} | same number picked by own confidence: right {R[top,0].mean():.0%} | nearest agrees {int(R[:,3].sum())}: {R[R[:,3]==1,0].mean():.0%} | among CONFIDENT (>=0.7) {int(c.sum())}: right {R[c,0].mean():.0%}; with fly agreeing {int((c&a).sum())}: {R[c&a,0].mean():.0%}; fly disagreeing {int((c&~a).sum())}: {R[c&~a,0].mean():.0%} (then fly right {R[c&~a,4].mean():.0%})")
