# Engine variant: bots see the ORIGINAL market book (our takes do not remove liquidity for them)
import sys, copy
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
import main as M
from datamodel import State
from ordermatching import match_order
from bots_functions import add_bot_orders
def process_tick_nodeplete(state, bot_orders, algo, portfolio):
    ob_copy = {p:{s:o.copy() for s,o in ob.items()} for p,ob in state.orderbook.items()}
    publicstate = State(ob_copy, state.positions.copy(), state.products.copy(), state.pos_limit.copy(),
        currency_pairs=portfolio.currency_pairs, price_scale=portfolio.price_scale, lot_size=portfolio.lot_size)
    algo_orders = algo.run(publicstate)
    algo_resting = {p:{"BUY":{}, "SELL":{}} for p in state.products}
    orig_book = {p:{s:o.copy() for s,o in ob.items()} for p,ob in state.orderbook.items()}
    if algo_orders:
        algo_resting = match_order(algo_orders, state.orderbook, portfolio, state.pos_limit)
    add_bot_orders(bot_orders, orig_book, algo_resting, portfolio, state.pos_limit)
    portfolio.mark_to_market(state.orderbook)
