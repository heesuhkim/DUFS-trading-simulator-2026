"""Round 3 ETF strategy with fill-aware passive quotes.

The strategy chooses an inside-spread ETF quote by multiplying estimated
fill size by edge to the inventory-adjusted basket value. The fill curve
is calibrated on the first public replay window and stays fixed. Runtime
decisions use the public book and portfolio state.

The Kalman filter also uses open stock moves to inform closed stock
values, with a stock innovation correlation fixed at 0.18.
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


# Expected bot fill by signed distance from the current market mid and order size.
# Calibrated on the first replay window and frozen during validation.
EXPECTED_FILL = {
    -8: (
        0.0, 0.7672, 1.5344, 2.3013, 3.067, 3.83, 4.5842, 5.3239,
        6.0376, 6.7101, 7.3264, 7.8753, 8.3514, 8.7524, 9.0768, 9.3335,
        9.5319, 9.6819, 9.7912, 9.8694, 9.9245, 9.9636, 9.9901, 10.0079,
        10.0189, 10.026, 10.0299, 10.0318, 10.0328, 10.0334, 10.0338, 10.0341,
        10.0342, 10.0342, 10.0343, 10.0343, 10.0343, 10.0343, 10.0343, 10.0343,
        10.0343,
    ),
    -7: (
        0.0, 0.7671, 1.5342, 2.3011, 3.0668, 3.8297, 4.5838, 5.3234,
        6.037, 6.7095, 7.3257, 7.8746, 8.3507, 8.7517, 9.0761, 9.3328,
        9.5312, 9.6811, 9.7905, 9.8686, 9.9238, 9.9628, 9.9894, 10.0071,
        10.0182, 10.0253, 10.0292, 10.031, 10.0321, 10.0327, 10.0331, 10.0334,
        10.0334, 10.0335, 10.0336, 10.0336, 10.0336, 10.0336, 10.0336, 10.0336,
        10.0336,
    ),
    -6: (
        0.0, 0.7666, 1.5333, 2.2997, 3.0649, 3.8274, 4.5811, 5.3203,
        6.0335, 6.7055, 7.3213, 7.8698, 8.3457, 8.7465, 9.0708, 9.3275,
        9.5259, 9.6759, 9.7852, 9.8634, 9.9185, 9.9576, 9.9841, 10.0019,
        10.0129, 10.02, 10.0239, 10.0258, 10.0268, 10.0274, 10.0278, 10.0281,
        10.0282, 10.0282, 10.0283, 10.0283, 10.0283, 10.0283, 10.0283, 10.0283,
        10.0283,
    ),
    -5: (
        0.0, 0.7648, 1.5296, 2.2941, 3.0574, 3.818, 4.5698, 5.3072,
        6.0186, 6.6889, 7.3031, 7.8503, 8.3251, 8.7249, 9.0485, 9.3046,
        9.5027, 9.6524, 9.7617, 9.8398, 9.8949, 9.9339, 9.9604, 9.9782,
        9.9893, 9.9963, 10.0002, 10.0021, 10.0031, 10.0037, 10.0041, 10.0044,
        10.0045, 10.0045, 10.0046, 10.0046, 10.0046, 10.0046, 10.0046, 10.0046,
        10.0046,
    ),
    -4: (
        0.0, 0.7536, 1.5071, 2.2604, 3.0126, 3.762, 4.5026, 5.2288,
        5.9294, 6.5891, 7.1933, 7.7315, 8.1986, 8.5921, 8.9101, 9.1616,
        9.3563, 9.5034, 9.6107, 9.6875, 9.7418, 9.7805, 9.8068, 9.8244,
        9.8355, 9.8426, 9.8464, 9.8483, 9.8494, 9.85, 9.8504, 9.8506,
        9.8507, 9.8508, 9.8508, 9.8508, 9.8508, 9.8508, 9.8508, 9.8508,
        9.8508,
    ),
    -3: (
        0.0, 0.7122, 1.4244, 2.1364, 2.8472, 3.5554, 4.2554, 4.9414,
        5.6033, 6.227, 6.7977, 7.306, 7.7472, 8.1187, 8.4189, 8.6564,
        8.8412, 8.9807, 9.0822, 9.1551, 9.2068, 9.2434, 9.2686, 9.2858,
        9.2967, 9.3035, 9.3073, 9.3091, 9.3101, 9.3107, 9.3111, 9.3113,
        9.3114, 9.3115, 9.3115, 9.3115, 9.3115, 9.3115, 9.3115, 9.3115,
        9.3115,
    ),
    -2: (
        0.0, 0.6212, 1.2424, 1.8634, 2.4835, 3.1013, 3.7117, 4.3098,
        4.8875, 5.4306, 5.9271, 6.3688, 6.7532, 7.0782, 7.3408, 7.5486,
        7.7101, 7.8316, 7.9202, 7.9843, 8.0297, 8.0618, 8.0842, 8.0993,
        8.1091, 8.1154, 8.1189, 8.1207, 8.1216, 8.1221, 8.1225, 8.1227,
        8.1227, 8.1228, 8.1229, 8.1229, 8.1229, 8.1229, 8.1229, 8.1229,
        8.1229,
    ),
    -1: (
        0.0, 0.4694, 0.9388, 1.4081, 1.8769, 2.3443, 2.8065, 3.2594,
        3.697, 4.1072, 4.4834, 4.8166, 5.1065, 5.3524, 5.5507, 5.7073,
        5.8297, 5.9223, 5.9897, 6.0385, 6.0728, 6.0977, 6.1152, 6.1272,
        6.135, 6.14, 6.1431, 6.1445, 6.1454, 6.1458, 6.1462, 6.1464,
        6.1464, 6.1465, 6.1466, 6.1466, 6.1466, 6.1466, 6.1466, 6.1466,
        6.1466,
    ),
    0: (
        0.0, 0.2919, 0.5839, 0.8757, 1.1673, 1.4578, 1.7454, 2.0268,
        2.2999, 2.5552, 2.7894, 2.9969, 3.1776, 3.3319, 3.4566, 3.5548,
        3.6306, 3.6875, 3.7296, 3.7596, 3.7808, 3.7957, 3.8061, 3.8131,
        3.8175, 3.8205, 3.8222, 3.823, 3.8235, 3.8237, 3.8239, 3.8239,
        3.824, 3.8241, 3.8241, 3.8241, 3.8241, 3.8241, 3.8241, 3.8241,
        3.8241,
    ),
    1: (
        0.0, 0.1477, 0.2954, 0.4431, 0.5907, 0.738, 0.8835, 1.0258,
        1.1636, 1.2929, 1.4111, 1.5168, 1.6085, 1.6865, 1.7498, 1.7999,
        1.8388, 1.8679, 1.8891, 1.9041, 1.9149, 1.9226, 1.9277, 1.9307,
        1.9326, 1.9341, 1.9348, 1.9352, 1.9354, 1.9355, 1.9356, 1.9357,
        1.9358, 1.9358, 1.9359, 1.9359, 1.9359, 1.9359, 1.9359, 1.9359,
        1.9359,
    ),
    2: (
        0.0, 0.0532, 0.1063, 0.1595, 0.2126, 0.2654, 0.3177, 0.369,
        0.4187, 0.4652, 0.5077, 0.5454, 0.5779, 0.6053, 0.6278, 0.6456,
        0.6595, 0.6692, 0.676, 0.6807, 0.6842, 0.6869, 0.6885, 0.6898,
        0.6906, 0.6913, 0.6915, 0.6917, 0.6919, 0.6919, 0.692, 0.6921,
        0.6921, 0.6922, 0.6923, 0.6923, 0.6923, 0.6923, 0.6923, 0.6923,
        0.6923,
    ),
    3: (
        0.0, 0.0142, 0.0284, 0.0426, 0.0568, 0.0708, 0.0847, 0.0983,
        0.1117, 0.1242, 0.1358, 0.1458, 0.1544, 0.1619, 0.168, 0.1727,
        0.1763, 0.1787, 0.1804, 0.1816, 0.1824, 0.1831, 0.1836, 0.1839,
        0.1841, 0.1841, 0.1841, 0.1841, 0.1841, 0.1841, 0.1841, 0.1841,
        0.1841, 0.1841, 0.1841, 0.1841, 0.1841, 0.1841, 0.1841, 0.1841,
        0.1841,
    ),
    4: (
        0.0, 0.0023, 0.0045, 0.0068, 0.009, 0.0111, 0.0133, 0.0153,
        0.0174, 0.0193, 0.021, 0.0225, 0.0238, 0.0249, 0.0257, 0.0262,
        0.0266, 0.027, 0.0273, 0.0276, 0.0278, 0.028, 0.0282, 0.0284,
        0.0285, 0.0286, 0.0286, 0.0286, 0.0286, 0.0286, 0.0286, 0.0286,
        0.0286, 0.0286, 0.0286, 0.0286, 0.0286, 0.0286, 0.0286, 0.0286,
        0.0286,
    ),
    5: (
        0.0, 0.0003, 0.0005, 0.0008, 0.0011, 0.0013, 0.0016, 0.0019,
        0.0021, 0.0024, 0.0027, 0.0028, 0.0029, 0.0031, 0.0032, 0.0033,
        0.0033, 0.0033, 0.0033, 0.0033, 0.0033, 0.0033, 0.0033, 0.0033,
        0.0033, 0.0033, 0.0033, 0.0033, 0.0033, 0.0033, 0.0033, 0.0033,
        0.0033, 0.0033, 0.0033, 0.0033, 0.0033, 0.0033, 0.0033, 0.0033,
        0.0033,
    ),
    6: (
        0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
        0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
        0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
        0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
        0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
        0.0,
    ),
}
FORECAST_WEIGHT = 0.0


def choose_quote(book, side, mid, value, size, original):
    best_bid = int(max(book["BUY"]))
    best_ask = int(min(book["SELL"]))
    quotes = range(best_bid + 1, best_ask)
    best_quote = original
    best_score = 0.0
    for price in quotes:
        offset = math.ceil(side * (mid - price))
        curve = EXPECTED_FILL.get(max(-8, offset))
        if curve is None:
            continue
        score = side * (value - price) * curve[size]
        if score > best_score:
            best_score = score
            best_quote = price
    return best_quote


class Trader:
    def __init__(self):
        self.last_mid = {}
        self.closed = ()
        self.kx = []
        self.kp = []

    def _stock_values(self, books, mids, live):
        # Keep a fixed state across closures so past ETF residuals and
        # covariance survive a stock going dark or reopening.
        names = STOCKS + ETFS
        dim = len(names)
        if not self.kx:
            self.kx = [mids[p] for p in STOCKS] + [0.0, 0.0]
            self.kp = [[0.0] * dim for _ in names]
            for i, p in enumerate(names):
                self.kp[i][i] = STOCK_STEP_VAR if p in STOCKS else NOISE_SD[p] ** 2
        transition = [1.0] * len(STOCKS) + [NOISE_PHI[e] for e in ETFS]
        variances = [STOCK_STEP_VAR] * len(STOCKS) + [NOISE_SD[e] ** 2 for e in ETFS]
        self.kx = [value * f for value, f in zip(self.kx, transition)]
        self.kp = [[self.kp[i][j] * transition[i] * transition[j]
                    + (variances[i] if i == j else 0.0)
                    for j in range(dim)] for i in range(dim)]

        # Shared stock moves let an open stock update a closed stock.
        for i, j in ((0, 1), (0, 2), (1, 2)):
            self.kp[i][j] += 0.18 * STOCK_STEP_VAR
            self.kp[j][i] += 0.18 * STOCK_STEP_VAR

        def observe(weights, observed, observation_var):
            cov = [sum(w * x for w, x in zip(weights, row)) for row in self.kp]
            innovation = observed - sum(w * x for w, x in zip(weights, self.kx))
            variance = observation_var + sum(w * c for w, c in zip(weights, cov))
            gain = [c / variance for c in cov]
            self.kx = [x + g * innovation for x, g in zip(self.kx, gain)]
            self.kp = [[self.kp[i][j] - gain[i] * cov[j]
                        for j in range(dim)] for i in range(dim)]

        for i, p in enumerate(STOCKS):
            if live[p]:
                observe([float(i == j) for j in range(dim)], mids[p], 0.0)
        for e in ETFS:
            book = books.get(e, {})
            if book.get("BUY") and book.get("SELL"):
                weights = [ETF_WEIGHTS[e][p] for p in STOCKS]
                weights += [float(e == other) for other in ETFS]
                observe(weights, mids[e], OBS_VAR)

        self.closed = tuple(p for p in STOCKS if not live[p])
        return dict(zip(STOCKS, self.kx))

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
            if p in ETF_WEIGHTS:
                prediction = FORECAST_WEIGHT * NOISE_PHI[p] * (mids[p] - fair[p])
                passive_value = center + prediction
                if bq > 0:
                    bid = choose_quote(book, 1, mids[p], passive_value, bq, bid)
                if sq > 0:
                    ask = choose_quote(book, -1, mids[p], passive_value, sq, ask)
                if bid >= ask:
                    bid = min(math.floor(center - EDGE[p]), int(min(book["SELL"])) - 1)
                    ask = max(math.ceil(center + EDGE[p]), int(max(book["BUY"])) + 1)
            if bq > 0 and bid > 0:
                orders.append(Order(p, bid, bq))
            if sq > 0 and ask > 0:
                orders.append(Order(p, ask, -sq))
        return orders
