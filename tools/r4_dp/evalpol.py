import numpy as np, pickle, sys
sys.path.insert(0,'/home/user/r4/dp')
from dp import *
st=pickle.load(open('/home/user/r4/dp/states.pkl','rb'))
rng=np.random.default_rng(1)
pool=[s for s in st if s['b'][0][0]>=8 and s['a'][0][0]<=92 and s['n']>20 and s['Va']<110 and s['Vb']<110]
S=[pool[i] for i in rng.choice(len(pool),size=300,replace=False)]
VA,VB=vgrid(9,src=st)
V5=np.array([55,62,68,74,82.])
h=np.load('/home/user/r4/dp/h.npy')
def policy_eval(choose):
    n=2*LIM+1
    M=np.zeros((n,n)); R=np.zeros(n)
    for s in S:
        rew,p3=build(s,VA,VB)
        a=choose(s,rew,p3)  # action index per p
        ar=np.arange(n)
        r=rew[a,ar]  # p x va x vb
        R+=r.mean(axis=(1,2))
        nxt=p3[a,ar].reshape(n,-1)
        for k in range(nxt.shape[1]):
            np.add.at(M,(ar,nxt[:,k]),1.0/nxt.shape[1])
    M/=len(S); R/=len(S)
    mu=np.ones(n)/n
    for _ in range(3000): mu=mu@M
    return mu@R, mu
def dp_choose(s,rew,p3):
    return (rew+h[p3]).mean(axis=(2,3)).argmax(axis=0)
def quad_choose(pen=0.04,pc=30.0):
    def f(s,rew,p3):
        r5,q5=build(s,V5,V5)
        v=(r5-pen*((q5-LIM)-pc)**2/2).mean(axis=(2,3))
        return v.argmax(axis=0)
    return f
g,mu=policy_eval(dp_choose); print('DP g %.2f  mean pos %.1f'%(g,(mu*P).sum()))
for pen,pc in ((0.04,30),(0.04,20),(0.06,30),(0.03,30),(0.02,30),(0.04,40)):
    g,mu=policy_eval(quad_choose(pen,pc)); print('quad pen %.2f pc %d g %.2f mean pos %.1f'%(pen,pc,g,(mu*P).sum()))
