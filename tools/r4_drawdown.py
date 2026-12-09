import sys, numpy as np
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
import run
algo=sys.argv[1]; data=sys.argv[2] if len(sys.argv)>2 else '/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv'
pnl,pf,ser=run.run(algo,data=data,ret_series=True)
eq=np.array([v for _,v,_ in ser]); peak=np.maximum.accumulate(eq); dd=(peak-eq).max()
maxabs=max(max(abs(q) for q in pos.values()) for _,_,pos in ser)
print('pnl %.0f maxDD %.0f max|pos| %d'%(pnl,dd,maxabs))
