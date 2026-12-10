import pandas as pd, numpy as np
from math import erf
D='/home/user/foxhenderson/dufs-trading-simulator-2026/Data/'
df=pd.read_csv(D+'Round_4.csv'); bots=pd.read_csv(D+'Round_4_bots.csv')
df['mid']=(df.bid_price_1+df.ask_price_1)/2
b=df[df['product']=='BTC_SPOT'].set_index('timestamp').sort_index()
bb=bots[bots['product']=='BTC_SPOT'].set_index('timestamp').sort_index()
S=b.mid; dS=S.diff()
jump=(dS.abs()>100)
print("BTC ticks",len(S),"jumps>100:",int(jump.sum()))
x=dS[~jump & ~jump.shift(1,fill_value=False)].dropna()
d=dS.where(~jump)
for L in range(1,6):
    print("BTC dS autocorr lag%d: %.4f"%(L,d.corr(d.shift(L))))
def corr(a,b_):
    m=a.notna()&b_.notna(); return np.corrcoef(a[m],b_[m])[0,1], m.sum()
I1=(b.bid_volume_1-b.ask_volume_1)/(b.bid_volume_1+b.ask_volume_1)
Iall=((b.bid_volume_1+b.bid_volume_2+b.bid_volume_3)-(b.ask_volume_1+b.ask_volume_2+b.ask_volume_3))/(b.bid_volume_1+b.bid_volume_2+b.bid_volume_3+b.ask_volume_1+b.ask_volume_2+b.ask_volume_3)
micro=(b.bid_price_1*b.ask_volume_1+b.ask_price_1*b.bid_volume_1)/(b.bid_volume_1+b.ask_volume_1)-b.mid
nxt=d.shift(-1); nxt5=(S.shift(-5)-S).where(~jump.rolling(6).max().shift(-5).fillna(1).astype(bool))
for nm,f in [('I1',I1),('Iall',Iall),('micro',micro)]:
    print("BTC %s -> next dS corr %.4f (n=%d); -> next5 %.4f"%(nm,*corr(f,nxt),corr(f,nxt5)[0]))
bimb=(bb.bid_volume_1-bb.ask_volume_1)
print("BTC bot vol imbalance -> next dS %.4f, same-tick dS %.4f"%(corr(bimb,nxt)[0],corr(bimb,d)[0]))
print("BTC spread values:",(b.ask_price_1-b.bid_price_1).value_counts().head().to_dict())
# options
def ncdf(z): return 0.5*(1+np.vectorize(erf)(np.asarray(z)/np.sqrt(2)))
rows=[]
for i in range(1,11):
    p='option_%03d'%i
    o=df[(df['product']==p)&df.strike.notna()].set_index('timestamp').sort_index()
    o=o[o.index<o.expiry_timestamp]
    ob=bots[bots['product']==p].set_index('timestamp').sort_index()
    K=o.strike.iloc[0]; T=o.expiry_timestamp.iloc[0]
    n=(T-o.index)/100
    Sp=S.shift(1).reindex(o.index); St=S.reindex(o.index)
    model=100*ncdf((Sp-K)/(12.5*np.sqrt(n+1)))
    r=o.mid-model
    payoff=100.0*(S.reindex([T]).iloc[0]>K) if T in S.index else np.nan
    x=pd.DataFrame({'opt':i,'n':n,'omid':o.mid,'model':model,'r':r,'I1':(o.bid_volume_1-o.ask_volume_1)/(o.bid_volume_1+o.ask_volume_1),
       'botb':ob.bid_volume_1.reindex(o.index),'bots':ob.ask_volume_1.reindex(o.index),'pay':payoff,'Smodel':100*ncdf((St-K)/(12.5*np.sqrt(n)))})
    x['dr_next']=x.r.shift(-1)-x.r
    x['r_next']=x.r.shift(-1)
    rows.append(x)
X=pd.concat(rows)
Y=X[(X.n>50)&(X.model>5)&(X.model<95)]
print("option residual sd %.2f; AR1 phi (r_next on r) %.3f"%(Y.r.std(), np.polyfit(Y.r[Y.r_next.notna()],Y.r_next[Y.r_next.notna()],1)[0]))
for nm in ['I1','botb','bots']:
    print("opt %s -> next residual change corr %.4f"%(nm,corr(Y[nm],Y.dr_next)[0]))
Y2=Y.assign(bimb=Y.botb-Y.bots)
print("opt bot imbalance -> next residual change %.4f"%corr(Y2.bimb,Y2.dr_next)[0])
# does residual predict payoff beyond model (with current S)?
Z=X[(X.n>20)&(X.Smodel>5)&(X.Smodel<95)&X.pay.notna()&X.r.notna()&X.Smodel.notna()]
print('payoffs by option:',X.groupby('opt').pay.first().to_dict())
A=np.vstack([np.ones(len(Z)),Z.Smodel,Z.r]).T
c=np.linalg.lstsq(A,Z.pay,rcond=None)[0]
print("payoff ~ %.2f + %.3f*model(S_t) + %.3f*residual  (n=%d)"%(c[0],c[1],c[2],len(Z)))
for lo,hi in [(20,100),(100,250),(250,500)]:
    Zs=Z[(Z.n>lo)&(Z.n<=hi)]; A=np.vstack([np.ones(len(Zs)),Zs.Smodel,Zs.r]).T; c=np.linalg.lstsq(A,Zs.pay,rcond=None)[0]
    print("  n in (%d,%d]: model coef %.3f residual coef %.3f (n=%d)"%(lo,hi,c[1],c[2],len(Zs)))
