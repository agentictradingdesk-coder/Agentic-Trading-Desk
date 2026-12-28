#!/usr/bin/env python3
"""prod_COIN_C10_v5.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 5, THE CORE = edition 2 (prod_COIN_C10_v2.py 0cd515c49a3d1b0a)
with ONLY its producer imports through the one loader (code/edition_loader_v1.py: the newest row of registers/PRODUCER_EDITIONS.tsv,
sha16 checked; FOR ARC 20:08:44Z (2) and (3), FOR ARC 21:01:05Z; registers/EDITION_IMPORTS_AUDIT_V1.tsv 7e465c01420c04a8, COIN_C10
rows): Y3 (the leader list), C13 (the roster) and COIN_C1 are the editions in force, never prod_Y3_v2, prod_C13_v1 or prod_COIN_C1_v1 by
name. Every rule, value, setting and name unchanged. It is not built by itself: edition 6 (prod_COIN_C10_v6.py) wraps it whole, as
edition 3 wraps edition 2. EDITION 2 FOLLOWS.
prod_COIN_C10_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = prod_COIN_C10_v1.py (51b6cb2c66b69f2c) on the owner's
fire-list ruling (5 Oct 2026, 04:40 UTC), from registers/CARD_COIN_C10_V3.md (option A of the brief of 06:48Z): the followers are the
engine's CUSUM, CUSUM_W30 and CUSUM_W40 rows of mode EXHAUSTION (rule 1), the leader is Y3 edition 2's FireList (prod_Y3_v2: the same
EXHAUSTION rows; rule 2), for the engine and for the positions beside (OPEN-3 settled); the default kind is 'engine'; the kind
'replay' is refused (the replay is never read). Rows, calls and stamps as edition 1, whose docstring follows.
prod_COIN_C10_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C10 leader_grade, written from its
card registers/CARD_COIN_C10_V1.md (15 rules, OPEN-1 to OPEN-5 as applied) and its settings registers/SETTINGS_COIN_C10_V1.tsv (12
settings), nothing else. A fire producer: for every fire of the follower list (the owner's OPEN-1: 'replay', 'engine' or 'positions',
the list's rows an argument), the minute's leader by Y3's own code (prod_Y3_v1.FireList on Y3's list: window, seen, nofile, flags), the
leader's top of book through prod_reader_book_ticker_v2.py (the in_force rule; quotes beside through prod_reader_quotes_v2.py) and its
2-hour dial from COIN_C1 (prod_COIN_C1_v1.py). Exact (Fraction on the readers' integers), each value rounded once to 6 decimals, half up.
No clock, no randomness; the only files written are the readers' packs: the same inputs give the same rows.
  day(D, kind='replay', inputs=None, ...)   one row per fire of the list on D, keyed by its fid (a position's pid), as_of its t, for
                                             S01 to S12 and '<S>.quotes_off' beside for S04 to S09; inputs = {'FIRES': the reader's pack
                                             of kind for D, 'Y3_LIST': prod_Y3_v1.FireList of the leader list, 'COIN_C1': {D: (rows,
                                             manifest)}, 'ROSTER': C13.roster(D)}; what is missing is built through the readers
  at(e_us, coin, side, kind='replay', ...)  the same rules for a fire (coin, side 'up' or 'down') at the moment e
A row is (who, as_of_us, value, known_at_us, stale, empty_reason, flags): a value is a word (S01, S02, S12), a Decimal (S03 seconds;
S04 to S08), an int (S09, S10, S11) or None. stamp_rows() gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>'.
  python3 -c "import prod_COIN_C10_v1 as P; out, man = P.day('20260917', 'engine', workers=8); print(sum(len(v) for v in out.values()))" """
import datetime, hashlib, os, sys, csv
from decimal import Decimal
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_fire_list_v1 as RD
import prod_reader_book_ticker_v2 as RB
import prod_reader_quotes_v2 as RQ
import edition_loader_v1 as EL
Y3 = EL.load('Y3')                                                                     # M:r2_leader_by_Y3_v2_exhaustion_list (edition 5: Y3 through the loader)
C13 = EL.load('C13')                                                                   # edition 5: C13 through the loader
C1 = EL.load('COIN_C1')                                                                # edition 5: COIN_C1 through the loader
import prod_stamper_v2 as ST
US = 1_000_000; MIN = 60 * US; DAYUS = 86_400 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_COIN_C10_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
NAMES = [s['setting'] for s in SET]; BOOK = ['S04', 'S05', 'S06', 'S07', 'S08', 'S09']
LEADER_LIST = {'engine': 'engine', 'positions': 'engine'}                              # M:r2_leader_list_the_engine_for_every_kind_OPEN3
QUOTE_MIN_US = 1 * US                                                                  # M:r5_quote_min_1s
BOOK_MAX_US = 30 * US                                                                  # M:r7_book_hole_over_30s
STALE = {'LIST_SILENT', 'BOOK_HOLE'}                                                   # M:r12_stale
REFUSED = (RD.ChecksumError, RB.ChecksumError, RQ.ChecksumError) + tuple(C1.REFUSED)  # M:r15_changed_file_refused
PRODUCER = [os.path.abspath(__file__), RD.THIS, RB.THIS, RQ.THIS, os.path.abspath(Y3.__file__)] + list(C1.PRODUCER) + [SETTINGS]
BIG = np.iinfo(np.int64).max


