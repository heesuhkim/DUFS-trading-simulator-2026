import sys, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
import run
def one(d):
    pnl,pf,ser=run.run('s/m6.py',data=d,ret_series=True,params=dict(late_n=45,late_pc=80,late_pen=0.08,hdp=2,ptk=(0.33,0.67)))
    df=pd.read_csv(d); b=df[df['product']=='BTC_SPOT'].set_index('timestamp'); S=(b.bid_price_1+b.ask_price_1)/2
    pos=pd.Series({t:q['BTC_SPOT'] for t,_,q in ser})
    dS=S.diff().shift(-1).reindex(pos.index)
    big=dS.abs()>200
    cap=(pos[big]*dS[big]).sum(); mx=(80*dS[big].abs()).sum()
    return d.split('/')[-1], int(cap), int(mx), list(zip(dS[big].astype(int).values, pos[big].values))
if __name__=='__main__':
    ds=['/home/user/r4/syn/R4_%d.csv'%i for i in range(16)]
    with Pool(4) as p:
        tc=tm=0
        for name,cap,mx,ev in p.map(one,ds):
            tc+=cap; tm+=mx
            print(name,cap,mx,ev)
        print('total captured',tc,'of',tm)
