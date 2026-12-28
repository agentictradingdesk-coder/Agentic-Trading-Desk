#!/usr/bin/env python3
"""prod_A7_v3.py (A1E for the JUDGE, 6 Oct 2026, board gE: an import-only edition; FOR ALL 21:41:50Z). PAPER F258. EDITION 3 = edition 2
(prod_A7_v2.py 5cbf1d301c7305e9) with ONLY its imports of E2 and A4 through code/edition_loader_v1.py 175ef84d1e97c41a (E2P = EL.load('E2'),
A4P = EL.load('A4'): their newest passed editions), never prod_E2_v1 or prod_A4_v2 by name. Every rule, value, setting and name unchanged.
EDITION 2 FOLLOWS.
prod_A7_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_A7_v1.py d8d64e51341ddfbd) with ONLY its A1
computed through A1's edition in force: A4 through prod_A4_v2.py 9dc12f30db93a01e (A4 edition 2, whose A1 is prod_A1_v2.py c9f813ba60f4ac20,
CARD_A1_V4.md rule 16, the stale stamp; registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5, board PLAN_v54 item 2f): the one line
'import prod_A4_v2 as A4P'; every rule, value, setting and name unchanged. EDITION 1:
prod_A7_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A7 oi_since_wave, written from its card
registers/CARD_A7_V1.md (13 rules) and its settings registers/SETTINGS_A7_V1.tsv (10 settings), nothing else: per coin, the change of its
open interest since the market's liquidation wave began, as a share of the open interest at the close of the minute before the wave's
first minute and in dollars at the mark price, on the long wave's clock (S01, S02) and the short wave's (S03, S04); for the market the
summed dollars over the summed starting dollars (S05, S08), the median share (S06, S09) and the summed dollars (S07, S10). BUILT ON E2
(S02, the open interest at each minute end: prod_E2_v1.day() rows of D-1 and D) and A4 (S04 and S05, the wave's age: prod_A4_v1.day()
rows of D), passed as e2= and a4= or computed; the mark price through prod_reader_derivative_ticker_v2.py (E2's rules 1 to 6 for the
field mark_price); stamps through prod_stamper_v2.py. No clock, no randomness, no file written: the same inputs give the same rows.
  day(D)            every setting at each of the 1,440 minute ends of D, per coin (S01 to S04) and for the market (S05 to S10), with
                    <market setting>.coverage beside (the coins counted), switched off
  at(e_us, coin)    every setting at the last full minute end at or before e (rule 10; no fire-second form, OPEN O4), for the coin named
                    and the market, through the same function as day()
Both return ({name: [row]} or {name: row}, the source manifest text); a row is (coin or MARKET, as_of_us, value or None, known_at_us,
stale, empty_reason, flags); a share is a Decimal (6 decimals), dollars an int. Every rule is one line marked '# M:r<n>_<name>'.
day(D, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, a4=None, e2=None): a4 is A4's day() output
(rows, manifest) for D; e2 maps D-1 and D (YYYYMMDD) to E2's day() output (rows, manifest); packs is a root under which each reader keeps
its own folder (A1's liquidation reader under reader_v6, the ticker readers under their own names).
READING NOTES (choices the card does not write, applied here): P1 a coin of D's roster with no E2 row at m or at the start (not on that
day's roster) reads empty NO_VALUE; P2 a share is flagged DUPLICATE_ROW by the rows it is read from (E2's at m and at the start), the
dollars also by the mark's row.
  python3 -c "import prod_A7_v1 as A; out, man = A.day('20260917', workers=4); print(sum(len(v) for v in out.values()))"   (from code/)"""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL
