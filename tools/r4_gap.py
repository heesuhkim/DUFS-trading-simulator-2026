# Where does the zip's option PnL fall short of the one-tick oracle? Capture vs fair value by phase.
import sys; sys.path.insert(0,'/home/user/r4'); sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
import numpy as np, pandas as pd, run, datamodel
from scipy.stats import norm
algo=sys.argv[1] if len(sys.argv)>1 else 's/m29.py'
path='/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv' if len(sys.argv)<3 else sys.argv[2]
fills=[]; cur={'t':0}
orig=datamodel.Portfolio.apply_fill
def af(self,product,price,q):
    fills.append((cur['t'],product,float(price),int(q))); orig(self,product,price,q)
datamodel.Portfolio.apply_fill=af
import main as M
op=M.process_tick
def pt(state,bo,algo_,pf):
    # timestamp from BTC book is not available; track via counter
    cur['t']+=100; return op(state,bo,algo_,pf)
M.process_tick=pt
pnl,pf,ser=run.run(algo,data=path,ret_series=True)
datamodel.Portfolio.apply_fill=orig; M.process_tick=op
F=pd.DataFrame(fills,columns=['timestamp','product','price','q'])
df=pd.read_csv(path); bt=pd.read_csv(path[:-4]+'_bots.csv')
b=df[df['product']=='BTC_SPOT'].set_index('timestamp').sort_index(); S=(b.bid_price_1+b.ask_price_1)/2; Sp=S.shift(1).fillna(S)
m=df[df['product'].str.startswith('option')&df.strike.notna()].copy()
m=m[m.timestamp<m.expiry_timestamp]
m['n']=(m.expiry_timestamp-m.timestamp)/100
s=S.reindex(m.timestamp).values; sp=Sp.reindex(m.timestamp).values; K=m.strike.values; n=m.n.values
m['fv']=(m.bid_price_1+m.ask_price_1).values/2+1.2*(100*norm.cdf((s-K)/(13*np.sqrt(n)))-100*norm.cdf((sp-K)/(13*np.sqrt(n+1))))
m['mid']=(m.bid_price_1+m.ask_price_1)/2
key=m.set_index(['timestamp','product'])
F=F[F['product'].str.startswith('option')]
F=F.join(key[['fv','n','mid']],on=['timestamp','product'])
F=F[F.fv.notna()]
F['cap']=-F.q*(F.price-F.fv)   # selling above fv / buying below fv is positive
# oracle per tick
exec(open(''+__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'r4_oracle_core.py')+'').read())
O=oracle_frame(m,bt)
def phase(nn):
    return np.where(nn<=45,'late n<=45',np.where(nn<=100,'n 46-100','n>100'))
F['ph']=phase(F.n); O['ph']=phase(O.n)
mon=lambda mid: np.where((mid<12)|(mid>88),'deep','near')
F['mo']=mon(F.mid); O['mo']=mon(O.mid)
g1=F.groupby(['ph','mo']).cap.sum(); g2=O.groupby(['ph','mo']).orc.sum(); cnt=O.groupby(['ph','mo']).size()
R=pd.DataFrame({'ticks':cnt,'zip_capture':g1.round(),'oracle':g2.round()}); R['gap']=R.oracle-R.zip_capture
print(R.to_string()); print('totals: zip capture %.0f oracle %.0f; option PnL incl. inventory %.0f'%(F.cap.sum(),O.orc.sum(),pnl-0))
