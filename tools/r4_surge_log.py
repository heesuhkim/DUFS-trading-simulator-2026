import sys, numpy as np, pandas as pd
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
import run, main as M
data=sys.argv[1] if len(sys.argv)>1 else '/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv'
log=[]; cur={'t':0}
orig=M.process_tick
def pt(state,bo,algo,pf):
    cur['t']+=100
    lp=getattr(algo,'last_plan',None); algo.last_plan=None
    orig(state,bo,algo,pf)
    lp=getattr(algo,'last_plan',None)
    if lp:
        prod=lp['prod']; actual=pf.quantity[prod]
        vb=bo.get(prod,{}).get('BUY',{}); va=next(iter(vb.values()),0) if vb else 0
        log.append(dict(t=cur['t'],prod=prod,n=algo.cur_n,exp=lp['exp_end'],mn=lp['min_end'],mx=lp['max_end'],act=actual,botbuy=va,acap=lp['acap'],ad=lp['ad'],ar=lp['ar']))
M.process_tick=pt
run.run('s/m8.py',data=data)
M.process_tick=orig
L=pd.DataFrame(log); L['res']=L.act-L.exp; L['below']=L.act<L.mn
L['surge']=L.botbuy>=110
for late,g in L.groupby(L.n<=45):
    print('late' if late else 'early')
    print(g.groupby('surge').agg(n=('res','size'),res_mean=('res','mean'),res_sd=('res','std'),below=('below','mean')).round(2))
L.to_pickle('/tmp/surgelog.pkl')
