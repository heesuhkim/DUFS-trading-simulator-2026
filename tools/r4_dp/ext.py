# DP optimum with extended action spaces: resting quantity caps and partial takes.
import numpy as np, pickle, sys
sys.path.insert(0,'/home/user/r4/dp')
from dp import LIM, P, vgrid
st=pickle.load(open('/home/user/r4/dp/states.pkl','rb'))
rng=np.random.default_rng(0)
pool=[s for s in st if s['b'][0][0]>=8 and s['a'][0][0]<=92 and s['n']>20 and s['Va']<110 and s['Vb']<110]
S=[pool[i] for i in rng.choice(len(pool),size=150,replace=False)]
VA,VB=vgrid(9,src=st)
def cands(levels, fv, sign, kmax=2, caps=(999,), partial=()):
    z=[(int(p)*sign,int(q)) for p,q in levels]
    last=z[-1][0]; f=fv*sign
    out=[]; Q=0; C=0.0
    for k in range(min(kmax,len(z))+1):
        if k:
            pr,q=z[k-1]
            if pr>=last or Q+q>160: break
            # partial take of level k before taking it fully
            for fr in partial:
                x=int(q*fr)
                if x<=0: continue
                Qp=Q+x; Cp=C+x*(pr-f)
                for r in list(dict.fromkeys([p-1 for p,_ in z[k:]]+[last-1])):
                    if r>=last or r<pr: continue
                    depth=(q-x)+sum(qq for pp,qq in z[k:] if pp<=r and pp!=pr)
                    for cp in caps: out.append((Qp,Cp,r-f,depth,cp))
            Q+=q; C+=q*(pr-f)
        cs=list(dict.fromkeys([p-1 for p,_ in z[k:]]+[last-1]+([z[k-1][0]] if k else [])))
        for r in cs:
            if r>=last or (k and r<z[k-1][0]) or not 1<=r*sign<=99: continue
            depth=sum(q for pr,q in z[k:] if pr<=r)
            for cp in caps: out.append((Q,C,r-f,depth,cp))
        out.append((Q,C,0.0,999,0))
    return out
def build(s, caps, partial):
    ac=cands(s['a'],s['fv'],1,caps=caps,partial=partial); bc=cands(s['b'],s['fv'],-1,caps=caps,partial=partial)
    A=np.array([a+b for a in ac for b in bc],dtype=float)
    Ta,Ca,ea,Aa,qa,Tb,Cb,eb,Ab,qb=[A[:,i][:,None,None,None] for i in range(10)]
    p=P[None,:,None,None].astype(float)
    va=VA[None,None,:,None]; vb=VB[None,None,None,:]
    p1=p+Ta-Tb
    feas=(p1>=-LIM)&(p1<=LIM)&~((p+Ta>LIM)&(p-Tb<-LIM))
    Fa=np.minimum(np.minimum(np.clip(va-Aa,0,None),qa),LIM+p1)
    p2=p1-Fa
    Fb=np.minimum(np.minimum(np.clip(vb-Ab,0,None),qb),LIM-p2)
    p3=p2+Fb
    rew=np.where(feas,-Ca-Cb+Fa*ea+Fb*eb,-1e9)
    return rew.astype(np.float32), (np.clip(np.where(feas,p3,p),-LIM,LIM).astype(np.int16)+LIM)
def solve(caps,partial,label):
    B=[build(s,caps,partial) for s in S]
    h=np.zeros(2*LIM+1)
    for it in range(200):
        tot=np.zeros(2*LIM+1)
        for rew,p3 in B:
            tot+=(rew+h[p3]).mean(axis=(2,3)).max(axis=0)
        tot/=len(B); g=tot[LIM]-h[LIM]; hn=tot-tot[LIM]
        d=np.abs(hn-h).max(); h=hn
        if d<1e-3: break
    print(label,'g %.2f'%g,'actions/state ~%d'%np.mean([b[0].shape[0] for b in B]),flush=True)
solve((999,),(),'base')
solve((999,30,50,70),(),'caps30/50/70')
solve((999,),(0.25,0.5,0.75),'partial')
solve((999,40,60),(0.5,),'caps+partial')
