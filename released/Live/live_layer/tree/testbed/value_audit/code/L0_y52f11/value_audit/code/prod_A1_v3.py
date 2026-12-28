#!/usr/bin/env python3
"""prod_A1_v3.py (CLK for the JUDGE, 6 Oct 2026, board p4). PAPER F258. EDITION 3 = edition 2 (prod_A1_v2.py c9f813ba60f4ac20) + RULE 17 of
CARD_A1_V5.md, the clock (the owner, 5 Oct 2026, ruling 3 B, 1j 17:10Z; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv
b2fe2847661005db): day(D) gives each setting at every step of its own clock, SETTINGS_A1_V4.tsv step_s: S01 and S02 every 5 s (the 17,280
moments 00:00:00 to 23:59:55), S03, S04 and S07 with its two variants every 30 s (the 2,880 moments 00:00:00 to 23:59:30), every other
setting at the 1,440 minute ends as before; a step's value is the setting's value at that moment (the window ends there; rule 16 at that
moment); every minute end is a step of every clock and its row is edition 2's; at(e) is unchanged. Nothing else changes. EDITION 2:
prod_A1_v2.py (A1S for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_A1_v1.py a3a48073381fae4a) + RULE 16 of
CARD_A1_V4.md: the whole market's liquidation stream (every roster coin, USDT and USDC, D-1 and D, either side, a bad row too) silent
longer than T (SETTINGS_A1_V3.tsv market_silence_s) at the moment a value describes makes every value at that moment stale; each coin
job gives the latest exchange time of its rows received by each point (Coin.last), the parent takes the market's latest over every
roster coin (market_last) and stamps (stale_on, coin_row); a minute-end value read at a fire is measured at its minute, a fire-second
value at the fire (at_moments). The values, known_at, reasons and flags are edition 1's, line for line. EDITION 1:
prod_A1_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A1 liq_dollars, written from its card
registers/CARD_A1_V3.md (15 rules) and its settings registers/SETTINGS_A1_V2.tsv (13 settings), nothing else. Edition 1 widens the proven
prod_liq_minute_v7.py (its market sums are S12 and S13: PROOF_liq_minute_V1.tsv) to every setting: W 5, 30 or 60 s; a coin or the market;
the minute end or the fire second; the sum, or the largest 30 s sum over the last 600 s (S07, rule 9 with the owner's B of 4 Oct: empty
unless the coin was seen through the whole 630 s); both contracts or USDC only. It reads only through prod_reader_liquidations_v6.py and
stamps through prod_stamper_v2.py (the stamps of v1, field for field). No clock, no randomness, no file written: same inputs, same bytes.
  day(D)            every setting at each of the 1,440 minute ends of D: per coin (S01 to S11) and the market (S12, S13), with the
                    variants beside, switched off: S12/S13 strict and arrival and the coverage; S07 seen only at e (A) and on a 3 s grid
  at(e_us, coin)    the read at a moment e: a minute-end setting gives the last full minute, with the window ending at e beside, switched
                    off; a fire-second setting gives the window ending at e; for the coin named and for the market
Both return ({name: [row]}, the source manifest); a row is (coin or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason,
flags); stamp_rows() turns rows into the 8 stamps. Every rule is one line marked '# M:<name>' (card rule numbers in the names)."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal, ROUND_HALF_UP
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_liquidations_v6 as RD
import prod_stamper_v2 as ST
US, MIN = RD.US, RD.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_A1_V4.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
COIN_SET = [s for s in SET if s['scope'] == 'coin']
ORDER = ('NO_FILE', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT')                              # M:r5_reason_order
STALE_REASONS = {'TRADES_HOLE', 'THIN_FEED'}                                               # M:stale_reasons
STALE_S = 60                                                                               # M:max_staleness_60s
SPAN_US = 630 * US                                                                         # M:r9_span_630s
CODE = {'long': 1, 'short': -1}                                                            # M:r3_sell_long_buy_short
PRODUCER = [os.path.abspath(__file__), RD.THIS, os.path.abspath(ST.__file__), SETTINGS]
_T = {int(s['market_silence_s']) for s in SET}
assert len(_T) == 1, 'one T for every setting: %s' % _T
TSIL_US = _T.pop() * US                                                                    # M:r16_T_setting
STEP = {s['setting']: int(s['step_s']) for s in SET}                                       # M:r17_step_of_each_setting
assert all(v in (5, 30, 60) for v in STEP.values()), STEP
GRID_US = min(STEP.values()) * US                                                          # M:r17_every_step_is_on_the_finest
assert all((v * US) % GRID_US == 0 for v in STEP.values())


def marks(t, arr, q, d0):
    """rule 16: (the moment each row is both stamped and received, its exchange time) of the rows with a time: both contracts, D-1 and D"""
    ok = (t >= 0) & (arr >= 0)                                                               # M:r16_row_has_time
    return np.maximum(t[ok], arr[ok]), t[ok]                                                 # M:r16_received_by_e M:r16_exchange_time


def is_silent(last, P):
    return last is None or P - last > TSIL_US                                                # M:r16_longer_than_T


def market_last(got, k):
    """the latest exchange time at point k over every roster coin, seen or not (None: no row)"""
    v = [o['_last'][k] for c, o, f in got if o['_last'][k] is not None]                     # M:r16_every_roster_coin
    return max(v) if v else None


def at_moments(m_r, e_us):
    return m_r, e_us                                                                         # M:r16_each_value_at_its_as_of


def stale_on(row, silent):
    return row[:4] + (True,) + row[5:] if silent else row                                   # M:r16_every_value_stale


def half_up(x):
    return int(x.quantize(Decimal(1), rounding=ROUND_HALF_UP))                               # M:r2_round_once_half_up


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                           # M:r8_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r14_roster_symbols


def blank(s):
    return dict(W=int(s['window_s']) * US, mx=s['aggregate'].startswith('max'), usdc=s['contracts'] == 'USDC only',
                code=CODE[s['side']], fire=s['window_ends_at'] == 'fire second')


class Coin:
    """one coin's rows of D-1 and D, read once; ev() gives a setting's value at an end point P"""

    def __init__(self, coin, sym, D, store=None, packs=None, expected=None):
        self.rd = rd = RD.LiqReader(coin, store=store or RD.STORE, symbol=sym, packs=packs, expected=expected)   # M:r15_checksum
        self.coin, self.D, self.d0, self.Dp = coin, D, RD.day_start_us(D), RD.shift(D, -1)
        self.pk = {d: rd.liquidations(d) for d in (self.Dp, D)}
        dol = rd.dollars(self.Dp) + rd.dollars(D)
        cat = lambda f: np.concatenate([self.pk[self.Dp][f], self.pk[D][f]])
        t, arr, side, bad, dup, q = cat('t'), cat('arr'), cat('side'), cat('bad'), cat('dup'), cat('q')
        o = np.argsort(t, kind='stable')
        self.t, self.arr, self.side, self.bad, self.dup, self.q = t[o], arr[o], side[o], bad[o], dup[o], q[o]
        self.dol = [dol[i] for i in o]
        oa = np.argsort(self.arr, kind='stable'); self.oa, self.arr_a = oa, self.arr[oa]
        self.thD, self.thP = rd.thin(D)[0], rd.thin(self.Dp, 0)[0]
        c, tt = marks(self.t, self.arr, self.q, self.d0); o2 = np.argsort(c, kind='stable')
        self.sil_c, self.sil_t = c[o2], (np.maximum.accumulate(tt[o2]) if len(tt) else tt)  # M:r16_both_contracts_both_days

    def last(self, P):
        i = np.searchsorted(self.sil_c, P, 'right') - 1
        return int(self.sil_t[i]) if i >= 0 else None                                        # M:r16_latest_row_by_P

    def thin_at(self, P):
        """(thin state of the last full minute before P, its state is missing)"""
        k = (P - (P - self.d0) % MIN - self.d0) // MIN - 1
        st = self.thD if k >= 0 else self.thP
        return (bool(st[k if k >= 0 else 1440 + k]) if st is not None else False), st is None   # M:r5_thin_last_full_minute

    def reason(self, P, b, idx, strict_span=True):
        days = (self.Dp, self.D) if P - (SPAN_US if b['mx'] else b['W']) < self.d0 else (self.D,)
        thin, _ = self.thin_at(P)
        if b['mx'] and strict_span:
            thin = thin or any(self.thin_at(P - j * MIN)[0] for j in range(1, 12))            # M:r9_B_no_thin_minute_in_span
        cond = {'NO_FILE': not all(self.pk[d]['has_usdt'] for d in days) or (b['usdc'] and not all(self.pk[d]['has_usdc'] for d in days)),   # M:r5_no_file M:r6_usdc_only_no_file
                'TRADES_HOLE': not self.rd.alive(P) or (b['mx'] and strict_span and not self.rd.alive_all(P - SPAN_US, P)),          # M:r5_trades_hole M:r9_B_seen_through_span
                'THIN_FEED': thin,                                                            # M:r5_thin_feed
                'BAD_INPUT': any(bool(self.bad[i]) for i in idx)}                             # M:r4_bad_row_both_sides
        return next((r for r in ORDER if cond[r]), None), days

    def flags(self, P, b, days):
        fl = []
        if not b['usdc'] and any(self.rd.usdc_expected(d) and not self.pk[d]['has_usdc'] for d in days):
            fl.append('USDC_MISSING')                                                         # M:r6_usdc_missing
        if self.thin_at(P)[1]:
            fl.append('NO_RATE_BASE')                                                         # M:no_rate_base
        return fl

    def rows_in(self, P, span, b):
        lo = np.searchsorted(self.t, P - span, 'right'); hi = np.searchsorted(self.t, P, 'right')   # M:r1_after_start_up_to_end
        return [i for i in range(lo, hi) if self.arr[i] <= P and (not b['usdc'] or self.q[i] == 1)]   # M:r1_received_by_e M:r6_contracts

    def ev(self, P, b, strict_span=True, grid=False, arrival=False):
        """(reason or None, raw Decimal, known_at or None, a repeated row, flags) of the setting b at P"""
        idx = self.rows_in(P, SPAN_US if b['mx'] else b['W'], b)
        reason, days = self.reason(P, b, idx, strict_span)
        fl = self.flags(P, b, days)
        if reason is not None:
            return reason, None, None, False, fl
        if arrival:
            la = np.searchsorted(self.arr_a, P - b['W'], 'right'); ha = np.searchsorted(self.arr_a, P, 'right')
            sel = [int(self.oa[x]) for x in range(la, ha) if not self.bad[self.oa[x]] and self.side[self.oa[x]] == b['code']]   # M:o2_arrival_variant
        elif not b['mx']:
            sel = [i for i in idx if self.side[i] == b['code'] and self.t[i] > P - b['W']]    # M:r3_side
        else:
            sel = self.best30(P, [i for i in idx if self.side[i] == b['code']], grid)        # M:r9_largest_30s
        tot = sum((self.dol[i] for i in sel), Decimal(0))                                     # M:r2_sum_raw
        return None, tot, max((int(self.arr[i]) for i in sel), default=None), any(bool(self.dup[i]) for i in sel), fl   # M:r10_duplicate

    def best30(self, P, cand, grid=False):
        """the rows of the largest 30 s sum as known at a moment of (P - 600 s, P]: a row counts at u when t in (u - 30 s, u] and arr <= u"""
        W30 = 30 * US
        if grid:
            us = [P - 3 * US * j for j in range(200)]                                         # M:r9_grid_variant
        else:
            us = sorted({max(int(self.t[i]), int(self.arr[i])) for i in cand} | {P - 600 * US + 1, P})   # M:r9_every_step
        best, rows = Decimal(0), []
        for u in us:
            if not (P - 600 * US < u <= P):
                continue
            w = [i for i in cand if u - W30 < self.t[i] <= u and self.arr[i] <= u]
            s = sum((self.dol[i] for i in w), Decimal(0))
            if s > best:
                best, rows = s, w
        return rows


def own(points, sid, d0):
    """rule 17: the points of setting sid's own clock in the day call (d0 given); every point in the call at a moment (d0 None)"""
    return points if d0 is None else [P for P in points if (P - d0) % (STEP[sid] * US) == 0]   # M:r17_own_step


