import sys
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
import run, main as M, bots_functions as BF
from datamodel import Portfolio
lost={'opt':0,'btc':0,'ticks_opt':0}
orig_fc=Portfolio.fill_capacity
state={'in_bot':False,'req':0}
def add_bot_orders(bot_orders, market_orderbook, algo_resting_orders, portfolio, pos_limit):
    # copy of engine logic with logging
    for product, sides in bot_orders.items():
        for side_name, mk_side, algo_side, sgn in (("BUY","SELL","SELL",-1),("SELL","BUY","BUY",1)):
            if side_name in sides:
                bo = sides[side_name]
                bp = next(iter(bo.keys()), -1)
                if bp != -1:
                    bq = bo[bp]
                    prices=set(market_orderbook[product][mk_side].keys())
                    if product in algo_resting_orders: prices.update(algo_resting_orders[product][algo_side].keys())
                    for pp in sorted(prices, reverse=(side_name=="SELL")):
                        if (side_name=="BUY" and bp < pp) or (side_name=="SELL" and bp > pp): break
                        if bq == 0: break
                        ms=market_orderbook[product][mk_side]
                        if pp in ms:
                            f=min(bq, ms[pp])
                            if f>0: ms[pp]-=f; bq-=f
                        if bq>0 and product in algo_resting_orders:
                            al=algo_resting_orders[product][algo_side]
                            if pp in al:
                                room=portfolio.fill_capacity(product, pp, sgn, pos_limit)
                                want=min(bq, al[pp])
                                f=min(want, room)
                                if want>room:
                                    key='btc' if product=='BTC_SPOT' else 'opt'
                                    lost[key]+=want-room
                                    if key=='opt':
                                        lost['ticks_opt']+=1
                                        tot=sides[side_name][bp]
                                        lost['surge' if tot>=130 else 'normal']=lost.get('surge' if tot>=130 else 'normal',0)+want-room
                                if f>0:
                                    portfolio.apply_fill(product, pp, sgn*f); al[pp]-=f; bq-=f
    BF.clean_resting_orders(algo_resting_orders)
M.add_bot_orders=add_bot_orders
print(run.run(sys.argv[1], params=eval(sys.argv[2]) if len(sys.argv)>2 else None))
print(lost)
