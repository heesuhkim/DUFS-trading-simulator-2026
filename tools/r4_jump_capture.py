import sys, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026'); sys.path.insert(0,'/home/user/r4')
import run
ALGO=sys.argv[1] if len(sys.argv)>1 else 's/m11f.py'
def one(d):
    pnl,pf,ser=run.run(ALGO,data=d,ret_series=True)
    df=pd.read_csv(d); b=df[df['product']=='BTC_SPOT'].set_index('timestamp'); S=(b.bid_price_1+b.ask_price_1)/2
    pos=pd.Series({t:q['BTC_SPOT'] for t,_,q in ser})
    idx=list(pos.index)
    dS=S.diff().shift(-1).reindex(pos.index)
    ev=[]
    for i,t in enumerate(idx):
        if dS[t]>200:
            path=[int(pos[idx[j]]) for j in range(max(0,i-12),i+1)]
            n=500-((t//100)%500) if (t//100)%500 else 0
            ev.append((int(dS[t]), n, path))
    cap=sum(e[0]*e[2][-1] for e in ev); mx=sum(80*e[0] for e in ev)
    return d.split('/')[-1], int(cap), int(mx), ev
if __name__=='__main__':
    U='/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv'
    sets={'sample':[U],'F':['syn/F_%d.csv'%i for i in range(800,808)],'F1':['syn/F1_%d.csv'%i for i in range(808,816)],'base16':['syn/R4_%d.csv'%i for i in range(16)]}
    ds=[d for v in sets.values() for d in v]
    with Pool(4) as p: res=dict((r[0],r) for r in p.map(one,ds))
    for k,v in sets.items():
        tc=tm=0; ne=0; hist=[]
        for d in v:
            name,cap,mx,ev=res[d.split('/')[-1]]
            tc+=cap; tm+=mx; ne+=len(ev)
            for e in ev: hist.append(e[2][-1])
            if k in ('sample','F'):
                for e in ev: print(k,name,'jump',e[0],'n_left',e[1],'pos path(12 ticks before->at jump)',e[2])
        h=np.array(hist)
        print('SET',k,'jumps',ne,'captured',tc,'of max',tm,'(%.0f%%)'%(100*tc/max(tm,1)),'pos at jump: mean %.1f, share at 80: %.2f, share<=40: %.2f'%(h.mean(),(h>=79).mean(),(h<=40).mean()))
