# Upper bound on option market-making profit: each tick, each side, best of
# k=0,1,2 cleared levels with perfect knowledge of that tick's bot volume,
# measured against fair value = quote mid + one-tick lag correction.
# Ignores the position limit across ticks (relaxation), caps a side at 160/tick.
import pandas as pd, numpy as np, sys
from scipy.stats import norm
D='/home/user/foxhenderson/dufs-trading-simulator-2026/Data/' if len(sys.argv)<2 else None
path=sys.argv[1] if len(sys.argv)>1 else D+'Round_4.csv'
df=pd.read_csv(path); bt=pd.read_csv(path[:-4]+'_bots.csv')
b=df[df['product']=='BTC_SPOT'].set_index('timestamp').sort_index(); S=(b.bid_price_1+b.ask_price_1)/2
Sp=S.shift(1).fillna(S)
m=df.merge(bt,on=['timestamp','product'],suffixes=('','_bot'))
m=m[m['product'].str.startswith('option')&(m.ask_price_1>m.bid_price_1)&m.strike.notna()]
m=m[m.timestamp<m.expiry_timestamp]
n=(m.expiry_timestamp-m.timestamp)/100
s=S.reindex(m.timestamp).values; sp=Sp.reindex(m.timestamp).values; K=m.strike.values
fv=(m.bid_price_1+m.ask_price_1).values/2+1.2*(100*norm.cdf((s-K)/(13*np.sqrt(n)))-100*norm.cdf((sp-K)/(13*np.sqrt(n+1))))
tot=0; tot0=0
A=[m[f'ask_price_{i}'].values for i in (1,2,3)]; AV=[m[f'ask_volume_{i}'].values for i in (1,2,3)]
B=[m[f'bid_price_{i}'].values for i in (1,2,3)]; BV=[m[f'bid_volume_{i}'].values for i in (1,2,3)]
bv=np.minimum(m.bid_volume_1_bot.values,160); av=np.minimum(m.ask_volume_1_bot.values,160)
def side(P,Vl,botv,f,sg):
    # sg=+1 ask side (we sell), -1 bid side (we buy)
    best=np.zeros(len(f)); k0=None
    for k in (0,1,2):
        rest=P[k]-sg*1 if k<3 else None
        # cannot rest beyond the bot's limit (level 3) and must stay inside next level
        edge=sg*(rest-f)
        cost=np.zeros(len(f))
        for j in range(k): cost+=Vl[j]*sg*(P[j]-f)
        val=botv*edge-cost
        if k==0: k0=val.copy()
        best=np.maximum(best,val)
    return best,k0
sa,sa0=side(A,AV,bv,fv,1); sb,sb0=side(B,BV,av,fv,-1)
print("ticks",len(fv))
print("one-tick oracle, both sides, any clearing: %.0f (%.0f per option tick)"%((sa+sb).sum(),(sa+sb).mean()))
print("plain inside quotes both sides (k=0): %.0f"%(np.maximum(sa0,0)+np.maximum(sb0,0)).sum())
