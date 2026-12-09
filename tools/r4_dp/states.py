# Extract option book states relative to the strategy's fair value, plus bot volumes.
import pandas as pd, numpy as np
from math import erf, sqrt
D='/home/user/foxhenderson/dufs-trading-simulator-2026/Data/'
def ncdf(x): return 0.5*(1+erf(x/sqrt(2)))
def states(path=D+'Round_4.csv', sig=13.0, dmul=1.2):
    df=pd.read_csv(path); bt=pd.read_csv(path[:-4]+'_bots.csv')
    b=df[df['product']=='BTC_SPOT'].set_index('timestamp'); S=(b.bid_price_1+b.ask_price_1)/2
    m=df.merge(bt,on=['timestamp','product'],suffixes=('','_bot'))
    m=m[m['product'].str.startswith('option')&(m.ask_price_1>m.bid_price_1)&(m.bid_volume_1>0)]
    out=[]
    for r in m.itertuples():
        t=r.timestamp
        if t-100 not in S.index: continue
        n=(r.expiry_timestamp-t)/100
        if n<1: continue
        K=r.strike; s=S[t]; sp=S[t-100]
        mm=(r.bid_price_1+r.ask_price_1)/2
        fv=mm+dmul*(100*ncdf((s-K)/(sig*sqrt(n)))-100*ncdf((sp-K)/(sig*sqrt(n+1))))
        out.append(dict(t=t,n=n,fv=fv,a=[(r.ask_price_1,r.ask_volume_1),(r.ask_price_2,r.ask_volume_2),(r.ask_price_3,r.ask_volume_3)],
                        b=[(r.bid_price_1,r.bid_volume_1),(r.bid_price_2,r.bid_volume_2),(r.bid_price_3,r.bid_volume_3)],
                        Va=r.bid_volume_1_bot, Vb=r.ask_volume_1_bot))
    return out
if __name__=='__main__':
    st=states(); import pickle; pickle.dump(st,open('/home/user/r4/dp/states.pkl','wb')); print(len(st))
