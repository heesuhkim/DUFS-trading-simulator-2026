import sys, json, numpy as np
from multiprocessing import Pool
import run
DATA=['/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv']+['/home/user/r4/syn/R4_%d.csv'%i for i in range(8)]
def one(a):
    algo,pr,d=a
    return run.run(algo,data=d,params=pr)
def ev(algo, prs):
    with Pool(8) as p:
        for pr in prs:
            r=p.map(one,[(algo,pr,d) for d in DATA])
            print(json.dumps(pr), 'sample %.0f syn_mean %.0f syn_min %.0f'%(r[0],np.mean(r[1:]),np.min(r[1:])), flush=True)
if __name__=='__main__':
    ev(sys.argv[1], [json.loads(x) for x in sys.argv[2:]] or [{}])
