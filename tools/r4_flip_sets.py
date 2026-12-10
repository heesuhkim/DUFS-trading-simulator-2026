"""Transient-shock and repeated-flip bot volume sets (10 Dec 06:05).
TS_1070-1073: bots buy ~84 / sell ~52 for ticks 2000-2299 only, 68/68 otherwise.
RF_1074-1077: buy/sell 84/52 and 52/84, flipping every 1000 ticks (starts 84/52).
CS_1080-1083: common volume 90 on both sides for ticks 2000-2299 only, 68 otherwise."""
import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from r4_synth_regime import gen
from multiprocessing import Pool
def ts_b(tk): return 84 if 2000<=tk<2300 else 68
def ts_s(tk): return 52 if 2000<=tk<2300 else 68
def rf_b(tk): return 84 if (tk//1000)%2==0 else 52
def rf_s(tk): return 52 if (tk//1000)%2==0 else 84
def cs_v(tk): return 90 if 2000<=tk<2300 else 68
def job(a):
    name,sd=a
    if name=='TS': gen(sd,'syn/TS_%d.csv'%sd,vbm=ts_b,vsm=ts_s)
    elif name=='CS': gen(sd,'syn/CS_%d.csv'%sd,vbm=cs_v,vsm=cs_v)
    else: gen(sd,'syn/RF_%d.csv'%sd,vbm=rf_b,vsm=rf_s)
    return a
if __name__=='__main__':
    os.makedirs('syn',exist_ok=True)
    J=[('TS',sd) for sd in range(1070,1074)]+[('RF',sd) for sd in range(1074,1078)]
    if len(sys.argv)>1: J=[(n,sd) for n,sd in J+[('CS',sd) for sd in range(1080,1084)] if n in sys.argv[1].split(',')]
    with Pool(2) as p: p.map(job,J)
    print('done',len(J))
