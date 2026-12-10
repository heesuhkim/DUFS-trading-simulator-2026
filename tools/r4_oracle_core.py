def oracle_frame(m,bt):
    mm=m.merge(bt,on=['timestamp','product'],suffixes=('','_bot'))
    mm=mm[mm.ask_price_1>mm.bid_price_1].copy()
    f=mm.fv.values
    A=[mm[f'ask_price_{i}'].values for i in (1,2,3)]; AV=[mm[f'ask_volume_{i}'].values for i in (1,2,3)]
    B=[mm[f'bid_price_{i}'].values for i in (1,2,3)]; BV=[mm[f'bid_volume_{i}'].values for i in (1,2,3)]
    bv=np.minimum(mm.bid_volume_1_bot.values,160); av=np.minimum(mm.ask_volume_1_bot.values,160)
    def side(P,Vl,botv,sg):
        best=np.zeros(len(f))
        for k in (0,1,2):
            edge=sg*(P[k]-sg-f); cost=np.zeros(len(f))
            for j in range(k): cost+=Vl[j]*sg*(P[j]-f)
            best=np.maximum(best,botv*edge-cost)
        return best
    mm['orc']=side(A,AV,bv,1)+side(B,BV,av,-1)
    return mm[['timestamp','product','n','mid','orc']]
