import numpy as np, pickle, sys
sys.path.insert(0,'/home/user/r4/dp')
from dp import *
st=pickle.load(open('/home/user/r4/dp/states.pkl','rb'))
rng=np.random.default_rng(0)
# typical states: unclipped books, not near expiry, not surge
pool=[s for s in st if s['b'][0][0]>=8 and s['a'][0][0]<=92 and s['n']>20 and s['Va']<110 and s['Vb']<110]
print('pool',len(pool))
idx=rng.choice(len(pool),size=int(sys.argv[1]) if len(sys.argv)>1 else 200,replace=False)
S=[pool[i] for i in idx]
VA,VB=vgrid(9,src=st)
print('VA',VA.round(1),'VB',VB.round(1))
B=[build(s,VA,VB) for s in S]
nV=len(VA)*len(VB)
h=np.zeros(2*LIM+1)
for it in range(400):
    tot=np.zeros(2*LIM+1)
    for rew,p3 in B:
        q=(rew+h[p3]).mean(axis=(2,3))  # action x p
        tot+=q.max(axis=0)
    tot/=len(B)
    g=tot[LIM]-h[LIM]
    hn=tot-tot[LIM]
    d=np.abs(hn-h).max(); h=hn
    if it%20==0: print(it,'g %.2f'%g,'d %.4f'%d,flush=True)
    if d<1e-3: break
print('g',g)
np.save('/home/user/r4/dp/h.npy',h)
print('h at p=-80..80 step 10:',[round(h[i],1) for i in range(0,161,10)])
