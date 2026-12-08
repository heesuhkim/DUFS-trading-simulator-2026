"""Synthetic Round 3 datasets for robustness tests.

Stocks are integer random walks (step sd 2) with random closures (book emptied,
price frozen, no bots); each ETF = round(basket + AR(1) noise). Book volumes and
bot orders (relative to the mid) are resampled from the real Round 3 data.

Usage: python tools/r3_synth.py --algos round3_strategy.py other.py [--seeds 6]
Prints mean PnL per scenario (base, weaker/stronger noise reversion, noise x1.5/x0.6).
"""
import numpy as np, pandas as pd, sys, os
REAL = 'Data/Round_3.csv'
def gen(seed, n=1500, phi=(-0.79,-0.81), sd=(7.75,4.5), closures=None, out='/tmp/r3/syn/S.csv', step_sd=2.0):
    rng = np.random.default_rng(seed)
    d = pd.read_csv(REAL); b = pd.read_csv(REAL[:-4] + '_bots.csv')
    d['mid'] = (d.bid_price_1 + d.ask_price_1) / 2
    live = ~((d.bid_volume_1 == 0) & (d.ask_volume_1 == 0))
    vols = {p: d[(d['product'] == p) & live][[c for c in d.columns if 'volume' in c]].values for p in d['product'].unique()}
    bm = b.merge(d[['timestamp', 'product', 'mid']], on=['timestamp', 'product'])
    bm = bm[bm.bid_volume_1 + bm.ask_volume_1 > 0]
    bots = {p: np.c_[bm[bm['product'] == p].bid_price_1 - bm[bm['product'] == p].mid, bm[bm['product'] == p].bid_volume_1,
                     bm[bm['product'] == p].ask_price_1 - bm[bm['product'] == p].mid, bm[bm['product'] == p].ask_volume_1] for p in vols}
    start = {'ANT': 2000, 'GOOG': 1000, 'NVDA': 1500}
    true = {p: start[p] + np.cumsum(np.r_[0, np.round(rng.normal(0, step_sd, n - 1))]) for p in start}
    if closures is None:
        closures = []
        for p in start:
            if rng.random() < 0.6:
                lo = int(rng.integers(50, n - 100)); closures.append((p, lo, int(min(n, lo + rng.integers(50, 1250)))))
    closed = {p: np.zeros(n, bool) for p in start}
    for p, lo, hi in closures: closed[p][lo:hi] = True
    disp = {}
    for p in start:
        m = true[p].copy()
        for t in range(1, n):
            if closed[p][t]: m[t] = m[t - 1]
        disp[p] = m
    W = {'ETF_AI_TRIO': (1, 1, 1), 'ETF_NVDA_PLUS': (1, 1, 2)}
    etf = {}
    for k, (e, w) in enumerate(W.items()):
        basket = w[0] * true['ANT'] + w[1] * true['GOOG'] + w[2] * true['NVDA']
        z = np.zeros(n)
        for t in range(1, n): z[t] = phi[k] * z[t - 1] + rng.normal(0, sd[k])
        etf[e] = np.round(basket + z)
    hs = {'ANT': 2, 'GOOG': 2, 'NVDA': 2, 'ETF_AI_TRIO': 5, 'ETF_NVDA_PLUS': 2}
    rows, brows = [], []
    for t in range(n):
        ts = (t + 1) * 100
        for p in ['ANT', 'ETF_AI_TRIO', 'ETF_NVDA_PLUS', 'GOOG', 'NVDA']:
            mid = disp[p][t] if p in disp else etf[p][t]
            v = vols[p][rng.integers(len(vols[p]))].copy()
            isc = p in closed and closed[p][t]
            if isc: v[:] = 0
            h = hs[p]
            rows.append([ts, mid - h, v[0], mid - h - 1, v[1], mid - h - 2, v[2], mid + h, v[3], mid + h + 1, v[4], mid + h + 2, v[5], p])
            bt = bots[p][rng.integers(len(bots[p]))]
            bv = (0, 0) if isc else (bt[1], bt[3])
            brows.append([mid + bt[0], bv[0], mid + bt[2], bv[1], p, ts])
    cols = ['timestamp', 'bid_price_1', 'bid_volume_1', 'bid_price_2', 'bid_volume_2', 'bid_price_3', 'bid_volume_3',
            'ask_price_1', 'ask_volume_1', 'ask_price_2', 'ask_volume_2', 'ask_price_3', 'ask_volume_3', 'product']
    df = pd.DataFrame(rows, columns=cols)
    for c in cols[1:-1]: df[c] = df[c].astype(int)
    bdf = pd.DataFrame(brows, columns=['bid_price_1', 'bid_volume_1', 'ask_price_1', 'ask_volume_1', 'product', 'timestamp'])
    for c in ['bid_price_1', 'bid_volume_1', 'ask_price_1', 'ask_volume_1']: bdf[c] = bdf[c].astype(int)
    df.to_csv(out, index=False); bdf.to_csv(out[:-4] + '_bots.csv', index=False)
    return closures

SCENARIOS = {
    'base': dict(),
    'phi-0.6': dict(phi=(-0.6, -0.6)),
    'phi-0.9': dict(phi=(-0.9, -0.9)),
    'sd x1.5': dict(sd=(11.6, 6.75)),
    'sd x0.6': dict(sd=(4.65, 2.7)),
}

if __name__ == '__main__':
    import argparse, tempfile
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import backtest
    ap = argparse.ArgumentParser()
    ap.add_argument('--algos', nargs='+', required=True)
    ap.add_argument('--seeds', type=int, default=6)
    args = ap.parse_args()
    res = {a: {} for a in args.algos}
    with tempfile.TemporaryDirectory() as tmp:
        for sn, kw in SCENARIOS.items():
            for s in range(args.seeds):
                path = os.path.join(tmp, f'S_{s}.csv')
                gen(1000 + s, out=path, **kw)
                ts = sorted(pd.read_csv(path).timestamp.unique())[:1499]
                for a in args.algos:
                    res[a].setdefault(sn, []).append(backtest.run(path, a, ts)['pnl'])
    print('mean PnL (k) over', args.seeds, 'seeds')
    print('algo'.ljust(28), ''.join(s.rjust(10) for s in SCENARIOS))
    for a in args.algos:
        print(os.path.basename(a).ljust(28), ''.join(f'{np.mean(res[a][s]) / 1000:10.1f}' for s in SCENARIOS))
