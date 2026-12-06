"""Round 2 (FX) market maker: six pairs, four currencies, PnL in USD.

What the Round 2 data shows (see NOTES.md):
- The three USD majors' mids (EUR_USD, GBP_USD, USD_JPY) are the cleanest prices; the
  crosses' fair value is implied from them. EUR_GBP and EUR_JPY books sometimes show a
  stray order far from fair value for one tick: we take it.
- Bots buy and sell around fair value, well inside the book. Resting a quote at
  fair +/- EDGE x half spread catches that flow.
- Lead-lag: GBP_USD repeats EUR_USD's moves 3 ticks later (beta 0.76, corr 0.89), which
  is also why GBP_JPY bots look informed. The lag, leader and beta are learned online for
  every currency pair; fair values move ahead by the moves already due. If no lagged
  correlation reaches LL_MIN_CORR, this switches itself off (= the plain market maker).
- GBP_JPY is quoted at the book's touch only, slightly lower.
- Inventory: every fill changes currency balances. We shrink the quote that adds to a
  currency we're already long or short, and hedge with the major past HEDGE_USD.
Nothing is hard-coded to a price level: everything is relative to the current books.
"""
import math

from datamodel import Order

PAIRS = {
    "EUR_USD": ("EUR", "USD"), "GBP_USD": ("GBP", "USD"), "USD_JPY": ("USD", "JPY"),
    "EUR_GBP": ("EUR", "GBP"), "EUR_JPY": ("EUR", "JPY"), "GBP_JPY": ("GBP", "JPY"),
}
# quote distance from fair value, as a fraction of the typical half spread
EDGE = {"EUR_USD": 0.6, "GBP_USD": 0.6, "USD_JPY": 0.5, "EUR_GBP": 0.2, "EUR_JPY": 0.45, "GBP_JPY": 1.0}
# shift both quotes by this fraction of the half spread (negative = lower)
SHIFT = {"EUR_USD": 0.0, "GBP_USD": 0.0, "USD_JPY": 0.0, "EUR_GBP": 0.0, "EUR_JPY": 0.0, "GBP_JPY": -0.2}
TAKE_FRAC = 1.0      # take book levels that beat fair value by more than this x half spread
QUOTE_LOTS = 40
CCY = ("EUR", "GBP", "JPY")
MAX_LAG = 5
LL_WARMUP = 60       # ticks before trusting the lead-lag estimate
LL_MIN_CORR = 0.4    # use a leader only if its lagged correlation is at least this
LL_FAR = 0.3         # weight of known moves beyond the next tick
SKEW_USD = 3e6       # exposure (USD) at which the quote adding to it is fully switched off
HEDGE_USD = 5e6      # beyond this exposure, hedge the excess with the major at the touch
HEDGE_PAIR = {"EUR": ("EUR_USD", 1), "GBP": ("GBP_USD", 1), "JPY": ("USD_JPY", -1)}


