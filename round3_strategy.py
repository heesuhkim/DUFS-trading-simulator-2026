"""Round 3: ETF basket trading with a mean-reversion forecast.

Products: ANT, GOOG, NVDA and two ETFs over them:
    ETF_AI_TRIO   ~ ANT + GOOG + NVDA      (+ a slowly drifting premium)
    ETF_NVDA_PLUS ~ ANT + GOOG + 2 * NVDA  (+ a slowly drifting premium)

The ETF quotes are noisy around that basket value, and the noise flips sign
from one tick to the next. ETF_AI_TRIO's premium also echoes ETF_NVDA_PLUS's
premium one or two ticks later. We forecast the next ETF mid as
    basket + linear model(premium lags of both ETFs, premium EMAs)
with coefficients refitted online (ridge regression shrunk toward priors fitted
on the sample data). Each ETF gets one buy order at forecast - edge and one
sell order at forecast + edge for all remaining capacity: the part that crosses
the book takes liquidity, the rest rests for the bots to hit. The single
stocks are random walks and are market made one tick inside the book.
"""
import math

from datamodel import Order

ETF_WEIGHTS = {
    "ETF_AI_TRIO": {"ANT": 1, "GOOG": 1, "NVDA": 1},
    "ETF_NVDA_PLUS": {"ANT": 1, "GOOG": 1, "NVDA": 2},
}
NLAGS = 6
PREM_ALPHA = 0.1
# Feature order: own premium lags 0..5, other ETF premium lags 0..5,
# own premium EMA, other premium EMA. Least squares on the whole Round 3 sample.
PRIOR_COEF = {
    "ETF_AI_TRIO": [-0.7737, 0.0732, 0.0075, -0.0373, -0.0256, -0.0063,
                    0.4991, 0.5751, 0.2864, 0.1715, 0.0459, 0.0142,
                    1.0444, -0.8942],
    "ETF_NVDA_PLUS": [-0.3366, 0.6025, 0.2857, 0.1315, 0.0454, 0.0447,
                    0.0769, 0.1023, 0.0561, 0.0171, -0.0219, -0.0382,
                    0.0361, -0.0046],
}
ETF_EDGE = 2.0        # demanded edge vs forecast for ETF orders
STOCK_EDGE = 1        # quote mid +/- this for single stocks
STOCK_SKEW = 0.05     # price shift per unit of inventory for stocks
LEARN_AFTER = 100     # ticks before online coefficients replace the priors
RIDGE = 2000.0        # shrinkage of the online fit toward the priors
USE_ONLINE = True
REST_REACH = 1        # resting ETF orders sit at most this far past the mid


def _solve(a, b):
    """Gaussian elimination for a small dense system."""
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        if abs(m[c][c]) < 1e-12:
            return None
        for r in range(n):
            if r != c:
                f = m[r][c] / m[c][c]
                for k in range(c, n + 1):
                    m[r][k] -= f * m[c][k]
    return [m[i][n] / m[i][i] for i in range(n)]


