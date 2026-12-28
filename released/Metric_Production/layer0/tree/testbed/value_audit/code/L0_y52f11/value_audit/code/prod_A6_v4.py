"""prod_A6_v4.py (LAYERS, 11 Oct 2026, PAPER F258; S1, layer 0's speed; for ARCH's and E1R's review). EDITION 4 = prod_A6_v3.py
5163a44563bc5f15 with ONE change, THE LADDER'S SPEED (made by make_prod_A6_v4.py): job 11138's profile (8 Oct, 81 coins) gave A6's chain
most of its time in Side.window (12.8 million calls), sorted() (19.5 million: every window, cross and reconcile sorted the ladder again),
cross, reconcile, price_of (1.31 billion calls) and the prune's list; COIN_C1B runs the same chain through A6's own functions. Edition 4
keeps each side's bins in ascending order in three lists (bins, units, prices), computes each bin's price once (the same G ** b), and
finds the crossed bins, a window's bins and a print's nearby bins by bisect; every sum adds the same numbers in the same order from 0.0
and every unit is changed by the same operation, so every float is edition 3's (test_side_v4.py: both editions side by side, every
minute's reading and ladder the same to the bit). If a price ever broke the order of the bins (G ** b grows with b), that side scans
every bin as edition 3 did. The rules, their lines and every other function are edition 3's, byte for byte. EDITION 3'S TEXT FOLLOWS.
prod_A6_v3.py (E1R for the JUDGE, 7 Oct 2026, board spR; FOR E1R 12:31:06Z (2), SPEED). PAPER F258. EDITION 3 = prod_A6_v1.py
16bd067192e6707a (every rule line, written out here, no A6 edition imported) with ONLY two rules added (card registers/CARD_A6_V4.md):
  r18 (prod_A6_v2.py's, DB2 5 Oct 2026, unchanged): E2's S02 rows of D-14 to D come from E2's built parts when they are given and pass
      18a (the banner names producer E2 and prod_E2_v1.py, the text's sha16 is the text_sha16 of the manifest part beside it, else
      PartError), restored exactly (18b: value Decimal, as_of and known_at int, stale True for '1', the empty reason or None, the flags);
      a day without a part is computed as in edition 1; the manifest names the parts read (18c). run_day(D, packs, workers, e2_0 .. e2_14).
  r19 in coin_job, after each day dd of a coin's chain, its readers' cached packs of the days before dd are dropped (day dd reads dd-1
      and dd only): one worker holds two days of packs, not sixteen (21 Jul r7: the largest worker 7,239 MB; job 8968, BTC: 4,769 -> 2,520
      MB, the same 1,440 minutes and sources).
The same inputs give the same rows: no clock, no randomness, no file written. EDITION 1'S TEXT FOLLOWS.
prod_A6_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A6 liq_ladder, written from its card
registers/CARD_A6_V3.md (17 rules) and its settings registers/SETTINGS_A6_V1.tsv (49 settings), nothing else: per coin, two ladders (long
below the price, short above) of the open interest placed at the liquidation level of four leverage bands when it is opened, taken off by
liquidation prints, by the price crossing a level, and pro rata when the open interest falls; read at each minute end as the units within
1, 2, 3 and 5 percent of the price, in dollars and as a share of the open interest, with the placed share and the minute's diagnostics; for
the market, sums and medians over the roster coins. BUILT ON E2: the open interest is E2's S02 (prod_E2_v1.day() rows, passed as e2= or
computed); the trades through prod_reader_trades_v1.py, the liquidations through prod_reader_liquidations_v7.py; stamps through
prod_stamper_v2.py. No clock, no randomness, no file written: the same inputs give the same rows.
  day(D)            every setting at each of the 1,440 minute ends of D, per coin (S01 to S24) and for the market (S25 to S49), with
                    <market setting>.coverage beside
  at(e_us, coin)    every setting at the last full minute end before e (rule 15)
Both return ({name: [row]} or {name: row}, the source manifest text); a row is (coin or MARKET, as_of_us, value or None, known_at_us,
stale, empty_reason, flags); values: dollars int, shares Decimal (4 decimals), units Decimal (6 decimals), counts int. Every rule is one
line marked '# M:r<n>_<name>'. day(D, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, e2=None, warmup=14): e2 maps a
day to E2's day() output {name: rows} for the chain's days D - warmup to D (computed when None); packs a root under which each reader keeps
its own folder."""
import csv, datetime, hashlib, math, os, sys
from bisect import bisect_left, bisect_right                                              # edition 4
from decimal import Decimal, ROUND_HALF_UP
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_E2_v1 as E2P
import prod_reader_trades_v1 as RT
import prod_reader_liquidations_v7 as RL
import prod_stamper_v2 as ST
US, MIN = 1_000_000, 60_000_000; DAYUS = 86400 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_A6_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
BANDS = (10, 20, 50, 100); WL = 0.25                                                     # M:r8_bands_and_share_OPEN_O1_O2
G = 1.0005; LNG = math.log(G)                                                            # M:r4_grid_5bp
TOL = 0.01                                                                               # M:r6_tol_1pct
WINDOWS = (1, 2, 3, 5)                                                                   # M:r10_windows
PRUNE = 1e-12                                                                            # M:r9_prune
WARMUP = 14                                                                              # M:r14_warmup_14_days
STALE_S = E2P.STALE_S['B']
PRODUCER = [os.path.abspath(__file__), SETTINGS, RT.THIS, RL.THIS, os.path.abspath(ST.__file__)] + list(E2P.PRODUCER)
CHECKSUM = (E2P.RB.ChecksumError, E2P.RH.ChecksumError, RT.ChecksumError, RL.ChecksumError)
COIN_SET = [s for s in SET if s['scope'] == 'coin']; MKT_SET = [s for s in SET if s['scope'] == 'market']


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def d0_us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def day_of_us(t):
    return datetime.datetime.fromtimestamp(t // US, datetime.timezone.utc).strftime('%Y%m%d')


def bin_of(x):
    return math.floor(math.log(x) / LNG)                                                  # M:r4_bin


def price_of(b):
    return G ** b                                                                         # M:r4_bin_price_lower_edge


def usd(x):
    return int(Decimal(x).quantize(Decimal(1), rounding=ROUND_HALF_UP))                   # M:out_dollars_half_up


def dq(x, nd):
    return Decimal(x).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP).normalize()   # M:out_share_4_units_6


