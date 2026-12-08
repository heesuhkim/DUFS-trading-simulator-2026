import sys, json, numpy as np
from multiprocessing import Pool
import run
def one(a):
    algo,pr,d=a
    return run.run(algo,data=d,params=pr)
if __name__=='__main__':
    sets={'qsig16':['/home/user/r4/syn/Q_%d.csv'%i for i in range(100,104)],'jumpy':['/home/user/r4/syn/J_%d.csv'%i for i in range(200,204)]}
    with Pool(4) as p:
        for algo,pr in [('s/v8.py',{}),('s/v12.py',{"wm":1.0})]:
            for k,ds in sets.items():
                r=p.map(one,[(algo,pr,d) for d in ds]); print(algo,k,'mean %.0f min %.0f'%(np.mean(r),np.min(r)),flush=True)
