import numpy as np, pickle, sys, json
sys.path.insert(0,'/home/user/r4/dp')
from dp import *
st=pickle.load(open('/home/user/r4/dp/states.pkl','rb'))
rng=np.random.default_rng(0)
VA,VB=vgrid(9,src=st)
classes={
 'typ': lambda s: s['b'][0][0]>=8 and s['a'][0][0]<=92,
 'otm': lambda s: s['b'][0][0]<8,
 'itm': lambda s: s['a'][0][0]>92,
}
out={}
for name,fn in classes.items():
    pool=[s for s in st if fn(s) and s['n']>20 and s['Va']<110 and s['Vb']<110]
    S=[pool[i] for i in rng.choice(len(pool),size=min(150,len(pool)),replace=False)]
    B=[build(s,VA,VB) for s in S]
    h=np.zeros(2*LIM+1)
    for it in range(300):
        tot=np.zeros(2*LIM+1)
        for rew,p3 in B: tot+=(rew+h[p3]).mean(axis=(2,3)).max(axis=0)
        tot/=len(B); g=tot[LIM]-h[LIM]; hn=tot-tot[LIM]; d=np.abs(hn-h).max(); h=hn
        if d<1e-3: break
    h=h-h.max()
    out[name]=[round(float(x),2) for x in h]
    print(name,len(pool),'g %.1f'%g,'argmax p',int(np.argmax(h))-LIM,'h at -80,-40,0,40,80:',[round(h[i],1) for i in (0,40,80,120,160)])
json.dump(out,open('/home/user/r4/dp/hclass.json','w'))
