"""Perfect-foresight PnL ceiling per product for a 1,499-tick window.

Dynamic programme over positions -40..40: each tick it may trade any amount
against the 3 book levels and against that tick's bot order at the bot's price,
knowing every future price. An upper bound: no strategy can beat it.

Usage: python tools/oracle_bound.py --round Data/Round_3.csv [--start 0]
"""
import pandas as pd, numpy as np, sys
import argparse
ap=argparse.ArgumentParser(); ap.add_argument('--round',default='Data/Round_3.csv'); ap.add_argument('--start',type=int,default=0); args=ap.parse_args(); lo=args.start
d=pd.read_csv(args.round); b=pd.read_csv(args.round[:-4]+'_bots.csv')
ts=sorted(d.timestamp.unique())[lo:lo+1499]
d=d[d.timestamp.isin(ts)]; b=b[b.timestamp.isin(ts)]
L=40; S=np.arange(-L,L+1)
tot=0;tot_t=0
for p in sorted(d['product'].unique()):
  g=d[d['product']==p].sort_values('timestamp').reset_index(drop=True); bb=b[b['product']==p].set_index('timestamp')
  mid=((g.bid_price_1+g.ask_price_1)/2).values
  def run(use_bots):
    V=S*mid[-1]*1.0
    for t in range(len(g)-1,-1,-1):
      r=g.iloc[t]; asks=[(r[f'ask_price_{i}'],r[f'ask_volume_{i}']) for i in (1,2,3)]; bids=[(r[f'bid_price_{i}'],r[f'bid_volume_{i}']) for i in (1,2,3)]
      if use_bots and r.timestamp in bb.index:
        q=bb.loc[r.timestamp]
        if q.ask_volume_1>0: asks.append((q.ask_price_1,q.ask_volume_1))
        if q.bid_volume_1>0: bids.append((q.bid_price_1,q.bid_volume_1))
      asks.sort(); bids.sort(reverse=True)
      buyc=[0.0]; 
      for pr,v in asks:
        for _ in range(int(v)): buyc.append(buyc[-1]+pr)
      sellc=[0.0]
      for pr,v in bids:
        for _ in range(int(v)): sellc.append(sellc[-1]+pr)
      NB=len(buyc)-1; NS=len(sellc)-1
      # cost of moving delta: delta>0 -> -buyc[delta]; delta<0 -> +sellc[-delta]
      cost=np.full(2*L+1+2*L, -np.inf)  # index delta+2L
      for dlt in range(-2*L,2*L+1):
        if dlt>=0 and dlt<=NB: cost[dlt+2*L]=-buyc[dlt]
        if dlt<0 and -dlt<=NS: cost[dlt+2*L]=sellc[-dlt]
      # Vnew(s)=max_s2 cost(s2-s)+V(s2)
      M=cost[(S[None,:]-S[:,None])+2*L]+V[None,:]
      V=M.max(1)
    return V[L]
  o1=run(False); o2=run(True); tot_t+=o1; tot+=o2
  print(p,'taker-oracle',round(o1),'taker+bot-oracle',round(o2),flush=True)
print('TOTAL taker',round(tot_t),'with bots',round(tot))