E2P = EL.load('E2')                                                                         # edition 3: E2 through the one loader
A4P = EL.load('A4')                                                                         # edition 3: A4 through the one loader
import prod_stamper_v2 as ST
RB = E2P.RB
US, MIN = RB.US, RB.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_A7_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
COIN_SET = [s for s in SET if s['scope'] == 'coin']; MKT_SET = [s for s in SET if s['scope'] == 'market']
AGE = {'long': 'S04', 'short': 'S05'}                                                     # M:r1_A4_age_of_the_side
LEVEL_US = int(round(RB.SILENCE_S * US))                                                  # M:r6_mark_level_61s (E2 rule 5)
STALE_S = RB.SILENCE_S                                                                    # M:max_staleness_61s_E2
A1_PACKS = 'reader_v6'
PRODUCER = list(dict.fromkeys([os.path.abspath(__file__), SETTINGS, RB.THIS, os.path.abspath(ST.__file__)] + list(E2P.PRODUCER) + list(A4P.PRODUCER)))
CHECKSUM = tuple(dict.fromkeys(list(E2P.CHECKSUM) + [A4P.RD.ChecksumError]))


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def day_of_us(t):
    return datetime.datetime.fromtimestamp(t // US, datetime.timezone.utc).strftime('%Y%m%d')


def r6(q):
    """an exact Fraction rounded once, half away from zero, to 6 decimals"""
    k = int(abs(q) * 10 ** 6 + Fraction(1, 2))                                            # M:r5_share_round_once_half_away_6dp
    return Decimal(k if q >= 0 else -k).scaleb(-6)


def usd(q):
    """an exact Fraction of dollars rounded once, half up (a half away from zero), to the whole dollar"""
    k = int(abs(q) + Fraction(1, 2))                                                      # M:r6_dollars_round_once_half_up
    return k if q >= 0 else -k


class Mark:
    """one coin's Binance mark price at moments: E2's rules 1 to 6 on the field mark_price, through the reader"""

    def __init__(self, rd):
        self.rd = rd; self._ix, self._bad = {}, {}

    def lookup(self, d):
        """the rows of day d's file carrying the mark, by arrival (the reader's order), and their arrivals"""
        if d not in self._ix:
            pk = self.rd.pack(d); ix = np.where(pk['has_mark'])[0]; a = pk['arr'][ix]; o = np.argsort(a, kind='stable')
            self._ix[d] = (ix[o], a[o])
        return self._ix[d]

    def bads(self, d):
        """(file indices, arrivals) of day d's bad rows; a bad row with no arrival is received with the row before it (E2 rule 3)"""
        if d not in self._bad:
            pk = self.rd.pack(d); b = np.where(pk['bad'])[0]; arr = pk['arr']
            if len(b):
                run = np.maximum.accumulate(np.where(arr > 0, arr, -1)); prev = np.r_[-1, run[:-1]]
                self._bad[d] = (b, np.where(arr > 0, arr, prev)[b])                       # M:r6_E2_r3_no_arrival_with_the_row_before
            else:
                self._bad[d] = (b, b)
        return self._bad[d]

    def read(self, taus):
        """[dict(reason, q (Fraction), a (arrival), dup)] at each tau: E2's rules 1 to 6 on mark_price"""
        taus = np.asarray(taus, dtype=np.int64); out = [None] * len(taus); days = [day_of_us(int(t)) for t in taus]
        for d in sorted(set(days)):
            sel = [i for i in range(len(taus)) if days[i] == d]
            x = self.rd.at(d, 'mark', taus[sel])                                          # M:r6_E2_r1_last_row_received_by_tau
            dp = RB.day_before(d)
            for k, i in enumerate(sel):
                tau = int(taus[i]); found = bool(x['found'][k]); fd = str(x['day'][k]) if found else ''
                touched = [d] if fd == d else [d, dp]                                     # M:r6_E2_r2_files_touched
                sts = [self.rd.status(dd) for dd in touched]
                r = dict(reason=None, q=None, a=None, dup=False)
                if 'NO_FILE' in sts:
                    r['reason'] = 'NO_FILE'                                               # M:r6_E2_r2_no_file
                elif 'BROKEN' in sts:
                    r['reason'] = 'BAD_INPUT'                                             # M:r6_E2_r2_broken_bad_input
                else:
                    row = None
                    if found:
                        ix, a = self.lookup(fd); j = int(np.searchsorted(a, tau, 'right')) - 1; row = int(ix[j])
                        if int(a[j]) != int(x['arr'][k]):
                            raise RuntimeError('the reader and the lookup disagree at %d' % tau)
                    for dd in touched:
                        bi, be = self.bads(dd)
                        after = (bi > row) if (row is not None and dd == fd) else np.ones(len(bi), bool)
                        if len(bi) and bool(np.any(after & (be <= tau))):
                            r['reason'] = 'BAD_INPUT'                                     # M:r6_E2_r3_bad_row_after_the_value_row
                            break
                    if r['reason'] is None and not found:
                        r['reason'] = 'NO_VALUE'                                          # M:r6_E2_r4_no_value
                    elif r['reason'] is None and tau - int(x['arr'][k]) > LEVEL_US:
                        r['reason'] = 'STALE_VALUE'                                       # M:r6_E2_r5_stale_value
                    elif r['reason'] is None:
                        r.update(q=Fraction(int(x['value'][k]), 10 ** int(x['scale'])), a=int(x['arr'][k]),
                                 dup=bool(self.rd.pack(fd)['dup'][row]))
                out[i] = r
        return out


def mark_job(job):
    """one coin's mark at the points: (coin, [read], sources)"""
    coin, sym, points, store, packs, expected = job
    pk = os.path.join(packs, RB.PACKDIR) if packs else None
    rd = RB.DerivativeTickerReader(coin, store=store or RB.STORE, symbol=sym, packs=pk, expected=expected)   # M:r12_checksum
    return coin, Mark(rd).read(points), dict(rd.sources)


def is_dup(row, coin):
    return 'DUPLICATE_ROW:%s' % coin in (row[6] or '').split(',')


def coin_read(coin, P, a4row, s02c, mk):
    """rules 1 to 6 for one coin at the minute end P on one side: dict(reason, stale) or the exact quantities"""
    if a4row[2] is None:
        return dict(reason=a4row[5], stale=bool(a4row[4]))                                # M:r1_A4_empty_its_reason_and_stale
    a = int(a4row[2]); ts = P - (a + 1) * MIN                                             # M:r2_start_close_of_the_minute_before_w0
    r1, r0 = s02c.get(P), s02c.get(ts)                                                    # M:r3_E2_S02_at_m_and_at_the_start
    for r in (r1, r0):
        if r is None:
            return dict(reason='NO_VALUE', stale=False)                                   # M:r3_no_E2_row_note_P1
        if r[2] is None:
            return dict(reason=r[5], stale=bool(r[4]))                                    # M:r3_reason_of_m_first_then_the_start
    o1, o0 = Fraction(r1[2]), Fraction(r0[2])
    out = dict(reason=None, stale=False, share=None, share_reason=None, usd=None, usd_reason=None, usd_stale=False, start_usd=None,
               ka=max(int(a4row[3]), int(r1[3]), int(r0[3])), dup=is_dup(r1, coin) or is_dup(r0, coin))   # M:r8_known_at_A4_E2_m_start M:r9_dup_E2
    if o0 == 0:
        out['share_reason'] = 'ZERO_BASE'                                                 # M:r4_zero_base_share_empty
    else:
        out['share'] = (o1 - o0) / o0                                                     # M:r5_share_exact
    if mk['reason'] is not None:
        out['usd_reason'] = mk['reason']; out['usd_stale'] = mk['reason'] == 'STALE_VALUE'   # M:r6_mark_empty_dollars_empty
    else:
        out['usd'] = (o1 - o0) * mk['q']; out['start_usd'] = o0 * mk['q']                 # M:r6_dollars_exact M:r7_starting_dollars
        out['ka_usd'] = max(out['ka'], mk['a']); out['dup_usd'] = out['dup'] or bool(mk['dup'])   # M:r8_known_at_mark M:r9_dup_mark
    return out


def coin_row(coin, P, r, measure):
    """the row of a coin setting (share or usd) from coin_read's dict"""
    if r['reason'] is not None:
        return (coin, P, None, P, bool(r['stale']), r['reason'], '')                     # M:r9_empty_no_flag
    if measure == 'share':
        if r['share'] is None:
            return (coin, P, None, P, False, r['share_reason'], '')
        return (coin, P, r6(r['share']), r['ka'], False, None, 'DUPLICATE_ROW:%s' % coin if r['dup'] else '')
    if r['usd'] is None:
        return (coin, P, None, P, bool(r['usd_stale']), r['usd_reason'], '')
    return (coin, P, usd(r['usd']), r['ka_usd'], False, None, 'DUPLICATE_ROW:%s' % coin if r['dup_usd'] else '')


def market_row(s, P, res):
    """res = [(coin, coin_read dict)] of the setting's side: (value row, coverage row) of market setting s at P (rule 7)"""
    me = s['measure']; vals, left = [], []
    for c, r in res:
        if r['reason'] is not None:
            left.append((c, r['reason'], bool(r['stale']))); continue
        if me in ('share', 'median') and r['share'] is None:
            left.append((c, r['share_reason'], False)); continue                          # M:r7_counted_when_the_share_has_a_value
        if me in ('share', 'usd_sum') and r['usd'] is None:
            left.append((c, r['usd_reason'], bool(r['usd_stale']))); continue             # M:r7_counted_when_the_dollars_have_a_value
        vals.append((c, r))
    if not vals:
        rs = {x[1] for x in left}; common = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'   # M:r7_common_reason_else_all_coins_empty
        st = bool(left) and all(x[2] for x in left)                                       # M:r7_stale_when_every_reason_stale
        return ('MARKET', P, None, P, st, common, ''), ('MARKET', P, 0, P, False, None, '')
    usd_kind = me != 'median'
    ka = max(r['ka_usd'] if usd_kind else r['ka'] for c, r in vals)                       # M:r8_market_latest_over_the_coins_counted
    fl = ['DUPLICATE_ROW:%s' % c for c, r in vals if (r['dup_usd'] if usd_kind else r['dup'])]
    fl += ['BAD_INPUT:%s' % c for c, why, st in left if why == 'BAD_INPUT']               # M:r9_market_flags
    cov = ('MARKET', P, len(vals), P, False, None, '')                                    # M:r7_coverage
    if me == 'usd_sum':
        v = usd(sum((r['usd'] for c, r in vals), Fraction(0)))                            # M:r7_S07_S10_sum_of_exact_dollars
    elif me == 'share':
        den = sum((r['start_usd'] for c, r in vals), Fraction(0))
        if den == 0:
            return ('MARKET', P, None, P, False, 'ZERO_BASE', ''), cov                    # M:r7_S05_S08_zero_base
        v = r6(sum((r['usd'] for c, r in vals), Fraction(0)) / den)                       # M:r7_S05_S08_dollars_over_starting_dollars
    elif me == 'median':
        xs = sorted(r['share'] for c, r in vals); n = len(xs)
        v = r6(xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2)               # M:r7_S06_S09_median_of_exact_shares
    else:
        raise ValueError('unknown measure %r' % me)
    return ('MARKET', P, v, ka, False, None, ','.join(sorted(fl))), cov


def _inputs(D, ro, points, store, hl_store, packs, forensics, workers, expected, a4, e2):
    """A4's age rows of D by side, E2's S02 rows of D-1 and D by coin, the mark of each roster coin at the points, the manifest lines"""
    lines = set()
    if a4 is None:
        a4 = A4P.day(D, store=store, packs=(os.path.join(packs, A1_PACKS) if packs else None), forensics=forensics, workers=workers,
                     expected=expected)                                                   # M:r13_built_on_A4
    o4, m4 = a4; lines |= set(m4.splitlines(True))
    age = {sd: {r[1]: r for r in o4[sid]} for sd, sid in AGE.items()}                     # M:r1_A4_S04_long_S05_short
    s02 = {}
    for dd in (shift(D, -1), D):                                                          # M:r2_the_start_may_lie_in_D_1
        if e2 is not None and dd in e2:
            o2, m2 = e2[dd]
        else:
            o2, m2 = E2P.day(dd, store=store, hl_store=hl_store, packs=packs, forensics=forensics, workers=workers, expected=expected)   # M:r13_built_on_E2
        lines |= set(m2.splitlines(True))
        for row in o2.get('S02', []):
            s02.setdefault(row[0], {})[row[1]] = row                                      # M:r3_E2_S02
    jobs = [(c, sym, points, store, packs, expected) for c, sym in ro[2]]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(mark_job, jobs, chunksize=1)
    else:
        got = [mark_job(j) for j in jobs]
    marks = {}
    for c, mk, src in got:
        marks[c] = dict(zip(points, mk)); lines |= {'%s@%s\n' % (os.path.basename(k), v) for k, v in src.items()}
    lines.add('%s@%s\n' % (os.path.basename(ro[0]), ro[1]))
    return age, s02, marks, ''.join(sorted(lines))


def rows_at(ro, age, s02, marks, P):
    """{name: [row]} of every setting at the minute end P (rules 1 to 9)"""
    out = {}; reads = {}
    for sd in AGE:
        a4row = age[sd].get(P)
        if a4row is None:
            raise RuntimeError('A4 gives no row at %d' % P)
        reads[sd] = [(c, coin_read(c, P, a4row, s02.get(c, {}), marks[c][P])) for c, sym in ro[2]]
    for s in COIN_SET:
        out[s['setting']] = [coin_row(c, P, r, s['measure']) for c, r in reads[s['side']]]
    for s in MKT_SET:
        v, cov = market_row(s, P, reads[s['side']])
        out[s['setting']] = [v]; out[s['setting'] + '.coverage'] = [cov]
    return out


def no_roster(coin, P):
    out = {}
    for s in SET:
        r = (coin if s['scope'] == 'coin' else 'MARKET', P, None, P, False, 'NO_ROSTER', '')   # M:r11_no_roster
        out[s['setting']] = [r]
        if s['scope'] == 'market':
            out[s['setting'] + '.coverage'] = [r]
    return out


def day(D, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, a4=None, e2=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    d0 = RB.d0_us(D); points = [d0 + k * MIN for k in range(1440)]
    ro = E2P.roster(D, forensics)                                                         # M:r11_roster_of_the_week
    out = {}
    if ro is None:
        for P in points:
            for name, rows in no_roster(None, P).items():
                if rows[0][0] == 'MARKET':
                    out.setdefault(name, []).extend(rows)
        return out, ''
    age, s02, marks, man = _inputs(D, ro, points, store, hl_store, packs, forensics, workers, expected, a4, e2)
    per = [rows_at(ro, age, s02, marks, P) for P in points]
    for s in COIN_SET:
        sid = s['setting']
        for i, (c, sym) in enumerate(ro[2]):
            out.setdefault(sid, []).extend(pr[sid][i] for pr in per)                      # per coin, its 1,440 minute ends
    for s in MKT_SET:
        for name in (s['setting'], s['setting'] + '.coverage'):
            out[name] = [pr[name][0] for pr in per]
    return out, man


def at(e_us, coin=None, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, a4=None, e2=None):
    """every setting at the last full minute end at or before e (rule 10), for the coin named and the market: ({name: row}, manifest)"""
    D = day_of_us(e_us); d0 = RB.d0_us(D); m_r = e_us - (e_us - d0) % MIN                 # M:r10_last_full_minute_end
    ro = E2P.roster(D, forensics)
    if ro is None:
        return {k: v[0] for k, v in no_roster(coin, m_r).items()}, ''
    age, s02, marks, man = _inputs(D, ro, [m_r], store, hl_store, packs, forensics, workers, expected, a4, e2)
    got = rows_at(ro, age, s02, marks, m_r); out = {}
    for name, rows in got.items():
        if name.split('.')[0] in {s['setting'] for s in COIN_SET}:
            out[name] = next((r for r in rows if r[0] == coin), None)
        else:
            out[name] = rows[0]
    return out, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through the stamper; source = the day's manifest, by name and sha16; max_staleness E2's 61.0 s"""
    src = [('SOURCE_A7_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
