import math

from datamodel import Order

PAIRS = {
    "EUR_USD": ("EUR", "USD"), "GBP_USD": ("GBP", "USD"), "USD_JPY": ("USD", "JPY"),
    "EUR_GBP": ("EUR", "GBP"), "EUR_JPY": ("EUR", "JPY"), "GBP_JPY": ("GBP", "JPY"),
}
EDGE = {"EUR_USD": 0.6, "GBP_USD": 0.6, "USD_JPY": 0.5, "EUR_GBP": 0.2, "EUR_JPY": 0.45, "GBP_JPY": 1.0}
SHIFT = {"EUR_USD": 0.0, "GBP_USD": 0.0, "USD_JPY": 0.0, "EUR_GBP": 0.0, "EUR_JPY": 0.0, "GBP_JPY": -0.2}
TAKE_FRAC = 1.0
QUOTE_LOTS = 40
CCY = ("EUR", "GBP", "JPY")
MAX_LAG = 5
LL_WARMUP = 60
LL_MIN_CORR = 0.65
LL_FAR = 1.2
SKEW_USD = 3e6
ACTIVE_SKEW = 12e6
ACTIVE_HEDGE = 20e6
TARGET = 1.5e11
DECAY = 0.995
ACTIVE_EDGE = dict(zip(PAIRS, (0.6, 0.1, 0.7, 0.2, 0.45, 0.9)))
ACTIVE_LOTS = dict(zip(PAIRS, (30, 40, 40, 150, 40, 30)))
HEDGE_USD = 5e6
HEDGE_PAIR = {"EUR": ("EUR_USD", 1), "GBP": ("GBP_USD", 1), "JPY": ("USD_JPY", -1)}

