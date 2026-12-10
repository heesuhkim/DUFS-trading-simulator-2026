import sys, importlib.util, traceback, time
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026'); sys.path.insert(0,'/home/user/r4')
from multiprocessing import Pool
def one(d):
    import pandas as pd, main as M, engreject
    from datamodel import State
    from dataimport import read_file, build_book_index, orders_from_index, bot_orders_from_index
    spec=importlib.util.spec_from_file_location('xr'+str(time.time()).replace('.',''),sys.argv[1]); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    T=mod.Trader; cnt={'n':0,'msg':None}
    def rw(self,state):
        try:
            out=self._run(state)
        except Exception:
            cnt['n']+=1
            if cnt['msg'] is None: cnt['msg']=traceback.format_exc(limit=4)
            return []
        try:
            if self.P['rtest']: self.reject_check(state,out)
            if self.safe: out=self.cap_orders(state,out)
        except Exception:
            cnt['n']+=1
            if cnt['msg'] is None: cnt['msg']=traceback.format_exc(limit=4)
        return out
    T.run=rw
    products,_,df=read_file(d); bot_df=pd.read_csv(d[:-4]+'_bots.csv')
    bi=build_book_index(df); boti=build_book_index(bot_df,levels=1)
    pf=M.initialise_portfolio(products); lim={p:M.POSITION_LIMIT for p in pf.quantity}
    algo=T(); safe_at=None
    for i,t in enumerate([t for t in sorted(df.timestamp.unique()) if 0<t<M.MAX_TICKS*100]):
        ob={p:orders_from_index(bi,t,p) for p in products}; bo={p:bot_orders_from_index(boti,t,p) for p in products}
        engreject.process_tick_reject(State(ob,pf.quantity,products,lim),bo,algo,pf)
        if safe_at is None and getattr(algo,'safe',False): safe_at=i+1
    return d.split('/')[-1], cnt['n'], cnt['msg'], pf.pnl, safe_at
if __name__=='__main__':
    ds=['/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv','/home/user/r4/syn/R4_0.csv','/home/user/r4/syn/F1_808.csv','/home/user/r4/syn/V50_300.csv']
    with Pool(4) as p:
        for name,n,msg,pnl,sa in p.map(one,ds): print(name,'exceptions',n,'pnl %.0f'%pnl,'safe mode from tick',sa, msg or '')
