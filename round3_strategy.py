"""Round 3: ETF basket arbitrage with closure-aware stock values.

Products: ANT, GOOG, NVDA and two ETFs over them:
    ETF_AI_TRIO   = ANT + GOOG + NVDA      + noise
    ETF_NVDA_PLUS = ANT + GOOG + 2 * NVDA  + noise
The ETF noise has mean zero and mostly flips sign every tick, so the ETFs keep
snapping back to the basket value.

1. Stock values. An open stock is worth its mid. A stock can close (empty book,
   frozen displayed price) while its value keeps moving; we then track it with
   a Kalman filter whose state is the closed stocks' values plus both ETF
   noises (random walks and AR(1) noise; each ETF mid is observed exactly).
   E.g. NVDA ~ PLUS - TRIO.
2. ETFs. Fair = basket value. Take every level priced through fair -/+ TAKE
   (centre skewed by inventory), then quote fair -/+ EDGE with the remaining
   room, sized down as inventory builds.
3. Open stocks are quoted around their value the same way.

Merges two versions: closure-aware fair value and execution from the
"closure-aware ETF arbitrage" candidate, Kalman closed-stock filter from the
"ETF mean reversion" candidate.
"""
import math

from datamodel import Order

STOCKS = ("ANT", "GOOG", "NVDA")
ETF_WEIGHTS = {
    "ETF_AI_TRIO": {"ANT": 1, "GOOG": 1, "NVDA": 1},
    "ETF_NVDA_PLUS": {"ANT": 1, "GOOG": 1, "NVDA": 2},
}
ETFS = tuple(ETF_WEIGHTS)
PRODUCTS = STOCKS + ETFS

# Execution (tuned on the sample; all windows agree).
EDGE = {"ANT": 0.5, "GOOG": 0.5, "NVDA": 0.5, "ETF_AI_TRIO": 2.0, "ETF_NVDA_PLUS": 1.5}
TAKE = {"ETF_AI_TRIO": 0.5, "ETF_NVDA_PLUS": 1.0}
TAKE_SKEW = 0.04      # take-centre shift per unit of ETF inventory
QUOTE_SKEW = 0.01     # quote-centre shift per unit of inventory
SKEW_SIZE = 60.0      # quote size shrinks linearly to 0 at this inventory
QUOTE_SIZE = {"ETF_AI_TRIO": 30, "ETF_NVDA_PLUS": 30, "ANT": 40, "GOOG": 40, "NVDA": 40}

# ETF noise model (lag-1 coefficient and innovation sd), from the sample's
# all-stocks-open stretches.
NOISE_PHI = {"ETF_AI_TRIO": -0.79, "ETF_NVDA_PLUS": -0.81}
NOISE_SD = {"ETF_AI_TRIO": 7.75, "ETF_NVDA_PLUS": 4.5}  # sd of the AR(1) innovation
OBS_VAR = 0.25
STOCK_STEP_VAR = 4.0                                     # per-tick variance of a stock


