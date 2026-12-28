#!/usr/bin/env python3
"""oracle_TRUTH_TRAIL_v1.py (TRT, the JUDGE lane, 6 Oct 2026). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF TRUTH_TRAIL,
written from its card registers/CARD_TRUTH_TRAIL_V1.md (1352e75775aac595: 18 rules, OPEN-T1 to T5 ruled A) and nothing else, never from
the producer. The path of a planted fire is oracle_TRUTH_PATH_v2's reading (every state of the window, the plant read with its own code);
each plan is read here from those states one by one, as the card says it: the arm is the first state at or above +A; the stop the first at
or below -S; a stop at or before the arm closes the plan there (heat first); once armed, the high H is kept from the arm on and the plan
closes at the first later state at or below H - T; else out at W with the last state's value (in force at e + W): OUT_ARMED or OUT. The
fill is the closing state's value (never better); the fixed pairs (take X, stop Y) are TRUTH_NET's: +X or -Y exactly, else the close.
For T3 on a real day, plans_rows() reads the same from oracle_TRUTH_PATH_v2.reading_rows() (numpy scans, exact integers, the high
recomputed from each arm). parse() keeps the plant string beside oracle_TRUTH_PATH_v2's items; answer(P, setting row, at, coin) gives
value, flags, known_at (seconds after e), stale and V-QUOTES."""
from decimal import Decimal
from fractions import Fraction
import oracle_TRUTH_PATH_v2 as OP
US = OP.US; MIN = OP.MIN


def parse(plant):
    P = OP.parse(plant); P['_plant'] = plant
    return P


def word_secs(us):
    return OP.dec(Decimal(us) / Decimal(US))


class Plans:
    """the plans of one path: vals [(us after e, exact value)], the entry's state first"""

    def __init__(self, vals, W):
        self.vals, self.W, self.arm, self.stp, self.cls = vals, W, {}, {}, {}

    def first(self, test):
        return next((i for i in range(1, len(self.vals)) if test(self.vals[i][1])), None)

    def arm_of(self, A):
        if A not in self.arm:
            self.arm[A] = self.first(lambda v: v >= A)                       # card rule 4: at or above +A
        return self.arm[A]

    def stop_of(self, S):
        if S not in self.stp:
            self.stp[S] = self.first(lambda v: v <= -S)                      # card rule 5: at or below -S
        return self.stp[S]

    def close_of(self, A, T):
        if (A, T) not in self.cls:
            a = self.arm_of(A); c = None; H = self.vals[a][1]
            for i in range(a + 1, len(self.vals)):
                v = self.vals[i][1]
                if v > H:
                    H = v                                                    # card rule 6: the high from the arm on
                elif v <= H - T:
                    c = i; break                                             # card rule 6: at or below H - T
            self.cls[A, T] = c
        return self.cls[A, T]

    def trail(self, A, T, S):
        """(net, us after e, exit) of the plan (card rules 4 to 10)"""
        a, s = self.arm_of(A), self.stop_of(S)
        if s is not None and (a is None or s <= a):
            return self.vals[s][1], self.vals[s][0], 'STOP'
        if a is not None:
            c = self.close_of(A, T)
            if c is not None:
                return self.vals[c][1], self.vals[c][0], 'TRAIL'
            return self.vals[-1][1], self.W * MIN, 'OUT_ARMED'
        return self.vals[-1][1], self.W * MIN, 'OUT'

    def pair(self, X, Y):
        t, s = self.arm_of(X), self.stop_of(Y)
        if t is not None and (s is None or t < s):
            return X
        if s is not None:
            return -Y
        return self.vals[-1][1]


def written(PL, s):
    """the value of setting s as the card writes it (rules 9, 10 and 12)"""
    if s['take']:
        return OP.round6(PL.pair(Fraction(s['take']), Fraction(s['stop'])))
    v, t, x = PL.trail(Fraction(s['arm']), Fraction(s['trail']), Fraction(s['stop']))
    return {'net': OP.round6(v), 'secs': word_secs(t), 'exit': x}[s['what']]


_P = {}


