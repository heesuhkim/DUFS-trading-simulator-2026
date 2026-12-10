"""Exception scan that also saves each tape's PnL. Usage: ALGO=path OUT=json python3 exccheck_pnl.py [PREFIX,...]"""
import sys, glob, os, json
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
    json.dump({n[:-4]:pnl for n,c,m,pnl in out},open(os.environ['OUT'],'w'))
    bad=[(n,c,m) for n,c,m,_ in out if c]
    print('files',len(ds),'total exceptions',sum(c for _,c,_,_ in out)); [print(b) for b in bad[:5]]
