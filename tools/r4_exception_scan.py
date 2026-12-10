import sys, importlib.util, traceback, glob
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026'); sys.path.insert(0,'/home/user/r4')
import run
from multiprocessing import Pool
def one(d):
    import os; spec=importlib.util.spec_from_file_location('cand_x',os.environ.get('ALGO','/home/user/r4/s/m11f.py')); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    T=mod.Trader; cnt={'n':0,'msg':None}
    def rw(self,state):
        try: return self._run(state)
        except Exception as e:
            cnt['n']+=1
            if cnt['msg'] is None: cnt['msg']=traceback.format_exc(limit=3)
            return []
    T.run=rw
    # run.run loads module from path; emulate by writing a shim
    import main as M
    from datamodel import State
    import pandas as pd
    from dataimport import read_file, build_book_index, orders_from_index, bot_orders_from_index
    products,_,df=read_file(d); bot_df=pd.read_csv(d[:-4]+'_bots.csv')
    bi=build_book_index(df); boti=build_book_index(bot_df,levels=1)
    pf=M.initialise_portfolio(products); lim={p:M.POSITION_LIMIT for p in pf.quantity}
    algo=T()
    for t in [t for t in sorted(df.timestamp.unique()) if 0<t<M.MAX_TICKS*100]:
        ob={p:orders_from_index(bi,t,p) for p in products}; bo={p:bot_orders_from_index(boti,t,p) for p in products}
        M.process_tick(State(ob,pf.quantity,products,lim),bo,algo,pf)
    return d.split('/')[-1], cnt['n'], cnt['msg'], pf.pnl
if __name__=='__main__':
    ds=['/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv']+sorted(glob.glob('/home/user/r4/syn/*.csv'))
    ds=[d for d in ds if not d.endswith('_bots.csv')]
    with Pool(4) as p:
        tot=0
        for name,n,msg,pnl in p.map(one,ds):
            tot+=n
            if n: print(name,n,msg)
        print('files',len(ds),'total exceptions',tot)
