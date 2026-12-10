"""Light paired runner: PnL per (algo, tape) without keeping tapes in memory.
Usage: NPROC=2 python3 prun.py OUT.json ALGO1,ALGO2 TAPE1,TAPE2,...   (tapes by name in /home/user/r4/syn)"""
import sys, json, os
sys.path.insert(0,'/home/user/r4'); sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
from multiprocessing import Pool
def one(a):
    algo,t=a
    import run
    d='/home/user/r4/syn/%s.csv'%t
    try: r=run.run(algo,data=d)
    except Exception as e: r=float('nan')
    run._cache.clear()
    return algo.split('/')[-1][:-3],t,r
if __name__=='__main__':
    out=sys.argv[1]; algos=sys.argv[2].split(','); tapes=sys.argv[3].split(',')
    with Pool(int(os.environ.get('NPROC','2')),maxtasksperchild=2) as p: R=p.map(one,[(a,t) for a in algos for t in tapes])
    res={}
    for a,t,r in R: res.setdefault(a,{})[t]=r
    json.dump(res,open(out,'w'))
    print('done',len(R))
