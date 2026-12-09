"""Race a candidate Round 4 strategy against the current baseline.
Usage: python3 race.py CANDIDATE.py LABEL [BASELINE.py]
Prints a markdown block for CHATGPT_R4_RESULTS.md."""
import sys, os, json, glob, subprocess, importlib.util, traceback
import numpy as np
from multiprocessing import Pool
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026'); sys.path.insert(0,'/home/user/r4')
U='/home/user/foxhenderson/dufs-trading-simulator-2026'
SAMPLE=U+'/Data/Round_4.csv'
SETS={'base16':['R4_%d'%i for i in range(16)],'qsig':['Q_%d'%i for i in range(100,104)],'jumpy':['J_%d'%i for i in range(200,204)],
      'V50':['V50_%d'%i for i in range(300,303)],'V90':['V90_%d'%i for i in range(400,403)],'L1_35':['L1_%d'%i for i in range(500,503)],
      'L23':['L23_%d'%i for i in range(600,608)],'S1_fewjumps':['S1_%d'%i for i in range(700,704)],'S2_reversals':['S2_%d'%i for i in range(704,708)],
      'S3_nojumps':['S3_%d'%i for i in range(708,712)],'S4_lead23':['S4_%d'%i for i in range(712,716)],'F_chain_lead23':['F_%d'%i for i in range(800,808)],
      'F1_chain_lead13':['F1_%d'%i for i in range(808,816)],
      'AB84_botsbuy84_sell52':['AB84_%d'%i for i in range(900,903)],'AB76_botsbuy76_sell60':['AB76_%d'%i for i in range(906,909)],
      'AS84_botssell84_buy52':['AS84_%d'%i for i in range(903,906)],'AS76_botssell76_buy60':['AS76_%d'%i for i in range(909,912)]}
def tape(name): return '/home/user/r4/syn/%s.csv'%name
def one(a):
    algo,d=a
    import run
    try:
        return run.run(algo,data=d)
    except Exception as e:
        return float('nan')
def eng(algo):
    import run, main as M, engvar, engmi, engswap, engreject
    orig=M.process_tick; out={}
    for name,pt in (('no-depletion',engvar.process_tick_nodeplete),('market_info',None),('sells-first',engswap.process_tick_swap),('limit-reject',engreject.process_tick_reject)):
        if name=='market_info':
            engmi.load_info(SAMPLE); engmi.CUR['t']=0; pt=engmi.process_tick_mi
        M.process_tick=pt
        try: out[name]=run.run(algo)
        except Exception as e: out[name]=float('nan')
        M.process_tick=orig
    return out
def exc_dd(algo):
    import run
    spec=importlib.util.spec_from_file_location('cand_exc',algo); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    cnt=[0]; T=mod.Trader; inner=T.run
    def rw(self,state):
        try: return self._run(state) if hasattr(self,'_run') else inner(self,state)
        except Exception: cnt[0]+=1; return []
    # run through run.run with params None: use module path directly
    pnl,pf,ser=run.run(algo,ret_series=True)
    eq=np.array([v for _,v,_ in ser]); dd=float((np.maximum.accumulate(eq)-eq).max())
    mx=max(max(abs(q) for q in pos.values()) for _,_,pos in ser)
    return pnl,dd,mx
def official(algo):
    import shutil
    os.makedirs('/tmp/race_off',exist_ok=True); shutil.copy(algo,'/tmp/race_off/my_strategy.py')
    r=subprocess.run(['python3','main.py','--round','Data/Round_4.csv','--algo','/tmp/race_off/my_strategy.py'],cwd=U,capture_output=True,text=True,env=dict(os.environ,MPLBACKEND='Agg'),timeout=900)
    for line in r.stdout.splitlines():
        if line.startswith('PnL:'): return float(line.split()[1])
    return float('nan')
def results(algo, cache=None):
    if cache and os.path.exists(cache):
        return json.load(open(cache))
    names=[n for v in SETS.values() for n in v]
    with Pool(4) as p:
        r=p.map(one,[(algo,tape(n)) for n in names])
    res=dict(zip(names,r))
    if cache: json.dump(res,open(cache,'w'))
    return res
if __name__=='__main__':
    cand=sys.argv[1]; label=sys.argv[2]; base=sys.argv[3] if len(sys.argv)>3 else '/home/user/r4/s/m21.py'
    bc='/home/user/r4/race_cache_%s.json'%os.path.basename(base).replace('.py','')
    B=results(base,bc); C=B if os.path.abspath(cand)==os.path.abspath(base) else results(cand)
    off=official(cand); offb=official(base)
    pnl,dd,mx=exc_dd(cand); _,ddb,_=exc_dd(base)
    E=eng(cand); EB=eng(base)
    print('### %s'%label)
    print('- Official main.py, full sample: candidate **%s**, baseline %s (diff %+.0f)'%(format(off,',.0f'),format(offb,',.0f'),off-offb))
    print('- Sample max drawdown: candidate %s, baseline %s. Max |position|: %d (limit 80)'%(format(dd,',.0f'),format(ddb,',.0f'),mx))
    print('- Engine variants (candidate / baseline): '+'; '.join('%s %s / %s'%(k,format(E[k],',.0f'),format(EB[k],',.0f')) for k in E))
    print('')
    print('| Synthetic set | tapes | candidate mean | baseline mean | diff | candidate min | wins |')
    print('|---|---|---|---|---|---|---|')
    tw=0; tn=0; td=[]
    for k,v in SETS.items():
        c=np.array([C[n] for n in v]); b=np.array([B[n] for n in v]); w=int((c>b).sum()); tw+=w; tn+=len(v); td+=list(c-b)
        print('| %s | %d | %s | %s | %+.0f | %s | %d/%d |'%(k,len(v),format(c.mean(),',.0f'),format(b.mean(),',.0f'),(c-b).mean(),format(c.min(),',.0f'),w,len(v)))
    print('| **all** | %d | | | %+.0f | | %d/%d |'%(tn,np.mean(td),tw,tn))
    names=[n for v in SETS.values() for n in v]; dl=np.array([C[n]-B[n] for n in names])
    print('')
    print('- Paired deltas over the %d tapes: min %+.0f (%s), max %+.0f (%s), median %+.0f'%(len(names),dl.min(),names[int(dl.argmin())],dl.max(),names[int(dl.argmax())],np.median(dl)))
    import re
    json.dump(C,open('/home/user/r4/race_res_%s.json'%re.sub('[^A-Za-z0-9_.-]+','_',label),'w'))