def coin_job(job):
    coin, sym, D, points, store, packs, expected, d0 = job
    c = Coin(coin, sym, D, store, packs, expected); out = {}
    for s in COIN_SET:
        b = blank(s); sid = s['setting']; pts = own(points, sid, d0)
        out[sid] = [c.ev(P, b) for P in pts]                                                  # M:r17_value_at_the_step
        if b['mx']:
            out[sid + '.seen_at_e_off'] = [c.ev(P, b, strict_span=False) for P in pts]       # M:r9_A_variant M:r17_variant_at_its_base_step
            out[sid + '.grid_off'] = [c.ev(P, b, grid=True) for P in pts]
        if sid in ('S08', 'S09'):
            out[sid + '.arrival'] = [c.ev(P, b, arrival=True) for P in pts]
    out['_last'] = [c.last(P) for P in points]                                                # M:r17_silence_at_every_step
    return coin, out, dict(c.rd.sources)


def coin_row(coin, P, r, silent=False):
    reason, tot, ka, dup, fl = r
    if reason is not None:
        return (coin, P, None, P, reason in STALE_REASONS or silent, reason, '')                       # M:r7_empty_with_reason M:r10_empty_no_flags
    fl = ['%s:%s' % (x, coin) for x in fl] + (['DUPLICATE_ROW:%s' % coin] if dup else [])
    return (coin, P, half_up(tot), ka if ka is not None else P, silent, None, ','.join(sorted(fl)))   # M:r7_zero_when_seen M:known_at


