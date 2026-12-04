"""Round 1 baseline market maker (ANCHOR + WALK).

What the Round 1 data shows (see NOTES.md):
- ANCHOR's fair value is 10,000. Bots always buy at fair + 1 and sell at fair - 1.
- WALK's book is always mid +/- 4. Bots always buy and sell one tick inside the book.

So we quote exactly where the bots trade (the best price we can get filled at),
take any ANCHOR liquidity that is mispriced against fair value, and control
inventory by shrinking the size on the side that would push us further from flat.
No price level is hard-coded: ANCHOR's fair value is the average mid seen so far,
and WALK's quotes are placed relative to the current book.
"""
import math

from datamodel import Order

WALK_SKEW = 0.1    # shrink the side that adds inventory by 2 * WALK_SKEW * |pos|
                   # (0.1 beat 0.25 on 29 of 30 random WALK paths and on average in all 12 stress scenarios; 0 is slightly higher on average but riskier at high volatility)


STALE_TICKS = 15


class Trader:
    def __init__(self):
        self.anchor_mids = []
        # Safety net: if WALK's position hasn't changed for STALE_TICKS ticks, the bots
        # are no longer reaching our quotes, so quote one tick closer to mid from then on.
        self.walk_tighten = 0
        self.walk_last_pos = None
        self.walk_stale = 0

    def run(self, state):
        orders = []
        for product in state.products:
            book = state.orderbook[product]
            pos = int(state.positions.get(product, 0))
            limit = state.pos_limit[product]
            if product == "ANCHOR":
                orders += self.anchor(book, pos, limit)
            else:
                orders += self.walk(product, book, pos, limit)
        return orders

    def anchor(self, book, pos, limit):
        orders = []
        self.anchor_mids.append((max(book["BUY"]) + min(book["SELL"])) / 2)
        ANCHOR_FAIR = round(sum(self.anchor_mids) / len(self.anchor_mids))
        buy_room, sell_room = limit - pos, limit + pos
        # 1. Take anything priced better than fair value.
        for price in sorted(book["SELL"]):
            if price < ANCHOR_FAIR and buy_room > 0:
                q = min(book["SELL"][price], buy_room)
                orders.append(Order("ANCHOR", int(price), int(q)))
                buy_room -= q
        for price in sorted(book["BUY"], reverse=True):
            if price > ANCHOR_FAIR and sell_room > 0:
                q = min(book["BUY"][price], sell_room)
                orders.append(Order("ANCHOR", int(price), -int(q)))
                sell_room -= q
        # 2. Rest quotes where the bots trade.
        if buy_room > 0:
            orders.append(Order("ANCHOR", ANCHOR_FAIR - 1, int(buy_room)))
        if sell_room > 0:
            orders.append(Order("ANCHOR", ANCHOR_FAIR + 1, -int(sell_room)))
        return orders

    def walk(self, product, book, pos, limit):
        best_bid, best_ask = max(book["BUY"]), min(book["SELL"])
        mid = (best_bid + best_ask) / 2
        self.walk_stale = self.walk_stale + 1 if pos == self.walk_last_pos else 0
        self.walk_last_pos = pos
        if self.walk_stale >= STALE_TICKS:
            self.walk_tighten += 1
            self.walk_stale = 0
        # One tick inside the book (= mid +/- 3 in Round 1), but always at least 1 from mid.
        t = self.walk_tighten
        bid_px = int(min(best_bid + 1 + t, math.ceil(mid) - 1))
        ask_px = int(max(best_ask - 1 - t, math.floor(mid) + 1))
        k = WALK_SKEW
        buy_q = max(0, limit - pos - int(k * max(pos, 0) * 2))
        sell_q = max(0, limit + pos - int(k * max(-pos, 0) * 2))
        orders = []
        if buy_q > 0:
            orders.append(Order(product, bid_px, int(buy_q)))
        if sell_q > 0:
            orders.append(Order(product, ask_px, -int(sell_q)))
        return orders
