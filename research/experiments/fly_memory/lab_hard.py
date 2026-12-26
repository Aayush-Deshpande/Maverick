import numpy as np, lab_test as F, os, sys
O=F.O; T0=F.load(O,0); sets={}
for d,s,l in((f"{O}/sev100",2001,"unseen tail 2001, full strength"),(f"{O}/sev50",2002,"unseen tail 2002, HALF strength"),(f"{O}/opB",2003,"unseen tail 2003, OTHER FLIGHT CONDITION (80 %, 4000 ft, 25 C)")):
    r=F.load(d,s)
    if len(r)>200: sets[l]=r
A=F.load(f"{O}/opA",2010)
for l,r in sets.items(): F.run(T0,r,"one example per fault | "+l,seeds=(0,1,2))
if len(A)>200:
    for l,r in sets.items(): F.run(T0+A,r,"two examples per fault (second at 45 %, 12000 ft, -5 C) | "+l,seeds=(0,1,2))
# novelty: hide each fault from the memory; is its best match weaker than for known faults?
for l,r in {"tail 1000":F.load(O,1000),**sets}.items():
    known,new=[],[]
    for e in sorted({x[0] for x in r}):
        d=len(next(x for x in r if x[0]==e)[4]); M=F.Fly(2*d)
        for _,f,ch,q,_n in T0:
            if _==e and q: M.learn(F.key(f,ch),np.array([x[0] for x in q][len(q)//2:]))
        for _,f,ch,q,_n in r:
            if _!=e or not q or F.key(f,ch) not in M.mem: continue
            k=M.rank(q[-1][0]); known.append(k[0][0]); new.append(next(v for v,g in k if g!=F.key(f,ch)))
    known,new=np.array(known),np.array(new); auc=(known[:,None]>new[None]).mean(); th=np.quantile(known,.1)
    print(f"novelty | {l}: AUROC {auc:.2f}; keeping 90 % of known faults, it admits 'never seen this' for {np.mean(new<th):.0%} of hidden faults")