def market_rows(P, res):
    """res = [(coin, value result, arrival result)]: (value, strict, arrival, coverage) rows of the market at P (rule 8, O1, O2)"""
    vis = [c for c, r, a in res if r[0] is None]; left = {c: r[0] for c, r, a in res if r[0] is not None}
    if not vis:
        rs = set(left.values()); common = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'   # M:r8_common_reason
        e = ('MARKET', P, None, P, all(v in STALE_REASONS for v in left.values()), common, '')   # M:r8_empty_none_seen
        return e, e, e, ('MARKET', P, 0, P, False, None, '')
    tot = sum((r[1] for c, r, a in res if r[0] is None), Decimal(0))                        # M:r8_sum_of_seen
    ka = max([r[2] for c, r, a in res if r[0] is None and r[2] is not None], default=P)
    fl = ['%s:%s' % (x, c) for c, r, a in res if r[0] is None for x in r[4]] + ['DUPLICATE_ROW:%s' % c for c, r, a in res if r[0] is None and r[3]] + \
         ['BAD_INPUT:%s' % c for c, v in left.items() if v == 'BAD_INPUT']                  # M:r10_flags_counted_only
    val = ('MARKET', P, half_up(tot), ka, False, None, ','.join(sorted(fl)))
    lr = sorted(set(left.values()))
    strict = ('MARKET', P, None, P, False, lr[0] if len(lr) == 1 else 'ALL_COINS_EMPTY', '') if left else val   # M:o1_strict_variant
    atot = sum((a[1] for c, r, a in res if r[0] is None and a[0] is None), Decimal(0))
    aka = max([a[2] for c, r, a in res if r[0] is None and a[0] is None and a[2] is not None], default=P)
    arrival = ('MARKET', P, half_up(atot), aka, False, None, ','.join(sorted(fl)))           # M:o2_arrival_variant
    return val, strict, arrival, ('MARKET', P, len(vis), P, False, None, '')                 # M:r8_coverage


