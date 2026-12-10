import numpy as np, pandas as pd, os
from math import erf, sqrt
def Phi(x): return 0.5*(1+erf(x/sqrt(2)))
def gen(seed, out, p_jump=0.5, p_rev=0.2, p_decoy=0.3, sig=12.3, qsig=12.5, ticks=4999, life=499, vmean=68, v1mean=21, vbm=None, vsm=None, lead=(1,4), chain=0, surge=(150,320), p_second=0.0, jump=(380,640), qn=0.8, jwin=None, olead=None, drift=0.0, dwin=None, btcv=8):
    R=np.random.default_rng(seed)
    T=np.arange(1,ticks+1)*100
    nl=10
    # jump schedule
    S=np.zeros(ticks); s=60000.0
    jumps={}; btc_surge={}; opt_surge={}
    for L in range(nl):
        exp_tick=min((L+1)*500, ticks)  # tick index (1-based) of expiry
        if R.random()<p_jump:
            if jwin is not None: tau=exp_tick-R.integers(jwin[0],jwin[1])
            else: tau=exp_tick-(R.integers(4,14) if chain else R.integers(1,14))
            jumps[tau]=jumps.get(tau,0)+R.uniform(jump[0],jump[1])
            st=tau-R.integers(lead[0],lead[1])
            for k in range(st, st+7): btc_surge[k]=('B',R.integers(100,180))
            if olead is not None: so=tau-R.integers(olead[0],olead[1])
            else: so=exp_tick-(R.integers(32,42) if chain else R.integers(30,40))
            se=st if chain else so+R.integers(17,29)
            for k in range(so, se): opt_surge[(L,k)]=('B',R.integers(surge[0],surge[1]))
            if R.random()<p_rev:
                jumps[tau+R.integers(3,8)]=-R.uniform(300,400)
            if p_second and R.random()<p_second:
                t2=min(int(tau+R.integers(2,6)), exp_tick-1)
                jumps[t2]=jumps.get(t2,0)+R.uniform(300,500)
        elif R.random()<p_decoy:
            so=exp_tick-(R.integers(dwin[0],dwin[1]) if dwin is not None else R.integers(30,40))
            side='B' if R.random()<0.8 else 'S'
            for k in range(so, so+R.integers(17,29)): opt_surge[(L,k)]=(side,R.integers(surge[0],surge[1]))
        if R.random()<0.1:
            st=R.integers(L*500+50, L*500+450)
            for k in range(st,st+7): btc_surge[k]=('S',R.integers(100,200))
        if R.random()<0.15:
            jumps[R.integers(L*500+50, L*500+480)]=R.choice([-1,1])*R.uniform(80,130)
    for i in range(ticks):
        tk=i+1
        if i>0: s+=round(R.normal(drift,sig))+round(jumps.get(tk,0))
        S[i]=s
    rows=[]; brows=[]
    def lv(base, sgn, gaps, vols):
        out=[]; p=base
        for g,v in zip(gaps,vols):
            out.append((p,v)); p=p+sgn*g
        return out
    noise=np.zeros(nl)
    K=[None]*nl
    for i in range(ticks):
        tk=i+1; t=int(T[i]); m=int(S[i])
        bids=[(m-2,max(5,int(R.normal(16,4)))),(m-4,max(10,int(R.normal(26,5)))),(m-6,int(R.normal(141,12)))]
        asks=[(m+2,max(5,int(R.normal(16,4)))),(m+4,max(10,int(R.normal(26,5)))),(m+6,int(R.normal(141,12)))]
        rows.append([t]+[x for pq in bids for x in pq]+[x for pq in asks for x in pq]+['BTC_SPOT','',''])
        bhi=22 if btcv==8 else int(round(22*btcv/8))
        bv=int(np.clip(round(R.normal(btcv,2.8*btcv/8)),0,bhi)); av=int(np.clip(round(R.normal(btcv,2.8*btcv/8)),1,bhi))
        if tk in btc_surge:
            sd,v=btc_surge[tk]
            if sd=='B': bv=int(v)
            else: av=int(v)
        brows.append([m+6,bv,m-6,av,'BTC_SPOT',t])
        for L in range(nl):
            name='option_%03d'%(L+1)
            open_tk=L*500+1; exp_tk=min((L+1)*500,ticks)
            if tk<open_tk:
                rows.append([t]+[0]*12+[name,'','']); brows.append([0,0,0,0,name,t]); continue
            if tk==open_tk: K[L]=S[i]
            if tk>=exp_tk:
                pay=100 if S[exp_tk-1]>K[L] else 0
                v=160 if tk==exp_tk else 0
                rows.append([t]+[pay,v]*6+[name,K[L],exp_tk*100]); brows.append([pay,0,pay,0,name,t]); continue
            n=exp_tk-tk
            noise[L]=0.97*noise[L]+R.normal(0,qn)
            fm=100*Phi((S[i-1]-K[L])/(qsig*sqrt(n)))+noise[L]
            b1=int(round(fm-6.5)); a1=b1+13
            a1=min(a1,97); b1=max(b1,3)
            a1=max(a1,b1+4) if a1<=b1+3 else a1
            if a1>97: a1=97; b1=min(b1,93)
            if b1<3: b1=3; a1=max(a1,7)
            a2=min(a1+int(R.integers(1,8)),98); a3=min(a2+int(R.integers(1,8)),99)
            if a2<=a1: a2=a1+1
            if a3<=a2: a3=a2+1
            b2=max(b1-int(R.integers(1,8)),2); b3=max(b2-int(R.integers(1,8)),1)
            if b2>=b1: b2=b1-1
            if b3>=b2: b3=b2-1
            bl=[(b1,max(1,int(R.normal(v1mean,4)))),(b2,int(R.normal(41,7))),(b3,int(R.normal(360,15)))]
            al=[(a1,max(1,int(R.normal(v1mean,4)))),(a2,int(R.normal(41,7))),(a3,int(R.normal(360,15)))]
            rows.append([t]+[x for pq in bl for x in pq]+[x for pq in al for x in pq]+[name,K[L],exp_tk*100])
            mb=vbm(tk) if callable(vbm) else (vbm if vbm is not None else vmean); ms=vsm(tk) if callable(vsm) else (vsm if vsm is not None else vmean)
            bv=int(np.clip(R.normal(mb,8),20,140)); av=int(np.clip(R.normal(ms,8),20,140))
            if (L,tk) in opt_surge:
                sd,v=opt_surge[(L,tk)]
                if sd=='B': bv=int(v)
                else: av=int(v)
            brows.append([a3,bv,b3,av,name,t])
    cols=['timestamp','bid_price_1','bid_volume_1','bid_price_2','bid_volume_2','bid_price_3','bid_volume_3','ask_price_1','ask_volume_1','ask_price_2','ask_volume_2','ask_price_3','ask_volume_3','product','strike','expiry_timestamp']
    df=pd.DataFrame(rows,columns=cols)
    for c in cols[1:13]: df[c]=df[c].astype(int)
    df.to_csv(out,index=False)
    pd.DataFrame(brows,columns=['bid_price_1','bid_volume_1','ask_price_1','ask_volume_1','product','timestamp']).astype({'bid_price_1':int,'ask_price_1':int}).to_csv(out[:-4]+'_bots.csv',index=False)
if __name__=='__main__':
    import sys
    os.makedirs('syn',exist_ok=True)
    for sd in range(int(sys.argv[1]),int(sys.argv[2])):
        gen(sd,'syn/R4_%d.csv'%sd)
