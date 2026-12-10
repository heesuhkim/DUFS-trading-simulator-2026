import sys
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
import run, main as M
import engvar, engmi
D='/home/user/foxhenderson/dufs-trading-simulator-2026/Data/Round_4.csv'
orig=M.process_tick
for algo in sys.argv[1:]:
    M.process_tick=engvar.process_tick_nodeplete
    a=run.run(algo)
    engmi.load_info(D); engmi.CUR['t']=0
    M.process_tick=engmi.process_tick_mi
    b=run.run(algo)
    M.process_tick=orig
    print(algo,'nodeplete %.0f'%a,'market_info %.0f'%b,flush=True)