class Trader:
    def __init__(self):
        self.last_mid = {}
        self.closed = ()
        self.kx = []
        self.kp = []

    def _stock_values(self, books, mids, live=None):
        """Open stock: its mid. Closed stock (empty book, frozen price): Kalman
        filter on the state [closed stock values..., TRIO noise, PLUS noise],
        where each stock is a random walk, each ETF noise is AR(1), and each
        ETF mid = known part + its closed stocks + its noise (exactly)."""
        if live is None:
            live = {p: any(q > 0 for side in ("BUY", "SELL") for q in books[p][side].values())
                    for p in STOCKS}
        closed = tuple(p for p in STOCKS if not live[p])
        val = {p: mids[p] for p in STOCKS}
        known = {e: sum(q * mids[p] for p, q in ETF_WEIGHTS[e].items() if p not in closed)
                 for e in ETFS}
        if not closed:
            self.closed = ()
            return val
        k = len(closed)
        dim = k + len(ETFS)
        if closed != self.closed:
            old = dict(zip(self.closed, self.kx[:len(self.closed)]))
            oldvar = {p: self.kp[i][i] for i, p in enumerate(self.closed)}
            x = [old.get(p, mids[p]) for p in closed]
            noise = [mids[e] - known[e] - sum(ETF_WEIGHTS[e][p] * x[i] for i, p in enumerate(closed))
                     for e in ETFS]
            self.kx = x + noise
            self.kp = [[0.0] * dim for _ in range(dim)]
            for i, p in enumerate(closed):
                self.kp[i][i] = oldvar.get(p, 0.0)
            self.closed = closed
        # Predict.
        f = [1.0] * k + [NOISE_PHI[e] for e in ETFS]
        q = [STOCK_STEP_VAR] * k + [NOISE_SD[e] ** 2 for e in ETFS]
        self.kx = [f[i] * self.kx[i] for i in range(dim)]
        self.kp = [[f[i] * f[j] * self.kp[i][j] + (q[i] if i == j else 0.0)
                    for j in range(dim)] for i in range(dim)]
        # Update with each ETF mid.
        for ei, e in enumerate(ETFS):
            h = [ETF_WEIGHTS[e][p] for p in closed] + [1.0 if j == ei else 0.0
                                                       for j in range(len(ETFS))]
            y = mids[e] - known[e]
            ph = [sum(self.kp[i][j] * h[j] for j in range(dim)) for i in range(dim)]
            s_ = sum(h[i] * ph[i] for i in range(dim)) + OBS_VAR
            innov = y - sum(h[i] * self.kx[i] for i in range(dim))
            g = [ph[i] / s_ for i in range(dim)]
            self.kx = [self.kx[i] + g[i] * innov for i in range(dim)]
            self.kp = [[self.kp[i][j] - g[i] * ph[j] for j in range(dim)] for i in range(dim)]
        for i, p in enumerate(closed):
            val[p] = self.kx[i]
        return val

    def run(self, state):
        try:
            return self._run(state)
        except Exception:
            # Never let an unexpected book crash the whole run.
            return []

    def _run(self, state):
        books = state.orderbook
        has_book = {p: p in books and bool(books[p]["BUY"]) and bool(books[p]["SELL"])
                    for p in PRODUCTS}
        for p in PRODUCTS:
            if has_book[p]:
                self.last_mid[p] = (max(books[p]["BUY"]) + min(books[p]["SELL"])) / 2
        if any(p not in self.last_mid for p in PRODUCTS):
            return []
        mids = dict(self.last_mid)
        # A stock with an empty book (or only zero-volume levels) counts as closed.
        live = {p: has_book[p] and any(q > 0 for side in ("BUY", "SELL")
                                       for q in books[p][side].values())
                for p in STOCKS}
        fair = self._stock_values(books, mids, live)
        for e, w in ETF_WEIGHTS.items():
            fair[e] = sum(q * fair[p] for p, q in w.items())

        orders = []
        for p in PRODUCTS:
            if p in self.closed or not has_book[p]:
                continue
            book = books[p]
            pos = int(state.positions.get(p, 0))
            lim = int(state.pos_limit[p])
            projected = pos

            if p in ETF_WEIGHTS:
                center = fair[p] - TAKE_SKEW * pos
                buy_room = max(0, lim - pos)
                sell_room = max(0, lim + pos)
                for px in sorted(book["SELL"]):
                    if px >= center - TAKE[p] or buy_room <= 0:
                        break
                    q = min(buy_room, int(book["SELL"][px]))
                    if q > 0:
                        orders.append(Order(p, int(px), q))
                        buy_room -= q
                        projected += q
                for px in sorted(book["BUY"], reverse=True):
                    if px <= center + TAKE[p] or sell_room <= 0:
                        break
                    q = min(sell_room, int(book["BUY"][px]))
                    if q > 0:
                        orders.append(Order(p, int(px), -q))
                        sell_room -= q
                        projected -= q

            center = fair[p] - QUOTE_SKEW * projected
            bid = min(math.floor(center - EDGE[p]), int(min(book["SELL"])) - 1)
            ask = max(math.ceil(center + EDGE[p]), int(max(book["BUY"])) + 1)
            size = QUOTE_SIZE[p]
            bq = int(min(lim - projected, size * max(0.0, min(1.0, 1 - projected / SKEW_SIZE))))
            sq = int(min(lim + projected, size * max(0.0, min(1.0, 1 + projected / SKEW_SIZE))))
            if bq > 0 and bid > 0:
                orders.append(Order(p, bid, bq))
            if sq > 0 and ask > 0:
                orders.append(Order(p, ask, -sq))
        return orders
