#!/usr/bin/env python3
"""fifths_fast_v2.py (ARCH, 11 Oct 2026, PAPER F258) = fifths_fast_v1.py 517a5b0fae372dbd with ONE addition, Record(equiv): EDITIONS PROVEN
EQUAL COUNT AS ONE in a window's editions (FIFTHS rule 13's EDITIONS_MIXED): each day's banner edition (its sha16 and ';', as
prod_FIFTHS_v11.L0B.lines reads it) is mapped through equiv before it joins the set; equiv empty (the default): v1 exactly. Only an
edition whose parts are the same rows as the one it maps to (a proof job named in the caller) may be in equiv. v1's text follows.
fifths_fast_v1.py (ARCH, 11 Oct 2026, PAPER F258; for the owner's goal "Both layers done in 15-20 minutes max"): prod_FIFTHS_v11's
record() with THE SAME ANSWERS, faster. Job 11228 measured FIFTHS on 8 Oct: record() is nearly all of its time (D1 151.7 of 160.6 s,
D4 117.2 of 123.4 s, C1 65.5 of 70.0 s), called once per (name, owner) and window (7, 14, 30, 60, 90 days) and each call sorting its
window from nothing. Here, nothing of a rule changes; only the work:
  (1) the windows of one (name, owner) are built on each other: _core calls them in order (7 days, then 14, ...), each the days of the
      one before and more, so the day sums are carried and the sizes sorted once more with only the new days' (np.sort kind='stable':
      the runs already sorted are merged; the same values in the same order, sizes being > 0 or the zeros of n0);
  (2) the runs of the sorted sizes (fifths_rule_v2._runs) are found once per call, not in each of cuts, cuts again, runs, counts and
      type_of; the same formulas (fifths_rule_v2's _grades, num, KS, PARTS, MOSTLY_ZERO, FALLBACK);
  (3) rule 12c's pooled cuts, which record() drops (it puts its own q with FALLBACK), are not computed; each side's own cuts are.
A call whose days are not the last call's and more (or another sums, owner or D0) starts from nothing, as v11's. The returned editions
are a new set each call. Use: F.record = fifths_fast_v1.Record() before F.day() or F._core()."""
from fractions import Fraction
import numpy as np
import fifths_rule_v2 as FR


def _sorted(s, name):
    parts = s[name]
    if not parts:
        return np.zeros(0)
    a = np.sort(np.concatenate(parts), kind='stable')
    s[name] = [a]
    return a


def _positions(a, st, ln):
    n = len(a); g = FR._grades(st, ln, n); out = []
    for k in FR.KS:
        i = np.flatnonzero(g == k)
        out.append(FR.num(a[int(st[i[-1]])]) if len(i) else None)
    return tuple(out)


def _cuts(a, st, ln, min_count, n_none=0, signs=1):
    n = len(a)
    if n == 0 or n < min_count:
        return 'FEW_VALUES'
    if n_none == 0 and signs <= 1 and a[0] == a[n - 1]:
        return 'ONE_VALUE'
    return _positions(a, st, ln)


def _runs_of(st, ln):
    return (int(len(ln)), int(ln.max())) if len(ln) else (0, 0)


def _counts(a, st, ln):
    n = len(a); g = FR._grades(st, ln, n)
    return tuple(int(ln[g == k].sum()) for k in range(1, FR.PARTS + 1))


def _type_of(a, st, ln, n_none, n_neg, n_same):
    n = len(a); rows = n + n_none
    if rows == 0:
        return 'NO_VALUES', 'no'
    signed = 'yes' if n_neg > 0 else 'no'
    d, t = _runs_of(st, ln)
    if n == 0 or (n_none == 0 and d == 1 and n_neg in (0, n)):
        return 'NEVER_CHANGES', signed
    if 0 in _counts(a, st, ln):
        return 'FEW_DISTINCT', signed
    if Fraction(n_none, rows) >= FR.MOSTLY_ZERO:
        return 'MOSTLY_ZERO', signed
    return 'CONTINUOUS', signed


