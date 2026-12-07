import math
from datamodel import Order

STOCKS = ("ANT", "GOOG", "NVDA")
ETFS = ("ETF_AI_TRIO", "ETF_NVDA_PLUS")
PRODUCTS = ("ANT", "ETF_AI_TRIO", "ETF_NVDA_PLUS", "GOOG", "NVDA")
EDGE = dict(zip(PRODUCTS, (0.5, 2.0, 1.5, 0.5, 0.5)))
TAKE = {"ETF_AI_TRIO": 0.5, "ETF_NVDA_PLUS": 1.0}
ALPHA = 0.30
WEIGHT = 0.25
TAKE_SKEW = 0.04
QUOTE_SKEW = 0.01
SKEW_SIZE = 60.0


class Trader:
    def __init__(self):
        self.estimate = None

    def run(self, state):
        books = state.orderbook
        if any(p not in books or not books[p]["BUY"] or not books[p]["SELL"]
               for p in PRODUCTS):
            return []
        mids = {p: (max(books[p]["BUY"]) + min(books[p]["SELL"])) / 2
                for p in PRODUCTS}
        live = {p: any(q > 0 for side in ("BUY", "SELL")
                       for q in books[p][side].values()) for p in PRODUCTS}
        if self.estimate is None:
            self.estimate = {p: mids[p] for p in STOCKS}
        a, g, n = (mids[p] for p in STOCKS)
        e1, e2 = (mids[p] for p in ETFS)
        old = self.estimate

        if not live["ANT"] and live["GOOG"] and live["NVDA"]:
            obs = WEIGHT * (e1 - g - n) + (1 - WEIGHT) * (e2 - g - 2 * n)
            a = old["ANT"] + ALPHA * (obs - old["ANT"])
        elif not live["GOOG"] and live["ANT"] and live["NVDA"]:
            obs = WEIGHT * (e1 - a - n) + (1 - WEIGHT) * (e2 - a - 2 * n)
            g = old["GOOG"] + ALPHA * (obs - old["GOOG"])
        elif not live["GOOG"] and not live["NVDA"] and live["ANT"]:
            n = old["NVDA"] + ALPHA * (e2 - e1 - old["NVDA"])
            obs = WEIGHT * (e1 - a - n) + (1 - WEIGHT) * (e2 - a - 2 * n)
            g = old["GOOG"] + ALPHA * (obs - old["GOOG"])
        elif not live["NVDA"] and live["ANT"] and live["GOOG"]:
            obs = WEIGHT * (e1 - a - g) + (1 - WEIGHT) * (e2 - a - g) / 2
            n = old["NVDA"] + ALPHA * (obs - old["NVDA"])
        elif not all(live[p] for p in STOCKS):
            for p in STOCKS:
                if live[p]:
                    old[p] = mids[p]
            return []

        self.estimate = {"ANT": a, "GOOG": g, "NVDA": n}
        fair = {"ANT": a, "GOOG": g, "NVDA": n,
                "ETF_AI_TRIO": a + g + n,
                "ETF_NVDA_PLUS": a + g + 2 * n}
        orders = []
        for p in PRODUCTS:
            if not live[p]:
                continue
            book = books[p]
            pos = int(state.positions.get(p, 0))
            lim = int(state.pos_limit[p])
            projected = pos

            if p in ETFS:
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
            size = 30 if p in ETFS else 40
            bq = int(min(lim - projected, size * max(0.0, min(1.0, 1 - projected / SKEW_SIZE))))
            sq = int(min(lim + projected, size * max(0.0, min(1.0, 1 + projected / SKEW_SIZE))))
            if bq > 0 and bid > 0:
                orders.append(Order(p, bid, bq))
            if sq > 0 and ask > 0:
                orders.append(Order(p, ask, -sq))
        return orders
