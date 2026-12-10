"""Run algos on tapes, report PnL and learned liquidity/imbalance shifts.
Usage: python3 imblog.py ALGO1 [ALGO2 ...] -- TAPE1 TAPE2 ..."""
import sys, importlib.util, time
import numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026'); sys.path.insert(0,'/home/user/r4')
def one(a):
    algo,d=a
    import main as M
    from datamodel import State
    from dataimport import read_file, build_book_index, orders_from_index, bot_orders_from_index
    products,_,df=read_file(d); bot_df=pd.read_csv(d[:-4]+'_bots.csv')
    bi=build_book_index(df); boti=build_book_index(bot_df,levels=1)
    pf=M.initialise_portfolio(products); lim={p:M.POSITION_LIMIT for p in pf.quantity}
    spec=importlib.util.spec_from_file_location('il'+str(time.time()).replace('.',''),algo); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    tr=mod.Trader(); ls=[]; im=[]
    for t in [t for t in sorted(df.timestamp.unique()) if 0<t<M.MAX_TICKS*100]:
        ob={p:orders_from_index(bi,t,p) for p in products}; bo={p:bot_orders_from_index(boti,t,p) for p in products}
        M.process_tick(State(ob,pf.quantity,products,lim),bo,tr,pf)
        ls.append(getattr(tr,'liq_shift',0)); im.append(getattr(tr,'imb_shift',0))
    ls=np.array(ls); im=np.array(im)
    return algo.split('/')[-1], d.split('/')[-1][:-4], float(pf.pnl), int(ls[-1]), int((ls!=0).sum()), int(im[-1]), int((im!=0).sum()), sorted(set(im.tolist()))+[getattr(tr,'jl_est',None)]
if __name__=='__main__':
    i=sys.argv.index('--'); algos=sys.argv[1:i]; tapes=sys.argv[i+1:]
    jobs=[(a,t) for t in tapes for a in algos]
    with Pool(4) as p: res=p.map(one,jobs)
    by={}
    for r in res: by.setdefault(r[1],{})[r[0]]=r
    for t,d in by.items():
        rs=[d[a.split('/')[-1]] for a in algos]
        base=rs[0][2]
        print('%-10s '%t+'  '.join('%s %.0f (%+.0f) liq %+d/%d imb %+d/%d %s'%(r[0],r[2],r[2]-base,r[3],r[4],r[5],r[6],r[7]) for r in rs))
