from load import *
import run, datamodel, sys
fills=[]
orig=datamodel.Portfolio.apply_fill
cur={'t':0}
def af(self,p,price,q):
    fills.append((cur['t'],p,price,q)); orig(self,p,price,q)
datamodel.Portfolio.apply_fill=af
import main as M
op=M.process_tick
def pt(state,bo,algo,pf):
    cur['t']+=100; op(state,bo,algo,pf)
M.process_tick=pt
pnl,pf,ser=run.run(sys.argv[1], params=eval(sys.argv[2]) if len(sys.argv)>2 else None, ret_series=True)
df,b,o=load()
S=b.mid
o=o.copy(); o['Sp']=S.shift(1).reindex(o.index)
o['fvm']=100*ncdf((o.S-o.K)/(13*np.sqrt(o.n))); o['fvp']=100*ncdf((o.Sp-o.K)/(13*np.sqrt(o.n+1)))
o['fvc']=o.omid+o.fvm-o.fvp
o['fvtrue']=o.fvm
F=pd.DataFrame(fills,columns=['t','p','px','q'])
F=F[F.p!='BTC_SPOT']; F['opt']=F.p.str[-3:].astype(int)
o2=o.reset_index().rename(columns={'timestamp':'t'})
F=F.merge(o2[['t','opt','fvc','fvm','n']],on=['t','opt'],how='left')
F['edge_c']=F.q*(F.fvc-F.px); F['edge_m']=F.q*(F.fvm-F.px)
opt_pnl=sum(v for k,v in run.breakdown(sys.argv[1], params=eval(sys.argv[2]) if len(sys.argv)>2 else None)[1].items() if k!='BTC_SPOT')
print('pnl',pnl,'opt pnl',opt_pnl,'edge vs centred fv',round(F.edge_c.sum()),'edge vs model fv',round(F.edge_m.sum()),'units',F.q.abs().sum())
print('fills per side-tick', F.q.abs().sum()/4990/2)
F['taker']=F.edge_c<0
print(F.groupby(F.q>0).q.sum())
