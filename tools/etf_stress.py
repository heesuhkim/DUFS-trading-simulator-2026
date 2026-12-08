"""Round 3 robustness checks.

1. Signal removed: rebuild Round 3 with each ETF quote smoothed (6-tick rolling
   mean), shifting the ETF bots by the same amount, so the tick-to-tick
   flip in the ETF noise is mostly gone.
2. Extra closures: NVDA closed for ticks 300-1200 and ANT for 600-900 (so two
   stocks are closed at once), books emptied, prices frozen, no bot flow.
3. Empty book: GOOG's book is an empty dict for ticks 300-600 (no levels at all).

Usage: python tools/etf_stress.py --algo round3_strategy.py
"""
import argparse
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pandas as pd  # noqa: E402

import backtest  # noqa: E402
import main as sim  # noqa: E402

ETFS = ["ETF_AI_TRIO", "ETF_NVDA_PLUS"]


def smoothed(round_path, out_dir):
    d = pd.read_csv(round_path)
    b = pd.read_csv(round_path[:-4] + "_bots.csv")
    pcols = [c for c in d.columns if "price" in c]
    for p in ETFS:
        s = d["product"] == p
        mid = (d.loc[s, "bid_price_1"] + d.loc[s, "ask_price_1"]) / 2
        delta = (mid.rolling(6, min_periods=1).mean().round() - mid).round().astype(int)
        d.loc[s, pcols] = d.loc[s, pcols].add(delta, axis=0)
        shift = b.loc[b["product"] == p, "timestamp"].map(
            dict(zip(d.loc[s, "timestamp"], delta))).fillna(0).astype(int)
        for c in ["bid_price_1", "ask_price_1"]:
            b.loc[b["product"] == p, c] += shift
    path = os.path.join(out_dir, "Smooth.csv")
    d.to_csv(path, index=False)
    b.to_csv(path[:-4] + "_bots.csv", index=False)
    return path


def closures(round_path, out_dir):
    d = pd.read_csv(round_path)
    b = pd.read_csv(round_path[:-4] + "_bots.csv")
    for p, (lo, hi) in {"NVDA": (30000, 120000), "ANT": (60000, 90000)}.items():
        s = (d["product"] == p) & (d["timestamp"] >= lo) & (d["timestamp"] < hi)
        frozen = d[(d["product"] == p) & (d["timestamp"] == lo - 100)].iloc[0]
        for c in d.columns:
            if "price" in c:
                d.loc[s, c] = frozen[c]
            elif "volume" in c:
                d.loc[s, c] = 0
        sb = (b["product"] == p) & (b["timestamp"] >= lo) & (b["timestamp"] < hi)
        b.loc[sb, ["bid_volume_1", "ask_volume_1"]] = 0
    path = os.path.join(out_dir, "Close.csv")
    d.to_csv(path, index=False)
    b.to_csv(path[:-4] + "_bots.csv", index=False)
    return path


def windows(round_path):
    ts = sorted(pd.read_csv(round_path)["timestamp"].unique())
    n = sim.MAX_TICKS - 1
    return [ts[i:i + n] for i in range(0, len(ts) - n + 1, n)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", default="Data/Round_3.csv")
    ap.add_argument("--algo", default="round3_strategy.py")
    args = ap.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        path = smoothed(args.round, tmp)
        res = [backtest.run(path, args.algo, w)["pnl"] for w in windows(path)]
        print("Signal removed (smoothed ETFs):", [round(r) for r in res])

    with tempfile.TemporaryDirectory() as tmp:
        path = closures(args.round, tmp)
        res = [backtest.run(path, args.algo, w)["pnl"] for w in windows(path)]
        print("Extra closures (NVDA, ANT overlapping):", [round(r) for r in res])

    src = open(args.algo).read()
    with tempfile.TemporaryDirectory() as tmp:
        algo = os.path.join(tmp, "empty_book.py")
        with open(algo, "w") as f:
            f.write(src + """

class _EmptyBook(Trader):
    _n = 0

    def run(self, state):
        self._n += 1
        if 300 <= self._n < 600:
            state.orderbook["GOOG"] = {"BUY": {}, "SELL": {}}
        return super().run(state)


Trader = _EmptyBook
""")
        res = [backtest.run(args.round, algo, w)["pnl"] for w in windows(args.round)]
        print("GOOG book empty for ticks 300-600:", [round(r) for r in res])


if __name__ == "__main__":
    main()
