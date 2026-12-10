import sys, json, numpy as np, glob
from multiprocessing import Pool
import run
def one(a):
    algo,pr,d=a
    return run.run(algo,data=d,params=pr)
if __name__=='__main__':
    sets={'base16':['/home/user/r4/syn/R4_%d.csv'%i for i in range(16)],
          'qsig16':['/home/user/r4/syn/Q_%d.csv'%i for i in range(100,104)],
          'jumpy':['/home/user/r4/syn/J_%d.csv'%i for i in range(200,204)],
          'V50':['/home/user/r4/syn/V50_%d.csv'%i for i in range(300,303)],
          'V90':['/home/user/r4/syn/V90_%d.csv'%i for i in range(400,403)],
          'L1_35':['/home/user/r4/syn/L1_%d.csv'%i for i in range(500,503)]}
    cfgs=[json.loads(x) for x in sys.argv[1:]]
    with Pool(4) as p:
        for c in cfgs:
            algo=c.pop('algo'); 
            for k,ds in sets.items():
                r=p.map(one,[(algo,c,d) for d in ds]); print(algo,json.dumps(c),k,'mean %.0f min %.0f'%(np.mean(r),np.min(r)),flush=True)
