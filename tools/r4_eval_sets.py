import sys, json, numpy as np
from multiprocessing import Pool
import run
def one(a):
    algo,pr,d=a
    return run.run(algo,data=d,params=pr)
SETS={'sample':['/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv'],
      'base16':['/home/user/r4/syn/R4_%d.csv'%i for i in range(16)],
      'L23':['/home/user/r4/syn/L23_%d.csv'%i for i in range(600,608)],
      'jumpy':['/home/user/r4/syn/J_%d.csv'%i for i in range(200,204)]}
if __name__=='__main__':
    sets=sys.argv[1].split(',')
    cfgs=[json.loads(x) for x in sys.argv[2:]]
    jobs=[]
    for ci,c in enumerate(cfgs):
        c=dict(c); algo=c.pop('algo')
        for k in sets:
            for d in SETS[k]: jobs.append((ci,k,(algo,c,d)))
    with Pool(4) as p:
        res=p.map(one,[j[2] for j in jobs])
    for ci,c in enumerate(cfgs):
        line=[]
        for k in sets:
            r=[res[i] for i,j in enumerate(jobs) if j[0]==ci and j[1]==k]
            line.append('%s %.0f'%(k,np.mean(r)))
        print(json.dumps(c),' | '.join(line),flush=True)
