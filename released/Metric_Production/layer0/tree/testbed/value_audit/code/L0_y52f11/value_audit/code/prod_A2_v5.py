#!/usr/bin/env python3
"""prod_A2_v5.py (CLK for the JUDGE, 6 Oct 2026 22:2xZ, board p4b). PAPER F258. A2 EDITION 3 = prod_A2_v4.py bebdf6433b7d08af (its clock
passed the fast path, jobs 8601 and 8602) with ONLY its import of A1 through code/edition_loader_v1.py 175ef84d1e97c41a (FOR CLK 21:41:50Z
(2), FOR ALL 21:41:50Z): A1 = EL.load('A1'), the newest row of registers/PRODUCER_EDITIONS.tsv. prod_A2_v4.py, as written: A2 EDITION 3
(its first draft prod_A2_v3.py b5414f4e7f997db1 is
never used: its fast path, jobs 8594 and 8595, F3 FAILED on S03.w60_off and S04.w60_off at the 30 s marks, because it read A1 S05 and S06 at
the last full minute while at(e) reads them at e, their window ending at the fire second). EDITION 3 = edition 2 (prod_A2_v2.py e68b9416c8037df7) + RULE 22 of
CARD_A2_V6.md, THE CLOCK ONLY (the one 5 s clock; THE CLOCK FAST PATH, FOR CLK 20:04:13Z and 20:22:31Z): day(D) gives S01 to S04 (and their
variants) at every 30 s mark of D (2,880, SETTINGS_A2_V3.tsv step_s), S05 and S06 at the 1,440 minute ends as before; a 30 s mark e between
two minute ends reads what at(e) reads: each A1 setting whose window ends at the fire second (S03, S04, S05, S06) at e, from A1's
own _run() at the 1,440 half-minute marks and coin_row() with the silence at e, the A1 minute settings (S08, S09) at the last full minute, the series
of minute ends unchanged; every minute-end row is edition 2's. A1 is read through its newest passed edition (edition 5, prod_A1_v3.py
98349a4fa1c99f12), whose S03 and S04 are every 30 s: the series take only its minute-end rows; its coin_job takes d0 (None: every point).
Nothing else changed. EDITION 2, as written:
prod_A2_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_A2_v1.py fd2c3a23d1d8cdb2) with ONLY its A1
computed through A1's edition in force, prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16, the stale stamp; registers/A1_EDITION_USE_V1.md
8cb0638a01931ed5, board PLAN_v54 item 2f): the one line 'import prod_A1_v2 as A1'; every rule, value, setting and name unchanged. EDITION 1:
prod_A2_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A2 liq_breadth, written from its card
registers/CARD_A2_V2.md (21 rules; the JUDGE's rulings A to J, C = the z baseline is the 30 s count at the 360 minute ends of the 6 h before
e) and its settings registers/SETTINGS_A2_V2.tsv (6 settings), nothing else. Built on A1 (prod_A1_v1.py): it reads A1's coin values only
through A1's day() (the rows of the minute ends of D and of D-1, each day read once) and at() (a fire second), and through A1's coin_job for
a coin of e's roster that is not on the roster of the week before (rule 11, a Monday); it reads no stream file. The market only:
  S01, S02  the number of roster coins whose A1 S03, S04 value at e is above 0 (30 s, fire second), with the coverage (coins seen)
  S03, S04  the z of the S01, S02 count at e against the same count at the 360 minute ends in [e - 21,600 s, e) (rule 10, n = 360)
  S05, S06  the same count over A1 S08, S09 (60 s, minute end); at a fire the last full minute
  day(D)            every setting at the 1,440 minute ends of D, with the variants beside, switched off: <S>.coverage; <S>.strict_off (V1,
                    the counts); <S>.w60_off (V3), .e_inside_off (V5), .n1_off (V6), .own_roster_off (V7), .flat0_off (V8) (the z)
  at(e_us, coin)    the read at a moment e: S01 to S04 at the fire second (S03, S04 against the 360 minute ends before e); S05, S06 the
                    last full minute, with the 60 s window ending at e beside (<S>.fire_second_off, V2); coin is ignored (market only)
day() returns ({name: [row]}, the source manifest), at() ({name: row}, manifest); a row is ('MARKET', as_of_us, value or None, known_at_us,
stale, empty_reason, flags): a count an int, a z a float, written as its repr (rule 13). Both compute through one function, values_at().
stamp_rows() gives the 8 stamps through prod_stamper_v2.py. No clock, no randomness, no file written. Every rule is one line marked
'# M:r<n>_<name>' (n = the card's rule number; v<n> a variant)."""
import csv, datetime, hashlib, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import edition_loader_v1 as EL
A1 = EL.load('A1')                                                                         # edition 3: A1 through the one loader (its newest passed edition)
import prod_stamper_v2 as ST
RD = A1.RD
US, MIN = A1.US, A1.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_A2_V3.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
STEP = {r['setting']: int(r['step_s']) for r in SET}                                     # M:r22_step_of_each_setting
HALF_SIDS = ('S03', 'S04')                                                                 # M:r22_A1_read_at_the_30s_mark
N_BASE = 360                                                                               # M:r10_n_360
SPAN_US = 21600 * US                                                                       # M:r10_six_hours
STALE_REASONS = A1.STALE_REASONS                                                           # M:r18_stale_reasons
STALE_S = 60
A1_READ = {'S01': 'S03', 'S02': 'S04', 'S03': 'S03', 'S04': 'S04', 'S05': 'S08', 'S06': 'S09'}   # M:r5_r6_the_A1_setting_read
A1_60S = {'long': 'S05', 'short': 'S06'}                                                   # M:v2_v3_the_60s_window
NEEDED = ('S03', 'S04', 'S05', 'S06', 'S08', 'S09')
NEG = -(1 << 62)
PRODUCER = [os.path.abspath(__file__), os.path.abspath(A1.__file__), RD.THIS, os.path.abspath(ST.__file__), SETTINGS]


