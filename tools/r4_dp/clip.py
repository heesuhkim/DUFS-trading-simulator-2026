import numpy as np, pickle, sys
sys.path.insert(0,'/home/user/r4/dp')
from dp import *
st=pickle.load(open('/home/user/r4/dp/states.pkl','rb'))
rng=np.random.default_rng(0)
which=sys.argv[1]
if which=='clip':
    pool=[s for s in st if (s['b'][0][0]<8 or s['a'][0][0]>92) and s['n']>20 and s['Va']<110 and s['Vb']<110]
elif which=='last':
    pool=[s for s in st if s['n']<=20 and s['Va']<110 and s['Vb']<110]
print(which,'pool',len(pool))
S=[pool[i] for i in rng.choice(len(pool),size=min(150,len(pool)),replace=False)]
VA,VB=vgrid(9,src=st)
B=[build(s,VA,VB) for s in S]
h=np.zeros(2*LIM+1)
for it in range(300):
    tot=np.zeros(2*LIM+1)
    for rew,p3 in B: tot+=(rew+h[p3]).mean(axis=(2,3)).max(axis=0)
    tot/=len(B); g=tot[LIM]-h[LIM]; hn=tot-tot[LIM]; d=np.abs(hn-h).max(); h=hn
    if d<1e-3: break
print('DP optimum g %.1f'%g)
V5=np.array([55,62,68,74,82.])
n=2*LIM+1
def peval(choose):
    M=np.zeros((n,n)); R=np.zeros(n); ar=np.arange(n)
    for s,(rew,p3) in zip(S,B):
        a=choose(s,rew,p3); r=rew[a,ar]; R+=r.mean(axis=(1,2)); nxt=p3[a,ar].reshape(n,-1)
        for k in range(nxt.shape[1]): np.add.at(M,(ar,nxt[:,k]),1.0/nxt.shape[1])
    M/=len(S); R/=len(S); mu=np.ones(n)/n
    for _ in range(3000): mu=mu@M
    return mu@R
def quad(pen=0.04,pc=30.0):
    def f(s,rew,p3):
        r5,q5=build(s,V5,V5); return (r5-pen*((q5-LIM)-pc)**2/2).mean(axis=(2,3)).argmax(axis=0)
    return f
print('quad policy g %.1f'%peval(quad()))
