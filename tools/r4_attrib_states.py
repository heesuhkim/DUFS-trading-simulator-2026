# Per-tick attribution of option PnL: edge vs strategy fv at the tick, by state category; plus inventory revaluation.
import sys, pickle, numpy as np, pandas as pd
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
import run, datamodel
algo=sys.argv[1] if len(sys.argv)>1 else 's/m3.py'
data=sys.argv[2] if len(sys.argv)>2 else '/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv'
sys.path.insert(0,'/home/user/r4/dp')
from states import states
st={ (s['t']): s for s in states(data)}
fills=[]
cur={'t':0}
orig=datamodel.Portfolio.apply_fill
def af(self,product,price,q):
    fills.append((cur['t'],product,price,q)); orig(self,product,price,q)
datamodel.Portfolio.apply_fill=af
import main as M
orig_pt=M.process_tick
def pt(state,bo,algo_,pf):
    # timestamp unknown in State; infer from counter
    cur['t']+=100
    return orig_pt(state,bo,algo_,pf)
M.process_tick=pt
pnl,pf,ser=run.run(algo,data=data,ret_series=True)
datamodel.Portfolio.apply_fill=orig
f=pd.DataFrame(fills,columns=['t','prod','px','q'])
f=f[f['prod'].str.startswith('option')]
def cat(s):
    if s is None: return 'none'
    if s['Va']>=110 or s['Vb']>=110: return 'surge'
    if s['n']<=20: return 'last20'
    if s['b'][0][0]<8 or s['a'][0][0]>92: return 'clipped'
    return 'typical'
f['fv']=[st[t]['fv'] if t in st else np.nan for t in f.t]
f['edge']=np.where(f.q>0,(f.fv-f.px)*f.q,(f.px-f.fv)*(-f.q))
f['cat']=[cat(st.get(t)) for t in f.t]
ticks=pd.Series([cat(s) for s in st.values()]).value_counts()
g=f.groupby('cat').edge.sum()
print('total pnl',pnl)
print(pd.DataFrame({'ticks':ticks,'edge':g.round(0),'edge/tick':(g/ticks).round(1)}))
print('total edge %.0f'%f.edge.sum())
# realized vs payoff
df=pd.read_csv(data)
pay={}
for prod,g in df[df['product'].str.startswith('option')].groupby('product'):
    e=g.expiry_timestamp.dropna().iloc[0]
    r=g[g.timestamp==e].iloc[0]; pay[prod]=r.bid_price_1
f['pay']=f['prod'].map(pay)
f['real']=(f.pay-f.px)*f.q
print(f.groupby('cat')[['edge','real']].sum().round(0))
print('total real %.0f'%f.real.sum())
# by moneyness side within clipped
def side(t):
    s=st.get(t); 
    if s is None: return 'none'
    return 'otm' if s['b'][0][0]<8 else ('itm' if s['a'][0][0]>92 else 'mid')
f['mon']=[side(t) for t in f.t]
print(f[f.cat=='clipped'].groupby(['mon','prod'])[['edge','real','q']].sum().round(0))
