# Engine variant: Prosperity-style limit check. If a product's total buy (or sell) order quantity could take the
# position past the limit, ALL of that product's orders are rejected for the tick.
import sys
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
import main as M
from datamodel import State
from ordermatching import match_order
from bots_functions import add_bot_orders
def process_tick_reject(state, bot_orders, algo, portfolio):
    ob_copy = {p:{s:o.copy() for s,o in ob.items()} for p,ob in state.orderbook.items()}
    ps = State(ob_copy, state.positions.copy(), state.products.copy(), state.pos_limit.copy(),
        currency_pairs=portfolio.currency_pairs, price_scale=portfolio.price_scale, lot_size=portfolio.lot_size)
    algo_orders = algo.run(ps) or []
    keep=[]
    byp={}
    for o in algo_orders: byp.setdefault(o.product,[]).append(o)
    for prod,os_ in byp.items():
        pos=portfolio.quantity.get(prod,0); lim=state.pos_limit[prod]
        b=sum(o.quantity for o in os_ if o.quantity>0); s=-sum(o.quantity for o in os_ if o.quantity<0)
        if pos+b<=lim and pos-s>=-lim: keep.extend(os_)
    algo_resting = {p:{"BUY":{}, "SELL":{}} for p in state.products}
    if keep:
        algo_resting = match_order(keep, state.orderbook, portfolio, state.pos_limit)
    add_bot_orders(bot_orders, state.orderbook, algo_resting, portfolio, state.pos_limit)
    portfolio.mark_to_market(state.orderbook)
if __name__=='__main__':
    import run
    orig=M.process_tick
    for algo in sys.argv[1:]:
        M.process_tick=process_tick_reject
        a=run.run(algo)
        M.process_tick=orig
        print(algo,'reject-engine %.0f'%a,flush=True)
