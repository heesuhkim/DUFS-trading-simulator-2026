import sys, importlib.util, time
U='/home/user/foxhenderson/dufs-trading-simulator-2026'
sys.path.insert(0,U)
import pandas as pd
import main as M
from datamodel import State
from dataimport import read_file, build_book_index, orders_from_index, bot_orders_from_index
_cache={}
def run(algo_path, data=U+'/Data/Round_4.csv', verbose=False, ret_series=False, params=None):
    if data not in _cache:
        products,_,df=read_file(data)
        bot_df=pd.read_csv(data[:-4]+'_bots.csv')
        _cache[data]=(products,df,build_book_index(df),build_book_index(bot_df,levels=1))
    products,df,bi,boti=_cache[data]
    pf=M.initialise_portfolio(products)
    lim={p:M.POSITION_LIMIT for p in pf.quantity}
    spec=importlib.util.spec_from_file_location('tm'+str(time.time()).replace('.',''),algo_path)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    if params: mod.Trader.P=dict(mod.Trader.P, **params)
    algo=mod.Trader()
    ts=[t for t in sorted(df.timestamp.unique()) if 0<t<M.MAX_TICKS*100]
    ser=[]
    for t in ts:
        ob={p:orders_from_index(bi,t,p) for p in products}
        bo={p:bot_orders_from_index(boti,t,p) for p in products}
        st=State(ob,pf.quantity,products,lim)
        M.process_tick(st,bo,algo,pf)
        if ret_series: ser.append((t,pf.pnl,dict(pf.quantity)))
    return (pf.pnl,pf,ser) if ret_series else pf.pnl
if __name__=='__main__':
    for a in sys.argv[1:]:
        print(a, round(run(a),1))

def breakdown(algo_path, data=U+'/Data/Round_4.csv', params=None):
    import datamodel
    cash={}
    orig=datamodel.Portfolio.apply_fill
    def af(self,product,price,q):
        cash[product]=cash.get(product,0)-q*price
        vol[product]=vol.get(product,0)+abs(q)
        orig(self,product,price,q)
    vol={}
    datamodel.Portfolio.apply_fill=af
    try:
        pnl,pf,ser=run(algo_path,data,ret_series=True,params=params)
    finally:
        datamodel.Portfolio.apply_fill=orig
    products,df,bi,boti=_cache[data]
    t=max(df.timestamp[df.timestamp<M.MAX_TICKS*100])
    res={}
    for p in pf.quantity:
        bids,asks=bi[(t,p)]
        mid=(bids[0][0]+asks[0][0])/2
        res[p]=round(cash.get(p,0)+pf.quantity[p]*mid)
    return pnl,res,vol
