import pandas as pd, numpy as np
D='/home/user/foxhenderson/dufs-trading-simulator-2026/Data/'
def load():
    df=pd.read_csv(D+'Round_4.csv')
    df['mid']=(df.bid_price_1+df.ask_price_1)/2
    b=df[df['product']=='BTC_SPOT'].set_index('timestamp')
    rows=[]
    for i in range(1,11):
        o=df[(df['product']=='option_%03d'%i)&df.strike.notna()].set_index('timestamp')
        o=o[o.index<o.expiry_timestamp]
        x=pd.DataFrame({'opt':i,'K':o.strike,'T':o.expiry_timestamp,'omid':o.mid,'obid':o.bid_price_1,'oask':o.ask_price_1,'obv':o.bid_volume_1,'oav':o.ask_volume_1,'S':b.mid.reindex(o.index)})
        x['n']=(x['T']-x.index)/100
        rows.append(x)
    return df,b,pd.concat(rows)
from math import erf
def ncdf(x): return 0.5*(1+np.vectorize(erf)(np.asarray(x)/np.sqrt(2)))
