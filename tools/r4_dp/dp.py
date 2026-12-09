import numpy as np, pickle, sys
LIM=80
P=np.arange(-LIM,LIM+1)
def cands(levels, fv, sign, kmax=2):
    # levels sorted best-first; sign=+1 asks, -1 bids. Returns list of (T, C, e, A): take qty, take cost vs fv,
    # rest edge per unit vs fv, depth ahead of our rest (999 = no rest)
    z=[(int(p)*sign,int(q)) for p,q in levels]
    last=z[-1][0]; f=fv*sign
    out=[]; Q=0; C=0.0
    for k in range(min(kmax,len(z))+1):
        if k:
            pr,q=z[k-1]
            if pr>=last or Q+q>160: break
            Q+=q; C+=q*(pr-f)
        cs=list(dict.fromkeys([p-1 for p,_ in z[k:]]+[last-1]+([z[k-1][0]] if k else [])))
        for r in cs:
            if r>=last or (k and r<z[k-1][0]) or not 1<=r*sign<=99: continue
            depth=sum(q for pr,q in z[k:] if pr<=r)
            out.append((Q,C,r-f,depth))
        out.append((Q,C,0.0,999))
    return out
def build(st, VA, VB):
    """Arrays over (action, p, va, vb): reward and next position."""
    ac=cands(st['a'],st['fv'],1); bc=cands(st['b'],st['fv'],-1)
    A=np.array([(a[0],a[1],a[2],a[3],b[0],b[1],b[2],b[3]) for a in ac for b in bc],dtype=float)
    Ta,Ca,ea,Aa,Tb,Cb,eb,Ab=[A[:,i][:,None,None,None] for i in range(8)]
    p=P[None,:,None,None].astype(float)
    va=np.asarray(VA,float)[None,None,:,None]; vb=np.asarray(VB,float)[None,None,None,:]
    p1=p+Ta-Tb
    feas=(p1>=-LIM)&(p1<=LIM)&~((p+Ta>LIM)&(p-Tb<-LIM))
    Fa=np.clip(va-Aa,0,None); Fa=np.minimum(Fa,LIM+p1)
    p2=p1-Fa
    Fb=np.clip(vb-Ab,0,None); Fb=np.minimum(Fb,LIM-p2)
    p3=p2+Fb
    rew=-Ca-Cb+Fa*ea+Fb*eb
    rew=np.where(feas,rew,-1e9)
    p3=np.where(feas,p3,p)
    return rew, np.clip(p3,-LIM,LIM).astype(int)+LIM
def vgrid(n=9, surge_cut=110, src=None):
    va=np.array([s['Va'] for s in src if s['Va']<surge_cut]); vb=np.array([s['Vb'] for s in src if s['Vb']<surge_cut])
    q=(np.arange(n)+0.5)/n
    return np.quantile(va,q), np.quantile(vb,q)