class Trader:
    def __init__(self):
        self.logs = {c: [] for c in CCY}
        self.stats = {}
        self.half = {}
        self.confidence = {c: 0.0 for c in CCY}

    def lead_lag(self, mid):
        lv = {"EUR": math.log(mid["EUR_USD"]), "GBP": math.log(mid["GBP_USD"]),
              "JPY": -math.log(mid["USD_JPY"])}
        for c in CCY:
            self.logs[c].append(lv[c])
        n = len(self.logs["EUR"])
        r = {c: [self.logs[c][i] - self.logs[c][i - 1] for i in range(max(1, n - MAX_LAG - 1), n)] for c in CCY}
        if n >= MAX_LAG + 2:
            for a in CCY:
                for b in CCY:
                    if a == b:
                        continue
                    y = r[b][-1]
                    for lag in range(1, MAX_LAG + 1):
                        x = r[a][-1 - lag]
                        st = self.stats.setdefault((a, b, lag), [0, 0.0, 0.0, 0.0, 0.0, 0.0])
                        for i in range(6):
                            st[i] *= DECAY
                        st[0] += 1; st[1] += x; st[2] += y; st[3] += x * x; st[4] += y * y; st[5] += x * y
        pred = {"USD": 0.0, "EUR": 0.0, "GBP": 0.0, "JPY": 0.0}
        self.confidence = {c: 0.0 for c in CCY}
        if n < LL_WARMUP:
            return pred
        for b in CCY:
            best = None
            for a in CCY:
                if a == b:
                    continue
                for lag in range(1, MAX_LAG + 1):
                    st = self.stats.get((a, b, lag))
                    if not st or st[0] < 30:
                        continue
                    k, sx, sy, sxx, syy, sxy = st
                    vx, vy = sxx / k - (sx / k) ** 2, syy / k - (sy / k) ** 2
                    if vx <= 0 or vy <= 0:
                        continue
                    cov = sxy / k - sx * sy / k / k
                    corr = cov / math.sqrt(vx * vy)
                    if best is None or abs(corr) > abs(best[0]):
                        best = (corr, a, lag, cov / vx)
            if best is None or abs(best[0]) < LL_MIN_CORR:
                continue
            corr, a, lag, beta = best
            self.confidence[b] = abs(corr)
            ra = r[a]
            tot = 0.0
            for j in range(1, lag + 1):
                w = 1.0 if j == 1 else LL_FAR
                tot += w * ra[-1 - (lag - j)]
            pred[b] = beta * tot
        return pred

    def run(self, state):
        books = state.orderbook
        mid = {}
        for p in PAIRS:
            bb, ba = max(books[p]["BUY"]), min(books[p]["SELL"])
            mid[p] = (bb + ba) / 2
        fair = dict(mid)
        fair["EUR_GBP"] = mid["EUR_USD"] / mid["GBP_USD"] * 1e4
        fair["EUR_JPY"] = mid["EUR_USD"] * mid["USD_JPY"] / 1e4
        fair["GBP_JPY"] = mid["GBP_USD"] * mid["USD_JPY"] / 1e4
        g = self.lead_lag(mid)
        active = any(v >= LL_MIN_CORR for v in self.confidence.values())
        alpha = 0.2 if active else 0.05
        for p in PAIRS:
            book = books[p]
            hs = (min(book['SELL']) - max(book['BUY'])) / 2
            self.half[p] = hs if p not in self.half else (1 - alpha) * self.half[p] + alpha * hs
        if any(g.values()):
            for p, (X, Y) in PAIRS.items():
                fair[p] *= math.exp(g[X] - g[Y])

        usd = {"USD": 1.0, "EUR": mid["EUR_USD"] / 1e4, "GBP": mid["GBP_USD"] / 1e4,
               "JPY": 1e4 / mid["USD_JPY"]}
        expo = {c: float(state.positions.get(c, 0)) * usd[c] for c in usd}
        expo["USD"] = 0.0
        orders = []

        for c, (hp, sgn) in HEDGE_PAIR.items():
            x = expo[c]
            hedge = ACTIVE_HEDGE if active else HEDGE_USD
            if active and self.confidence[c] >= LL_MIN_CORR and x * g[c] > 0:
                hedge *= 2
            if abs(x) > hedge:
                lots = int((abs(x) - hedge * 0.5) / 1e5 / (usd[c] if c != "JPY" else 1.0))
                direction = -1 if x > 0 else 1
                q = direction * sgn * lots
                book = books[hp]
                if q > 0:
                    orders.append(Order(hp, int(min(book["SELL"])), q))
                elif q < 0:
                    orders.append(Order(hp, int(max(book["BUY"])), q))
                expo[c] += direction * lots * 1e5 * (usd[c] if c != "JPY" else 1.0)

        for p in PAIRS:
            f, hs, book = fair[p], self.half[p], books[p]
            X, Y = PAIRS[p]
            take = 0.75 if active and "GBP" in (X, Y) else TAKE_FRAC
            for px in sorted(book["SELL"]):
                if px < f - take * hs:
                    orders.append(Order(p, int(px), int(book["SELL"][px])))
            for px in sorted(book["BUY"], reverse=True):
                if px > f + take * hs:
                    orders.append(Order(p, int(px), -int(book["BUY"][px])))
            e, sh = (ACTIVE_EDGE[p] if active else EDGE[p]) * hs, SHIFT[p] * hs
            bid = min(math.floor(f + sh - e), min(book["SELL"]) - 1)
            ask = max(math.ceil(f + sh + e), max(book["BUY"]) + 1)
            X, Y = PAIRS[p]
            pressure = (expo[X] - expo[Y] - TARGET * (g[X] - g[Y])) / (ACTIVE_SKEW if active else SKEW_USD)
            quote_lots = ACTIVE_LOTS[p] if active else QUOTE_LOTS
            bq = int(quote_lots * max(0.0, min(1.0, 1 - pressure)))
            sq = int(quote_lots * max(0.0, min(1.0, 1 + pressure)))
            if bq > 0:
                orders.append(Order(p, int(bid), bq))
            if sq > 0:
                orders.append(Order(p, int(ask), -sq))
        return orders
