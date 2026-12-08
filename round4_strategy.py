from datamodel import Order
from math import erf, sqrt, floor, ceil

LIMIT = 80
LIFE = 499

def ncdf(x):
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))

class Trader:
    P = dict(sig=13.0, e_opt=0.0, take=3.0, skew_o=0.07, skew_b=0.05, btc_edge=1,
             V=68, dmax=30, btc_q=20, mode='opt', e_opt0=0, det=25, det_thr=26, hold=3, jump=80, cool=12, pj=0.0, jwin=40, jsize=450, sweep=12, surge=1, skew_o3=0.0, band=0, wm=1.0, take_model=0)

    VQ = (55, 60, 62, 65, 67, 69, 71, 74, 77, 82)

    def __init__(self):
        self.tick = 0
        self.S = None
        self.opts = {}
        self.bpos_prev = 0
        self.bmode = 0   # 0 normal, +1 long-surge, -1 short-surge
        self.bstart = 0
        self.bS0 = None
        self.full = False
        self.cool_until = 0

    @staticmethod
    def levels(book, side):
        d = book.get(side, {}) or {}
        lv = [(p, q) for p, q in d.items() if q > 0]
        lv.sort(reverse=(side == "BUY"))
        return lv

    def run(self, state):
        try:
            return self._run(state)
        except Exception:
            return []

    def choose(self, lv, fv, cap, sign, V, dmax, e):
        # sign=+1 for ask side (lv ascending asks), -1 for bid side (lv descending bids)
        if not lv:
            return None
        best = None; bestv = -1e18
        cands = set()
        for p, q in lv:
            cands.add(p - sign)
        top = lv[0][0]
        for p in cands:
            if sign * (p - top) > dmax:
                continue
            edge = sign * (p - fv)
            if edge < e:
                continue
            ahead = sum(q for (pp, q) in lv if sign * (pp - p) <= 0)
            fill = 0.0
            for vv in self.VQ:
                fill += max(0, min(cap, vv * V / 68.0 - ahead))
            fill /= len(self.VQ)
            v = fill * edge
            if v > bestv:
                bestv = v; best = p
        if best is None:
            # fallback: quote at fair+e beyond book
            p = int(ceil(fv + e)) if sign > 0 else int(floor(fv - e))
            return p
        return best

    def _run(self, state):
        self.tick += 1
        P = self.P
        out = []
        ob = state.orderbook
        pos = state.positions
        bl = self.levels(ob.get("BTC_SPOT", {}), "BUY")
        al = self.levels(ob.get("BTC_SPOT", {}), "SELL")
        if bl and al:
            self.S = (bl[0][0] + al[0][0]) / 2
        S = self.S
        Sp = getattr(self, 'Sprev', None)
        if Sp is None: Sp = S
        self.Sprev = S
        if S is None:
            return out
        self.bpos_prev = pos.get('BTC_SPOT', 0) if not (bl and al) else self.bpos_prev
        if bl and al:
            p = pos.get("BTC_SPOT", 0)
            d = p - self.bpos_prev
            if P['surge'] and self.full and self.bmode == 0 and self.tick > self.cool_until:
                if d <= -P['det_thr']:
                    self.bmode = 1; self.bstart = self.tick; self.bS0 = S
                elif d >= P['det_thr']:
                    self.bmode = -1; self.bstart = self.tick; self.bS0 = S
            if self.bmode != 0:
                moved = self.bmode * (S - self.bS0)
                if moved >= P['jump']:
                    self.bmode = 0; self.cool_until = self.tick + P['cool']
                elif self.tick - self.bstart >= P['hold']:
                    self.bmode = 0
            self.full = False
            if self.bmode == 1:
                if p < LIMIT:
                    out.append(Order("BTC_SPOT", int(S + P['sweep']), LIMIT - p))
            elif self.bmode == -1:
                if p > -LIMIT:
                    out.append(Order("BTC_SPOT", int(S - P['sweep']), -(LIMIT + p)))
            else:
                sk = P['skew_b'] * p
                bid = min(bl[0][0] + 1, int(floor(S - P['btc_edge'] - sk)))
                ask = max(al[0][0] - 1, int(ceil(S + P['btc_edge'] - sk)))
                qb = min(P['btc_q'], LIMIT - p); qa = min(P['btc_q'], LIMIT + p)
                if qb > 0: out.append(Order("BTC_SPOT", bid, qb))
                if qa > 0: out.append(Order("BTC_SPOT", ask, -qa))
                D = P['det']
                db = min(D, LIMIT - p - max(qb, 0)); da = min(D, LIMIT + p - max(qa, 0))
                if D > 0 and len(al) > 1 and len(bl) > 1:
                    pa = al[1][0] - 1 if al[1][0] - al[0][0] >= 2 else al[1][0]
                    pb = bl[1][0] + 1 if bl[0][0] - bl[1][0] >= 2 else bl[1][0]
                    if da > 0: out.append(Order("BTC_SPOT", int(pa), -da))
                    if db > 0: out.append(Order("BTC_SPOT", int(pb), db))
                    self.full = (qa == P['btc_q'] and qb == P['btc_q'] and da == D and db == D)
            self.bpos_prev = p
        for prod in state.products:
            if not prod.startswith("option"):
                continue
            lb = self.levels(ob.get(prod, {}), "BUY")
            la = self.levels(ob.get(prod, {}), "SELL")
            if not lb or not la or la[0][0] <= lb[0][0]:
                continue
            if prod not in self.opts:
                self.opts[prod] = dict(open=self.tick, K=S)
            info = self.opts[prod]
            n = max(1, LIFE - (self.tick - info['open']))
            fv = 100.0 * ncdf((S - info['K']) / (P['sig'] * sqrt(n)))
            fv_model = fv
            if P['wm'] > 0:
                fv_prev = 100.0 * ncdf((Sp - info['K']) / (P['sig'] * sqrt(n + 1)))
                mm = (lb[0][0] + la[0][0]) / 2.0
                fv = (1 - P['wm']) * fv + P['wm'] * (mm + fv - fv_prev)
            if P['pj'] > 0 and n <= P['jwin']:
                fj = 100.0 * ncdf((S + P['jsize'] - info['K']) / (P['sig'] * sqrt(n)))
                fv = fv + P['pj'] * (fj - fv)
            p = pos.get(prod, 0)
            fva = fv - P['skew_o'] * p - P['skew_o3'] * p * p * p / 6400.0
            cap_b = LIMIT - p; cap_s = LIMIT + p
            fvt = (fv_model if P['take_model'] else fv) - P['skew_o'] * p
            for px, q in la:
                if px <= fvt - P['take'] and cap_b > 0:
                    k = min(q, cap_b); out.append(Order(prod, int(px), k)); cap_b -= k
            for px, q in lb:
                if px >= fvt + P['take'] and cap_s > 0:
                    k = min(q, cap_s); out.append(Order(prod, int(px), -k)); cap_s -= k
            if P['mode'] == 'opt':
                ask = self.choose(la, fva, cap_s, +1, P['V'], P['dmax'], P['e_opt'])
                bid = self.choose(lb, fva, cap_b, -1, P['V'], P['dmax'], P['e_opt'])
            else:
                bid = min(lb[0][0] + 1, int(floor(fva - P['e_opt'])))
                ask = max(la[0][0] - 1, int(ceil(fva + P['e_opt'])))
            if P['band'] and p > P['band']: cap_b = 0
            if P['band'] and p < -P['band']: cap_s = 0
            if bid is not None and bid >= 1 and cap_b > 0:
                out.append(Order(prod, int(bid), cap_b))
            if ask is not None and 0 < ask <= 99 and cap_s > 0:
                out.append(Order(prod, int(ask), -cap_s))
        return out