def counts(v):
    return v is not None and v >= 1                                                        # M:r4_counts_above_0


def count(rows):
    """rules 3 to 9, 17, 18 over A1's coin rows at one moment (one per roster coin): (value or None, reason, stale, kc = the latest known_at
    of the coins that count or None, flags, coverage, the reasons of the coins out)"""
    seen = [r for r in rows if r[2] is not None]                                           # M:r3_seen_not_empty
    out = tuple(r[5] for r in rows if r[2] is None)
    if not seen:
        rs = set(out)
        reason = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'                           # M:r8_common_reason
        return (None, reason, all(x in STALE_REASONS for x in out), None, '', 0, out)       # M:r18_stale_every_coin_out_stale
    hit = [r for r in seen if counts(r[2])]
    kc = max((r[3] for r in hit), default=None)                                            # M:r17_known_at_of_coins_that_count
    fl = [f for r in seen for f in r[6].split(',') if f] + ['BAD_INPUT:%s' % r[0] for r in rows if r[2] is None and r[5] == 'BAD_INPUT']   # M:r9_flags_of_coins_seen
    return (len(hit), None, False, kc, ','.join(sorted(fl)), len(seen), out)               # M:r5_count M:r7_zero_when_seen


def count_row(P, c):
    if c[0] is None:
        return ('MARKET', P, None, P, c[2], c[1], '')                                       # M:r9_empty_no_flag M:r17_empty_known_at_e
    return ('MARKET', P, c[0], c[3] if c[3] is not None else P, False, None, c[4])


def cov_row(P, c):
    return ('MARKET', P, c[5], P, False, None, '')                                          # M:r5_coverage


