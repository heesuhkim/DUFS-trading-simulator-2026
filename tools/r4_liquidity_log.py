import sys, glob, importlib.util, time
import numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026'); sys.path.insert(0,'/home/user/r4')
ALGO=sys.argv[1]
def one(d):
    import main as M
    from datamodel import State
    from dataimport import read_file, build_book_index, orders_from_index, bot_orders_from_index
    products,_,df=read_file(d); bot_df=pd.read_csv(d[:-4]+'_bots.csv')
    bi=build_book_index(df); boti=build_book_index(bot_df,levels=1)
    pf=M.initialise_portfolio(products); lim={p:M.POSITION_LIMIT for p in pf.quantity}
    spec=importlib.util.spec_from_file_location('ll'+str(time.time()).replace('.',''),ALGO); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    tr=mod.Trader(); shifts=[]
    for t in [t for t in sorted(df.timestamp.unique()) if 0<t<M.MAX_TICKS*100]:
        ob={p:orders_from_index(bi,t,p) for p in products}; bo={p:bot_orders_from_index(boti,t,p) for p in products}
        M.process_tick(State(ob,pf.quantity,products,lim),bo,tr,pf)
        shifts.append(tr.liq_shift)
    w=[np.exp(v*0.35) for v in tr.liq_log]; mu=sum(m*x for m,x in zip(tr.liq_mus,w))/sum(w)
    s=np.array(shifts)
    ov=bot_df[bot_df['product'].str.startswith('option')]
    ov=ov[(ov.bid_volume_1>0)&(ov.bid_volume_1<130)].bid_volume_1.mean()
    return d.split('/')[-1], round(mu,1), int(s[-1]), int((s!=0).sum()), sorted(set(s.tolist())), round(ov,1)
if __name__=='__main__':
    U='/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv'
    ds=[U]+['syn/R4_%d.csv'%i for i in range(16)]+['syn/V50_%d.csv'%i for i in range(300,303)]+['syn/V90_%d.csv'%i for i in range(400,403)]+['syn/F_%d.csv'%i for i in range(800,804)]
    with Pool(4) as p:
        for r in p.map(one,ds): print('%-12s inferred mu %5.1f final shift %+3d ticks shifted %4d shifts seen %s  (actual ordinary bot buy vol mean %.1f)'%r)
