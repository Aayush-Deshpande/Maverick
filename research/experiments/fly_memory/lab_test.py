import sys; import glob; import pickle; sys.path.insert(0,"D:/Programming/PS054-beta")
import numpy as np
from collections import defaultdict
from backend.diagnose.isolator import BayesianIsolator
O="D:/AI/handoff/fly_id"
def smooth(rec,upto=None):
    """same 10-frame average the app's diagnosis uses, at the times an alarm is up"""
    zb=None; out=[]
    for t,z,a,C in rec:
        if z is not None: z=np.nan_to_num(np.array(z,float)); zb=z if zb is None else zb+.1*(z-zb)
        if a and zb is not None: out.append((zb.copy(),C,t))
    return out
def load(d,seed): 
    r=[]
    for f in glob.glob(f"{d}/*_{seed}_?.pkl"):
        e=f.replace("\\","/").split("/")[-1].rsplit("_",2)[0]
        for fid,ch,rec,names in pickle.load(open(f,"rb")): r.append((e,fid,ch,smooth(rec),names))
    return r
class Fly:
    """published fly circuit (Dasgupta 2017): sparse random projection, winner take all; one memory per fault = mean tag"""
    def __init__(s,d,m=2000,k=.05,p=.1,seed=0):
        r=np.random.default_rng(seed); s.W=(r.random((m,d))<p).astype(np.float32); s.n=int(m*k); s.mem={}; s.c={}
    def tag(s,Z):
        Z=np.atleast_2d(Z); X=np.c_[np.maximum(Z,0),np.maximum(-Z,0)]          # rate codes are positive: up and down get own neurons
        X=X/np.maximum(X.sum(1,keepdims=True),1e-9); A=X@s.W.T; i=np.argpartition(-A,s.n,1)[:,:s.n]; T=np.zeros_like(A); np.put_along_axis(T,i,1,1); return T
    def learn(s,f,Z):
        T=s.tag(Z).mean(0); n=s.c.get(f,0); s.mem[f]=(s.mem.get(f,0)*n+T)/(n+1); s.c[f]=n+1
    def rank(s,z):
        t=s.tag(z)[0]; q=[(float(t@m)/np.linalg.norm(m)/np.linalg.norm(t),f) for f,m in s.mem.items()]; return sorted(q,reverse=True)
class Cos:
    def __init__(s): s.m={}
    def learn(s,f,Z): s.m[f]=s.m.get(f,0)+(Z/np.maximum(np.linalg.norm(Z,axis=1,keepdims=True),1e-9)).mean(0)
    def rank(s,z): return sorted(((float(z@m)/np.linalg.norm(m)/max(np.linalg.norm(z),1e-9),f) for f,m in s.m.items()),reverse=True)
class NN:
    def __init__(s): s.m=[]
    def learn(s,f,Z): s.m+=[(f,z/max(np.linalg.norm(z),1e-9)) for z in Z[::5]]
    def rank(s,z):
        z=z/max(np.linalg.norm(z),1e-9); b={}
        for f,m in s.m: b[f]=max(b.get(f,-9),float(z@m))
        return sorted(((v,f) for f,v in b.items()),reverse=True)
key=lambda f,ch: f if ch is None else "S:"+ch.replace("[","_").replace("]","")
def run(train,test,label,seeds=(0,1,2)):
    R=defaultdict(list)
    for e in sorted({r[0] for r in test}):
        tr=[r for r in train if r[0]==e and r[3]]; te=[r for r in test if r[0]==e]
        if not te: continue
        d=len(te[0][4]); M={f"fly{s}":Fly(2*d,seed=s) for s in seeds}; M["cosine"]=Cos(); M["nearest"]=NN()
        for _,f,ch,q,_n in tr:
            Z=np.array([x[0] for x in q][len(q)//2:])
            for m in M.values(): m.learn(key(f,ch),Z)
        for _,f,ch,q,names in te:
            k=key(f,ch); row={}
            if not q: 
                R["bayes"].append((e,k,0,0,None)); [R[m].append((e,k,0,0,None)) for m in M]; continue
            z,C,t=q[-1]; I=BayesianIsolator(e,names); I.zbar=z; h=I.posterior(C,t=t); b=[("S:"+x.channel.replace("[","_").replace("]","") if x.kind=="SENSOR" else x.fault_id) for x in h if x.fault_id]
            R["bayes"].append((e,k,b[:1]==[k],k in b[:3],b[0] if b else None))
            for n,m in M.items(): r=[x[1] for x in m.rank(z)]; R[n].append((e,k,r[0]==k,k in r[:3],r[0]))
    print(f"\n== {label}")
    for g,sel in(("engine faults",lambda k:k[0]=="F"),("sensor faults",lambda k:k[0]=="S")):
        for m,v in R.items():
            v=[x for x in v if sel(x[1])]; print(f"  {g:14s}{m:8s} n {len(v)} first {sum(x[2] for x in v)} top3 {sum(x[3] for x in v)}",end=" |")
        print()
    b,f=R["bayes"],R["fly0"]; P=[(x,y) for x,y in zip(b,f) if x[1][0]=="F"]
    print("  engine faults: both right",sum(x[2] and y[2] for x,y in P),"only bayes",sum(bool(x[2]) and not y[2] for x,y in P),"only fly",sum(bool(y[2]) and not x[2] for x,y in P),"| when they agree on the answer:",sum(bool(x[2]) for x,y in P if x[4] and x[4]==y[4]),"right of",sum(1 for x,y in P if x[4] and x[4]==y[4]))
    return R
if __name__=="__main__":
    A=load(O,0); run(A,load(O,1000),"learn on tail 0, test on tail 1000 (full strength)")
