"""Headless Round 3 validation using the official matching engine.

Run from the repository root, using the latest upstream simulator and CSVs:
    python tools/round3_validate.py --algo round3_strategy.py
    python tools/round3_validate.py --algo round3_strategy.py --full
The full 5000-tick test is research only, not the official 1499-tick score.
"""
import argparse
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pandas as pd
from datamodel import State
from dataimport import read_file, build_book_index, orders_from_index, bot_orders_from_index
from main import import_trader, initialise_portfolio, process_tick, POSITION_LIMIT, MAX_TICKS


def run(algo_path, products, book_index, bot_index, timestamps):
    portfolio = initialise_portfolio(products, fx=False)
    trader = import_trader(algo_path)()
    limits = {p: POSITION_LIMIT for p in products}
    peak = 0.0
    drawdown = 0.0
    for ts in timestamps:
        book = {p: orders_from_index(book_index, ts, p) for p in products}
        bots = {p: bot_orders_from_index(bot_index, ts, p) for p in products}
        state = State(book, portfolio.quantity, products, limits)
        process_tick(state, bots, trader, portfolio)
        pnl = float(portfolio.pnl)
        peak = max(peak, pnl)
        drawdown = max(drawdown, peak - pnl)
        assert all(abs(portfolio.quantity[p]) <= limits[p] for p in products)
    return float(portfolio.pnl), drawdown


def optimistic_bound(products, bi, bo, timestamps):
    # PnL = sum of inventory x next mid change + execution edge vs current mid.
    # Perfect direction and every favourable execution can only overestimate PnL.
    total = 0.0
    for p in products:
        for i, ts in enumerate(timestamps):
            bid, ask = bi[(ts, p)]
            bb, ba = bo[(ts, p)]
            mid = (bid[0][0] + ask[0][0]) / 2
            if i + 1 < len(timestamps):
                nb, na = bi[(timestamps[i + 1], p)]
                nxt = (nb[0][0] + na[0][0]) / 2
                total += POSITION_LIMIT * abs(nxt - mid)
            total += sum(max(0, mid - price) * min(qty, 2 * POSITION_LIMIT)
                         for price, qty in list(ask) + list(ba))
            total += sum(max(0, price - mid) * min(qty, 2 * POSITION_LIMIT)
                         for price, qty in list(bid) + list(bb))
    return total


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--algo", nargs="+", default=["round3_strategy.py"])
    p.add_argument("--round", default="Data/Round_3.csv")
    p.add_argument("--full", action="store_true")
    args = p.parse_args()
    products, _, df = read_file(args.round)
    bots = pd.read_csv(args.round[:-4] + "_bots.csv")
    bi = build_book_index(df)
    bo = build_book_index(bots, levels=1)
    ts = sorted(df["timestamp"].unique())
    official = [t for t in ts if 0 < t < MAX_TICKS * 100]
    n = len(official)
    windows = [(0, official)]
    for start in (750, 1500, 2250, 3000, len(ts) - n):
        if start > 0 and start + n <= len(ts):
            windows.append((start, ts[start:start + n]))
    if args.full:
        windows.append(("full", ts))
    for start, w in windows:
        cap = optimistic_bound(products, bi, bo, w)
        print(f"Start {start}, ticks {len(w)}, loose hindsight bound {cap:,.0f}")
        for algo in args.algo:
            pnl, dd = run(algo, products, bi, bo, w)
            print(f"  {algo}: PnL {pnl:,.0f}; max drawdown {dd:,.0f}", flush=True)


if __name__ == "__main__":
    main()
