"""Exception scan on the sample + the race's 85 tapes + optional extra prefixes. Usage: ALGO=path python3 exccheck_sets.py [PREFIX,...]"""
import sys, glob
sys.path.insert(0,'/home/user/r4')
from multiprocessing import Pool
import exccheck, race
if __name__=='__main__':
    names=[n for v in race.SETS.values() for n in v]
    ds=['/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv']+[race.tape(n) for n in names]
    if len(sys.argv)>1:
        pre=tuple(sys.argv[1].split(','))
        ds+=sorted(d for d in glob.glob('/home/user/r4/syn/*.csv') if not d.endswith('_bots.csv') and d.split('/')[-1].startswith(pre))
    with Pool(4) as p: out=p.map(exccheck.one,ds)
    bad=[(n,c,m) for n,c,m,_ in out if c]
    print('files',len(ds),'total exceptions',sum(c for _,c,_,_ in out)); [print(b) for b in bad[:5]]
