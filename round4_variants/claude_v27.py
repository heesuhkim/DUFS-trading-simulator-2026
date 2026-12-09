from datamodel import Order
from math import erf, sqrt, floor, ceil

LIMIT = 80
LIFE = 499

def ncdf(x):
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))

class Trader:
    P = dict(sig=13.0, e_opt=0.0, take=3.0, skew_o=0.07, skew_b=0.05, btc_edge=1,
             V=68, dmax=30, btc_q=20, mode='opt', e_opt0=0, det=25, det_thr=26, hold=3, jump=80, cool=12, pj=0.0, jwin=40, jsize=450, sweep=12, surge=1, skew_o3=0.0, band=0, wm=1.0, take_model=0, qplan=1, kmax=2, tgt=20, joint=1, lam=0.05, band2=0.0, ctest=1, ct_max=8, ct_thr=30, btc_tgt=-40, full_min=45, jzone=45)

    VQ = (55, 60, 62, 65, 67, 69, 71, 74, 77, 82)
    VQ5 = (57, 63, 68, 72, 79)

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
        self.clear_ok = None if self.P['ctest'] else True
        self.kmax_eff = self.P['kmax']
        self.ct_pending = None
        self.ct_yes = 0
        self.ct_no = 0
        self.ct_side = 1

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

    def plan(self, lv, Pbot, fv, cap_take, cap_rest, sign):
        """Ask-side view: lv ascending [[price, vol]], bot buys up to Pbot.
        Returns (takes [(price, qty)], rest price, expected value)."""
        P = self.P
        best = (None, None, 0.0)
        n = len(lv)
        VQ = self.VQ
        cost = 0.0; took = 0; takes = []
        for k in range(0, n + 1):
            if k > 0:
                px, q = lv[k - 1]
                if px >= Pbot:
                    break
                if took + q > cap_take or k > P['kmax']:
                    break
                cost += q * (px - fv); took += q; takes = takes + [(px, q)]
            lo = lv[k - 1][0] if k > 0 else None
            cands = set()
            for j in range(k, n):
                cands.add(lv[j][0] - 1)
            if lo is not None:
                cands.add(lo)
            cands.add(Pbot - 1)
            for r in cands:
                if r > Pbot - 1 or (lo is not None and r < lo):
                    continue
                edge = r - fv
                if edge < P['e_opt']:
                    continue
                ahead = 0
                for j in range(k, n):
                    if lv[j][0] <= r:
                        ahead += lv[j][1]
                cap = cap_rest + took
                fill = 0.0
                for vv in VQ:
                    f = vv - ahead
                    if f > 0:
                        fill += f if f < cap else cap
                fill /= len(VQ)
                val = fill * edge - cost
                if val > best[2]:
                    best = (list(takes), r, val)
        if best[1] is None:
            return [], None, 0.0
        return best

    def side_cands(self, lv, Pbot, fv, cap_take):
        """Ask-view candidates: (takes, took, cost, r, ahead, edge). lv ascending."""
        P = self.P
        out = [([], 0, 0.0, None, 0, 0.0)]
        n = len(lv)
        cost = 0.0; took = 0; takes = []
        for k in range(0, n + 1):
            if k > 0:
                px, q = lv[k - 1]
                if px >= Pbot or k > self.kmax_eff or took + q > cap_take:
                    break
                cost += q * (px - fv); took += q; takes = takes + [(px, q)]
            lo = lv[k - 1][0] if k > 0 else None
            cands = set(lv[j][0] - 1 for j in range(k, n))
            if lo is not None:
                cands.add(lo)
            cands.add(Pbot - 1)
            for r in cands:
                if r > Pbot - 1 or (lo is not None and r < lo):
                    continue
                edge = r - fv
                if edge < P['e_opt']:
                    continue
                ahead = sum(lv[j][1] for j in range(k, n) if lv[j][0] <= r)
                out.append((list(takes), took, cost, r, ahead, edge))
        return out

    def joint(self, ra, Pa, rb_neg, Pb_neg, fv, pos1):
        P = self.P
        VQ = self.VQ5
        A = self.side_cands(ra, Pa, fv, LIMIT - pos1)
        best = None; bestv = -1e18
        lam = P['lam']; tgt = P['tgt']; band = P['band2']
        for (ta, ba, ca, rA, aA, eA) in A:
            B = self.side_cands(rb_neg, Pb_neg, -fv, LIMIT + pos1 + ba)
            for (tb, sb, cb, rB, aB, eB) in B:
                pt = pos1 + ba - sb
                acc = 0.0
                for vb in VQ:
                    sold = 0
                    if rA is not None:
                        sold = vb - aA
                        if sold < 0: sold = 0
                        if sold > LIMIT + pt: sold = LIMIT + pt
                    pm = pt - sold
                    for vs in VQ:
                        bought = 0
                        if rB is not None:
                            bought = vs - aB
                            if bought < 0: bought = 0
                            if bought > LIMIT - pm: bought = LIMIT - pm
                        pe = pm + bought
                        d = abs(pe - tgt) - band
                        pen = lam * d * d if d > 0 else 0.0
                        acc += sold * eA + bought * eB - pen
                v = acc / (len(VQ) * len(VQ)) - ca - cb
                if v > bestv:
                    bestv = v; best = (ta, rA, tb, rB)
        return best

    def minfo(self, state, prod):
        """(strike, ticks_left or None) from state.market_info when the engine provides it."""
        try:
            mi = getattr(state, 'market_info', None)
            if not mi or prod not in mi:
                return None
            d = mi[prod]
            K = float(d['strike'])
            tl = None
            ts = getattr(state, 'timestamp', None)
            ex = d.get('expiry_timestamp') if hasattr(d, 'get') else None
            if ts is not None and ex is not None:
                tl = int(round((float(ex) - float(ts)) / 100.0))
            return (K, tl)
        except Exception:
            return None

    def ctest_update(self, prod, p):
        """Score last tick's one-sided two-level clearing test from our position change."""
        t = self.ct_pending
        self.ct_pending = None
        if t is None or t['prod'] != prod:
            return
        if t['side'] > 0:
            filled = t['p0'] + t['take'] - p      # units the bot bought from us
        else:
            filled = p - t['p0'] + t['take']      # units the bot sold to us
        # cleared book: the bot fills us for its whole size; otherwise the 2 levels it still sees come first
        if filled >= self.P['ct_thr']:
            self.ct_yes += 1
        else:
            self.ct_no += 1
        if self.ct_yes >= 3 and self.ct_yes >= self.ct_no + 2:
            self.clear_ok = True
        elif self.ct_no >= 3 and self.ct_no >= self.ct_yes + 2:
            self.clear_ok = False
        elif self.ct_yes + self.ct_no >= self.P['ct_max']:
            self.clear_ok = self.ct_yes > self.ct_no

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
                tgt_b = P['btc_tgt'] if getattr(self, 'cur_n', 0) > P['jzone'] else 0
                sk = P['skew_b'] * (p - tgt_b)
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
                    self.full = (qa == P['btc_q'] and qb == P['btc_q'] and qa + da >= P['full_min'] and qb + db >= P['full_min'])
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
            mi = self.minfo(state, prod)
            if mi is not None:
                info['K'] = mi[0]
                if mi[1] is not None:
                    if mi[1] <= 0:
                        continue
                    n = max(1, mi[1])
            self.cur_n = n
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
            fva = fv - P['skew_o'] * (p - P['tgt'])
            # remaining book after value takes
            ra = [[px, q] for px, q in la]
            rb = [[px, q] for px, q in lb]
            Pa = la[-1][0]
            Pb = lb[-1][0]
            bought = 0; sold = 0
            for lvl in ra:
                if lvl[0] <= fva - P['take'] and LIMIT - p - bought > 0:
                    k = min(lvl[1], LIMIT - p - bought)
                    out.append(Order(prod, int(lvl[0]), k)); bought += k; lvl[1] -= k
            for lvl in rb:
                if lvl[0] >= fva + P['take'] and LIMIT + p - bought + sold > 0:
                    k = min(lvl[1], LIMIT + p - bought + sold)
                    out.append(Order(prod, int(lvl[0]), -k)); sold += k; lvl[1] -= k
            ra = [l for l in ra if l[1] > 0]
            rb = [l for l in rb if l[1] > 0]
            pos1 = p + bought - sold
            if self.ct_pending is not None:
                self.ctest_update(prod, p)
            if self.clear_ok is None:
                # one-sided test: take the first two levels on one side, rest just inside level 3,
                # nothing on the other side. If our takes clear the queue the bot fills us for its
                # whole size; if not, it fills the two market levels first and us only for the excess.
                side = self.ct_side
                lvls = ra if side > 0 else rb
                if len(lvls) >= 3:
                    q12 = lvls[0][1] + lvls[1][1]
                    room = (LIMIT - pos1) if side > 0 else (LIMIT + pos1)
                    if 40 <= q12 <= room:
                        r = lvls[2][0] - 1 if side > 0 else lvls[2][0] + 1
                        for px, q in lvls[:2]:
                            out.append(Order(prod, int(px), int(q) * side))
                        if side > 0:
                            out.append(Order(prod, int(max(r, lvls[1][0])), -2 * LIMIT))
                        else:
                            out.append(Order(prod, int(min(r, lvls[1][0])), 2 * LIMIT))
                        self.ct_pending = dict(prod=prod, side=side, p0=pos1, take=int(q12))
                        self.ct_side = -side
                        continue
            self.kmax_eff = P['kmax'] if self.clear_ok is True else 0
            if P['joint']:
                ta, rA, tb, rB = self.joint(ra, Pa, [[-x, q] for x, q in rb], -Pb, fv, pos1)
                for px, k in ta:
                    out.append(Order(prod, int(px), k))
                for px, k in tb:
                    out.append(Order(prod, int(-px), -k))
                if rA is not None and 0 < rA <= 99:
                    out.append(Order(prod, int(rA), -2 * LIMIT))
                if rB is not None and 0 < -rB <= 99:
                    out.append(Order(prod, int(-rB), 2 * LIMIT))
            elif P['qplan']:
                # ask side: bot buys V at up to Pa. plan = (takes from ra, rest price)
                pa_t, pa_r, va = self.plan(ra, Pa, fva, LIMIT - pos1, LIMIT + pos1, +1)
                for px, k in pa_t:
                    out.append(Order(prod, int(px), k)); pos1 += k
                pb_t, pb_r, vb = self.plan([[-x, q] for x, q in rb], -Pb, -fva, LIMIT + pos1, LIMIT - pos1, +1)
                for px, k in pb_t:
                    out.append(Order(prod, int(-px), -k)); pos1 -= k
                if pa_r is not None and 0 < pa_r <= 99:
                    out.append(Order(prod, int(pa_r), -2 * LIMIT))
                if pb_r is not None and 0 < -pb_r <= 99:
                    out.append(Order(prod, int(-pb_r), 2 * LIMIT))
            else:
                cap_b = LIMIT - pos1; cap_s = LIMIT + pos1
                ask = self.choose(ra or la, fva, cap_s, +1, P['V'], P['dmax'], P['e_opt'])
                bid = self.choose(rb or lb, fva, cap_b, -1, P['V'], P['dmax'], P['e_opt'])
                if bid is not None and bid >= 1 and cap_b > 0:
                    out.append(Order(prod, int(bid), cap_b))
                if ask is not None and 0 < ask <= 99 and cap_s > 0:
                    out.append(Order(prod, int(ask), -cap_s))
        return out