class Trader:
    def __init__(self):
        etfs = list(ETF_WEIGHTS)
        self.other = {etfs[0]: etfs[1], etfs[1]: etfs[0]}
        self.prem_hist = {e: [] for e in etfs}
        self.prem_ema = {}
        self.last_x = {e: None for e in etfs}
        self.last_basket = {e: None for e in etfs}
        nf = len(PRIOR_COEF[etfs[0]])
        self.nf = nf
        self.xtx = {e: [[0.0] * nf for _ in range(nf)] for e in etfs}
        self.xty = {e: [0.0] * nf for e in etfs}
        self.nobs = {e: 0 for e in etfs}
        self.coef = {e: list(PRIOR_COEF[e]) for e in etfs}

    @staticmethod
    def _mid(book):
        if not book["BUY"] or not book["SELL"]:
            return None
        return (max(book["BUY"]) + min(book["SELL"])) / 2

    def _learn(self, e, mid):
        x = self.last_x[e]
        if x is None:
            return
        y = mid - self.last_basket[e]
        nf = self.nf
        for i in range(nf):
            self.xty[e][i] += x[i] * y
            row = self.xtx[e][i]
            for j in range(nf):
                row[j] += x[i] * x[j]
        self.nobs[e] += 1
        if USE_ONLINE and self.nobs[e] >= LEARN_AFTER:
            a = [[self.xtx[e][i][j] + (RIDGE if i == j else 0.0) for j in range(nf)]
                 for i in range(nf)]
            b = [self.xty[e][i] + RIDGE * PRIOR_COEF[e][i] for i in range(nf)]
            sol = _solve(a, b)
            if sol is not None and all(abs(c) < 3 for c in sol):
                self.coef[e] = sol

    def _features(self, e):
        o = self.other[e]
        own = self.prem_hist[e]
        oth = self.prem_hist[o]
        x = [own[min(k, len(own) - 1)] for k in range(NLAGS)]
        x += [oth[min(k, len(oth) - 1)] for k in range(NLAGS)]
        x += [self.prem_ema[e], self.prem_ema[o]]
        return x

    @staticmethod
    def _orders(product, buy_px, sell_px, pos, limit):
        orders = []
        if buy_px >= sell_px:
            buy_px = sell_px - 1
        if limit - pos > 0:
            orders.append(Order(product, max(1, buy_px), limit - pos))
        if limit + pos > 0:
            orders.append(Order(product, sell_px, -(limit + pos)))
        return orders

    @staticmethod
    def _etf_orders(e, pred, mid, book, pos, limit):
        """Take every level priced better than pred -/+ edge, then rest the
        remaining capacity no more than REST_REACH ticks past the current mid,
        so bots that sell cheaply are not filled at our far-away limit."""
        orders = []
        buy_lim = math.floor(pred - ETF_EDGE)
        sell_lim = math.ceil(pred + ETF_EDGE)
        cap_buy, cap_sell = limit - pos, limit + pos
        take_buy = min(cap_buy, sum(v for p, v in book["SELL"].items() if p <= buy_lim))
        take_sell = min(cap_sell, sum(v for p, v in book["BUY"].items() if p >= sell_lim))
        if take_buy > 0:
            orders.append(Order(e, buy_lim, take_buy))
        if take_sell > 0:
            orders.append(Order(e, sell_lim, -take_sell))
        rest_buy = min(buy_lim, math.floor(mid + REST_REACH))
        rest_sell = max(sell_lim, math.ceil(mid - REST_REACH))
        if rest_buy >= rest_sell:
            rest_buy = rest_sell - 1
        if cap_buy - take_buy > 0:
            orders.append(Order(e, max(1, rest_buy), cap_buy - take_buy))
        if cap_sell - take_sell > 0:
            orders.append(Order(e, rest_sell, -(cap_sell - take_sell)))
        return orders

    def run(self, state):
        books = state.orderbook
        mids = {p: self._mid(books[p]) for p in state.products}
        orders = []

        ready = all(e in mids and mids[e] is not None
                    and all(mids.get(c) is not None for c in w)
                    for e, w in ETF_WEIGHTS.items())
        if ready:
            baskets = {e: sum(q * mids[c] for c, q in w.items())
                       for e, w in ETF_WEIGHTS.items()}
            for e in ETF_WEIGHTS:
                self._learn(e, mids[e])
            for e in ETF_WEIGHTS:
                prem = mids[e] - baskets[e]
                h = self.prem_hist[e]
                h.insert(0, prem)
                del h[NLAGS:]
                self.prem_ema[e] = prem if e not in self.prem_ema else (
                    self.prem_ema[e] + PREM_ALPHA * (prem - self.prem_ema[e]))
            for e in ETF_WEIGHTS:
                x = self._features(e)
                pred = baskets[e] + sum(c * v for c, v in zip(self.coef[e], x))
                self.last_x[e] = x
                self.last_basket[e] = baskets[e]
                pos = state.positions.get(e, 0)
                orders += self._etf_orders(e, pred, mids[e], books[e], pos,
                                           state.pos_limit[e])

        for p in state.products:
            if p in ETF_WEIGHTS or mids[p] is None:
                continue
            pos = state.positions.get(p, 0)
            best_bid, best_ask = max(books[p]["BUY"]), min(books[p]["SELL"])
            fair = mids[p] - STOCK_SKEW * pos
            # Passive only: never cross the book on the single stocks.
            buy_px = min(math.floor(fair - STOCK_EDGE), best_ask - 1)
            sell_px = max(math.ceil(fair + STOCK_EDGE), best_bid + 1)
            orders += self._orders(p, buy_px, sell_px, pos, state.pos_limit[p])
        return orders
