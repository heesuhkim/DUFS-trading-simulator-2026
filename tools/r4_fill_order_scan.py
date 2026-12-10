import sys, importlib.util, time, json, glob
import numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026'); sys.path.insert(0,'/home/user/r4')
ALGO=sys.argv[1]
def one(a):
    d,engine=a
    import main as M
    from datamodel import State
    from dataimport import read_file, build_book_index, orders_from_index, bot_orders_from_index
    pt=M.process_tick
    if engine=='swap':
        import engswap; pt=engswap.process_tick_swap
    products,_,df=read_file(d); bot_df=pd.read_csv(d[:-4]+'_bots.csv')
    bi=build_book_index(df); boti=build_book_index(bot_df,levels=1)
    pf=M.initialise_portfolio(products); lim={p:M.POSITION_LIMIT for p in pf.quantity}
    spec=importlib.util.spec_from_file_location('sf'+str(time.time()).replace('.',''),ALGO); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    tr=mod.Trader(); i=0
    for t in [t for t in sorted(df.timestamp.unique()) if 0<t<M.MAX_TICKS*100][:400]:
        ob={p:orders_from_index(bi,t,p) for p in products}; bo={p:bot_orders_from_index(boti,t,p) for p in products}
        pt(State(ob,pf.quantity,products,lim),bo,tr,pf); i+=1
        if tr.swap is not None: break
    return d.split('/')[-1][:-4], engine, i, tr.swap, getattr(tr,'ot_obs',None), round(getattr(tr,'ot_llr',float('nan')),2)
if __name__=='__main__':
    ds=['/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv']+sorted(d for d in glob.glob('/home/user/r4/syn/*.csv') if not d.endswith('_bots.csv'))
    jobs=[(d,e) for e in ('std','swap') for d in ds]
    with Pool(2) as p: res=p.map(one,jobs)
    for e in ('std','swap'):
        rr=[r for r in res if r[1]==e]
        wrong=[r for r in rr if r[3]!=(e=='swap')]
        ll=sorted(r[5] for r in rr)
        print(e, 'tapes',len(rr),'wrong',len(wrong), wrong[:10])
        print('  llr min/median/max', ll[0], ll[len(ll)//2], ll[-1], ' decided after obs:', sorted(set(r[4] for r in rr)))
        print('  closest to threshold:', sorted(rr, key=lambda r: abs(r[5]))[:6])
