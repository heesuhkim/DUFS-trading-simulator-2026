"""Stress-test strategies on perturbed copies of a round's data.

Usage: python tools/stress.py --round Data/Round_1.csv --algos my_strategy.py robust_strategy.py

Each scenario rewrites the book and bot CSVs in memory (e.g. moves ANCHOR's fair
value, changes where the bots trade, adds noise or a trend), then runs every
strategy on three 1,499-tick windows. A strategy that only works because of the
exact numbers in the sample data falls over here.
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import backtest as bt  # noqa: E402
from dataimport import build_book_index  # noqa: E402

PX = [f"{s}_price_{i}" for s in ("bid", "ask") for i in (1, 2, 3)]
BPX = ["bid_price_1", "ask_price_1"]


def per_product(df, product):
    return df["product"] == product


def shift(book, bots, product, amount):
    """Shift a product's whole price level (amount: scalar or per-timestamp Series)."""
    for df, cols in ((book, PX), (bots, BPX)):
        m = per_product(df, product)
        add = amount if np.isscalar(amount) else df.loc[m, "timestamp"].map(amount)
        for c in cols:
            df.loc[m, c] = (df.loc[m, c] + add).round().astype(int)


def bot_offset(book, bots, product, delta):
    """Move the bots' prices: bot buy += delta, bot sell -= delta (delta<0 = less aggressive)."""
    m = per_product(bots, product)
    bots.loc[m, "bid_price_1"] += delta
    bots.loc[m, "ask_price_1"] -= delta


def widen(book, bots, product, ticks):
    """Widen the book by `ticks` each side; the bots stay one tick inside the book."""
    m = per_product(book, product)
    for i in (1, 2, 3):
        book.loc[m, f"bid_price_{i}"] -= ticks
        book.loc[m, f"ask_price_{i}"] += ticks
    bot_offset(book, bots, product, ticks)


def jitter(book, bots, product, rng):
    m = per_product(bots, product)
    n = m.sum()
    bots.loc[m, "bid_price_1"] += rng.integers(-1, 2, n)
    bots.loc[m, "ask_price_1"] += rng.integers(-1, 2, n)


def scale_vol(bots, product, side, factor):
    m = per_product(bots, product)
    c = f"{side}_volume_1"
    bots.loc[m, c] = (bots.loc[m, c] * factor).round().astype(int)


def scenarios(book, bots):
    ts = np.sort(book["timestamp"].unique())
    rng = np.random.default_rng(0)
    walk_mid = book[per_product(book, "WALK")].set_index("timestamp")
    walk_mid = (walk_mid.bid_price_1 + walk_mid.ask_price_1) / 2
    yield "Original data", lambda b, o: None
    yield "ANCHOR fair moved to 10,007", lambda b, o: shift(b, o, "ANCHOR", 7)
    yield "ANCHOR fair moved to 9,950", lambda b, o: shift(b, o, "ANCHOR", -50)
    yield "Bots 1 tick less aggressive (both)", lambda b, o: (bot_offset(b, o, "ANCHOR", -1), bot_offset(b, o, "WALK", -1))
    yield "Bots 1 tick more aggressive (both)", lambda b, o: (bot_offset(b, o, "ANCHOR", 1), bot_offset(b, o, "WALK", 1))
    yield "WALK book 2 ticks wider", lambda b, o: widen(b, o, "WALK", 2)
    yield "WALK book 2 ticks tighter", lambda b, o: widen(b, o, "WALK", -2)
    yield "Bot prices jitter +/-1", lambda b, o: (jitter(b, o, "ANCHOR", rng), jitter(b, o, "WALK", rng))
    yield "WALK bots buy 2x more than sell", lambda b, o: scale_vol(o, "WALK", "bid", 2.0)
    yield "ANCHOR bots sell 2x more than buy", lambda b, o: scale_vol(o, "ANCHOR", "ask", 2.0)
    trend = pd.Series(np.arange(len(ts)) * 0.05, index=ts)
    yield "WALK trends up 75 per window", lambda b, o: shift(b, o, "WALK", trend)
    vol = (walk_mid.diff().fillna(0) * 2).cumsum()
    yield "WALK 3x volatility", lambda b, o: shift(b, o, "WALK", vol)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", required=True)
    ap.add_argument("--algos", nargs="+", required=True)
    args = ap.parse_args()
    book0 = pd.read_csv(args.round)
    bots0 = pd.read_csv(args.round[:-4] + "_bots.csv")
    ts = sorted(book0["timestamp"].unique())
    windows = [[t for t in ts if 0 < t < 150000], ts[1499:2998], ts[2998:4497]]
    products = book0["product"].unique().tolist()
    names = [os.path.basename(a) for a in args.algos]
    print("| Scenario | " + " | ".join(names) + " |")
    print("|---|" + "---|" * len(names))
    for name, fn in scenarios(book0, bots0):
        book, bots = book0.copy(), bots0.copy()
        fn(book, bots)
        bi, oi = build_book_index(book), build_book_index(bots, levels=1)
        cells = []
        for algo in args.algos:
            pnls = [bt.run(None, algo, w, bi, oi, products)["pnl"] for w in windows]
            cells.append(f"{np.mean(pnls):,.0f} (min {min(pnls):,.0f})")
        print(f"| {name} | " + " | ".join(cells) + " |", flush=True)


if __name__ == "__main__":
    main()
