"""Trace learned shifts per tick. Usage: python3 regtrace.py ALGO TAPE_PREFIXES(comma) [switch ticks for latency, comma]"""
import sys, glob, json, importlib.util, time
import numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026'); sys.path.insert(0,'/home/user/r4')
def go(a):
    algo,d=a
    import main as M
    from datamodel import State
    from dataimport import read_file, build_book_index, orders_from_index, bot_orders_from_index
    products,_,df=read_file(d); bot_df=pd.read_csv(d[:-4]+'_bots.csv')
    bi=build_book_index(df); boti=build_book_index(bot_df,levels=1)
    pf=M.initialise_portfolio(products); lim={p:M.POSITION_LIMIT for p in pf.quantity}
    spec=importlib.util.spec_from_file_location('rt'+str(time.time()).replace('.',''),algo); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    tr=mod.Trader(); L=[]; I=[]; C=[]; H=[]
    for t in [t for t in sorted(df.timestamp.unique()) if 0<t<M.MAX_TICKS*100]:
        ob={p:orders_from_index(bi,t,p) for p in products}; bo={p:bot_orders_from_index(boti,t,p) for p in products}
        M.process_tick(State(ob,pf.quantity,products,lim),bo,tr,pf)
        L.append(tr.liq_shift); I.append(tr.imb_shift); e=getattr(tr,'jl_est',None) or (0.0,0.0); C.append(e[0]); H.append(e[1])
    return d.split('/')[-1][:-4], L, I, C, H, pf.pnl
if __name__=='__main__':
    algo=sys.argv[1]; pre=tuple(sys.argv[2].split(','))
    ds=sorted(d for d in glob.glob('/home/user/r4/syn/*.csv') if not d.endswith('_bots.csv') and d.split('/')[-1].startswith(pre))
    if 'SAMPLE' in pre: ds=['/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv']+ds
    with Pool(4) as p: out=p.map(go,[(algo,d) for d in ds])
    json.dump([(o[0],o[1],o[2],o[3],o[4],o[5]) for o in out],open('/tmp/regtrace_%s_%s.json'%(algo.split('/')[-1][:-3],'_'.join(pre)),'w'))
    for name,L,I,C,H,pnl in out:
        print('%-10s pnl %9.0f  max|c| %5.1f  max|h| %5.1f  liq ticks %4d  imb ticks %4d'%(name,pnl,max(abs(x) for x in C),max(abs(x) for x in H),sum(1 for x in L if x),sum(1 for x in I if x)))
