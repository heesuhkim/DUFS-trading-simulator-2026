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
pnl=run.run(sys.argv[1], params=eval(sys.argv[2]) if len(sys.argv)>2 else None)
df,b,o=load()
S=b.mid
F=pd.DataFrame(fills,columns=['t','p','px','q'])
F=F[F.p!='BTC_SPOT']; F['opt']=F.p.str[-3:].astype(int)
o2=o.reset_index().rename(columns={'timestamp':'t'})
F=F.merge(o2[['t','opt','K','n','S','omid']],on=['t','opt'],how='left')
F['fv']=100*ncdf((F.S-F.K)/(13*np.sqrt(F.n)))
F['edge']=F.q*(F.fv-F.px)
F['edge_mid']=F.q*(F.omid-F.px)
print('pnl',pnl,'opt edge vs fv',F.edge.sum(),'vs mkt mid',F.edge_mid.sum(),'units',F.q.abs().sum())
F['life']=(500-F.n)//50
print(F.groupby('life').edge.sum().round())