def sub(packs, name):
    return os.path.join(packs, name) if packs else None


def r6(x):
    """a Fraction rounded once to 6 decimals, half up (a half away from 0) -> Decimal"""
    s = -1 if x < 0 else 1; q = int((abs(x) * 10 ** 6 + Fraction(1, 2)) // 1)              # M:r8_round_once_6_half_up
    return Decimal(s * q) / Decimal(10 ** 6)


def followers(pk, kind):
    """rule 1: [(who, coin, t_us, side)] of the list's pack for D"""
    mt = pk['meta']; out = []
    if kind == 'positions':
        for i in range(len(pk['p_t'])):
            if not pk['p_bad'][i] and not pk['p_dup'][i]:                                # M:r1_positions_no_bad_no_repeat
                out.append((str(pk['p_pid'][i]), mt['coins'][int(pk['p_coin'][i])], int(pk['p_t'][i]), int(pk['fdir'][int(pk['p_rep'][i])])))   # M:r1_position_at_card_t_side_fire_dir
        return out
    for i in range(len(pk['t'])):
        if pk['t'][i] < 0 or pk['bad'][i] or pk['dup'][i]:
            continue                                                                       # M:r1_valid_t_not_bad_not_repeated
        if kind == 'engine' and mt['trigger_types'][int(pk['trigger_type'][i])] not in Y3.CUSUM:
            continue                                                                       # M:r1_engine_cusum_types
        if kind == 'engine' and mt['modes'][int(pk['mode'][i])] != 'EXHAUSTION':
            continue                                                                       # M:r1_engine_exhaustion_rows_only
        out.append((str(pk['fid'][i]), mt['coins'][int(pk['coin'][i])], int(pk['t'][i]), int(pk['dir'][i])))
    return sorted(out, key=lambda x: x[2])


def tie_pick(L, tied):
    """rule 4: the coins tied at the leader's second: the first by name"""
    return min(L.fc[i] for i in tied)                                                      # M:r4_tie_by_coin_name_OPEN1


def standing_key(t, a):
    """rule 7: a row stands from the later of its stamp and its arrival"""
    return np.maximum(t, a)                                                                # M:r7_stamped_and_received_by_u


def between(k, tf):
    """rule 9: S09 counts the rows that come into force before t_f (the open span)"""
    return k < tf                                                                          # M:r9_n_open_span


def leader(L, tf):
    """rules 3 and 4 by Y3's own code: (reason or None, coin, side, t_l, flags)"""
    a = tf - tf % MIN                                                                      # M:r3_span_minute_start_to_tf
    if L.nofile(a, tf):
        return 'NO_FILE', None, None, None, ''                                             # M:r3_no_file
    if not L.seen(a, tf):
        return 'LIST_SILENT', None, None, None, ''                                         # M:r3_list_silent
    fl = L.flags(a, tf)                                                                    # M:r12_list_flags_over_the_span
    idx = list(L.window(a, tf))                                                            # M:r4_fires_in_minute_start_to_tf_left_out
    if not idx:
        return 'LEADER', None, None, None, fl                                               # M:r4_leader_none_before
    t0 = L.ft[idx[0]]; tied = [i for i in idx if L.ft[i] == t0]
    coin = tie_pick(L, tied)
    side = next(L.fs[i] for i in tied if L.fc[i] == coin)                                  # M:r4_side_of_its_first_row
    return None, coin, side, t0, fl


class Top:
    """one coin's top of book (book_ticker, or quotes beside) of D-1 and D in file order, D-1's file first: the in_force rule"""

    def __init__(self, R, name, coin, sym, D, store=None, packs=None, expected=None):
        rd = R(coin, store=store or PT.STORE, expected=expected, symbol=sym, packs=sub(packs, name)); self.d0 = RD.d0_us(D); parts = []
        self.has = {}
        for k, day in ((-1, RD.prev_day(D)), (0, D)):
            pk = rd.pack(day); self.has[k] = pk['meta']['status'] != 'NO_FILE'           # M:r7_no_file
            if self.has[k]:
                parts.append((k, pk))
        self.sources = dict(rd.sources); rd.forget(D); rd.forget(RD.prev_day(D))
        pp = max([p['meta']['pp'] for k, p in parts] or [0]); self.den = 2 * 10 ** pp
        cat = lambda f: np.concatenate([p[f].astype(np.int64) for k, p in parts]) if parts else np.zeros(0, np.int64)
        t, a = cat('t'), cat('arr'); self.t, self.a = t, a
        self.day = np.concatenate([np.full(len(p['t']), k, np.int64) for k, p in parts]) if parts else np.zeros(0, np.int64)
        bad = np.concatenate([p['bad'] for k, p in parts]) if parts else np.zeros(0, bool)
        self.mid2 = np.concatenate([(p['bid_px'].astype(np.int64) + p['ask_px'].astype(np.int64)) * (10 ** (pp - p['meta']['pp'])) for k, p in parts]) if parts else np.zeros(0, np.int64)
        whole = (t >= 0) & (a >= 0); key = standing_key(t, a)
        self.S = {}
        for nm, sel in (('good', whole & ~bad), ('bad', whole & bad)):
            k = np.where(sel, key, BIG); order = np.argsort(k, kind='stable'); ks = k[order]
            self.S[nm] = (ks, np.maximum.accumulate(np.where(ks < BIG, order, -1)))       # M:r7_last_row_in_file_order
        gd = whole & ~bad
        self.Sd = {}
        for dd in (-1, 0):
            sel = gd & (self.day == dd); k = np.where(sel, key, BIG); order = np.argsort(k, kind='stable'); ks = k[order]
            self.Sd[dd] = (ks, np.maximum.accumulate(np.where(ks < BIG, order, -1)))

    def last(self, nm, u, dd=None):
        ks, pm = self.S[nm] if dd is None else self.Sd[dd]
        j = int(np.searchsorted(ks, u, 'right')) - 1
        return int(pm[j]) if j >= 0 else -1

    def at(self, u):
        """(index or None, reason, skipped a bad row): rule 7"""
        dd = (u - self.d0) // DAYUS
        if not self.has.get(dd, False):
            return None, 'NO_FILE', False                                                  # M:r7_no_file_of_the_day
        j = self.last('good', u, dd)
        if j < 0:
            if not self.has.get(dd - 1, False):
                return None, 'NO_FILE', False                                              # M:r7_no_file_of_D_minus_1
            j = self.last('good', u, dd - 1)                                               # M:r7_D_minus_1_when_no_row_of_D_stands
            if j < 0:
                return None, 'BOOK_HOLE', False                                            # M:r7_no_row_stands
        if u - int(self.t[j]) > BOOK_MAX_US:
            return None, 'BOOK_HOLE', False                                                # M:r7_stamped_over_30s_before
        return j, None, self.last('bad', u) > j                                            # M:r7_skipped_bad_row_after_it

    def mid(self, j):
        return Fraction(int(self.mid2[j]), self.den)                                       # M:r8_mid_exact

    def way(self, tl, tf):
        """rule 9: [(key, index)] of the rows that come into force at a moment of (t_l, t_f], from the key-sorted prefix maximum"""
        ks, pm = self.S['good']
        lo = int(np.searchsorted(ks, tl, 'right')); hi = int(np.searchsorted(ks, tf, 'right'))
        prev = int(pm[lo - 1]) if lo > 0 else -1; out = []
        for p in range(lo, hi):
            if p + 1 < hi and ks[p + 1] == ks[p]:
                continue                                                                   # M:r9_one_moment_one_row_the_last_of_its_key
            if int(pm[p]) != prev:
                prev = int(pm[p]); out.append((int(ks[p]), prev))                         # M:r9_comes_into_force
        return out


def read_one(T, side, tl, tf):
    """rules 7 to 9 for one follower: (reason, None) or (None, dict)"""
    j0, e0, s0 = T.at(tl)
    if j0 is None:
        return e0, None                                                                    # M:r8_top_at_t_l_first
    j1, e1, s1 = T.at(tf)
    if j1 is None:
        return e1, None                                                                    # M:r8_then_top_at_t_f
    m0 = T.mid(j0); w = T.way(tl, tf); sg = Fraction(side)
    mv = lambda j: 100 * (T.mid(j) / m0 - 1)                                               # M:r8_move_points
    move = mv(j1); fors = [Fraction(0)] + [mv(j) * sg for k, j in w]                       # M:r9_best_worst_over_mid0_and_the_way
    return None, dict(move=move, signed=move * sg, mfe=max(fors), mae=min(fors), n=sum(1 for k, j in w if between(k, tf)),
                      ka4=max(int(T.a[j0]), int(T.a[j1])), kaw=max([int(T.a[j0])] + [int(T.a[j]) for k, j in w]), sk=s0 or s1)


def rows_of(who, c, tf, side, ld, tops, dl):
    """every setting of one follower: {name: row}; ld the leader (rule 4), tops {False: book Top, True: quotes Top} of the leader or
    None, dl {False: dial, True: quotes dial} at the minute end at or before t_l"""
    rs, lead, lside, tl, fl = ld; out = {}
    def put(nm, v, ka, reason=None, flags=None):
        out[nm] = (who, tf, None, tf, reason in STALE, reason, '') if reason is not None else (who, tf, v, ka, False, None, flags if flags is not None else fl)   # M:r12_empty_no_flag
    if rs is not None:
        for s in NAMES[:10]:
            put(s, None, tf, rs)
        for s in BOOK:
            put(s + '.quotes_off', None, tf, rs)
        put('S11', 0, tf); put('S12', rs, tf)                                              # M:r11_known_0_and_the_reason
        return out
    put('S01', lead, tl); put('S02', 'LONG' if lside > 0 else 'SHORT', tl)                 # M:r6_leader_and_its_side_known_at_t_l
    put('S03', Decimal(tf - tl) / Decimal(US), tf); put('S10', 1 if side == lside else 0, tf)   # M:r6_seconds_and_same_side
    pre = 'OWN_COIN_LED' if lead == c else ('UNDER_QUOTE_MIN' if tf - tl < QUOTE_MIN_US else None)   # M:r5_own_coin_then_quote_min
    for q in (False, True):
        tag = '.quotes_off' if q else ''
        reason, R = (pre, None) if pre is not None else read_one(tops[q], lside, tl, tf)
        if reason is not None:
            for s in BOOK:
                put(s + tag, None, tf, reason)
            if not q:
                put('S11', 0, tf); put('S12', reason, tf)
            continue
        bf = ','.join(sorted(set(x for x in fl.split(',') if x) | ({'SKIPPED_BAD_ROW:' + lead} if R['sk'] else set())))   # M:r12_skipped_bad_row_on_S04_to_S09
        put('S04' + tag, r6(R['move']), R['ka4'], flags=bf); put('S05' + tag, r6(R['signed']), R['ka4'], flags=bf)   # M:r8_signed_for_the_leader_side
        put('S07' + tag, r6(R['mfe']), R['kaw'], flags=bf); put('S08' + tag, r6(R['mae']), R['kaw'], flags=bf)
        put('S09' + tag, R['n'], R['kaw'], flags=bf)
        d = dl[q]
        if d[1] is not None:
            put('S06' + tag, None, tf, d[1])                                               # M:r10_the_dial_reason
        elif d[0] == 0:
            put('S06' + tag, None, tf, 'ZERO_RANGE')                                       # M:r10_zero_range
        else:
            put('S06' + tag, r6(R['signed'] / d[0]), max(R['ka4'], d[2]), flags=','.join(sorted(set(bf.split(',') if bf else []) | set(d[3]))))   # M:r10_over_the_dial
        if not q:
            put('S11', 1, tf); put('S12', 'KNOWN', tf)                                     # M:r11_known_1
    return out


def dials(c1_out):
    """COIN_C1's S01 (and S01.quotes_off) rows -> {(quotes, coin, minute end): (Fraction or None, reason, known_at, flags)}"""
    DL = {}
    for q, nm in ((False, 'S01'), (True, 'S01.quotes_off')):
        for c, u, v, ka, st, rs, fl in c1_out.get(nm, []):
            DL[(q, c, u)] = (Fraction(v) if v is not None else None, rs, ka, tuple(x for x in fl.split(',') if x))
    return DL


def group_job(job):
    """the followers led by one coin: its two Tops built once, every follower's rows"""
    lead, sym, items, D, store, packs, expected, DL = job; tops = {}; src = {}
    need = any(ld[0] is None and ld[1] != c and f[2] - ld[3] >= QUOTE_MIN_US for f, c, ld in items)
    if lead is not None and need:
        tops = {False: Top(RB.BookTickerReader, 'book_ticker_v2', lead, sym, D, store, packs, expected),
                True: Top(RQ.QuotesReader, 'quotes_v2', lead, sym, D, store, packs, expected)}   # M:r14_quotes_beside
        src.update(tops[False].sources); src.update(tops[True].sources)
    out = []
    for (who, c, tf, side), c_, ld in items:
        tl = ld[3]; e = tl - tl % MIN if tl is not None else None                          # M:r10_minute_end_at_or_before_t_l
        dl = {q: DL.get((q, lead, e), (None, 'NO_ROSTER', e, ())) for q in (False, True)}  # M:r10_no_row_off_the_roster
        out.append(rows_of(who, c, tf, side, ld, tops, dl))
    return out, src


def build(D, kind, inputs, store, packs, forensics, workers, expected):
    if kind not in LEADER_LIST:
        raise ValueError('COIN_C10: the kind %r is not read: the engine (the value) or the positions (beside); the replay is never read' % (kind,))   # M:r1_the_replay_is_never_read
    inputs = dict(inputs or {}); rd = None; man = []
    if 'FIRES' not in inputs or 'Y3_LIST' not in inputs:
        rd = RD.FireListReader(for_root=forensics, packs=sub(packs, 'fire_list_v1'), expected=expected)   # M:r15_expected_sha16
    pk = inputs.get('FIRES') or rd.pack(kind, D)
    L = inputs.get('Y3_LIST') or Y3.FireList(rd, LEADER_LIST[kind], D)                    # M:r2_leader_by_Y3_FireList
    ro = inputs['ROSTER'] if 'ROSTER' in inputs else C13.roster(D, forensics)
    if 'COIN_C1' in inputs:
        c1, mc = inputs['COIN_C1'][D]
    else:
        c1, mc = C1.day(D, store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)
    if rd is not None:
        man += ['%s@%s' % (os.path.basename(p), h) for p, h in rd.sources.items()]
    man += [x for x in mc.splitlines() if x] + (['%s@%s' % (os.path.basename(ro[0]), ro[1])] if ro else [])
    return pk, L, (dict(ro[2]) if ro else {}), dials(c1), man


def run(items, D, store, packs, expected, workers, sym, DL):
    """the followers grouped by their leader, one Top per leader (a worker each); rows in the follower order"""
    groups = {}
    for n, it in enumerate(items):
        groups.setdefault(it[2][1], []).append((n, it))
    jobs = [(g, sym.get(g, (g or '') + 'USDT'), [it for n, it in v], D, store, packs, expected,
             {k: x for k, x in DL.items() if k[1] == g}) for g, v in sorted(groups.items(), key=lambda kv: kv[0] or '')]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(group_job, jobs, chunksize=1)
    else:
        got = [group_job(j) for j in jobs]
    res = [None] * len(items); src = {}
    for (g, v), (rows, s) in zip(sorted(groups.items(), key=lambda kv: kv[0] or ''), got):
        src.update(s)
        for (n, it), r in zip(v, rows):
            res[n] = r
    return res, src


def manifest(lines, src):
    return ''.join(x + '\n' for x in sorted(set(lines) | {'%s@%s' % (os.path.basename(p), h) for p, h in src.items()}))


def day(D, kind='engine', inputs=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """one row per follower fire of the list on D (rule 13): ({name: [row]}, manifest text)"""
    pk, L, sym, DL, man = build(D, kind, inputs, store, packs, forensics, workers, expected)
    items = [(f, f[1], leader(L, f[2])) for f in followers(pk, kind)]
    res, src = run(items, D, store, packs, expected, workers, sym, DL)
    out = {n: [] for n in NAMES + [s + '.quotes_off' for s in BOOK]}
    for r in res:
        for nm, row in r.items():
            out[nm].append(row)
    return out, manifest(man, src)


def at(e_us, coin, side, kind='engine', inputs=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the same rules for a fire (coin, side 'up' or 'down') at the moment e (rule 13): ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    pk, L, sym, DL, man = build(D, kind, inputs, store, packs, forensics, workers, expected)
    f = (coin, coin, e_us, 1 if side == 'up' else -1)
    res, src = run([(f, coin, leader(L, e_us))], D, store, packs, expected, 1, sym, DL)
    return res[0], manifest(man, src)


def stamp_rows(name, rows, manifest_text, D, entry_us=None, kind='engine'):
    """the 8 stamps of each row: ST.stamp per value; a fire row is at its fire (age_at_entry 0) unless the caller names the entry"""
    src = [('SOURCE_COIN_C10_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    ms = 30 if name.split('.')[0] in BOOK else RD.NORMAL_GAP_S[LEADER_LIST[kind]]        # M:stamp_max_staleness
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us if entry_us is not None else P, ms, st, rs,
                     [x for x in fl.split(',') if x]) for who, P, v, ka, st, rs, fl in rows]
