import sys
sys.path.insert(0,'/home/user/r4'); sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
from multiprocessing import Pool
TAPES=['syn/R4_0.csv','syn/R4_1.csv','syn/R4_2.csv','syn/R4_3.csv','syn/F_800.csv','syn/F1_808.csv','syn/S3_708.csv','syn/V50_300.csv']
def f(args):
    a,d=args
    import run, main as M, engreject
    orig=M.process_tick; M.process_tick=engreject.process_tick_reject
    try: r=run.run('/home/user/r4/s/%s.py'%a, data='/home/user/r4/'+d)
    finally: M.process_tick=orig
    return a,d,r
if __name__=='__main__':
    jobs=[(a,d) for d in TAPES for a in ('m17f','m19')]
    with Pool(4) as p: R=p.map(f,jobs)
    res={(a,d):r for a,d,r in R}
    tot=0
    for d in TAPES:
        x=res[('m19',d)]-res[('m17f',d)]; tot+=x
        print(d,'reject engine: m17f %.0f  m19 %.0f  diff %+.0f'%(res[('m17f',d)],res[('m19',d)],x))
    print('mean diff %+.0f'%(tot/len(TAPES)))
