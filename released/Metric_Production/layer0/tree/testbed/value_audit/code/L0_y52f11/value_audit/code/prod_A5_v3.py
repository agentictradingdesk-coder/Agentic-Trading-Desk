#!/usr/bin/env python3
"""prod_A5_v3.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_A5_v2.py 84ebe850e59570b1) with ONLY its import of A1
through code/edition_loader_v1.py 175ef84d1e97c41a (FOR ALL 21:41:50Z, FOR A1E 21:42:06Z, board gE): A1 = EL.load('A1'), the newest row of registers/PRODUCER_EDITIONS.tsv, never prod_A1_v2
by name. Every rule, value, setting and name unchanged. EDITION 2 FOLLOWS.
prod_A5_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_A5_v1.py d2fef5ef3008d075) with ONLY its A1
computed through A1's edition in force, prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16, the stale stamp; registers/A1_EDITION_USE_V1.md
8cb0638a01931ed5, board PLAN_v54 item 2f): the one line 'import prod_A1_v2 as A1'; every rule, value, setting and name unchanged. EDITION 1:
prod_A5_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A5 liq_vs_flow, written from its card
registers/CARD_A5_V1.md (17 rules) and its settings registers/SETTINGS_A5_V2.tsv (10 settings), nothing else. Built on A1: A1's values come
only through prod_A1_v1.day() (every minute end) and prod_A1_v1.at() (a fire, once per roster coin); the taker dollars only through
prod_reader_trades_v1.py (exact integer units); the stamps through prod_stamper_v2.py. No clock, no randomness, no file written.
  day(D)            every setting at each of the 1,440 minute ends of D: S01, S02, S08, S10 per coin; S03 to S07 and S09 for the market,
                    with S05.coverage and S06.coverage beside (the coins in the median)
  at(e_us, coin)    the read at a moment e: every setting at the last full minute, with '<setting>.fire_second_off' beside (the 60 s
                    ending at e), for the coin named and the market
day() and at() give their points to the same function (values), so the two cannot disagree. Both return ({name: [row]} or {name: row}, the
source manifest); a row is (coin or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags); a value is a Decimal with
no trailing zeros (text() writes it), a coverage an int; stamp_rows() gives the 8 stamps. Each rule is one line marked '# M:r<n>_<name>'
(the card's rule numbers). Planted stores keep the trades packs in <store>/_packs_trades_v1, never in the real packs folder."""
import csv, datetime, os, sys
from decimal import Decimal
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL
A1 = EL.load('A1')                                                                         # edition 3: A1 through the one loader (its newest passed edition)
import prod_reader_trades_v1 as TR
import prod_stamper_v2 as ST
US, MIN = 1_000_000, 60_000_000
W = 60 * US                                                                                # M:r2_window_60s
SETTINGS = os.path.join(PT.VA, 'registers', 'SETTINGS_A5_V2.tsv')
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
TK = {'long': -1, 'short': 1}                                                              # M:r2_sell_for_long_buy_for_short
NOTK = {'long': 'NO_TAKER_SELL', 'short': 'NO_TAKER_BUY'}                                  # M:r8_no_taker_reasons
A1C = {'long': 'S08', 'short': 'S09'}; A1M = {'long': 'S12', 'short': 'S13'}               # M:r1_a1_settings_read
STALE = {'TRADES_HOLE', 'THIN_FEED'}                                                       # M:r14_stale_reasons
STALE_S = 60
PRODUCER = [os.path.abspath(__file__)] + list(A1.PRODUCER) + [TR.THIS, SETTINGS]


def text(v):
    return format(v, 'f') if isinstance(v, Decimal) else str(v)


def sig6(x):
    """rule 7: a Fraction >= 0, rounded once, half up, to 6 significant digits; a Decimal with no trailing zeros"""
    if x == 0:
        return Decimal(0)
    n, d = x.numerator, x.denominator
    e = len(str(n)) - len(str(d))
    if (n < d * 10 ** e) if e >= 0 else (n * 10 ** -e < d):
        e -= 1                                                                             # now 10^e <= x < 10^(e + 1)
    k = 5 - e
    num, den = (n * 10 ** k, d) if k >= 0 else (n, d * 10 ** -k)
    q = (2 * num + den) // (2 * den)                                                       # M:r7_round_once_half_up_6_significant
    if q == 10 ** 6:
        q, e = 10 ** 5, e + 1                                                              # M:r7_carry_into_a_new_digit
    return Decimal(q).scaleb(e - 5).normalize()