def _run(D, points, ro, store, packs, workers, expected, d0=None):
    jobs = [(coin, sym, D, points, store, packs, expected, d0) for coin, sym in (ro[2] if ro else [])]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=2)
    else:
        got = [coin_job(j) for j in jobs]
    files = {}
    for c, o, f in got:
        files.update(f)
    return got, files


def manifest(ro, files):
    lines = ['%s@%s' % (os.path.basename(p), h) for p, h in files.items()] + (['%s@%s' % (os.path.basename(ro[0]), ro[1])] if ro else [])
    text = ''.join(l + '\n' for l in sorted(set(lines)))
    return text, hashlib.sha256(text.encode()).hexdigest()[:16]


def _market(ro, got, points, side_sid, k):
    if ro is None:
        e = ('MARKET', points[k], None, points[k], False, 'NO_ROSTER', '')                     # M:r8_empty_no_roster
        return e, e, e, e
    return market_rows(points[k], [(c, o[side_sid][k], o[side_sid + '.arrival'][k]) for c, o, f in got])


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at each step of its own clock in D (rule 17; 60 s: the 1,440 minute ends): ({name: [row]}, manifest text)"""
    d0 = RD.day_start_us(D); points = [d0 + k * GRID_US for k in range(86400 * US // GRID_US)]   # M:r17_steps_of_D
    minutes = [d0 + k * MIN for k in range(1440)]                                             # M:c20_day_call
    ro = roster(D, forensics); got, files = _run(D, points, ro, store, packs, workers, expected, d0)
    sil = {P: bool(ro) and is_silent(market_last(got, k), P) for k, P in enumerate(points)}  # M:r16_no_roster_rule_off M:r17_silence_at_the_step
    out = {}
    for c, o, f in got:
        for name, rs in o.items():
            if not name.endswith('.arrival') and name != '_last':
                pts = own(points, name.split('.')[0], d0)
                out.setdefault(name, []).extend(coin_row(c, P, r, sil[P]) for P, r in zip(pts, rs))
    for sid, side_sid in (('S12', 'S08'), ('S13', 'S09')):
        for k in range(1440):
            v, s, a, cov = _market(ro, got, minutes, side_sid, k)
            for n, row in ((sid, v), (sid + '.strict_off', s), (sid + '.arrival_off', a), (sid + '.coverage', cov)):
                out.setdefault(n, []).append(stale_on(row, sil[minutes[k]]))
    return out, manifest(ro, files)[0]


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named and the market: ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = RD.day_start_us(D); m_r = e_us - (e_us - d0) % MIN                                 # M:r12_last_full_minute
    ro = roster(D, forensics); got, files = _run(D, [m_r, e_us], ro, store, packs, workers, expected)
    me, fe = at_moments(m_r, e_us); pts = [m_r, e_us]
    sil_m = bool(ro) and is_silent(market_last(got, pts.index(me)), me)                    # M:r16_minute_end_at_its_minute
    sil_f = bool(ro) and is_silent(market_last(got, pts.index(fe)), fe)                    # M:r16_fire_second_at_the_fire
    out = {}
    for c, o, f in got:
        if c != coin:
            continue
        for s in COIN_SET:
            sid = s['setting']
            if s['window_ends_at'] == 'fire second':
                out[sid] = coin_row(c, e_us, o[sid][1], sil_f)                                # M:r12_fire_second_window
                for x in ('.seen_at_e_off', '.grid_off'):
                    if sid + x in o:
                        out[sid + x] = coin_row(c, e_us, o[sid + x][1], sil_f)
            else:
                out[sid] = coin_row(c, m_r, o[sid][0], sil_m); out[sid + '.fire_second_off'] = coin_row(c, e_us, o[sid][1], sil_f)   # M:r12_minute_end_record
    if ro is None and coin:
        for s in COIN_SET:
            out[s['setting']] = (coin, e_us, None, e_us, False, 'NO_ROSTER', '')               # M:r8_coin_no_roster
    for sid, side_sid in (('S12', 'S08'), ('S13', 'S09')):
        v, s, a, cov = _market(ro, got, [m_r, e_us], side_sid, 0)
        vf = _market(ro, got, [m_r, e_us], side_sid, 1)[0]
        out.update({sid: stale_on(v, sil_m), sid + '.strict_off': stale_on(s, sil_m), sid + '.arrival_off': stale_on(a, sil_m),
                    sid + '.coverage': stale_on(cov, sil_m), sid + '.fire_second_off': stale_on(vf, sil_f)})
    return out, manifest(ro, files)[0]


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row (S1 to S9 of the card): ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_A1_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
