"""Surge recall/false alarms on chosen tape prefixes with a chosen truth threshold.
Usage: python3 alert_sets.py THR PREFIX1,PREFIX2 ALGO1 [ALGO2...]"""
import sys, glob, numpy as np, pandas as pd, importlib.util, time
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026'); sys.path.insert(0,'/home/user/r4')
from multiprocessing import Pool
def go(args):
    algo,d,thr=args
    import main as M
    from datamodel import State
    from dataimport import read_file, build_book_index, orders_from_index, bot_orders_from_index
    products,_,df=read_file(d); bot_df=pd.read_csv(d[:-4]+'_bots.csv')
    bi=build_book_index(df); boti=build_book_index(bot_df,levels=1)
    pf=M.initialise_portfolio(products); lim={p:M.POSITION_LIMIT for p in pf.quantity}
    spec=importlib.util.spec_from_file_location('as'+str(time.time()).replace('.',''),algo); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    tr=mod.Trader(); first={}
    for t in [t for t in sorted(df.timestamp.unique()) if 0<t<M.MAX_TICKS*100]:
        ob={p:orders_from_index(bi,t,p) for p in products}; bo={p:bot_orders_from_index(boti,t,p) for p in products}
        M.process_tick(State(ob,pf.quantity,products,lim),bo,tr,pf)
        L=(t-100)//50000
        if tr.alert and not getattr(tr,'alert_block',False) and L not in first: first[L]=((L+1)*50000-t)//100
    res=[]
    for L in range(10):
        name='option_%03d'%(L+1); ex=(L+1)*50000
        b=bot_df[(bot_df['product']==name)&(bot_df.timestamp>ex-4600)&(bot_df.timestamp<ex)]
        big=b[b.bid_volume_1>=thr]
        res.append((L, int((ex-big.timestamp.min())//100) if len(big) else None, first.get(L)))
    return d.split('/')[-1][:-4], res, pf.pnl
if __name__=='__main__':
    thr=int(sys.argv[1]); pre=tuple(sys.argv[2].split(',')); algos=sys.argv[3:]
    ds=sorted(d for d in glob.glob('/home/user/r4/syn/*.csv') if not d.endswith('_bots.csv') and d.split('/')[-1].startswith(pre))
    with Pool(4) as p: out=p.map(go,[(a,d,thr) for a in algos for d in ds])
    k=0
    for a in algos:
        o=out[k:k+len(ds)]; k+=len(ds)
        fa=miss=hit=0; lead=[]; fl=[]; ml=[]
        for name,res,pnl in o:
            for L,sn,an in res:
                if sn is None and an is not None: fa+=1; fl.append((name,L,an))
                elif sn is not None and an is None: miss+=1; ml.append((name,L))
                elif sn is not None: hit+=1; lead.append(an)
        print(a.split('/')[-1],'tapes',len(ds),'caught',hit,'missed',miss,'false',fa,'mean ticks-left at alert %.1f'%(np.mean(lead) if lead else float('nan')),'pnl mean %.0f'%np.mean([x[2] for x in o]),'missed:',ml[:12],'false:',fl[:6])
        print('   per tape pnl:',{x[0]:round(x[2]) for x in o})
