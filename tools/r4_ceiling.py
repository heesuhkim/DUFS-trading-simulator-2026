from load import *
import importlib.util, sys
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
spec=importlib.util.spec_from_file_location('x','s/v15.py'); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
df,b,o=load()
bt=pd.read_csv(D+'Round_4_bots.csv')
m=df.merge(bt,on=['timestamp','product'],suffixes=('','_bot'))
m=m[m['product'].str.startswith('option')&(m.ask_price_1>m.bid_price_1)]
S=b.mid
oi={i:o[o.opt==i] for i in range(1,11)}
tr=mod.Trader()
tot={'exp':0,'orc':0,'orc_k2':0}
VQ_true=None
for r in m.itertuples():
  i=int(r.product[-3:]); x=oi[i]
  if r.timestamp not in x.index: continue
  K=x.K.iloc[0]; n=x.n.loc[r.timestamp]
  # use market-centered fair (market mid + lag delta)
  Sp=S.shift(1).get(r.timestamp, S[r.timestamp])
  fvm=100*ncdf((S[r.timestamp]-K)/(13*np.sqrt(n))); fvp=100*ncdf((Sp-K)/(13*np.sqrt(n+1)))
  fv=(r.bid_price_1+r.ask_price_1)/2+fvm-fvp
  for side in (1,-1):
    if side==1:
      lv=[[r.ask_price_1,r.ask_volume_1],[r.ask_price_2,r.ask_volume_2],[r.ask_price_3,r.ask_volume_3]]; V=r.bid_volume_1_bot; Pb=r.ask_price_3; f=fv
    else:
      lv=[[-r.bid_price_1,r.bid_volume_1],[-r.bid_price_2,r.bid_volume_2],[-r.bid_price_3,r.bid_volume_3]]; V=r.ask_volume_1_bot; Pb=-r.bid_price_3; f=-fv
    # value-takes first
    tk=0
    for l in lv:
      if l[0]<=f-3: tk+= l[1]*(f-l[0]); l[1]=0
    lv=[l for l in lv if l[1]>0]
    tr.VQ=mod.Trader.VQ; tr.P=dict(mod.Trader.P)
    takes,rr,val=tr.plan(lv,Pb,f,999,80,+1)
    def realized(takes,rr):
      if rr is None: return 0
      cost=sum(q*(px-f) for px,q in takes); took=len(takes)
      ahead=sum(q for j,(px,q) in enumerate(lv) if j>=took and px<=rr)
      return min(80+sum(q for _,q in takes),max(0,V-ahead))*(rr-f)-cost
    tot['exp']+=realized(takes,rr)+tk
    best=0
    for kmax in (1,2):
      tr.P['kmax']=kmax
      tr.VQ=(V,)
      t2,r2,v2=tr.plan(lv,Pb,f,999,80,+1)
      best=max(best,realized(t2,r2))
    tot['orc']+=best+tk
print(tot)
