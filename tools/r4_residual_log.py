import sys, numpy as np, pandas as pd
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
import run, main as M, engswap
log=[]
def wrap(pt):
    def f(state,bo,algo,pf):
        pt(state,bo,algo,pf)
        lp=getattr(algo,'last_plan',None)
        if lp: log.append((lp['prod'],lp['pos'],lp['exp_end'],pf.quantity[lp['prod']],lp['late']))
    return f
orig=M.process_tick
for name,pt in (('std',orig),('swap',engswap.process_tick_swap)):
    log.clear()
    M.process_tick=wrap(pt)
    pnl=run.run('s/m9f.py')
    M.process_tick=orig
    L=pd.DataFrame(log,columns=['prod','pos','exp','act','late']); L['res']=L.act-L.exp
    E=L[~L.late]
    print(name,'pnl %.0f'%pnl,'early res mean %.2f sd %.2f'%(E.res.mean(),E.res.std()),'| by pos bucket:',E.groupby(pd.cut(E.pos,[-81,-40,0,40,81])).res.mean().round(1).to_dict())
    # rolling mean of residual over 20 early ticks
    r=E.res.rolling(20).mean()
    print('   rolling20 min %.2f, 1st pct %.2f, first tick below -10: %s'%(r.min(),r.quantile(0.01), (r< -10).idxmax() if (r< -10).any() else None))
