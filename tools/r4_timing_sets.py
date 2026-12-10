"""Jump-timing and thin-book robustness sets (9 Dec 23:55).
EJ_1000-1007: informed jumps 15-30 ticks before expiry, option surge 19-37 ticks before the jump (same lead as default), chain 0.
EJC_1008-1015: same, chain 1 (option surge runs until the BTC surge starts).
L10_1016-1023: level-1 option volume ~10 instead of 21, everything else default."""
import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from r4_synth_regime import gen
from multiprocessing import Pool
def job(a):
    name,sd,kw=a
    gen(sd,'syn/%s_%d.csv'%(name,sd),**kw)
    return name,sd
if __name__=='__main__':
    os.makedirs('syn',exist_ok=True)
    J=[('EJ',sd,dict(jwin=(15,31),olead=(19,38))) for sd in range(1000,1008)]
    J+=[('EJC',sd,dict(jwin=(15,31),olead=(19,38),chain=1)) for sd in range(1008,1016)]
    J+=[('L10',sd,dict(v1mean=10)) for sd in range(1016,1024)]
    with Pool(4) as p:
        for r in p.map(job,J): pass
    print('done',len(J))
