"""Headless FX backtester: same engine as `main.py --fx`, no charts.

python tools/fx_backtest.py --round Data/Round_2.csv --algo round2_strategy.py [--all-windows]
Official run = first 1,500 timestamps of the file (main.py's FX rule).
--all-windows also runs every other 1,500-tick window (unseen data).
"""
import argparse, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import pandas as pd  # noqa
import main as sim  # noqa
from datamodel import State  # noqa
from dataimport import build_book_index, orders_from_index, bot_orders_from_index  # noqa
from fx import FX_POSITION_LIMIT  # noqa


def run(algo_path, timestamps, book_index, bot_index, products, verbose=False):
    portfolio = sim.initialise_portfolio(products, fx=True)
    pos_limit = {c: FX_POSITION_LIMIT for c in portfolio.quantity}
    algo = sim.import_trader(algo_path)()
    path = []
    maxq = {c: 0 for c in portfolio.quantity}
    for ts in timestamps:
        ob = {p: orders_from_index(book_index, ts, p) for p in products}
        bots = {p: bot_orders_from_index(bot_index, ts, p) for p in products}
        state = State(ob, portfolio.quantity, products, pos_limit,
                      currency_pairs=portfolio.currency_pairs, price_scale=portfolio.price_scale,
                      lot_size=portfolio.lot_size)
        sim.process_tick(state, bots, algo, portfolio)
        path.append(float(portfolio.pnl))
        for c, q in portfolio.quantity.items():
            maxq[c] = max(maxq[c], abs(float(q)))
    peak, dd = float("-inf"), 0.0
    for v in path:
        peak = max(peak, v); dd = max(dd, peak - v)
    return float(portfolio.pnl), dd, {c: round(v / 1e5) for c, v in maxq.items()}


def load(round_path):
    df = pd.read_csv(round_path)
    products = df["product"].unique().tolist()
    return (df, products, build_book_index(df),
            build_book_index(pd.read_csv(round_path[:-4] + "_bots.csv"), levels=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", required=True)
    ap.add_argument("--algo", required=True, nargs="+")
    ap.add_argument("--all-windows", action="store_true")
    a = ap.parse_args()
    df, products, bi, boti = load(a.round)
    ts = sorted(df["timestamp"].unique())
    n = sim.MAX_TICKS
    wins = [(0, ts[:n])]
    if a.all_windows:
        s = n
        while s + n <= len(ts):
            wins.append((s, ts[s:s + n])); s += n
    for algo in a.algo:
        tot = []
        for s, w in wins:
            pnl, dd, mq = run(algo, w, bi, boti, products)
            tot.append(pnl)
            print(f"{os.path.basename(algo)} ticks {s}-{s+len(w)}: PnL ${pnl:,.0f}  maxDD ${dd:,.0f}  max|lots| {mq}")
        print(f"{os.path.basename(algo)} mean ${sum(tot)/len(tot):,.0f}")


if __name__ == "__main__":
    main()
