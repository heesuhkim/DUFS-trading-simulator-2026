import sys, numpy as np, pandas as pd, importlib.util, time, glob
from multiprocessing import Pool
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026'); sys.path.insert(0,'/home/user/r4')
import main as M
from datamodel import State
from dataimport import read_file, build_book_index, orders_from_index, bot_orders_from_index
def go(args):
    algo,d=args
    products,_,df=read_file(d); bot_df=pd.read_csv(d[:-4]+'_bots.csv')
    bi=build_book_index(df); boti=build_book_index(bot_df,levels=1)
    pf=M.initialise_portfolio(products); lim={p:M.POSITION_LIMIT for p in pf.quantity}
    spec=importlib.util.spec_from_file_location('ac'+str(time.time()).replace('.',''),algo); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    tr=mod.Trader()
    first_alert={}
    ts=[t for t in sorted(df.timestamp.unique()) if 0<t<M.MAX_TICKS*100]
    for t in ts:
        ob={p:orders_from_index(bi,t,p) for p in products}; bo={p:bot_orders_from_index(boti,t,p) for p in products}
        M.process_tick(State(ob,pf.quantity,products,lim),bo,tr,pf)
        L=(t-100)//50000
        if tr.alert and not getattr(tr,'alert_block',False) and L not in first_alert:
            first_alert[L]=(L+1)*50000-t
    # surge truth: option bot buy volume (bid_volume_1 column of bots file = bot buy) >= 140 in the life's last 45 ticks
    res=[]
    for L in range(10):
        name='option_%03d'%(L+1); exp=(L+1)*50000
        b=bot_df[(bot_df['product']==name)&(bot_df.timestamp>exp-4600)&(bot_df.timestamp<exp)]
        big=b[b.bid_volume_1>=140]
        surge_n=int((exp-big.timestamp.min())//100) if len(big) else None
        res.append((L,surge_n,first_alert.get(L)))
    return d.split('/')[-1], res, pf.pnl
if __name__=='__main__':
    algos=sys.argv[1:]
    U='/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv'
    ds=[U]+sorted(d for d in glob.glob('/home/user/r4/syn/*.csv') if not d.endswith('_bots.csv') and 'stress' not in d)
    for a in algos:
        with Pool(4) as p: out=p.map(go,[(a,d) for d in ds])
        fa=miss=hit=0; lat=[]; fa_list=[]
        for name,res,pnl in out:
            for L,sn,an in res:
                if sn is None and an is not None: fa+=1; fa_list.append((name,L,an))
                elif sn is not None and an is None: miss+=1
                elif sn is not None: hit+=1; lat.append(sn-an)
        print(a,'tapes',len(ds),'surges caught',hit,'missed',miss,'false alarms',fa,'detection delay ticks: mean %.2f'%np.mean(lat), 'dist',dict(zip(*np.unique(lat,return_counts=True))))
        print('  false alarms (tape, life, n at alert):',fa_list[:30])
        print('  sample:',[r for r in out if r[0]=='Round_4.csv'][0][1])