def strict_row(P, c):
    if c[0] is None or not c[6]:
        return count_row(P, c)
    rs = set(c[6])
    return ('MARKET', P, None, P, False, rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY', '')   # M:v1_strict


def zrow(P, c, st, n1=False, flat0=False):
    """rules 10, 12, 13, 14, 17, 18: the z at P of the count c against window stats st = (n, empties, S1, S2, latest kc)"""
    if c[0] is None:
        return ('MARKET', P, None, P, c[2], c[1], '')                                       # M:r12_count_reason_first
    n, empties, S1, S2, kmax = st
    assert n == N_BASE, n
    if empties:
        return ('MARKET', P, None, P, False, 'SHORT_HISTORY', '')                           # M:r12_short_history
    A = N_BASE * c[0] - S1; B = N_BASE * S2 - S1 * S1                                      # M:r10_whole_numbers
    if B == 0:
        if not (flat0 and A == 0):
            return ('MARKET', P, None, P, False, 'FLAT_BASE', '')                           # M:r12_flat_base
        z = 0.0                                                                            # M:v8_flat_is_0
    else:
        z = float(A) / math.sqrt(float(B))                                                 # M:r10_one_sqrt_one_division
    if n1:
        z = z * math.sqrt((N_BASE - 1) / N_BASE)                                           # M:v6_n_minus_1
    ka = max(c[3] if c[3] is not None else NEG, kmax)
    return ('MARKET', P, z, ka if ka != NEG else P, False, None, c[4])                     # M:r17_known_at_z M:r14_flags_of_count_at_e M:r13_unrounded


class Series:
    """count tuples at the extended minute ends T0 + j x MIN (T0 = 18:00 of D-1; j = 0 to 1,799), with prefix sums over the counts"""

    def __init__(self, cs):
        self.c = cs; p1, p2, pe = [0], [0], [0]
        for x in cs:
            v = x[0] if x is not None else None
            p1.append(p1[-1] + (v or 0)); p2.append(p2[-1] + (v or 0) * (v or 0)); pe.append(pe[-1] + (v is None))
        self.p1, self.p2, self.pe = p1, p2, pe
        self.kc = [x[3] if x is not None and x[0] is not None and x[3] is not None else NEG for x in cs]

    def stats(self, lo, hi):
        """(n, empty counts, S1, S2, latest kc) of the counts j in [lo, hi)"""
        return (hi - lo, self.pe[hi] - self.pe[lo], self.p1[hi] - self.p1[lo], self.p2[hi] - self.p2[lo], max(self.kc[lo:hi], default=NEG))


def window(e, T0, inside=False):
    """[lo, hi) of the minute ends T0 + j x MIN with e - 21,600 s <= t < e; inside (V5): e - 21,600 s < t <= e"""
    if inside:
        return (e - SPAN_US - T0) // MIN + 1, (e - T0) // MIN + 1                               # M:v5_e_inside
    return -((T0 + SPAN_US - e) // MIN), -((T0 - e) // MIN)                                    # M:r10_from_e_minus_6h_e_left_out


NOROSTER = (None, 'NO_ROSTER', False, None, '', 0, ())


def inputs(D, ro, store, packs, forensics, workers, expected, need_prev=True, half=None):
    """A1's day rows of D and (need_prev) of D-1, each read once -> the count series of e's roster and of each minute end's own roster, T0,
    and the manifest lines"""
    d0 = RD.day_start_us(D); T0 = d0 - SPAN_US; Dp = RD.shift(D, -1)
    coins = [c for c, s in ro[2]]
    out1, man = A1.day(D, store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)   # M:r11_A1_day_rows_of_D
    lines = set(l for l in man.splitlines() if l)
    rows = {a: {} for a in NEEDED}
    for a in NEEDED:
        for r in out1.get(a, []):
            if (r[1] - d0) % MIN:
                if half is not None:
                    half.setdefault(a, {})[(r[0], r[1])] = r                                    # M:r22_the_30s_rows_of_D
                continue                                                                    # M:r22_series_of_minute_ends_only
            rows[a][(r[0], 360 + (r[1] - d0) // MIN)] = r
    prev, own_differs = coins, False
    if need_prev:
        out0, man0 = A1.day(Dp, store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)   # M:r15_A1_day_rows_of_D_minus_1
        lines |= set(l for l in man0.splitlines() if l)
        for a in NEEDED:
            for r in out0.get(a, []):
                j = (r[1] - T0) // MIN
                if j >= 0 and (r[1] - T0) % MIN == 0:                                       # M:r22_series_of_minute_ends_only
                    rows[a][(r[0], j)] = r
        ro0 = A1.roster(Dp, forensics)
        prev = [c for c, s in ro0[2]] if ro0 else None
        pts = [T0 + j * MIN for j in range(360)]
        for c, sym in ro[2]:
            if prev is None or c not in prev:
                cc, o, src = A1.coin_job((c, sym, Dp, pts, store, packs, expected, None))             # M:r11_coin_job_for_a_coin_new_this_week
                lines |= set('%s@%s' % (os.path.basename(p), h) for p, h in src.items())
                for a in NEEDED:
                    for P, r in zip(pts, o[a]):
                        rows[a][(c, (P - T0) // MIN)] = A1.coin_row(c, P, r)
        own_differs = prev is None or set(prev) != set(coins)

    def series(a, own_side):
        cs = []
        for j in range(1800):
            if j < 360 and not need_prev:
                cs.append(None)
            elif j < 360 and own_side:
                cs.append(NOROSTER if prev is None else count([rows[a][(c, j)] for c in prev]))   # M:v7_roster_of_its_own_week
            else:
                cs.append(count([rows[a][(c, j)] for c in coins]))                                 # M:r11_roster_of_e
        return Series(cs)
    ser = {'e': {a: series(a, False) for a in NEEDED}}
    ser['own'] = {a: series(a, True) for a in ('S03', 'S04')} if own_differs else ser['e']        # M:v7_own_roster
    return ser, T0, lines


def values_at(e, me, cnt, ser, T0, fire):
    """every setting at e from the counts at e (cnt: A1 setting -> count; S08, S09 at the minute end me) and the series: the one function of
    the day call and the call at a moment (rule 21)"""
    out = {}
    for sid, a in (('S01', 'S03'), ('S02', 'S04')):
        c = cnt[a]
        out[sid], out[sid + '.coverage'], out[sid + '.strict_off'] = count_row(e, c), cov_row(e, c), strict_row(e, c)   # M:r5_window_ending_at_e
    for sid, a, a60 in (('S05', 'S08', 'S05'), ('S06', 'S09', 'S06')):
        c = cnt[a]
        out[sid], out[sid + '.coverage'], out[sid + '.strict_off'] = count_row(me, c), cov_row(me, c), strict_row(me, c)   # M:r6_last_full_minute
        if fire:
            out[sid + '.fire_second_off'] = count_row(e, cnt[a60])                             # M:v2_fire_second
    lo, hi = window(e, T0); li, hi2 = window(e, T0, inside=True)
    for sid, a, a60 in (('S03', 'S03', 'S05'), ('S04', 'S04', 'S06')):
        c = cnt[a]; st = ser['e'][a].stats(lo, hi)
        out[sid] = zrow(e, c, st)                                                              # M:r10_z_of_the_30s_count
        out[sid + '.coverage'] = cov_row(e, c)                                                 # M:r14_coverage_of_count_at_e
        out[sid + '.w60_off'] = zrow(e, cnt[a60], ser['e'][a60].stats(lo, hi))                 # M:v3_60s_z
        out[sid + '.e_inside_off'] = zrow(e, c, ser['e'][a].stats(li, hi2))
        out[sid + '.n1_off'] = zrow(e, c, st, n1=True)
        out[sid + '.own_roster_off'] = zrow(e, c, ser['own'][a].stats(lo, hi))
        out[sid + '.flat0_off'] = zrow(e, c, st, flat0=True)
    return out


def names(fire):
    """the output columns: a value and its variants"""
    n = []
    for sid in ('S01', 'S02', 'S05', 'S06'):
        n += [sid, sid + '.coverage', sid + '.strict_off'] + ([sid + '.fire_second_off'] if fire and sid in ('S05', 'S06') else [])
    for sid in ('S03', 'S04'):
        n += [sid, sid + '.coverage'] + [sid + x for x in ('.w60_off', '.e_inside_off', '.n1_off', '.own_roster_off', '.flat0_off')]
    return n


def no_roster(e, me, fire):
    """rule 8: without a roster file every value of every setting is empty NO_ROSTER, its coverage too"""
    return {n: ('MARKET', me if n[:3] in ('S05', 'S06') and not n.endswith('fire_second_off') else e, None,
                me if n[:3] in ('S05', 'S06') and not n.endswith('fire_second_off') else e, False, 'NO_ROSTER', '') for n in names(fire)}   # M:r8_no_roster


def manifest(lines, ro):
    lines = set(lines) | (set(['%s@%s' % (os.path.basename(ro[0]), ro[1])]) if ro else set())
    return ''.join(l + '\n' for l in sorted(lines))


def day(D, store=None, packs=None, forensics=A1.PT.FOR, workers=1, expected=None):
    """every setting at each step of its own clock in D (rule 22: S01 to S04 every 30 s, S05, S06 at the 1,440 minute ends): ({name: [row]},
    manifest text); A1's day call of D and of D-1, each once"""
    d0 = RD.day_start_us(D); points = [d0 + k * 30 * US for k in range(2880)]               # M:r22_the_30s_marks_of_D
    ro = A1.roster(D, forensics)                                                            # M:r1_roster_of_the_week
    if ro is None:
        out = {}
        for e in points:
            me = e - (e - d0) % MIN
            for n, row in no_roster(e, me, False).items():
                if e == me or STEP[n.split('.')[0]] < 60:                                     # M:r22_own_step
                    out.setdefault(n, []).append(row)
        return out, manifest(set(), None)
    ser, T0, lines = inputs(D, ro, store, packs, forensics, workers, expected, need_prev=True)
    coins = [c for c, s in ro[2]]
    hm = [d0 + k * MIN + 30 * US for k in range(1440)]                                      # M:r22_the_half_minute_marks
    got, files = A1._run(D, hm, ro, store, packs, workers, expected)                        # M:r22_A1_at_each_half_minute_mark (as at(e))
    lines = set(lines) | set('%s@%s' % (os.path.basename(p), h) for p, h in files.items())
    byc = {c: o for c, o, f in got}
    sil = [A1.is_silent(A1.market_last(got, i), P) for i, P in enumerate(hm)]               # M:r22_silence_at_e
    ends = {s['setting']: s['window_ends_at'] for s in A1.COIN_SET}
    out = {}
    for e in points:
        k = (e - d0) // MIN; j = 360 + k; me = d0 + k * MIN                                    # M:r6_latest_minute_end_at_or_before_e
        cnt = {a: ser['e'][a].c[j] for a in NEEDED}
        if e != me:
            i = (e - d0) // MIN
            for a in NEEDED:
                if ends[a] == 'fire second':
                    cnt[a] = count([A1.coin_row(c, e, byc[c][a][i], sil[i]) for c in coins])    # M:r22_A1_read_at_the_30s_mark M:r11_roster_of_e
        for n, row in values_at(e, me, cnt, ser, T0, False).items():
            if e == me or STEP[n.split('.')[0]] < 60:                                         # M:r22_own_step
                out.setdefault(n, []).append(row)
    return out, manifest(lines, ro)


def at(e_us, coin=None, store=None, packs=None, forensics=A1.PT.FOR, workers=1, expected=None):
    """the read at the moment e for the market (coin is ignored): ({name: row}, manifest text)"""
    assert e_us % US == 0, 'e is a whole second'                                            # M:r2_whole_second
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = RD.day_start_us(D); me = e_us - (e_us - d0) % MIN                                  # M:r6_latest_minute_end_at_or_before_e
    ro = A1.roster(D, forensics)
    if ro is None:
        return no_roster(e_us, me, True), manifest(set(), None)
    rows = {a: [] for a in NEEDED}; lines = set()
    for c, sym in ro[2]:
        got, man = A1.at(e_us, coin=c, store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)   # M:r5_A1_at_the_fire_second
        lines |= set(l for l in man.splitlines() if l)
        for a in NEEDED:
            rows[a].append(got[a])
    cnt = {a: count(rows[a]) for a in NEEDED}
    ser, T0, more = inputs(D, ro, store, packs, forensics, workers, expected, need_prev=e_us - SPAN_US < d0)   # M:r15_D_minus_1_when_the_6h_crosses_00_00
    return values_at(e_us, me, cnt, ser, T0, True), manifest(lines | more, ro)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through ST.stamp; source = the day's manifest (A1's files and the roster), by name and sha16"""
    src = [('SOURCE_A2_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