def _side(sizes, min_count):
    if len(sizes) < max(min_count, 1) or sizes[0] == sizes[len(sizes) - 1]:
        return None, FR.FALLBACK
    return FR.positions(sizes), None


class Record:
    """record(sums, days, who_key, D0, mc, mco) of prod_FIFTHS_v11, the same tuple"""

    def __init__(self, equiv=None):  # v2
        self.key, self.s = None, None
        self.equiv = dict(equiv or {})                                                    # v2: the editions proven equal

    def _state(self, sums, days, who_key, D0):
        k = (id(sums), who_key, D0); s = self.s if self.key == k else None
        if s is None or len(days) < len(s['days']) or list(days[:len(s['days'])]) != s['days']:
            s = dict(days=[], nz=[], n0=0, nN=0, ne=0, ka=None, eds=set(), ng=0, ns=0, neg=[], pos=[], acc=[0, 0.0, 0.0, 0.0, 0.0, 0.0])
        for d in days[len(s['days']):]:
            sm = sums[d]; s['eds'].add(self.equiv.get(sm['edition'], sm['edition'])); p = sm['rows'].get(who_key); s['days'].append(d)   # v2
            if p is None:
                continue
            s['nz'].append(p[0]); s['n0'] += p[1]; s['nN'] += p[2]; s['ne'] += p[3]; s['ng'] += p[7]; s['ns'] += p[8]
            s['neg'].append(p[9]); s['pos'].append(p[11])
            acc = s['acc']; s['acc'] = [acc[i] + p[10][i] for i in range(6)]
            ka = s['ka']; s['ka'] = p[4] if ka is None or (p[4] is not None and p[4] > ka) else ka
            late = []
            for kk, z, g, ss in p[5]:
                if kk <= D0:
                    if z == 'N':
                        s['nN'] += 1
                    elif z == 'Z':
                        s['n0'] += 1
                    else:
                        late.append(z)
                        (s['neg'] if g else s['pos']).append(np.array([z], dtype=np.float64))
                    s['ng'] += g; s['ns'] += ss
                    ka = s['ka']; s['ka'] = kk if ka is None or kk > ka else ka
            if late:
                s['nz'].append(np.array(late, dtype=np.float64))
        self.key, self.s = k, s
        return s

    def __call__(self, sums, days, who_key, D0, mc, mco):
        s = self._state(sums, days, who_key, D0)
        nz = _sorted(s, 'nz'); n0 = s['n0']
        if n0:
            a = np.concatenate((np.zeros(n0, dtype=np.float64), nz))
        else:
            a = nz if len(nz) else np.zeros(0)
        nN, ng, ns = s['nN'], s['ng'], s['ns']
        st, ln = FR._runs(a)
        sg = 2 if 0 < ng < len(a) else 1
        q = _cuts(a, st, ln, mc, nN, sg)
        qo = _cuts(a, st, ln, mco, nN, sg) if mco else None
        t = (ng, ns) + _runs_of(st, ln) + _counts(a, st, ln) + _type_of(a, st, ln, nN, ng, ns)
        cs = None
        if sg == 2 and not isinstance(q, str):
            mi = _side(_sorted(s, 'neg'), mc); pl = _side(_sorted(s, 'pos'), mc)
            cs = (q, mi if mi[1] is None else (q, FR.FALLBACK), pl if pl[1] is None else (q, FR.FALLBACK))
        n_, sx, sy, sxx, syy, sxy = s['acc']; lag1 = None
        if n_ >= 2:
            vx, vy = n_ * sxx - sx * sx, n_ * syy - sy * sy
            lag1 = round((n_ * sxy - sx * sy) / (vx * vy) ** 0.5, 4) if vx > 0 and vy > 0 else None
        return q, qo, (len(a), nN, s['ne']), s['ka'], set(s['eds']), t, cs, lag1
