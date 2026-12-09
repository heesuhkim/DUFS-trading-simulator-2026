# Engine variant: bot SELL orders processed before bot BUY orders.
import sys
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
import main as M, bots_functions as BF
from datamodel import State
from ordermatching import match_order
def add_bot_orders_swapped(bot_orders, market_orderbook, algo_resting_orders, portfolio, pos_limit):
    for product, sides in bot_orders.items():
        for sname in ("SELL","BUY"):
            if sname in sides:
                BF.add_bot_orders({product:{sname:sides[sname]}}, market_orderbook, algo_resting_orders, portfolio, pos_limit)
def process_tick_swap(state, bot_orders, algo, portfolio):
    ob_copy = {p:{s:o.copy() for s,o in ob.items()} for p,ob in state.orderbook.items()}
    ps = State(ob_copy, state.positions.copy(), state.products.copy(), state.pos_limit.copy(),
        currency_pairs=portfolio.currency_pairs, price_scale=portfolio.price_scale, lot_size=portfolio.lot_size)
    algo_orders = algo.run(ps)
    algo_resting = {p:{"BUY":{}, "SELL":{}} for p in state.products}
    if algo_orders:
        algo_resting = match_order(algo_orders, state.orderbook, portfolio, state.pos_limit)
    add_bot_orders_swapped(bot_orders, state.orderbook, algo_resting, portfolio, state.pos_limit)
    portfolio.mark_to_market(state.orderbook)
if __name__=='__main__':
    import run
    orig=M.process_tick
    for algo in sys.argv[1:]:
        M.process_tick=process_tick_swap
        a=run.run(algo)
        M.process_tick=orig
        print(algo,'swapped-sides engine %.0f'%a,flush=True)
