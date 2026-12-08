"""Stress test for the GBP lead-lag: shifts GBP_USD/GBP_JPY in time to change or remove the lag.

Usage: python tools/fx_stress.py algo1.py [algo2.py ...]  (run from the repo root)
"""
import sys, os, pandas as pd
sys.path.insert(0,'/home/user/dufs-trading-simulator-2026'); sys.path.insert(0,'/home/user/dufs-trading-simulator-2026/tools')
import fx_backtest as fb
from dataimport import build_book_index
d0=pd.read_csv('Data/Round_2.csv'); b0=pd.read_csv('Data/Round_2_bots.csv')
def shifted(df, prods, s):
    df=df.copy(); m=df['product'].isin(prods); df.loc[m,'timestamp']=df.loc[m,'timestamp']+s*100
    ts=set(df[~m].timestamp)&set(df[m].timestamp); return df[df.timestamp.isin(ts)]
scen={'original':0,'GBP lag 0 (shift -3)':-3,'GBP lag 2 (-1)':-1,'GBP lag 5 (+2)':2,'GBP unrelated (+400)':400}
algos=sys.argv[1:]
for name,s in scen.items():
    d=shifted(d0,['GBP_USD','GBP_JPY'],s); b=shifted(b0,['GBP_USD','GBP_JPY'],s)
    bi=build_book_index(d); bo=build_book_index(b,levels=1); prods=d['product'].unique().tolist()
    ts=sorted(d.timestamp.unique()); wins=[ts[i:i+1500] for i in (0,1500,3000) if i+1500<=len(ts)]
    out=[]
    for a in algos:
        r=[fb.run(a,w,bi,bo,prods)[0] for w in wins]; out.append(f"{os.path.basename(a)} mean {sum(r)/len(r):,.0f} min {min(r):,.0f}")
    print(name,' | '.join(out), flush=True)
