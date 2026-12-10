from datamodel import Order
from math import erf, sqrt, floor, ceil, exp, log

LIMIT = 80
LIFE = 499

def ncdf(x):
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))

class Trader:
    P = dict(sig=13.0, e_opt=0.0, take=3.0, skew_o=0.07, skew_b=0.05, btc_edge=1,
             V=68, dmax=30, btc_q=20, mode='opt', e_opt0=0, det=25, det_thr=26, hold=3, jump=80, cool=12, pj=0.0, jwin=40, jsize=450, sweep=12, surge=1, skew_o3=0.0, band=0, wm=1.0, take_model=0, qplan=1, kmax=1, pen=0.04, pen_c=30.0, dmul=1.2, ctest=1, ct_max=8, ct_thr=30, btc_tgt=-80, full_min=45, jzone=45, vtake=0, late_n=45, late_pc=80.0, late_pen=0.08, late_caps=(20, 40, 60), hdp=2, ptk=(0.33, 0.67), jw=15, jtgt=40, split_full=1, sdet=1, sthr=45, sk=1, sm=1, salert=1, sjump=150, sdn=65, jq_late=1, otest=1, ot_n=40, ot_thr=-8.0, ot_max=120, ot_prior=0.2, ot_conf=2.94, jl=1, jl_cband=12, jl_hband=8, jl_hn=60, sw_pc=-30.0, sw_late_pc=0.0, rtest=1, rt_n=4, SV=(140, 180, 220, 260, 300))
    HV = {"typ": [-426.26, -415.56, -405.1, -394.88, -384.91, -375.21, -365.78, -356.64, -347.9, -339.49, -331.4, -323.54, -315.86, -308.35, -301.03, -293.84, -286.84, -279.99, -273.02, -266.28, -259.65, -253.06, -246.61, -240.36, -234.28, -228.17, -222.24, -216.34, -210.49, -204.71, -198.89, -193.09, -187.29, -181.61, -176.04, -170.55, -165.13, -159.76, -154.45, -149.18, -144.03, -138.99, -134.11, -129.28, -124.58, -120.04, -115.59, -111.26, -107.05, -102.92, -98.94, -95.17, -91.58, -88.1, -84.66, -81.26, -78.01, -74.91, -71.91, -68.96, -66.14, -63.48, -60.91, -58.32, -55.86, -53.51, -51.23, -49.05, -47.0, -45.02, -43.11, -41.26, -39.44, -37.61, -35.82, -34.09, -32.43, -30.82, -29.15, -27.48, -25.81, -24.22, -22.57, -20.97, -19.47, -17.97, -16.5, -15.09, -13.69, -12.51, -11.24, -10.03, -8.95, -7.97, -7.53, -6.63, -6.18, -5.66, -4.83, -4.02, -3.31, -2.6, -3.62, -3.01, -2.42, -1.88, -1.36, -0.93, -0.5, -0.04, -0.67, -0.36, 0.0, -0.39, -0.17, -3.98, -3.83, -3.88, -5.07, -8.71, -8.44, -8.95, -8.85, -8.84, -10.54, -10.63, -11.31, -11.5, -12.19, -13.04, -14.88, -15.25, -16.13, -17.11, -17.7, -20.1, -20.93, -23.3, -25.67, -27.15, -28.88, -29.7, -30.93, -33.29, -34.27, -35.29, -36.27, -37.31, -38.4, -39.54, -40.77, -42.98, -44.45, -47.24, -49.05, -51.62, -53.14, -54.63, -57.39, -59.01, -63.58], "otm": [-135.88, -127.77, -119.89, -112.38, -105.23, -98.59, -92.27, -86.34, -80.82, -75.66, -70.94, -66.58, -62.5, -58.72, -55.26, -52.17, -49.44, -46.93, -44.65, -42.52, -40.39, -38.5, -36.7, -35.16, -33.76, -32.43, -31.13, -29.83, -28.58, -27.31, -26.03, -24.72, -23.5, -22.23, -20.89, -19.49, -18.05, -16.46, -14.77, -13.13, -11.45, -9.9, -8.51, -7.28, -6.21, -5.22, -4.28, -3.45, -2.74, -2.03, -1.36, -0.86, -0.52, -0.27, -0.07, 0.0, -0.03, -0.1, -0.31, -0.6, -0.97, -1.51, -2.15, -2.86, -3.66, -4.42, -5.18, -6.0, -6.85, -7.78, -8.76, -9.75, -10.82, -11.95, -13.2, -14.47, -15.75, -17.12, -18.52, -19.96, -21.46, -22.96, -24.5, -26.15, -27.86, -29.61, -31.36, -33.12, -34.87, -36.67, -38.51, -40.4, -42.25, -44.15, -46.08, -48.04, -50.03, -52.26, -54.3, -56.36, -58.43, -60.56, -62.71, -64.91, -67.13, -69.73, -71.95, -74.11, -76.26, -78.47, -80.8, -83.05, -85.3, -87.56, -91.52, -93.76, -96.34, -98.73, -100.99, -104.57, -107.19, -109.46, -111.78, -114.13, -116.53, -118.97, -121.44, -123.91, -126.42, -128.96, -131.53, -134.66, -137.29, -139.96, -143.71, -146.92, -150.41, -153.13, -157.28, -160.36, -163.12, -165.89, -168.9, -171.71, -175.33, -178.21, -181.56, -184.5, -187.45, -190.44, -193.78, -197.21, -200.28, -203.79, -207.4, -210.58, -214.38, -217.53, -222.41, -226.8, -230.52], "itm": [-662.27, -655.48, -648.71, -640.98, -634.28, -627.67, -619.66, -613.17, -605.78, -598.5, -592.09, -585.78, -579.52, -573.34, -567.21, -561.05, -554.95, -548.9, -542.88, -536.94, -531.03, -524.97, -518.95, -512.87, -506.82, -500.81, -494.72, -488.64, -482.61, -476.64, -470.78, -464.97, -459.21, -453.5, -447.76, -442.09, -436.39, -430.69, -425.02, -419.35, -413.7, -408.13, -402.6, -397.07, -391.56, -386.12, -380.7, -375.28, -369.9, -364.59, -359.25, -353.95, -348.68, -343.46, -338.29, -333.18, -328.17, -323.22, -318.31, -313.34, -308.44, -303.62, -298.87, -294.14, -289.4, -284.73, -280.11, -275.58, -271.11, -266.65, -262.21, -257.84, -253.4, -249.03, -244.65, -240.33, -236.08, -231.87, -227.69, -223.55, -219.47, -215.38, -211.34, -207.37, -203.46, -199.55, -195.62, -191.66, -187.7, -183.78, -179.9, -176.07, -172.33, -168.6, -164.81, -161.03, -157.28, -153.58, -149.93, -146.35, -142.75, -139.19, -135.72, -132.22, -128.72, -125.26, -121.79, -118.36, -114.99, -111.69, -108.45, -105.27, -102.06, -98.87, -95.69, -92.6, -89.57, -86.6, -83.72, -80.88, -78.11, -75.26, -72.38, -69.52, -66.71, -63.95, -61.28, -58.67, -56.1, -53.54, -51.03, -48.58, -46.17, -44.03, -41.69, -40.13, -37.89, -35.69, -33.99, -33.07, -30.9, -28.68, -26.41, -24.19, -22.5, -20.46, -18.47, -16.58, -14.79, -13.04, -11.36, -9.85, -8.4, -6.99, -5.57, -4.21, -3.03, -1.85, -0.97, -1.15, 0.0]}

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
        self.full_up = False
        self.full_dn = False
        self.cool_until = 0
        self.clear_ok = None if self.P['ctest'] else True
        self.ct_pending = None
        self.ct_yes = 0
        self.ct_no = 0
        self.ct_side = 1
        self.cur_n = LIFE
        self.last_plan = None
        self.liq_mus = (44,50,56,62,68,74,80,86,92,98)
        self.liq_log = [-((m-68)**2)/200.0 for m in self.liq_mus]
        self.liq_obs = 0
        self.imb_grid = (-24,-16,-8,0,8,16,24)
        self.imb_log = [-d*d/128.0 for d in self.imb_grid]
        self.imb_shift = 0
        # Joint estimate of ordinary bot buy shift a and sell shift b (CL-R4-05).
        self.jl_s = tuple(range(-30, 31, 6))
        self.jl_x = tuple(range(26, 111, 6))
        self.jl_c = [(a+b)/2.0 for a in self.jl_s for b in self.jl_s]
        self.jl_h = [(a-b)/2.0 for a in self.jl_s for b in self.jl_s]
        self.jl_ll = [-c*c/200.0 - h*h/128.0 for c, h in zip(self.jl_c, self.jl_h)]
        self.liq_shift = 0
        self.swap = None if self.P['otest'] else False
        self.res_hist = []
        # Engine fill-order test: likelihood over (order, bot buy shift, bot sell shift).
        self.ot_grid = [(o, a, b) for o in (0, 1) for a in (-24, -16, -8, 0, 8, 16, 24) for b in (-24, -16, -8, 0, 8, 16, 24)]
        self.ot_ll = [-(a*a + b*b)/288.0 for (o, a, b) in self.ot_grid]
        self.ot_obs = 0
        self.safe = False
        self.rt_still = 0
        self.rt_prev = None
        self.sflags = {}
        self.son = {}
        self.alert = False

    @staticmethod
    def levels(book, side):
        d = book.get(side, {}) or {}
        lv = [(p, q) for p, q in d.items() if q > 0]
        lv.sort(reverse=(side == "BUY"))
        return lv

    def run(self, state):
        try:
            out = self._run(state)
        except Exception:
            return []
        try:
            if self.P['rtest']:
                self.reject_check(state, out)
            if self.safe:
                out = self.cap_orders(state, out)
        except Exception:
            pass
        return out

    def reject_check(self, state, out):
        # If our option position never moves although we keep sending orders, the engine is rejecting them.
        if self.safe:
            return
        opt = [o for o in out if o.product.startswith('option')]
        prods = sorted(set(o.product for o in opt))
        snap = tuple((pp, int(state.positions.get(pp, 0))) for pp in prods)
        if self.rt_prev is not None:
            prev_snap, had = self.rt_prev
            if had and prev_snap:
                moved = any(int(state.positions.get(pp, 0)) != q for pp, q in prev_snap)
                if moved:
                    self.P = dict(self.P, rtest=0)   # engine fills our orders: stop checking
                    self.rt_prev = None
                    return
                self.rt_still += 1
                if self.rt_still >= self.P['rt_n']:
                    self.safe = True
                    self.clear_ok = None if self.P['ctest'] else True
                    self.ct_yes = 0; self.ct_no = 0; self.ct_pending = None
        self.rt_prev = (snap, bool(opt))

    def cap_orders(self, state, out):
        used = {}
        res = []
        for o in out:
            pos = int(state.positions.get(o.product, 0))
            ub, us = used.get(o.product, (0, 0))
            if o.quantity > 0:
                q = min(int(o.quantity), LIMIT - pos - ub)
                if q > 0:
                    res.append(Order(o.product, o.price, q)); ub += q
            elif o.quantity < 0:
                q = min(-int(o.quantity), LIMIT + pos - us)
                if q > 0:
                    res.append(Order(o.product, o.price, -q)); us += q
            used[o.product] = (ub, us)
        return res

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

    @staticmethod
    def joint_candidates(levels, sign, kmax=2, ptk=()):
        # In transformed coordinates, both sides are ascending.
        # Returns (take qty, take cash*sign, rest price, depth ahead, takes list [(price, qty)]).
        z = [(int(p)*sign, int(q)) for p, q in levels]
        if not z:
            return []
        last = z[-1][0]
        Q, A = 0, 0
        result = []
        for k in range(min(kmax, len(z)) + 1):
            if k:
                price, qty = z[k-1]
                if price >= last or Q + qty > 160:
                    break
                Q += qty
                A += price * qty
            tk = [(p*sign, q) for p, q in z[:k]]
            candidates = list(dict.fromkeys([p-1 for p, _ in z[k:]] + [last-1] + ([z[k-1][0]] if k else [])))
            for r in candidates:
                if r >= last or (k and r < z[k-1][0]) or not 1 <= r*sign <= 99:
                    continue
                depth = sum(q for price, q in z[k:] if price <= r)
                result.append((Q, A*sign, r*sign, depth, tk))
            result.append((Q, A*sign, 0, 999, tk))
            # partial take of the next level (never the last one)
            if ptk and k < len(z) - 1 and k < kmax:
                price, qty = z[k]
                for fr in ptk:
                    x = int(qty * fr)
                    if x <= 0 or x >= qty or Q + x > 160:
                        continue
                    tkx = tk + [(price*sign, x)]
                    for r in dict.fromkeys([p-1 for p, _ in z[k+1:]] + [last-1]):
                        if r >= last or r < price or not 1 <= r*sign <= 99:
                            continue
                        depth = (qty - x) + sum(q for pp, q in z[k+1:] if pp <= r)
                        result.append((Q + x, (A + price*x)*sign, r*sign, depth, tkx))
        return result

    def learn_joint(self, lp, observed):
        """Infer the bots' ordinary buy and sell volume shifts jointly from censored outcomes.
        When neither side is clipped the end position only reveals buy minus sell volume, so a
        separate common-shift estimate is biased whenever the two sides differ."""
        P = self.P
        p0, ar, ad, cap, br, bd = (lp[k] for k in ('p0', 'ar', 'ad', 'acap', 'br', 'bd'))
        bcap = lp.get('bcap', 2*LIMIT)
        X = self.jl_x
        fy = []
        for x in X:
            p1 = p0 - (max(0, min(LIMIT+p0, x-ad, cap)) if ar else 0)
            room = LIMIT - p1
            row = []
            for y in X:
                buy = max(0, min(room, y-bd, bcap)) if br else 0
                z = (p1+buy-observed)/5.0
                row.append(exp(-0.5*z*z))
            fy.append([row[j]+row[j+1]+row[j+2]+row[j+3]+row[j+4] for j in range(len(X)-4)])
        m = len(X) - 4
        ll = self.jl_ll
        # CG-R4-15: discounted challenger and persistent change gate.
        fast = getattr(self, 'jl_fast', ll[:])
        rapid = getattr(self, 'jl_rapid', ll[:])
        # Bayesian change-point challenger. A small reset probability lets
        # a genuinely new regime get weight without needing a long warm-up.
        u = 1.0 / len(ll)
        cp = getattr(self, 'cp_post', [u] * len(ll))
        slow_cp = getattr(self, 'cp_slow', [u] * len(ll))
        pred_new = pred_old = 0.0
        k = 0
        for ia in range(m):
            r0, r1, r2, r3, r4 = fy[ia], fy[ia+1], fy[ia+2], fy[ia+3], fy[ia+4]
            for ib in range(m):
                likelihood = 0.025 + 0.975*(r0[ib]+r1[ib]+r2[ib]+r3[ib]+r4[ib])/25.0
                inc = log(likelihood)
                cp[k] = (.992 * cp[k] + .008 * u) * likelihood
                pred_new += cp[k]
                pred_old += slow_cp[k] * likelihood
                ll[k] += inc
                fast[k] = 0.998*fast[k] + inc
                rapid[k] = 0.99*rapid[k] + inc
                k += 1
        top = max(ll)
        self.jl_ll = [v-top for v in ll]
        ft = max(fast)
        self.jl_fast = [v-ft for v in fast]
        rt = max(rapid)
        self.jl_rapid = [v-rt for v in rapid]
        self.cp_post = [p / pred_new for p in cp]
        self.cp_score = max(0.0, .965 * getattr(self, 'cp_score', 0.0) + log(pred_new / pred_old))
        self.liq_obs += 1
        if self.liq_obs >= 40 and self.liq_obs % 20 == 0:
            w = [exp(v*0.35) for v in self.jl_ll]
            W = sum(w)
            w0, W0 = w, W
            c = sum(wi*ci for wi, ci in zip(w, self.jl_c))/W
            h = sum(wi*hi for wi, hi in zip(w, self.jl_h))/W
            fw = [exp(v*0.35) for v in self.jl_fast]
            F = sum(fw)
            fc = sum(wi*ci for wi, ci in zip(fw, self.jl_c))/F
            fh = sum(wi*hi for wi, hi in zip(fw, self.jl_h))/F
            # Require persistent disagreement, with posterior support for a
            # displacement from the cumulative estimate, not merely from zero.
            mass = sum(wi for wi, ci, hi in zip(fw, self.jl_c, self.jl_h)
                       if abs(ci-c) >= 12 or abs(hi-h) >= 12)/F
            evidence = self.liq_obs >= 400 and mass >= 0.95 and max(abs(fc-c), abs(fh-h)) >= 14
            streak = getattr(self, 'jl_change_streak', 0)
            self.jl_change_streak = min(6, streak+1) if evidence else max(0, streak-1)
            active = getattr(self, 'jl_change_active', False)
            if self.jl_change_streak >= 4:
                active = True
            elif self.jl_change_streak == 0:
                active = False
            self.jl_change_active = active
            # CG-R4-18: rapid challenger for strong directional regime changes only.
            rw = [exp(v*0.35) for v in self.jl_rapid]
            R = sum(rw)
            rh = sum(wi*hi for wi, hi in zip(rw, self.jl_h))/R
            rc = sum(wi*ci for wi, ci in zip(rw, self.jl_c))/R
            direction = 1 if rh > h else -1
            rm = sum(wi for wi, hi in zip(rw, self.jl_h) if direction*(hi-h) >= 16)/R
            strong = self.liq_obs >= 400 and abs(rh-h) >= 20 and abs(rh) >= 12 and rm >= 0.99
            rs = getattr(self, 'jl_rapid_streak', 0)
            self.jl_rapid_streak = min(4, rs+1) if strong else max(0, rs-1)
            ra = getattr(self, 'jl_rapid_active', False)
            if self.jl_rapid_streak >= 3:
                ra = True
            elif self.jl_rapid_streak == 0:
                ra = False
            self.jl_rapid_active = ra
            if active:
                c, h, w, W = fc, fh, fw, F
            if ra:
                c, h, w, W = rc, rh, rw, R
            self.cp_slow = [q / W0 for q in w0]
            cp = self.cp_post
            cc = sum(q*z for q,z in zip(cp,self.jl_c))
            ch = sum(q*z for q,z in zip(cp,self.jl_h))
            dc = 1 if cc > c else -1
            dh = 1 if ch > h else -1
            pc = sum(q for q,z in zip(cp,self.jl_c) if dc*(z-c) >= 6)
            ph = sum(q for q,z in zip(cp,self.jl_h) if dh*(z-h) >= 6)
            evidence = self.liq_obs >= 160 and self.cp_score >= 6 and (
                (abs(cc-c) >= 10 and pc >= .90) or (abs(ch-h) >= 10 and ph >= .90))
            votes = getattr(self, 'cp_votes', 0)
            self.cp_votes = min(3, votes+1) if evidence else max(0, votes-1)
            if self.cp_votes >= 1 and evidence:
                c, h, w, W = cc, ch, cp, 1.0
            self.jl_est = (round(c, 1), round(h, 1))
            # CG-R4-14: allow moderate persistent common shifts only after
            # substantial evidence, using posterior mass outside the nominal band.
            band = P['jl_cband']
            if self.liq_obs >= 1000 and abs(c) >= 6:
                direction = 1 if c > 0 else -1
                confidence = sum(wi for wi, ci in zip(w, self.jl_c) if direction*ci >= 6)/W
                if confidence >= 0.98:
                    band = 6
            self.liq_shift = int(2*floor(c/2+0.5)) if abs(c) >= band else 0
            self.imb_shift = int(2*floor(h/2+0.5)) if self.liq_obs >= P['jl_hn'] and abs(h) >= P['jl_hband'] else 0

    def learn_liquidity(self, lp, observed):
        """Infer persistent ordinary volume from censored net-position outcomes."""
        if self.clear_ok is not True or self.swap is not False or self.safe:
            return
        if self.P['jl']:
            if lp is None or lp.get('late'):
                return
            return self.learn_joint(lp, observed)
        if lp is None or lp.get('late'):
            return
        mus = self.liq_mus
        V = (55, 62, 68, 74, 82)
        p0, ar, ad, cap, br, bd = (lp[k] for k in ('p0','ar','ad','acap','br','bd'))
        for j, m in enumerate(mus):
            delta = m - 68
            likelihood = 0.0
            for v in V:
                sell = max(0, min(LIMIT+p0, v+delta-ad, cap)) if ar else 0
                p1 = p0 - sell
                for w in V:
                    buy = max(0, min(LIMIT-p1, w+delta-bd)) if br else 0
                    z = (p1+buy-observed)/5.0
                    likelihood += exp(-0.5*z*z)
            self.liq_log[j] += log(0.025+0.975*likelihood/25.0)
        # Separate directional imbalance conditional on the common-volume estimate.
        # Positive imbalance means more bot buys (our sells).
        for j, d in enumerate(self.imb_grid):
            likelihood = 0.0
            for v in V:
                sell = max(0, min(LIMIT+p0, v+self.liq_shift+d-ad, cap)) if ar else 0
                p1 = p0-sell
                for w in V:
                    buy = max(0, min(LIMIT-p1, w+self.liq_shift-d-bd)) if br else 0
                    z = (p1+buy-observed)/5.0
                    likelihood += exp(-0.5*z*z)
            self.imb_log[j] += log(0.025+0.975*likelihood/25.0)
        itop = max(self.imb_log)
        self.imb_log = [v-itop for v in self.imb_log]
        top = max(self.liq_log)
        self.liq_log = [v-top for v in self.liq_log]
        self.liq_obs += 1
        if self.liq_obs >= 40 and self.liq_obs % 20 == 0:
            weights = [exp(v*0.35) for v in self.liq_log]
            mu = sum(m*w for m,w in zip(mus, weights))/sum(weights)
            self.liq_shift = int(2*floor((mu-68)/2+0.5)) if abs(mu-68)>=10 else 0
            iw = [exp(v*0.35) for v in self.imb_log]
            imbalance = sum(d*w for d,w in zip(self.imb_grid,iw))/sum(iw)
            self.imb_shift = int(2*floor(imbalance/2+0.5)) if self.liq_obs>=200 and abs(imbalance)>=8 else 0

    def otest_update(self, lp, observed):
        """Decide the engine's bot fill order (buys first or sells first) from our own fills.
        A one-sided bot volume imbalance shifts every outcome, while the fill order only matters
        where a limit clips one side, so both are fitted jointly and the order is read from the
        marginal likelihood."""
        P = self.P
        V = (55, 62, 68, 74, 82)
        p0, ar, ad, cap, br, bd = (lp[k] for k in ('p0', 'ar', 'ad', 'acap', 'br', 'bd'))
        bcap = lp.get('bcap', 2*LIMIT)
        for j, (o, a, b) in enumerate(self.ot_grid):
            lik = 0.0
            if o == 0:
                for v in V:
                    sell = max(0, min(LIMIT+p0, v+a-ad, cap)) if ar else 0
                    p1 = p0 - sell
                    for w in V:
                        buy = max(0, min(LIMIT-p1, w+b-bd, bcap)) if br else 0
                        z = (p1+buy-observed)/5.0
                        lik += exp(-0.5*z*z)
            else:
                for w in V:
                    buy = max(0, min(LIMIT-p0, w+b-bd, bcap)) if br else 0
                    p1 = p0 + buy
                    for v in V:
                        sell = max(0, min(LIMIT+p1, v+a-ad, cap)) if ar else 0
                        z = (p1-sell-observed)/5.0
                        lik += exp(-0.5*z*z)
            self.ot_ll[j] += log(0.025 + 0.975*lik/25.0)
        self.ot_obs += 1
        if self.ot_obs < P['ot_n']:
            return
        top = max(self.ot_ll)
        l0 = sum(exp(v-top) for (o, _, _), v in zip(self.ot_grid, self.ot_ll) if o == 0)
        l1 = sum(exp(v-top) for (o, _, _), v in zip(self.ot_grid, self.ot_ll) if o == 1)
        pr = P['ot_prior']
        llr = log(max(l1, 1e-300)) - log(max(l0, 1e-300)) + log(pr/(1.0-pr))
        self.ot_llr = llr
        if llr > P['ot_conf']:
            self.swap = True
        elif llr < -P['ot_conf']:
            self.swap = False
        elif self.ot_obs >= P['ot_max']:
            self.swap = llr > 0

    def joint_orders(self, prod, la, lb, pos, fv, late=False):
        km = 2 if self.clear_ok is True else 0
        ptk = self.P['ptk'] if km else ()
        asks = [a + (2*LIMIT,) for a in self.joint_candidates(la, 1, km, ptk)]
        if late:
            asks = asks + [a[:5] + (c,) for a in asks if a[2] for c in self.P['late_caps']]
        bids = self.joint_candidates(lb, -1, km, ptk)
        shift = self.liq_shift if self.clear_ok is True and self.swap is False and not self.safe else 0
        imb = self.imb_shift if self.clear_ok is True and self.swap is False and not self.safe else 0
        V = tuple(max(1,v+shift-imb) for v in (55, 62, 68, 74, 82))
        VA = self.P['SV'] if self.son.get(prod) else tuple(max(1,v+shift+imb) for v in (55,62,68,74,82))
        penalty = self.P['late_pen'] if late else self.P['pen']
        pc = self.P['late_pc'] if late else self.P['pen_c']
        swp = self.swap is True
        if swp:
            pc = self.P['sw_late_pc'] if late else self.P['sw_pc']
        hv = None
        if self.P['hdp'] and not late and not swp:
            cls = 'otm' if lb[0][0] < 8 else ('itm' if la[0][0] > 92 else 'typ')
            if self.P['hdp'] == 2 and cls == 'typ':
                hv = None
            else:
                hv = self.HV[cls]
        best = -float('inf')
        pair = None
        safe = bool(getattr(self, 'safe', False))
        for a in asks:
            aq, ac, ar, ad, ak, acap = a
            if ar and ar <= lb[0][0]:
                continue
            for b in bids:
                bq, bc, br, bd, bk = b
                p0 = pos + aq - bq
                if not -LIMIT <= p0 <= LIMIT:
                    continue
                if pos + aq > LIMIT and pos - bq < -LIMIT:
                    continue
                if (ar and br and ar <= br) or (br and br >= la[0][0]):
                    continue
                if safe:
                    # Engines that reject over-limit order sets check each side against the start position.
                    room_b = LIMIT - pos - aq
                    room_s = LIMIT + pos - bq
                    if room_b < 0 or room_s < 0:
                        continue
                    acap_e = min(acap, room_s)
                    bcap_e = room_b
                else:
                    acap_e = acap
                    bcap_e = 2*LIMIT
                value = (aq-bq)*fv-ac+bc
                score = 0.0
                if swp:
                    for w in V:
                        buy = max(0, min(LIMIT-p0, w-bd, bcap_e)) if br else 0
                        buy_gain = buy*(fv-br)
                        p1 = p0+buy
                        for v in VA:
                            sell = max(0, min(LIMIT+p1, v-ad, acap_e)) if ar else 0
                            end = p1-sell
                            score += buy_gain + sell*(ar-fv) - penalty*(end-pc)*(end-pc)/2
                else:
                  for v in VA:
                    sell = max(0, min(LIMIT+p0, v-ad, acap_e))
                    sell_gain = sell*(ar-fv)
                    p1 = p0-sell
                    for w in V:
                        buy = max(0, min(LIMIT-p1, w-bd, bcap_e))
                        end = p1+buy
                        if hv is None:
                            score += sell_gain + buy*(fv-br) - penalty*(end-pc)*(end-pc)/2
                        else:
                            score += sell_gain + buy*(fv-br) + hv[int(end) + LIMIT]
                val = value + score/25
                if val > best:
                    best, pair = val, (a, b, acap_e, bcap_e)
                    exp_end = None
        if pair is None:
            return []
        a, b, acap_e, bcap_e = pair
        # expected end position for the chosen pair (normal bot volumes)
        aq, ac, ar, ad, atk, acap = a; bq, bc, br, bd, btk = b
        p0 = pos + aq - bq; ends = []; sells = []
        if swp:
            for w in V:
                buy = max(0, min(LIMIT-p0, w-bd, bcap_e)) if br else 0
                for v in VA:
                    sell = max(0, min(LIMIT+p0+buy, v-ad, acap_e)) if ar else 0
                    ends.append(p0+buy-sell); sells.append(sell)
        else:
          for v in VA:
            sell = max(0, min(LIMIT+p0, v-ad, acap_e)) if ar else 0
            p1 = p0 - sell
            for w in V:
                buy = max(0, min(LIMIT-p1, w-bd, bcap_e)) if br else 0
                ends.append(p1+buy); sells.append(sell)
        # Surge detection window can start before the late-life planner (sdn >= late_n).
        det = bool(late or getattr(self, 'cur_n', 10**9) <= self.P.get('sdn', 0))
        self.last_plan = dict(late=late, det=det, prod=prod, pos=pos, exp_end=sum(ends)/len(ends), max_end=max(ends), min_end=min(ends), p0=p0, ar=ar, ad=ad, acap=acap_e, br=br, bd=bd, bcap=bcap_e)
        # Enforce intermediate as well as final position capacity by ordering the sweeps.
        buy_orders = [Order(prod, int(px), int(q)) for px,q in a[4]]
        sell_orders = [Order(prod, int(px), -int(q)) for px,q in b[4]]
        orders = buy_orders + sell_orders if pos+a[0] <= LIMIT else sell_orders + buy_orders
        if a[2] and acap_e > 0:
            orders.append(Order(prod, int(a[2]), -int(acap_e)))
        if b[2] and bcap_e > 0:
            orders.append(Order(prod, int(b[2]), int(bcap_e)))
        return orders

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

    def btc_joint_quotes(self, bl, al, p, S, bid, ask, tgt=None):
        """Choose primary passive quotes jointly, retaining the detection ladder."""
        P = self.P
        qb, qa = min(P['btc_q'], LIMIT-p), min(P['btc_q'], LIMIT+p)
        db = min(P['det'], LIMIT-p-qb)
        da = min(P['det'], LIMIT+p-qa)
        pb, pa = bl[1][0]+1, al[1][0]-1
        V = (4, 6, 8, 10, 12)
        def schedule(lv, quotes, sign):
            wall = lv[-1][0]
            qmap = {px:[q,0] for px,q in lv}
            for px,q in quotes:
                if q > 0 and sign*(px-wall) <= 0:
                    qmap.setdefault(px,[0,0])[1] += q
            return sorted(qmap.items(), key=lambda x: sign*x[0])
        def fill(sched, vol, cap, sign):
            f = g = 0
            for px, (market, ours) in sched:
                vol -= min(vol, market)
                q = min(vol, cap-f, ours)
                f += q
                g += q*sign*(px-S)
                vol -= q
                if not vol or f == cap:
                    break
            return f,g
        bs = list(dict.fromkeys((bid, bl[0][0]+1, bl[0][0], pb, bl[2][0]+1)))
        aa = list(dict.fromkeys((ask, al[0][0]-1, al[0][0], pa, al[2][0]-1)))
        best = -float('inf')
        result = (bid,ask)
        bids = [(b,schedule(bl,((b,qb),(pb,db)),-1)) for b in bs]
        for a in aa:
            sa = schedule(al,((a,qa),(pa,da)),1)
            sell_outcomes = [fill(sa,v,LIMIT+p,1) for v in V]
            for b,sb in bids:
                score = 0.0
                for f,g in sell_outcomes:
                    for v in V:
                        h,k = fill(sb,v,LIMIT-p+f,-1)
                        end = p-f+h
                        score += g+k-0.03*(end-(P['btc_tgt'] if tgt is None else tgt))**2
                if score > best:
                    best = score
                    result = (b,a)
        return result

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
        # CG-R4-02: evaluate the existing option-flow alert one tick earlier.
        # The previous plan's realised position is already observable here.
        # Do not mutate flags: the ordinary option loop records the observation once.
        lp0 = self.last_plan
        if P['salert'] and P['sdet'] and lp0 is not None and lp0.get('det', lp0.get('late')) and not getattr(self, 'alert_block', False):
            op0 = lp0['prod']
            if op0 in state.products and op0 in self.opts:
                lb0 = self.levels(ob.get(op0, {}), 'BUY')
                la0 = self.levels(ob.get(op0, {}), 'SELL')
                mi0 = self.minfo(state, op0)
                n0 = LIFE - (self.tick - self.opts[op0]['open'])
                if mi0 is not None and mi0[1] is not None:
                    n0 = mi0[1]
                if lb0 and la0 and la0[0][0] > lb0[0][0] and n0 > 1:
                    flag0 = int(int(pos.get(op0, 0)) - lp0['exp_end'] < -P['sthr'])
                    flags0 = self.sflags.get(op0, []) + [flag0]
                    if sum(flags0[-P['sm']:]) >= P['sk']:
                        self.alert = True
        self.bpos_prev = pos.get('BTC_SPOT', 0) if not (bl and al) else self.bpos_prev
        if bl and al:
            p = pos.get("BTC_SPOT", 0)
            d = p - self.bpos_prev
            fu = self.full_up if P['split_full'] else self.full
            fd = self.full_dn if P['split_full'] else self.full
            if P['surge'] and self.bmode == 0 and self.tick > self.cool_until:
                if d <= -P['det_thr'] and fu:
                    self.bmode = 1; self.bstart = self.tick; self.bS0 = S
                elif d >= P['det_thr'] and fd:
                    self.bmode = -1; self.bstart = self.tick; self.bS0 = S
            # Score a prior detected jump from prices seen since it, once.
            # The resulting vote only affects later jumps, not this event.
            last_event = getattr(self, 'hedge_jump', -100)
            if 1 <= self.tick - last_event <= 8 and getattr(self, 'hedge_voted', -100) != last_event:
                follow = S - self.hedge_anchor
                if abs(follow) >= 130:
                    self.hedge_voted = last_event
                    self.hedge_latest_up = follow >= 130
                    seconds, reversals = getattr(self, 'hedge_votes', (0, 0))
                    self.hedge_votes = (seconds + (follow >= 130), reversals + (follow <= -130))
            if self.alert and Sp is not None and S - Sp >= P['sjump']:
                seconds, reversals = getattr(self, 'hedge_votes', (0, 0))
                self.hedge_go = seconds > reversals and getattr(self, "hedge_latest_up", False)
                self.hedge_jump = self.tick
                self.hedge_anchor = S
                self.hedge_peak = S
                self.hedge_flip = -100
                self.alert = False
                for k in list(self.son):
                    self.son[k] = False
                self.alert_block = True
                self.cool_until = self.tick + P['cool']
                self.bpos_prev = p
            if self.bmode != 0:
                moved = self.bmode * (S - self.bS0)
                if moved >= P['jump']:
                    self.bmode = 0; self.cool_until = self.tick + P['cool']
                elif self.tick - self.bstart >= P['hold']:
                    self.bmode = 0
            self.full = False; self.full_up = False; self.full_dn = False
            since = self.tick - getattr(self, 'hedge_jump', -100)
            hedge_side = 0
            if self.bmode == 0 and 0 <= since <= 8:
                self.hedge_peak = max(self.hedge_peak, S)
                if False and self.hedge_peak - S >= 38 and self.hedge_flip < self.hedge_jump:
                    self.hedge_flip = self.tick
                if False and 0 <= self.tick - self.hedge_flip <= 2:
                    hedge_side = -1
                elif getattr(self, "hedge_go", False) and since <= 4 and self.hedge_peak - S < 38 and self.hedge_flip < self.hedge_jump:
                    hedge_side = 1
            if hedge_side:
                room = LIMIT - p if hedge_side > 0 else LIMIT + p
                ladder = al if hedge_side > 0 else bl
                for px, size in ladder:
                    if room <= 0 or hedge_side * (px - ladder[0][0]) > 12:
                        break
                    q = min(room, size)
                    if q > 0:
                        out.append(Order("BTC_SPOT", int(px), int(hedge_side*q)))
                        room -= q
            elif self.bmode == 1:
                if p < LIMIT:
                    out.append(Order("BTC_SPOT", int(S + P['sweep']), LIMIT - p))
            elif self.bmode == -1:
                if p > -LIMIT:
                    out.append(Order("BTC_SPOT", int(S - P['sweep']), -(LIMIT + p)))
            elif self.alert and not getattr(self, 'alert_block', False):
                bid = bl[0][0] + 1
                qb = LIMIT - p
                if qb > 0:
                    out.append(Order("BTC_SPOT", int(bid), int(qb)))
                self.full = False; self.full_up = False; self.full_dn = False
            else:
                if self.cur_n > P['jzone']:
                    tgt_b = P['btc_tgt']
                elif self.cur_n > P['jw']:
                    tgt_b = 0
                else:
                    tgt_b = P['jtgt']
                # CG-R4-13: after a confirmed alert-associated jump, stop
                # paying for pre-jump long insurance for the remainder of this life.
                # Keep the existing active BTC surge handling and passive quotes.
                if getattr(self, 'alert_block', False) and self.cur_n <= P['jzone']:
                    tgt_b = P['btc_tgt']
                sk = P['skew_b'] * (p - tgt_b)
                bid = min(bl[0][0] + 1, int(floor(S - P['btc_edge'] - sk)))
                ask = max(al[0][0] - 1, int(ceil(S + P['btc_edge'] - sk)))
                late_ok = P.get('jq_late', 0) and not getattr(self, 'alert_block', False)
                if ((self.cur_n > P['jzone'] or late_ok) and self.swap is False and self.clear_ok is True
                        and not self.safe and len(bl) == 3 and len(al) == 3
                        and al[0][0]-bl[0][0] >= 2
                        and al[1][0]-al[0][0] >= 2 and bl[0][0]-bl[1][0] >= 2
                        and al[2][0]-al[1][0] >= 2 and bl[1][0]-bl[2][0] >= 2):
                    bid, ask = self.btc_joint_quotes(bl, al, p, S, bid, ask, tgt=tgt_b)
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
                    self.full_up = (qa == P['btc_q'] and qa + da >= P['full_min'])
                    self.full_dn = (qb == P['btc_q'] and qb + db >= P['full_min'])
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
                self.alert_block = False
                self.alert = False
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
            p = int(pos.get(prod, 0))
            # Jointly choose both aggressive queue-clearing quantities and resting quotes.
            # The visible book and previous spot alone determine every action.
            mm = (lb[0][0] + la[0][0]) / 2.0
            prev_model = 100.0 * ncdf((Sp - info['K']) / (P['sig'] * sqrt(n + 1)))
            fv = mm + self.P['dmul'] * (fv_model - prev_model)
            if self.ct_pending is not None:
                self.ctest_update(prod, p)
            lp = self.last_plan
            self.last_plan = None
            if lp is not None and lp['prod'] == prod:
                self.learn_liquidity(lp, p)
            if self.swap is None and lp is not None and lp['prod'] == prod and not lp.get('late'):
                self.otest_update(lp, p)
            if P['sdet'] and lp is not None and lp['prod'] == prod and lp.get('det', lp.get('late')):
                fl = self.sflags.setdefault(prod, [])
                fl.append(1 if p - lp['exp_end'] < -P['sthr'] else 0)
                if sum(fl[-P['sm']:]) >= P['sk']:
                    self.son[prod] = True
                elif self.son.get(prod) and sum(fl[-3:]) == 0:
                    self.son[prod] = False
            if P['salert'] and P['sdet']:
                if self.son.get(prod) and not getattr(self, 'alert_block', False):
                    self.alert = True
                if n <= 1:
                    self.alert = False
            if self.clear_ok is None:
                side = self.ct_side
                lvls = la if side > 0 else lb
                if len(lvls) >= 3:
                    q12 = lvls[0][1] + lvls[1][1]
                    room = (LIMIT - p) if side > 0 else (LIMIT + p)
                    if 40 <= q12 <= room:
                        r = lvls[2][0] - 1 if side > 0 else lvls[2][0] + 1
                        for px, q in lvls[:2]:
                            out.append(Order(prod, int(px), int(q) * side))
                        if side > 0:
                            out.append(Order(prod, int(max(r, lvls[1][0])), -2 * LIMIT))
                        else:
                            out.append(Order(prod, int(min(r, lvls[1][0])), 2 * LIMIT))
                        self.ct_pending = dict(prod=prod, side=side, p0=p, take=int(q12))
                        self.ct_side = -side
                        continue
            if P['vtake']:
                ra = [[px, q] for px, q in la]; rb = [[px, q] for px, q in lb]
                bought = 0; sold = 0
                for lvl in ra:
                    if lvl[0] <= fv - P['take'] and LIMIT - p - bought > 0:
                        k = min(lvl[1], LIMIT - p - bought)
                        out.append(Order(prod, int(lvl[0]), int(k))); bought += k; lvl[1] -= k
                for lvl in rb:
                    if lvl[0] >= fv + P['take'] and LIMIT + p - bought + sold > 0:
                        k = min(lvl[1], LIMIT + p - bought + sold)
                        out.append(Order(prod, int(lvl[0]), -int(k))); sold += k; lvl[1] -= k
                if bought or sold:
                    la2 = [(px, q) for px, q in ra if q > 0]
                    lb2 = [(px, q) for px, q in rb if q > 0]
                    if la2 and lb2:
                        out.extend(self.joint_orders(prod, la2, lb2, p + bought - sold, fv))
                    continue
            out.extend(self.joint_orders(prod, la, lb, p, fv, late=(n <= P['late_n'])))
        return out