def plans(P, F, kind, sign, W):
    key = (P.get('_plant'), F['id'], kind, sign, W)
    if key not in _P:
        e = OP.mmoment(P) + F['t']; R = OP.reading(P, F['id'], W, kind, sign)
        _P[key] = (R['reason'], sorted(R['flags']), None if R['reason'] else Plans([(k - e, OP.value(R, q)) for k, q in R['states']], W))
    return _P[key]


def one(P, s, at, coin, kind):
    F = OP.fire_of(P, coin); e = OP.mmoment(P) + F['t']; W = int(s['window_min']); known = e + W * MIN
    sign = F['side'] if s['entry'] == 'fade' else -F['side']
    if at.startswith('read+') and e + OP.us(at[5:]) < known:
        return 'EMPTY:NOT_YET', [], OP.us(at[5:]) / US, False                # card rule 13
    rsn, fl, PL = plans(P, F, kind, sign, W)
    if rsn:
        return 'EMPTY:' + rsn, [], W * 60.0, rsn == 'FEED_HOLE'              # card rule 2: the reason passes, no flag
    return written(PL, s), fl, W * 60.0, False                               # card rules 13 and 14


def answer(P, s, at='m', coin=None):
    if P['bad']:
        return None
    if OP.refused(P):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    at = at or 'm'
    v, fl, ka, st = one(P, s, at, coin, 'BT')
    return dict(value=v, flags=fl, known_at=ka, stale=st, variants={'V-QUOTES': one(P, s, at, coin, 'QU')[0]})


# ---------------- T3: the plans of a real path (oracle_TRUTH_PATH_v2.reading_rows), numpy scans, exact integers ----------------
def plans_rows(R, W, sets):
    """{setting: value string} of one real path reading R for the settings rows sets of its entry and window, or None when the path is
    empty; a value at or above L when sign x (q - q0) x 100 is at or above (L + fee) x q0 (and so on, card rule 3); the high of a trail is
    recomputed from its own arm (np.maximum.accumulate over the states from the arm on), never shared with the entry's"""
    import numpy as np
    if R['reason']:
        return None
    K, Q, q0, e = R['K'], R['Q'], int(R['q0']), R['e']; d = R['sign'] * (Q.astype(np.int64) - q0); fee = OP.FEE
    val = lambda i: Fraction(int(d[i]) * 100, q0) - fee

    def first(h):
        return 1 + int(np.argmax(h)) if h.any() else None

    arm, stp, hi, cls = {}, {}, {}, {}

    def ge(L):
        if L not in arm:
            c = (L + fee) * q0 / 100; arm[L] = first(d[1:] >= -((-c.numerator) // c.denominator))
        return arm[L]

    def le(L):
        if L not in stp:
            c = (fee - L) * q0 / 100; stp[L] = first(d[1:] <= c.numerator // c.denominator)
        return stp[L]

    def close(A, T):
        if (A, T) not in cls:
            a = ge(A)
            if A not in hi:
                hi[A] = np.maximum.accumulate(d[a:])
            c = T * q0 / 100; h = (hi[A] - d[a:]) >= -((-c.numerator) // c.denominator)
            cls[A, T] = a + int(np.argmax(h)) if h.any() else None
        return cls[A, T]

    out = {}; last = OP.round6(val(len(d) - 1)); outs = word_secs(W * MIN)
    for s in sets:
        if s['take']:
            X, Y = Fraction(s['take']), Fraction(s['stop']); t, p = ge(X), le(Y)
            out[s['setting']] = OP.round6(X) if t is not None and (p is None or t < p) else (OP.round6(-Y) if p is not None else last)
            continue
        A, T, S = Fraction(s['arm']), Fraction(s['trail']), Fraction(s['stop']); a, p = ge(A), le(S)
        if p is not None and (a is None or p <= a):
            r = (OP.round6(val(p)), word_secs(int(K[p]) - e), 'STOP')
        elif a is not None:
            c = close(A, T)
            r = (OP.round6(val(c)), word_secs(int(K[c]) - e), 'TRAIL') if c is not None else (last, outs, 'OUT_ARMED')
        else:
            r = (last, outs, 'OUT')
        out[s['setting']] = r[{'net': 0, 'secs': 1, 'exit': 2}[s['what']]]
    return out