class Trader:
    def __init__(self):
        self.logs = {c: [] for c in CCY}
        self.stats = {}   # (leader, follower, lag) -> [n, sx, sy, sxx, syy, sxy]
        self.half = {}   # typical half spread per pair (EMA, robust to one-tick stray orders)

    def lead_lag(self, mid):
        """Predicted log move of each currency (vs USD) over the coming ticks."""
        lv = {"EUR": math.log(mid["EUR_USD"]), "GBP": math.log(mid["GBP_USD"]),
              "JPY": -math.log(mid["USD_JPY"])}
        for c in CCY:
            self.logs[c].append(lv[c])
        n = len(self.logs["EUR"])
        r = {c: [self.logs[c][i] - self.logs[c][i - 1] for i in range(max(1, n - MAX_LAG - 1), n)] for c in CCY}
        # update running stats: follower's latest move vs leader's move `lag` ticks earlier
        if n >= MAX_LAG + 2:
            for a in CCY:
                for b in CCY:
                    if a == b:
                        continue
                    y = r[b][-1]
                    for lag in range(1, MAX_LAG + 1):
                        x = r[a][-1 - lag]
                        st = self.stats.setdefault((a, b, lag), [0, 0.0, 0.0, 0.0, 0.0, 0.0])
                        st[0] += 1; st[1] += x; st[2] += y; st[3] += x * x; st[4] += y * y; st[5] += x * y
        pred = {"USD": 0.0, "EUR": 0.0, "GBP": 0.0, "JPY": 0.0}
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
            # b's move j ticks ahead = beta * a's move (lag - j) ticks ago, known for j = 1..lag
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
            hs = (ba - bb) / 2
            self.half[p] = hs if p not in self.half else 0.95 * self.half[p] + 0.05 * hs
        fair = dict(mid)
        fair["EUR_GBP"] = mid["EUR_USD"] / mid["GBP_USD"] * 1e4
        fair["EUR_JPY"] = mid["EUR_USD"] * mid["USD_JPY"] / 1e4
        fair["GBP_JPY"] = mid["GBP_USD"] * mid["USD_JPY"] / 1e4
        # 0. Lead-lag (learned online): in Round 2, GBP repeats EUR's moves 3 ticks later.
        #    Shift each follower currency's fair value by the moves it is already due to make.
        g = self.lead_lag(mid)
        if any(g.values()):
            for p, (X, Y) in PAIRS.items():
                fair[p] *= math.exp(g[X] - g[Y])

        # currency exposures in USD (USD itself is our PnL currency: no risk)
        usd = {"USD": 1.0, "EUR": mid["EUR_USD"] / 1e4, "GBP": mid["GBP_USD"] / 1e4,
               "JPY": 1e4 / mid["USD_JPY"]}
        expo = {c: float(state.positions.get(c, 0)) * usd[c] for c in usd}
        expo["USD"] = 0.0
        orders = []

        # 1. hedge large exposures with the majors
        for c, (hp, sgn) in HEDGE_PAIR.items():
            x = expo[c]
            if abs(x) > HEDGE_USD:
                lots = int((abs(x) - HEDGE_USD * 0.5) / 1e5 / (usd[c] if c != "JPY" else 1.0))
                direction = -1 if x > 0 else 1          # +1 = buy currency c
                q = direction * sgn * lots               # USD_JPY: buying JPY = selling the pair
                book = books[hp]
                if q > 0:
                    orders.append(Order(hp, int(min(book["SELL"])), q))
                elif q < 0:
                    orders.append(Order(hp, int(max(book["BUY"])), q))
                expo[c] += direction * lots * 1e5 * (usd[c] if c != "JPY" else 1.0)

        for p in PAIRS:
            f, hs, book = fair[p], self.half[p], books[p]
            # 2. take levels priced well away from fair value
            for px in sorted(book["SELL"]):
                if px < f - TAKE_FRAC * hs:
                    orders.append(Order(p, int(px), int(book["SELL"][px])))
            for px in sorted(book["BUY"], reverse=True):
                if px > f + TAKE_FRAC * hs:
                    orders.append(Order(p, int(px), -int(book["BUY"][px])))
            # 3. resting quotes for the bots, inside the book
            e, sh = EDGE[p] * hs, SHIFT[p] * hs
            bid = min(math.floor(f + sh - e), min(book["SELL"]) - 1)
            ask = max(math.ceil(f + sh + e), max(book["BUY"]) + 1)
            X, Y = PAIRS[p]
            pressure = (expo[X] - expo[Y]) / SKEW_USD    # >0: buying adds to existing risk
            bq = int(QUOTE_LOTS * max(0.0, min(1.0, 1 - pressure)))
            sq = int(QUOTE_LOTS * max(0.0, min(1.0, 1 + pressure)))
            if bq > 0:
                orders.append(Order(p, int(bid), bq))
            if sq > 0:
                orders.append(Order(p, int(ask), -sq))
        return orders
