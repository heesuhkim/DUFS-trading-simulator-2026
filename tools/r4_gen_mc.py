"""Monte Carlo tapes with randomised generator settings (10 Dec 09:45).
MC_<seed>: every setting drawn per tape around the sample's fitted values; settings saved to syn/MC_params.json.
Usage: python3 gen_mc.py FIRST_SEED LAST_SEED_EXCLUSIVE"""
import sys, json, os
sys.path.insert(0,'/home/user/r4')
import numpy as np
from synth_regime import gen
from multiprocessing import Pool
def draw(sd):
    R=np.random.default_rng(10**6+sd)
    sig=float(R.uniform(10.5,14.5))
    jlo=float(R.uniform(320,460)); slo=float(R.uniform(110,180))
    kw=dict(p_jump=float(R.uniform(0.25,0.65)), p_rev=float(R.uniform(0.1,0.4)), p_decoy=float(R.uniform(0.15,0.5)),
            sig=sig, qsig=sig+0.2, jump=(jlo, jlo+float(R.uniform(160,300))),
            surge=(int(slo), int(slo+R.uniform(100,200))), vmean=float(R.uniform(60,76)), v1mean=float(R.uniform(16,26)),
            qn=float(R.uniform(0.6,1.1)), drift=float(R.uniform(-0.4,0.05)), btcv=float(R.uniform(6,10)),
            chain=int(R.random()<0.5), p_second=(0.0 if R.random()<0.7 else float(R.uniform(0.1,0.4))))
    if R.random()<0.15: kw.update(jwin=(15,31), olead=(19,38))
    if R.random()<0.15: kw.update(dwin=(46,66))
    return kw
def job(sd):
    kw=draw(sd)
    gen(sd,'/home/user/r4/syn/MC_%d.csv'%sd,**kw)
    return sd,kw
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    with Pool(4) as p: res=p.map(job,range(a,b))
    pf='/home/user/r4/syn/MC_params.json'
    P=json.load(open(pf)) if os.path.exists(pf) else {}
    for sd,kw in res: P['MC_%d'%sd]=kw
    json.dump(P,open(pf,'w'),indent=0)
    print('done',len(res))