def day_start(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def tpacks_for(store, tpacks=None):
    if tpacks:
        return tpacks
    if store is None or os.path.abspath(store) == os.path.abspath(TR.STORE):
        return None
    return os.path.join(store, '_packs_trades_v1')


class Taker:
    """one coin's trades of D (and D-1 when a window needs it), each file read once through the reader, sorted by stamp"""

    def __init__(self, coin, sym, D, store=None, tpacks=None, expected=None):
        self.rd = TR.TradesReader(coin, store=store or TR.STORE, expected=expected, symbol=sym, packs=tpacks_for(store, tpacks))   # M:r16_checksum
        self.D, self.Dp, self.d0, self.f = D, shift(D, -1), day_start(D), {}

    def load(self, d):
        if d not in self.f:
            pk = self.rd.pack(d); m = pk['meta']
            if not m['has'] or len(pk['t']) == 0:
                self.f[d] = dict(has=m['has'], n=0)
            else:
                o = np.argsort(pk['t'], kind='stable')
                self.f[d] = dict(has=True, n=len(o), t=pk['t'][o], arr=pk['arr'][o], side=pk['side'][o], units=pk['units'][o],
                                 bad=pk['bad'][o], dup=pk['dup'][o], scale=10 ** (m['pp'] + m['qp']))   # M:r3_units_of_each_file
        return self.f[d]

    def read(self, P):
        """rules 2 to 6 at the window end P: (reason or None, {side: (dollars, latest arrival or None, a repeated row)})"""
        days = [self.D] + ([self.Dp] if P - W < self.d0 else [])                          # M:r4_files_the_window_touches
        fs = [self.load(d) for d in days]
        if not all(f['has'] for f in fs):
            return 'NO_FILE', None                                                         # M:r4_no_file
        out = {1: [Fraction(0), None, False], -1: [Fraction(0), None, False]}
        for f in fs:
            if not f['n']:
                continue
            i0 = int(np.searchsorted(f['t'], P - W, 'right')); i1 = int(np.searchsorted(f['t'], P, 'right'))   # M:r2_stamped_after_start_up_to_end
            if i1 <= i0:
                continue
            rec = f['arr'][i0:i1] <= P                                                     # M:r2_received_by_e
            bad = f['bad'][i0:i1]
            if (bad & rec).any():
                return 'BAD_INPUT', None                                                   # M:r5_bad_row_both_sides
            sd, dup, un, ar = f['side'][i0:i1], f['dup'][i0:i1], f['units'][i0:i1], f['arr'][i0:i1]
            for s in (1, -1):
                sel = rec & (sd == s)
                cnt = sel & ~dup                                                           # M:r6_repeat_not_counted
                if cnt.any():
                    o = out[s]; o[0] += Fraction(int(un[cnt].sum()), f['scale'])           # M:r3_exact_dollars
                    la = int(ar[cnt].max()); o[1] = la if o[1] is None else max(o[1], la)
                if (sel & dup).any():
                    out[s][2] = True                                                       # M:r6_flag_repeat_of_the_side
        return None, {s: tuple(v) for s, v in out.items()}


def share_row(c, P, a, tk, side):
    """rule 8 (S01, S02): (row, the exact share or None) from A1's row a and the taker reading tk"""
    if a[5] is not None:
        return (c, P, None, P, a[4], a[5], ''), None                                       # M:r8_a1_reason_first
    if tk[0] is not None:
        return (c, P, None, P, False, tk[0], ''), None                                     # M:r8_no_file_then_bad_input
    dol, last, rep = tk[1][TK[side]]
    if dol == 0:
        return (c, P, None, P, False, NOTK[side], ''), None                                # M:r8_no_taker
    q = Fraction(a[2]) / dol                                                               # M:r8_share_never_clipped
    fl = [x for x in a[6].split(',') if x] + (['DUPLICATE_TRADE:%s' % c] if rep else [])  # M:r13_flags_pass M:r13_duplicate_trade
    return (c, P, sig6(q), a[3] if last is None else max(a[3], last), False, None, ','.join(sorted(set(fl)))), q   # M:r14_known_at


def ratio_row(who, P, L, S, kind):
    """rules 11 and 12 (S07 to S10) from A1's long row L and short row S"""
    rs = L[5] if L[5] is not None else S[5]
    if rs is not None:
        return (who, P, None, P, L[4] if L[5] is not None else S[4], rs, '')                # M:r11_a1_reason
    lv, sv = L[2], S[2]
    if kind == 'short over long':
        if lv == 0:
            return (who, P, None, P, False, 'NO_LONG_LIQ', '')                             # M:r11_no_long_liq
        q = Fraction(sv, lv)                                                               # M:r11_short_over_long
    else:
        if lv + sv == 0:
            return (who, P, None, P, False, 'NO_LIQ', '')                                  # M:r12_no_liq
        q = Fraction(sv, lv + sv)                                                          # M:r12_two_sided_share
    fl = sorted(set(x for x in (L[6] + ',' + S[6]).split(',') if x))                      # M:r13_flags_of_both_sides
    return (who, P, sig6(q), max(L[3], S[3]), False, None, ','.join(fl))                    # M:r14_known_at_both


def market_share_row(P, M, coins, rows_c, tks, side):
    """rule 9 (S03, S04): A1's market row M over the taker dollars of the coins A1 counts (their A1 rows rows_c)"""
    if M[5] is not None:
        return ('MARKET', P, None, P, M[4], M[5], '')                                      # M:r9_a1_market_reason
    cnt = [c for c in coins if rows_c[c][5] is None]                                       # M:r9_coins_a1_counts
    for rs in ('NO_FILE', 'BAD_INPUT'):
        if any(tks[c][0] == rs for c in cnt):
            return ('MARKET', P, None, P, False, rs, '')                                   # M:r9_counted_coin_unknown_O2
    tk = [tks[c][1][TK[side]] for c in cnt]
    den = sum((t[0] for t in tk), Fraction(0))
    if den == 0:
        return ('MARKET', P, None, P, False, NOTK[side], '')                               # M:r9_no_taker
    fl = [x for x in M[6].split(',') if x] + ['DUPLICATE_TRADE:%s' % c for c, t in zip(cnt, tk) if t[2]]   # M:r13_market_flags
    ka = max([M[3]] + [t[1] for t in tk if t[1] is not None])
    return ('MARKET', P, sig6(Fraction(M[2]) / den), ka, False, None, ','.join(sorted(set(fl))))   # M:r9_share_of_the_sums


def median_row(P, coins, sh):
    """rule 10 (S05, S06): sh = {coin: (S01 or S02 row, exact share or None)}; (row, coverage row)"""
    val = [c for c in coins if sh[c][1] is not None]
    if not val:
        rs = {sh[c][0][5] for c in coins}; common = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'   # M:r10_common_reason
        return ('MARKET', P, None, P, all(sh[c][0][5] in STALE for c in coins), common, ''), ('MARKET', P, 0, P, False, None, '')
    q = sorted(sh[c][1] for c in val); n = len(q)
    med = q[n // 2] if n % 2 else (q[n // 2 - 1] + q[n // 2]) / 2                          # M:r10_median_of_the_exact_shares
    fl = {x for c in val for x in sh[c][0][6].split(',') if x} | {'BAD_INPUT:%s' % c for c in coins if sh[c][0][5] == 'BAD_INPUT'}   # M:r13_median_flags
    row = ('MARKET', P, sig6(med), max(sh[c][0][3] for c in val), False, None, ','.join(sorted(fl)))
    return row, ('MARKET', P, n, P, False, None, '')                                       # M:r10_coverage


def values(points, coins, A, M, TKS, no_roster=False):
    """THE ONE FUNCTION of day() and at(): A[c] = {'S08': rows, 'S09': rows}, A1's rows of coin c at the points; M = {'S12': rows,
    'S13': rows}, A1's market rows; TKS[c] = coin c's taker readings at the points. Returns {name: [row]} for every setting."""
    out = {s['setting']: [] for s in SET}; out.update({'S05.coverage': [], 'S06.coverage': []})
    share = {(c, sd): [share_row(c, P, A[c][A1C[sd]][i], TKS[c][i], sd) for i, P in enumerate(points)] for c in coins for sd in ('long', 'short')}
    for s in SET:
        sid, sd, sc, me, ag = s['setting'], s['side'], s['scope'], s['measure'], s['aggregate']
        if me == 'forced share' and sc == 'coin':
            for c in coins:
                out[sid] += [r for r, q in share[(c, sd)]]
        elif me == 'forced share' and ag == 'sums':
            out[sid] = [market_share_row(P, M[A1M[sd]][i], coins, {c: A[c][A1C[sd]][i] for c in coins}, {c: TKS[c][i] for c in coins}, sd)
                        for i, P in enumerate(points)]
        elif me == 'forced share':
            for i, P in enumerate(points):
                if no_roster:
                    row = cov = ('MARKET', P, None, P, False, 'NO_ROSTER', '')            # M:r10_no_roster
                else:
                    row, cov = median_row(P, coins, {c: share[(c, sd)][i] for c in coins})
                out[sid].append(row); out[sid + '.coverage'].append(cov)
        elif sc == 'coin':
            for c in coins:
                out[sid] += [ratio_row(c, P, A[c]['S08'][i], A[c]['S09'][i], me) for i, P in enumerate(points)]
        else:
            out[sid] = [ratio_row('MARKET', P, M['S12'][i], M['S13'][i], me) for i, P in enumerate(points)]
    return out


def tk_job(job):
    coin, sym, D, points, store, tpacks, expected = job
    t = Taker(coin, sym, D, store, tpacks, expected)
    return coin, [t.read(P) for P in points], dict(t.rd.sources)


def _takers(jobs, workers):
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            return p.map(tk_job, jobs, chunksize=2)
    return [tk_job(j) for j in jobs]


def manifest(a1_text, files):
    lines = [l for l in a1_text.splitlines() if l] + ['%s@%s' % (os.path.basename(p), h) for p, h in files.items()]
    return ''.join(l + '\n' for l in sorted(set(lines)))


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, tpacks=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    a1, man = A1.day(D, store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)   # M:r1_a1_day
    d0 = day_start(D); points = [d0 + k * MIN for k in range(1440)]
    ro = A1.roster(D, forensics); syms = ro[2] if ro else []; coins = [c for c, s in syms]
    A = {c: {'S08': [], 'S09': []} for c in coins}
    for n in ('S08', 'S09'):
        for r in a1.get(n, []):
            A[r[0]][n].append(r)
    assert all([r[1] for r in A[c][n]] == points for c in coins for n in ('S08', 'S09')), 'A1 rows out of order'
    got = _takers([(c, s, D, points, store, tpacks, expected) for c, s in syms], workers)
    TKS = {c: rs for c, rs, f in got}; files = {}
    for c, rs, f in got:
        files.update(f)
    return values(points, coins, A, {n: a1[n] for n in ('S12', 'S13')}, TKS, ro is None), manifest(man, files)


COIN_SIDS = [s['setting'] for s in SET if s['scope'] == 'coin']


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, tpacks=None):
    """the read at the moment e for the coin named and the market: ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = day_start(D); m_r = e_us - (e_us - d0) % MIN; points = [m_r, e_us]               # M:r15_last_full_minute
    ro = A1.roster(D, forensics); syms = ro[2] if ro else []; coins = [c for c, s in syms]
    kw = dict(store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)
    A, M, mans = {}, None, []
    for c in coins:
        g, mn = A1.at(e_us, coin=c, **kw); mans.append(mn)                                 # M:r1_a1_at
        A[c] = {n: [g[n], g[n + '.fire_second_off']] for n in ('S08', 'S09')}              # M:r15_fire_second_rows
        M = M or {n: [g[n], g[n + '.fire_second_off']] for n in ('S12', 'S13')}
    if M is None:
        g, mn = A1.at(e_us, coin=None, **kw); mans.append(mn)
        M = {n: [g[n], g[n + '.fire_second_off']] for n in ('S12', 'S13')}
    got = [tk_job((c, s, D, points, store, tpacks, expected)) for c, s in syms]
    files = {}
    for c, rs, f in got:
        files.update(f)
    out = values(points, coins, A, M, {c: rs for c, rs, f in got}, ro is None)
    res = {}
    for name, rows in out.items():
        who = coin if name.split('.')[0] in COIN_SIDS else 'MARKET'
        for r in rows:
            if r[0] == who and r[1] == m_r and name not in res:
                res[name] = r
            elif r[0] == who and r[1] == e_us and not name.endswith('.coverage'):
                res[name + '.fire_second_off'] = r                                         # M:r15_fire_second_off
    if ro is None and coin:
        for sid in COIN_SIDS:
            res[sid] = (coin, e_us, None, e_us, False, 'NO_ROSTER', '')
    return res, manifest(''.join(mans), files)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through the stamper; source = the day's manifest, by name and sha16"""
    import hashlib
    src = [('SOURCE_A5_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
