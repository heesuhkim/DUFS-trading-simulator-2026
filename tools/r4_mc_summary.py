"""Summarise Monte Carlo runs: python3 mc_summary.py OUT1.json[,OUT2.json] ALGO BASE"""
import sys, json, statistics as st
import numpy as np
files=sys.argv[1].split(','); a=sys.argv[2]; b=sys.argv[3]
R={}
for f in files:
    try: d=json.load(open(f))
    except Exception: continue
    for k,v in d.items(): R.setdefault(k,{}).update(v)
P=json.load(open(sys.argv[4] if len(sys.argv)>4 else '/home/user/r4/syn/MC_params.json'))
ts=sorted(t for t in R.get(a,{}) if t in R.get(b,{}))
x=np.array([R[a][t] for t in ts]); y=np.array([R[b][t] for t in ts]); d=x-y
print('tapes',len(ts),'nan',int(np.isnan(x).sum()+np.isnan(y).sum()))
for nm,v in ((a,x),(b,y)):
    print('%-5s mean %.0f median %.0f p5 %.0f min %.0f max %.0f' % (nm,v.mean(),np.median(v),np.percentile(v,5),v.min(),v.max()))
se=d.std(ddof=1)/np.sqrt(len(d))
print('diff mean %+.0f (se %.0f) median %+.0f wins %d/%d min %+.0f max %+.0f' % (d.mean(),se,np.median(d),(d>0).sum(),len(d),d.min(),d.max()))
keys=['p_jump','p_rev','p_decoy','sig','vmean','v1mean','qn','drift','btcv','chain','p_second']
X=np.array([[P[t][k] for k in keys]+[1.0 if 'jwin' in P[t] else 0.0, 1.0 if 'dwin' in P[t] else 0.0, P[t]['jump'][0], P[t]['surge'][0]] for t in ts])
names=keys+['early_jump','early_decoy','jump_lo','surge_lo']
for lab,v in ((a+' pnl',x),('diff',d)):
    print('corr with',lab+':',' '.join('%s %+.2f'%(n,np.corrcoef(X[:,i],v)[0,1]) for i,n in enumerate(names) if X[:,i].std()>0))
o=np.argsort(x)[:5]
print('lowest',a,[(ts[i],round(x[i]),round(d[i])) for i in o])
o=np.argsort(d)[:5]
print('worst diff',[(ts[i],round(d[i])) for i in o])
