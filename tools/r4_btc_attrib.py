import sys, numpy as np, pandas as pd
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
import run, datamodel, main as M
algo=sys.argv[1] if len(sys.argv)>1 else 's/m3.py'
data=sys.argv[2] if len(sys.argv)>2 else '/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv'
fills=[]; cur={'t':0}
orig=datamodel.Portfolio.apply_fill
def af(self,product,price,q):
    if product=='BTC_SPOT': fills.append((cur['t'],price,q))
    orig(self,product,price,q)
datamodel.Portfolio.apply_fill=af
opt=M.process_tick
def pt(state,bo,a,pf):
    cur['t']+=100; return opt(state,bo,a,pf)
M.process_tick=pt
pnl,pf,ser=run.run(algo,data=data,ret_series=True)
df=pd.read_csv(data); b=df[df['product']=='BTC_SPOT'].set_index('timestamp'); S=(b.bid_price_1+b.ask_price_1)/2
f=pd.DataFrame(fills,columns=['t','px','q'])
f['edge']=(S.reindex(f.t).values-f.px)*f.q
pos=pd.Series({t:q['BTC_SPOT'] for t,_,q in ser})
dS=S.diff().shift(-1).reindex(pos.index)  # move from t to t+100 applied to end-of-t position
carry=pos*dS
tl=(pos.index//100-1)%500
big=dS.abs()>80
print('BTC total %.0f'%(f.edge.sum()+carry.sum()))
print('fill edge vs mid %.0f'%f.edge.sum())
print('carry total %.0f | jumps %.0f | normal outside jzone(<455) %.0f | normal in jzone %.0f'%(carry.sum(),carry[big].sum(),carry[~big&(tl<455)].sum(),carry[~big&(tl>=455)].sum()))
print('mean pos outside jzone %.1f, in jzone %.1f'%(pos[tl<455].mean(),pos[tl>=455].mean()))
