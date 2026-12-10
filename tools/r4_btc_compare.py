import sys, numpy as np, pandas as pd
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
import run
D='/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv'
df=pd.read_csv(D); b=df[df['product']=='BTC_SPOT'].set_index('timestamp'); S=(b.bid_price_1+b.ask_price_1)/2
res={}
for name,algo,pr in (('m7f','s/m7f.py',None),('alert','s/m9.py',dict(sdet=1,salert=1))):
    pnl,pf,ser=run.run(algo,ret_series=True,params=pr)
    res[name]=pd.Series({t:q['BTC_SPOT'] for t,_,q in ser})
    eq=pd.Series({t:v for t,v,_ in ser}); res[name+'_pnl']=eq
dS=S.diff().shift(-1)
diff=(res['alert_pnl']-res['m7f_pnl'])
# pnl difference by life
life=(diff.index//100-1)//500
d_by_life=diff.groupby(life).last()-diff.groupby(life).first()
print('pnl diff by life (alert - m7f):'); print(d_by_life.round(0).to_dict())
for T in (99600,199200,298700,399300,448800,498600):
    print('== around',T)
    for t in range(T-4000,T+800,400):
        if t in res['m7f'].index: print(t,'S %d'%S[t],'m7f',res['m7f'][t],'alert',res['alert'][t])
