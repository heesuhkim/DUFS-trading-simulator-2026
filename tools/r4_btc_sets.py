"""BTC drift / BTC bot volume / early decoy sets (10 Dec 01:50).
D32_1030-1037: BTC diffusion drift -0.32/tick (as in the sample), else default.
D50M_1038-1041: drift -0.5. D50P_1042-1045: drift +0.5.
DE_1050-1057: decoy surges start 46-65 ticks before expiry (p_decoy 0.6), no early jumps.
B4_1060-1063: BTC bot volume ~4 a side. B16_1064-1067: ~16 a side."""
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
    J=[('D32',sd,dict(drift=-0.32)) for sd in range(1030,1038)]
    J+=[('D50M',sd,dict(drift=-0.5)) for sd in range(1038,1042)]
    J+=[('D50P',sd,dict(drift=0.5)) for sd in range(1042,1046)]
    J+=[('DE',sd,dict(dwin=(46,66),p_decoy=0.6)) for sd in range(1050,1058)]
    J+=[('B4',sd,dict(btcv=4)) for sd in range(1060,1064)]
    J+=[('B16',sd,dict(btcv=16)) for sd in range(1064,1068)]
    with Pool(2) as p:
        for r in p.map(job,J): pass
    print('done',len(J))
