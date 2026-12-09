"""Run several algos on all race tapes (85) with shift logging; compare per set vs a cached baseline.
Usage: python3 racelite.py OUT.json BASECACHE.json ALGO1 [ALGO2 ...]"""
import sys, json, importlib.util, time
import numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026'); sys.path.insert(0,'/home/user/r4')
import race
def one(a):
    algo,name=a
    d=race.tape(name)
    import main as M
    from datamodel import State
    from dataimport import read_file, build_book_index, orders_from_index, bot_orders_from_index
    products,_,df=read_file(d); bot_df=pd.read_csv(d[:-4]+'_bots.csv')
    bi=build_book_index(df); boti=build_book_index(bot_df,levels=1)
    pf=M.initialise_portfolio(products); lim={p:M.POSITION_LIMIT for p in pf.quantity}
    spec=importlib.util.spec_from_file_location('rl'+str(time.time()).replace('.',''),algo); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    tr=mod.Trader(); ls=[]; im=[]
    for t in [t for t in sorted(df.timestamp.unique()) if 0<t<M.MAX_TICKS*100]:
        ob={p:orders_from_index(bi,t,p) for p in products}; bo={p:bot_orders_from_index(boti,t,p) for p in products}
        M.process_tick(State(ob,pf.quantity,products,lim),bo,tr,pf)
        ls.append(getattr(tr,'liq_shift',0)); im.append(getattr(tr,'imb_shift',0))
    return dict(algo=algo, tape=name, pnl=float(pf.pnl), liq=int(ls[-1]), liq_n=int(sum(1 for x in ls if x)), imb=int(im[-1]), imb_n=int(sum(1 for x in im if x)), est=getattr(tr,'jl_est',None))
if __name__=='__main__':
    out=sys.argv[1]; B=json.load(open(sys.argv[2])); algos=sys.argv[3:]
    names=[n for v in race.SETS.values() for n in v]
    with Pool(4) as p: res=p.map(one,[(a,n) for a in algos for n in names])
    json.dump(res,open(out,'w'))
    for a in algos:
        R={r['tape']:r for r in res if r['algo']==a}
        print('==',a)
        tot=[]
        for k,v in race.SETS.items():
            d=np.array([R[n]['pnl']-B[n] for n in v]); tot+=list(d)
            print('  %-24s %+10.0f  wins %d/%d  min %+.0f  max %+.0f'%(k,d.mean(),(d>0).sum(),len(v),d.min(),d.max()))
        tot=np.array(tot); print('  ALL %+.0f  wins %d losses %d  min %+.0f'%(tot.mean(),(tot>0).sum(),(tot<0).sum(),tot.min()))
        hs=[abs(R[n]['est'][1]) for n in names if R[n]['est'] and not n.startswith('A')]
        cs=[R[n]['est'][0] for n in names if R[n]['est'] and not (n.startswith('A') or n.startswith('V'))]
        if hs: print('  symmetric tapes: max |h| %.1f; normal-volume c range %.1f..%.1f; tapes with imb active %d; liq active on normal %d'%(max(hs),min(cs),max(cs),sum(1 for n in names if not n.startswith('A') and R[n]['imb_n']>0),sum(1 for n in names if not (n.startswith('A') or n.startswith('V')) and R[n]['liq_n']>0)))
