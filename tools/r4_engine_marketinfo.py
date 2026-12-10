# Engine variant: State also carries market_info, timestamp, recent_trades (as the Round 4 brief describes)
import sys
sys.path.insert(0,'/home/user/foxhenderson/dufs-trading-simulator-2026')
import pandas as pd, main as M
from datamodel import State
from ordermatching import match_order
from bots_functions import add_bot_orders
INFO={}
def load_info(path):
    df=pd.read_csv(path)
    x=df[df.strike.notna()]
    for r in x.itertuples():
        INFO[(r.timestamp, r.product)]={'strike': float(r.strike), 'expiry_timestamp': int(r.expiry_timestamp)}
CUR={'t':0}
def process_tick_mi(state, bot_orders, algo, portfolio):
    CUR['t']+=100
    t=CUR['t']
    ob_copy = {p:{s:o.copy() for s,o in ob.items()} for p,ob in state.orderbook.items()}
    ps = State(ob_copy, state.positions.copy(), state.products.copy(), state.pos_limit.copy(),
        currency_pairs=portfolio.currency_pairs, price_scale=portfolio.price_scale, lot_size=portfolio.lot_size)
    ps.timestamp=t
    ps.market_info={p:INFO[(t,p)] for p in state.products if (t,p) in INFO}
    ps.recent_trades={}
    algo_orders = algo.run(ps)
    algo_resting = {p:{"BUY":{}, "SELL":{}} for p in state.products}
    if algo_orders:
        algo_resting = match_order(algo_orders, state.orderbook, portfolio, state.pos_limit)
    add_bot_orders(bot_orders, state.orderbook, algo_resting, portfolio, state.pos_limit)
    portfolio.mark_to_market(state.orderbook)
