import sys, numpy as np, pandas as pd, glob
from multiprocessing import Pool
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026'); sys.path.insert(0,'/home/user/r4')
ALGO=sys.argv[1] if len(sys.argv)>1 else '/home/user/r4/s/m17f.py'
def one(d):
    import run
    pnl,pf,ser=run.run(ALGO,data=d,ret_series=True)
    E=pd.Series({t:v for t,v,_ in ser})
    df=pd.read_csv(d); b=df[df['product']=='BTC_SPOT'].set_index('timestamp'); S=(b.bid_price_1+b.ask_price_1)/2
    bots=pd.read_csv(d[:-4]+'_bots.csv')
    dS=S.diff()
    rows=[]
    for L in range(10):
        t0=L*50000; t1=min((L+1)*50000, E.index.max())
        e0=E.get(t0, 0.0) if t0>0 else 0.0; e1=E.get(t1, E.iloc[-1])
        w=dS.loc[t1-2000:t1]
        jump=bool((w>200).any()); rev=False
        if jump:
            tj=w[w>200].index[0]; rev=bool((dS.loc[tj:t1+100]< -200).any())
        mid=bool(((dS.loc[t0+100:t1-2100].abs()>60)).any())
        ob=bots[(bots['product']=='option_%03d'%(L+1))&(bots.timestamp>t1-4600)&(bots.timestamp<t1)]
        surge=bool((ob.bid_volume_1>=140).any())
        cat=('jump_rev' if rev else 'jump') if jump else ('decoy' if surge else 'quiet')
        rows.append((d.split('/')[-1],L,cat,mid,e1-e0))
    return rows
if __name__=='__main__':
    U='/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv'
    ds=[U]+sorted(x for x in glob.glob('/home/user/r4/syn/*.csv') if not x.endswith('_bots.csv') and 'stress' not in x)
    with Pool(4) as p: R=[r for rr in p.map(one,ds) for r in rr]
    D=pd.DataFrame(R,columns=['tape','life','cat','midjump','pnl'])
    D['set']=D.tape.str.replace(r'_\d+\.csv$','',regex=True).str.replace('Round_4.csv','sample')
    print(D.groupby('cat').pnl.agg(['count','mean','std','min']).round(0))
    print(D[D.set!='sample'].groupby(['cat','midjump']).pnl.agg(['count','mean','min']).round(0))
    print('sample lives:'); print(D[D.set=='sample'][['life','cat','midjump','pnl']].round(0).to_string())
    print('worst 12 synthetic lives:'); print(D[D.set!='sample'].nsmallest(12,'pnl')[['tape','life','cat','midjump','pnl']].round(0).to_string())
    D.to_csv('/tmp/lifeattr_m17f.csv',index=False)
