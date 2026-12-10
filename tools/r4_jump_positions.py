"""BTC position just before each BTC jump (|move|>=250) and total PnL. Usage: python3 jumppos.py OUT.json PREFIXES ALGO1 [ALGO2...]"""
import sys, glob, json
sys.path.insert(0,'/home/user/r4'); sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
from multiprocessing import Pool
def go(a):
    algo,d=a
    import run, pandas as pd, numpy as np
    pnl,pf,ser=run.run(algo,data=d,ret_series=True)
    pos={t:q.get('BTC_SPOT',0) for t,_,q in ser}
    df=pd.read_csv(d); b=df[df['product']=='BTC_SPOT'].sort_values('timestamp')
    mid=((b.bid_price_1+b.ask_price_1)/2).values; ts=b.timestamp.values
    J=[]
    for i in range(1,len(mid)):
        if mid[i]-mid[i-1]>=250:
            J.append((int(ts[i]//100), int(pos.get(ts[i]-100, 0))))
    run._cache.clear()
    return algo.split('/')[-1][:-3], d.split('/')[-1][:-4], pnl, J
if __name__=='__main__':
    out=sys.argv[1]; pre=tuple(sys.argv[2].split(',')); algos=sys.argv[3:]
    ds=sorted(d for d in glob.glob('syn/*.csv') if not d.endswith('_bots.csv') and d.split('/')[-1].startswith(pre))
    with Pool(int(__import__('os').environ.get('NPROC','2')),maxtasksperchild=4) as p: R=p.map(go,[(a,d) for a in algos for d in ds])
    json.dump(R,open(out,'w'))
    for a in algos:
        rr=[r for r in R if r[0]==a.split('/')[-1][:-3]]
        js=[p for r in rr for _,p in r[3]]
        print(a.split('/')[-1], 'tapes',len(rr),'up-jumps',len(js),'at +80:',sum(1 for p in js if p>=80),'mean pos %.1f'%(sum(js)/max(1,len(js))))