def trade_minutes(TR, D):
    """rule 1 for the 1,440 minute ends of D from the good trades of D-1 and D: arrays p, lo, hi (nan when none), n, ka (the latest arrival
    of the minute's trades), and the carried trade (price, arrival; nan and -1 when none) of each minute end"""
    d0 = d0_us(D); parts = []
    for di, dd in enumerate((shift(D, -1), D)):
        pk = TR.pack(dd)
        if len(pk['t']):
            g = ~pk['bad']; sc = 10 ** int(pk['meta']['pp'])
            parts.append((pk['t'][g], pk['arr'][g], pk['px'][g] / sc, np.full(int(g.sum()), di, np.int64), pk['line'][g].astype(np.int64)))
    P = d0 + np.arange(1440, dtype=np.int64) * MIN
    out = dict(p=np.full(1440, np.nan), lo=np.full(1440, np.nan), hi=np.full(1440, np.nan), n=np.zeros(1440, np.int64),
               ka=np.full(1440, -1, np.int64), cp=np.full(1440, np.nan), ca=np.full(1440, -1, np.int64))
    if not parts:
        return out
    t, a, px, di, ln = (np.concatenate([x[k] for x in parts]) for k in range(5))
    o = np.lexsort((ln, di, t)); t, a, px, di, ln = t[o], a[o], px[o], di[o], ln[o]          # M:r1_order_stamp_then_file
    k = -((d0 - t) // MIN)                                                                # the minute end at or after the stamp: P - 60 s < t <= P
    ok = (k >= 0) & (k < 1440) & (a <= d0 + k * MIN)                                      # M:r1_stamped_in_the_minute_received_by_its_end
    if ok.any():
        kk, pp, aa = k[ok], px[ok], a[ok]
        starts = np.r_[0, np.flatnonzero(np.diff(kk)) + 1]; ends = np.r_[starts[1:], len(kk)]; ks = kk[starts]
        out['p'][ks] = pp[ends - 1]                                                       # M:r1_p_the_last_trade
        out['lo'][ks] = np.minimum.reduceat(pp, starts); out['hi'][ks] = np.maximum.reduceat(pp, starts)   # M:r1_lo_hi
        out['n'][ks] = ends - starts; out['ka'][ks] = np.maximum.reduceat(aa, starts)
    rank = np.arange(len(t)); oa = np.argsort(a, kind='stable')
    best = np.maximum.accumulate(rank[oa])                                                # the latest stamp received so far
    j = np.searchsorted(a[oa], P, 'right') - 1
    has = j >= 0; bi = best[np.where(has, j, 0)]
    keep = has & (t[bi] <= P)
    out['cp'] = np.where(keep, px[bi], np.nan); out['ca'] = np.where(keep, a[bi], -1)     # M:r1_carried_last_trade_received
    return out


def print_minutes(LQ, D):
    """rule 2 for the minute ends of D: {k: (good prints [(side, q, a, arrival)] in order, a bad row, a repeated row, latest arrival)}"""
    d0 = d0_us(D); rows = []
    for dd in (shift(D, -1), D):
        pk = LQ.liquidations(dd)
        for i in range(len(pk['t'])):
            if int(pk['q'][i]) != 0:
                continue                                                                  # M:r2_usdt_contract_only
            rows.append((int(pk['t'][i]), dd, int(pk['line'][i]), int(pk['arr'][i]), int(pk['side'][i]), bool(pk['bad'][i]), bool(pk['dup'][i]),
                         str(pk['px'][i]), str(pk['am'][i])))
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    out = {}
    for t, dd, ln, a, sd, bad, dup, px, am in rows:
        k = -((d0 - t) // MIN)
        if not (0 <= k < 1440) or a > d0 + k * MIN:
            continue                                                                      # M:r2_stamped_in_the_minute_received_by_its_end
        g, b, du, ka = out.get(k, ([], False, False, -1))
        if bad:
            b = True                                                                      # M:r2_bad_row_bad_input
        else:
            g = g + [('L' if sd == 1 else 'S', float(Decimal(px)), float(Decimal(am)), a)]
        out[k] = (g, b, du or dup, max(ka, a))
    return out


_PC = {}                                                                                  # edition 4: price_of(b) of every bin seen, once


def _price(b):
    """edition 4: price_of(b), the same float (G ** b), computed once per bin"""
    v = _PC.get(b)
    if v is None:
        v = _PC[b] = G ** b
    return v


class Side:
    """one side's ladder (bin -> units) and unplaced count. EDITION 4: the bins kept in ascending order (ks) with their units (vs) and
    their prices (ps) in three lists, so no step sorts the ladder or computes a price twice; every sum adds the same numbers in the same
    order as edition 3 (ascending bins, from 0.0), every unit is changed by the same operation, so every result is the same float. The
    crossed bins and the bins near a print are found by bisect on the prices, valid while the prices grow with the bins (G ** b does);
    a bin whose price would break that order turns the side to plain scans for good (mono False): the same predicates on every bin."""

    def __init__(self, oi, sign):
        self.ks, self.vs, self.ps, self.u, self.sign, self.mono = [], [], [], oi, sign, True   # M:r5_cold_start_all_unplaced

    @property
    def b(self):
        """edition 3's ladder as a dict (bin -> units), made on demand"""
        return dict(zip(self.ks, self.vs))

    def snap(self):
        """edition 4: the side as of the last minute, for take(): (units, prices, mono)"""
        return self.vs[:], self.ps[:], self.mono

    def _put(self, b, x):
        """edition 3's self.b[b] = self.b.get(b, 0.0) + x"""
        ks = self.ks; i = bisect_left(ks, b)
        if i < len(ks) and ks[i] == b:
            self.vs[i] = self.vs[i] + x
            return
        pb = _price(b)
        if self.mono and ((i > 0 and not self.ps[i - 1] < pb) or (i < len(ks) and not pb < self.ps[i])):
            self.mono = False
        ks.insert(i, b); self.vs.insert(i, 0.0 + x); self.ps.insert(i, pb)

    def _drop(self, idx):
        """the bins at the positions idx (ascending) leave the ladder"""
        if not idx:
            return
        if idx[-1] - idx[0] + 1 == len(idx):
            del self.ks[idx[0]:idx[-1] + 1]; del self.vs[idx[0]:idx[-1] + 1]; del self.ps[idx[0]:idx[-1] + 1]
            return
        gone = set(idx)
        self.ks = [x for j, x in enumerate(self.ks) if j not in gone]
        self.vs = [x for j, x in enumerate(self.vs) if j not in gone]
        self.ps = [x for j, x in enumerate(self.ps) if j not in gone]

    def take(self, q, a, before):
        """rule 6 for one print: (matched, level reached); before = snap() as of the last minute"""
        bv, bp, bmono = before
        if bmono and q == q:
            if self.sign < 0:
                lr = any(u > 0 for u in bv[bisect_left(bp, q):])                          # M:r6_level_reached_as_of_the_last_minute
            else:
                lr = any(u > 0 for u in bv[:bisect_right(bp, q)])
        else:
            lr = any(u > 0 and (x >= q if self.sign < 0 else x <= q) for u, x in zip(bv, bp))
        vs, ps = self.vs, self.ps
        if self.mono and q == q and q > 0 and q != float('inf'):
            rng = range(bisect_left(ps, q * 0.98), bisect_right(ps, q * 1.02))            # holds every bin within TOL (1 percent) of q
        else:
            rng = range(len(vs))
        ks = self.ks
        cand = sorted((j for j in rng if vs[j] > 0 and abs(ps[j] / q - 1) <= TOL), key=lambda j: (abs(ps[j] - q), ks[j]))   # M:r6_within_tol_nearest_first
        rem = a
        for j in cand:
            t = min(vs[j], rem); vs[j] -= t; rem -= t
            if rem <= 0:
                break
        if rem > 0:
            t = min(self.u, rem); self.u -= t                                             # M:r6_then_the_unplaced
        return bool(cand), lr

    def cross(self, lo, hi):
        ps = self.ps
        if self.mono and lo == lo and hi == hi:
            sel = list(range(bisect_left(ps, lo), len(ps))) if self.sign < 0 else list(range(0, bisect_right(ps, hi)))
        else:
            sel = [j for j, x in enumerate(ps) if (self.sign < 0 and x >= lo) or (self.sign > 0 and x <= hi)]
        gone = 0.0
        vs = self.vs
        for j in sel:
            gone += vs[j]                                                                  # M:r7_crossed_by_the_price
        self._drop(sel)
        return gone

    def reconcile(self, oi, p):
        tot = 0.0
        for v in self.vs:
            tot += v
        tot += self.u                                                                     # M:r8_total_in_bin_order
        add = 0.0
        if tot < oi:
            add = oi - tot
            for L in BANDS:
                b = bin_of(p * (1 + self.sign / L)); self._put(b, add * WL)               # M:r8_place_at_each_band_level
        elif tot > oi:
            f = oi / tot
            self.vs = [v * f for v in self.vs]
            self.u = self.u * f                                                           # M:r8_pro_rata
        thr = PRUNE * oi
        if self.vs:
            m = min(self.vs)
            if m < thr or m != m:
                self._drop([j for j, v in enumerate(self.vs) if v < thr])                 # M:r9_prune
        return add

    def window(self, lo_b, hi_b):
        vs = self.vs; u = 0.0
        for j in range(bisect_left(self.ks, lo_b), bisect_right(self.ks, hi_b)):
            u += vs[j]
        return u


def step_read(S, oi, p, lo, hi, prints):
    """rules 6 to 11 on the state S = {'L': Side, 'S': Side}: the minute's reading dict"""
    before = {s: S[s].snap() for s in 'LS'} if prints else None; d = dict(pl=0, ps=0, mt=0, lr=0)
    for side, q, a, arr in prints:
        m_, l_ = S[side].take(q, a, before[side]); d['pl' if side == 'L' else 'ps'] += 1; d['mt'] += m_; d['lr'] += l_   # M:r11_print_counts
    d['cl'] = S['L'].cross(lo, hi); d['cs'] = S['S'].cross(lo, hi)
    d['add'] = S['L'].reconcile(oi, p) + S['S'].reconcile(oi, p)                          # M:r8_added_both_sides
    bp = bin_of(p); w = {}
    for x in WINDOWS:
        w[('L', x)] = S['L'].window(bin_of(p * (1 - x / 100)), bp - 1)                    # M:r10_long_window_edge_in_price_out
        w[('S', x)] = S['S'].window(bp + 1, bin_of(p * (1 + x / 100)))                    # M:r10_short_window
    ps = None if oi == 0 else 1 - (S['L'].u + S['S'].u) / (2 * oi)                        # M:r10_placed_share
    return dict(w=w, ps=ps, dg=d)


def coin_job(job):
    """one coin's chain from 00:00 of the first day to the last minute asked: {P: minute dict} for the minutes of D up to upto"""
    coin, sym, D, days, s02, store, packs, expected, upto = job
    pk = lambda sub: os.path.join(packs, sub) if packs else None
    TR = RT.TradesReader(coin, store=store or RT.STORE, symbol=sym, packs=pk('trades_v1'), expected=expected)
    LQ = RL.LiqReader(coin, store=store or RL.STORE, symbol=sym, packs=pk('reader_v7'), expected=expected)
    S = None; out = {}
    for dd in days:
        d0 = d0_us(dd); tm = trade_minutes(TR, dd); pm = print_minutes(LQ, dd)
        for k in range(1440):
            P = d0 + k * MIN
            if P > upto:
                break
            row = s02.get(P); r = dict(reason=None, stale=False, dup=False, ka=P)
            g, bad, pdup, pka = pm.get(k, ([], False, False, -1))
            if row is None or row[2] is None:
                rs = row[5] if row is not None else 'NO_ROSTER'
                r.update(reason=rs, stale=(row is not None and bool(row[4])))             # M:r3_oi_empty_no_step
            else:
                if tm['n'][k]:
                    p, lo, hi, tka = float(tm['p'][k]), float(tm['lo'][k]), float(tm['hi'][k]), int(tm['ka'][k])
                elif tm['ca'][k] >= 0:
                    p = lo = hi = float(tm['cp'][k]); tka = int(tm['ca'][k])              # M:r1_no_trade_price_carried
                else:
                    p = None
                if p is None:
                    r['reason'] = 'NO_PRICE'                                              # M:r1_no_price_no_step
                else:
                    oi = float(row[2])
                    if S is None:
                        S = {'L': Side(oi, -1), 'S': Side(oi, 1)}
                    r.update(step_read(S, oi, p, lo, hi, g)); r.update(p=p, oi=oi, dup=bool(row[6]) or pdup,
                                                                      ka=max(x for x in (row[3], tka, pka) if x is not None and x >= 0))   # M:known_at_latest_input
                    if bad:
                        r['reason'] = 'BAD_INPUT'                                         # M:r2_bad_print_bad_input
            if dd == D:
                out[P] = r
        for rd in (TR, LQ):                                                               # M:r19_passed_days_leave_the_caches
            for k in [k for k in rd._pk if k < dd]:
                del rd._pk[k]
    return coin, out, dict(list(TR.sources.items()) + list(LQ.sources.items()))


def coin_value(s, r):
    """(value, reason, flags) of a coin setting from a minute dict (rules 10, 11, 13)"""
    if r['reason']:
        return None, r['reason'], ''
    n = int(s['setting'][1:]); fl = 'DUPLICATE_ROW:%s' if r['dup'] else ''
    if n <= 16:
        u = r['w'][('L' if s['side'] == 'long' else 'S', int(s['distance_pct']))]
        if s['unit'] == 'usd':
            return usd(u * r['p']), None, fl
        return (None, 'ZERO_BASE', '') if r['oi'] == 0 else (dq(u / r['oi'], 4), None, fl)   # M:r10_share_zero_base
    if n == 17:
        return (None, 'ZERO_BASE', '') if r['ps'] is None else (dq(r['ps'], 4), None, fl)
    k = {18: 'pl', 19: 'ps', 20: 'mt', 21: 'lr', 22: 'cl', 23: 'cs', 24: 'add'}[n]; x = r['dg'][k]
    return (int(x) if n <= 21 else dq(x, 6)), None, fl


def market_row(s, P, res):
    """rule 12: (value row, coverage row) of a market setting at P; res = [(coin, minute dict)] in roster order"""
    n = int(s['setting'][1:]) - 25
    side, x, agg = (None, None, 'placed') if n == 24 else (('L' if n < 12 else 'S'), WINDOWS[(n % 12) // 3], ('usd_sum', 'usd_median', 'share_median')[n % 3])
    vals, kas, left, fl = [], [], {}, []
    for c, r in res:
        if r['reason']:
            left[c] = r['reason']; continue
        v = r['ps'] if agg == 'placed' else (r['w'][(side, x)] * r['p'] if agg != 'share_median' else (None if r['oi'] == 0 else r['w'][(side, x)] / r['oi']))
        if v is None:
            left[c] = 'ZERO_BASE'; continue
        vals.append(v); kas.append(r['ka'])
        if r['dup']:
            fl.append('DUPLICATE_ROW:%s' % c)
    if not vals:
        rs = set(left.values()); common = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'     # M:r12_common_reason
        return ('MARKET', P, None, P, bool(left) and all(v == 'STALE_VALUE' for v in left.values()), common, ''), ('MARKET', P, 0, P, False, None, '')
    fl += ['BAD_INPUT:%s' % c for c, v in left.items() if v == 'BAD_INPUT']             # M:r13_market_flags
    if agg == 'usd_sum':
        t = 0.0
        for v in vals:
            t += v
        v = usd(t)                                                                        # M:r12_sum_rounded_once
    else:
        sv = sorted(vals); m = len(sv); md = sv[m // 2] if m % 2 else (sv[m // 2 - 1] + sv[m // 2]) / 2   # M:r12_median
        v = usd(md) if agg == 'usd_median' else dq(md, 4)
    return ('MARKET', P, v, max(kas), False, None, ','.join(sorted(fl))), ('MARKET', P, len(vals), P, False, None, '')


def _run(D, upto, store, hl_store, packs, forensics, workers, expected, e2, warmup):
    days = [shift(D, -k) for k in range(warmup, -1, -1)]                                  # M:r14_chain_from_D_less_warmup
    E2rows = e2 if e2 is not None else {}
    files = {}
    for dd in days:
        if dd not in E2rows:
            out, man = E2P.day(dd, store=store, hl_store=hl_store, packs=packs, forensics=forensics, workers=workers, expected=expected)   # M:r3_built_on_E2_S02
            E2rows[dd] = {'S02': out.get('S02', [])}; files.update({l.split('@')[0]: l.split('@')[1] for l in man.splitlines() if '@' in l})
    ro = E2P.roster(D, forensics)                                                         # M:r16_roster
    s02 = {}
    for dd in days:
        for row in E2rows[dd]['S02']:
            s02.setdefault(row[0], {})[row[1]] = row
    jobs = [(c, s, D, days, s02.get(c, {}), store, packs, expected, upto) for c, s in (ro[2] if ro else [])]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    for c, o, f in got:
        files.update({os.path.basename(k): v for k, v in f.items()})
    if ro:
        files[os.path.basename(ro[0])] = ro[1]
    return ro, got, files


def manifest(files):
    text = ''.join('%s@%s\n' % (k, v) for k, v in sorted(files.items()))
    return text, hashlib.sha256(text.encode()).hexdigest()[:16]


def rows_at(ro, got, P):
    """{name: row} of every setting at the minute end P"""
    out = {}; res = [(c, o[P]) for c, o, f in got]
    for s in COIN_SET:
        for c, r in res:
            v, rs, fl = coin_value(s, r)
            out.setdefault(s['setting'], []).append((c, P, v, P if v is None else r['ka'], bool(r['stale']) if v is None and rs == r['reason'] else False,
                                                     rs, (fl % c) if (fl and v is not None) else ''))   # M:r13_empty_no_flag
    for s in MKT_SET:
        v, cov = market_row(s, P, res); out.setdefault(s['setting'], []).append(v); out.setdefault(s['setting'] + '.coverage', []).append(cov)
    return out


def day(D, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, e2=None, warmup=WARMUP):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    d0 = d0_us(D); ro, got, files = _run(D, d0 + 1439 * MIN, store, hl_store, packs, forensics, workers, expected, e2, warmup); out = {}
    for k in range(1440):
        P = d0 + k * MIN
        if ro is None:
            for s in SET:
                out.setdefault(s['setting'], []).append(('MARKET', P, None, P, False, 'NO_ROSTER', ''))   # M:r16_no_roster
            continue
        for name, rows in rows_at(ro, got, P).items():
            out.setdefault(name, []).extend(rows)
    return out, manifest(files)[0]


def at(e_us, coin=None, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, e2=None, warmup=WARMUP):
    """every setting at the last full minute end at or before e (rule 15): ({name: row}, manifest text)"""
    D = day_of_us(e_us); d0 = d0_us(D); m_r = e_us - (e_us - d0) % MIN                   # M:r15_last_full_minute
    ro, got, files = _run(D, m_r, store, hl_store, packs, forensics, workers, expected, e2, warmup); out = {}
    if ro is None:
        return {s['setting']: (coin if s['scope'] == 'coin' else 'MARKET', m_r, None, m_r, False, 'NO_ROSTER', '') for s in SET}, manifest(files)[0]
    coin_names = {s['setting'] for s in COIN_SET}
    for name, rows in rows_at(ro, got, m_r).items():
        out[name] = next((r for r in rows if r[0] == coin), None) if name in coin_names else rows[0]
    return out, manifest(files)[0]


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through the stamper; source = the day's manifest, by name and sha16; max_staleness E2's 61.0 s"""
    src = [('SOURCE_A6_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]


# ---- rule 18 (prod_A6_v2.py of DB2, 5 Oct 2026, its text unchanged but for its imports of edition 1) ----
import gzip, time
P = 'A6'
EDS = {'E2': ('prod_E2_v1.py',)}                                                       # M:r18a_edition_of_e2
HEADER = ['name', 'coin', 'as_of_us', 'value', 'known_at_us', 'stale', 'empty_reason', 'flags']


class PartError(Exception):
    """rule 18a: a part that is not E2's, or whose text is not the one its manifest part names"""


REFUSED = (PartError,)


def val(v, Q):
    return None if v == '' else Decimal(v)                                            # M:r18b_exact_types


def read_part(path, D, Q, names):
    """({name: [row]} of names in the file's order, the manifest line) of Q's built part of the day D (rules 18a, 18b)"""
    data = open(path, 'rb').read(); fsha = hashlib.sha256(data).hexdigest()[:16]
    text = gzip.decompress(data); del data; tsha = hashlib.sha256(text).hexdigest()[:16]
    mp = os.path.join(os.path.dirname(path), 'parts', Q + '.manifest.tsv')
    if not os.path.exists(mp):
        raise PartError('no manifest part beside %s' % path)
    h, v = [l.rstrip('\n').split('\t') for l in open(mp)][:2]; m = dict(zip(h, v))
    lines = text.decode('utf-8').split('\n'); del text
    ban = lines[0].split('; '); ed = ban[2].split(' ') if len(ban) > 2 else []
    if len(ed) != 4 or ed[0] != 'producer' or ed[1] != Q or ed[2] not in EDS[Q] or ban[3] != 'day %s' % D:
        raise PartError('%s is not a %s part of %s: %s' % (path, Q, D, lines[0]))      # M:r18a_banner
    if tsha != m.get('text_sha16') or lines[1].split('\t') != HEADER:
        raise PartError('%s text %s, its manifest part %s' % (path, tsha, m.get('text_sha16')))   # M:r18a_text_hash
    out = {n: [] for n in names}
    for l in lines[2:]:
        if not l:
            continue
        n = l[:l.index('\t')]
        if n not in out:
            continue
        name, coin, a, v, k, s, e, fl = l.split('\t')
        out[name].append((coin, int(a), val(v, Q), int(k) if k != '' else None, s == '1', e if e != '' else None, fl))
    return out, '%s.tsv.gz %s file %s text %s edition %s@%s' % (Q, D, fsha, tsha, ed[2], ed[3])


def run_day(D, packs=None, workers=8, **e2parts):
    """rules 18a to 18c: (out, man, facts): edition 1's day(D, packs, workers, e2=the S02 rows of every day whose part is built)"""
    t0 = time.time(); e2 = {}; read = []; lines = []
    for k in range(WARMUP, -1, -1):
        dd = shift(D, -k); p = e2parts.get('e2_%d' % k)
        if p and os.path.exists(p):
            r, l = read_part(p, dd, 'E2', ('S02',)); e2[dd] = {'S02': r['S02']}; read.append(dd); lines.append(l)   # M:r18_from_its_part
    t1 = time.time(); out, man = day(D, packs=packs, workers=workers, e2=e2); t2 = time.time()
    man = man + ''.join(l + '\n' for l in lines)                                       # M:r18c_the_parts_named
    return out, man, dict(read_s=round(t1 - t0, 1), day_s=round(t2 - t1, 1), e2_parts=len(read), e2_computed=WARMUP + 1 - len(read))
