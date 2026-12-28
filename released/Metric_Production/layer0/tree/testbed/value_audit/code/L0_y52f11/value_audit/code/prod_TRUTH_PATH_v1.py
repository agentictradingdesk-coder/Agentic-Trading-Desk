#!/usr/bin/env python3
"""prod_TRUTH_PATH_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_PATH, written from its card
registers/CARD_TRUTH_PATH_V1.md (16 rules) and its settings registers/SETTINGS_TRUTH_PATH_V1.tsv (6 settings), nothing else. For every fire
of the rows the caller gives (the list's rows as an argument, made by fire_rows()), the path after the entry: the mid of the coin's top of
book (book_ticker, through prod_reader_book_ticker_v2.py) at every moment of [e, e + W], W 60 and 240 minutes, in points net of the fee
(fee_pp of E1_DIALS_V1.json), for the fade (the fire's side) and the ride (the mirror); the entry price; filled. Beside, switched off, the
same on quotes (prod_reader_quotes_v2.py): '<S>.quotes_off'. It stamps through prod_stamper_v2.py. No clock, no randomness, no file
written but the readers' own packs (in the packs folders the caller names): the same inputs give the same rows.
  fire_rows(kind, D)            the list's rows of D through prod_reader_fire_list_v1.py: {'kind', 'rows': [fire], 'sources'}; a fire is
                                dict(fid, coin, e (us), side (+1 the fade buys, -1 it sells), res (a card's resolved_t, us, or None), kind)
  day(D, fires)                 every setting of every fire given: ({name: [row]}, the source manifest)
  at(e_us, fire, D=None)        the read at a moment e of one fire: ({name: row}, manifest): empty NOT_YET before the setting's known_at
A row is (fid, as_of_us, value or None, known_at_us, stale, empty_reason, flags). A value: S01 a Decimal (USDT, exact); S02 to S05 a Path
(exact integers: the mid sums at every minute and at every new high and new low; read out by Path.readout()); S06 the int 1. as_of =
known_at = the end of what the value reads (e + W; e for S01; the card's resolved_t for S06). stamp_rows() gives the 8 stamps. Every rule
is one line marked '# M:r<n>_<name>' (n = the card's rule number).
Packs: None (the readers' folders under PT.PACKS), a base folder (<base>/book_ticker_v2, <base>/quotes_v2), or {'BT': f, 'QU': f}, f a
folder or a list of folders: a pack fresh in an earlier folder is read there, else the last folder is used (the reader builds there).
  python3 -c "import prod_TRUTH_PATH_v1 as T; f = T.fire_rows('positions', '20260917'); out, man = T.day('20260917', f)"   (from code/)"""
import bisect, csv, datetime, hashlib, json, os, sys
from decimal import Decimal
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_fire_list_v1 as FL
import prod_reader_book_ticker_v2 as BT
import prod_reader_quotes_v2 as QU
import prod_stamper_v2 as ST
US = 1_000_000; MIN = 60 * US; DAYUS = 86_400 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_TRUTH_PATH_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
DIALS = os.path.join(PT.REPO_FOR, 'testbed', 'e1_market_weather', 'E1_DIALS_V1.json')
GAP = BT.NORMAL_GAP_S * US                                                   # M:r7_normal_gap_30s (SOURCE_SPEC_book_ticker_V2 O2)
CUSUM = ('CUSUM', 'CUSUM_W30', 'CUSUM_W40')                                  # M:r1_trigger_types_cusum
PATHS = [s for s in SET if s['what'] == 'path']
PRODUCER = [os.path.abspath(__file__), FL.THIS, BT.THIS, QU.THIS, os.path.abspath(ST.__file__), SETTINGS]
STREAMS = (('BT', BT, ''), ('QU', QU, '.quotes_off'))                        # M:r15_quotes_beside_switched_off


def fee():
    """the owner's fee: fee_pp of E1_DIALS_V1.json, exact (0.09), and the file's sha16"""
    v = json.load(open(DIALS), parse_float=Decimal)['fee_pp']
    return Fraction(Decimal(v)), ST.sha16(DIALS)                             # M:r8_fee_from_the_dials


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    """(path, sha16, {coin: binance symbol}) of the week of D, or None"""
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), {r['coin']: (r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows if r.get('coin')}   # M:r4_roster_symbol


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def day_of(us):
    return datetime.datetime.fromtimestamp(us // US, datetime.timezone.utc).strftime('%Y%m%d')


def d0_us(D):
    return BT.d0_us(D)


def fire_rows(kind, D, forensics=PT.FOR, packs=None, expected=None):
    """the fires of list kind on day D (card rule 1)"""
    rd = FL.FireListReader(for_root=forensics, packs=packs or os.path.join(PT.PACKS, 'fire_list_v1'), expected=expected)   # M:r16_checksum
    pk = rd.pack(kind, D); rows = []
    if kind == 'positions':
        cs = pk['meta']['coins']
        for j in range(len(pk['p_pid'])):
            if pk['p_bad'][j] or pk['p_dup'][j]:
                continue                                                     # M:r1_position_neither_bad_nor_repeated
            rep = int(pk['p_rep'][j])
            rows.append(dict(fid=str(pk['p_pid'][j]), coin=cs[pk['p_coin'][j]], e=int(pk['p_t'][j]), side=int(pk['p_tdir'][j]),
                             res=int(pk['arr'][rep]), kind=kind))           # M:r1_position_pid_t_tradedir_resolved M:r2_entry_is_t
    else:
        cs, tt = pk['meta']['coins'], pk['meta']['trigger_types']
        for i in range(len(pk['t'])):
            if pk['bad'][i] or pk['dup'][i] or tt[pk['trigger_type'][i]] not in CUSUM:
                continue                                                     # M:r1_trigger_cusum_neither_bad_nor_repeated
            rows.append(dict(fid=str(pk['fid'][i]), coin=cs[pk['coin'][i]], e=int(pk['t'][i]), side=-int(pk['dir'][i]), res=None,
                             kind=kind))                                    # M:r1_fade_against_its_trigger
    src = {os.path.basename(p): h for p, h in rd.sources.items()}
    if kind == 'replay':
        ip = FL.present(rd.index)
        if ip:
            src[os.path.basename(ip)] = FL.sha16_cached(ip)
    return dict(kind=kind, rows=rows, sources=src)


def r6(x):
    """an exact fraction written rounded once to 6 decimals, a half away from zero (card rule 11)"""
    q, r = divmod(abs(x.numerator) * 1_000_000, x.denominator)
    q += 1 if r * 2 >= x.denominator else 0                                  # M:r11_round_6_half_away_from_zero
    s = ('-' if x < 0 and q else '') + '%d.%06d' % divmod(q, 1_000_000)
    s = s.rstrip('0').rstrip('.')
    return s if s not in ('-0', '') else '0'


def secs(us):
    """microseconds -> seconds, exact, written without trailing zeros"""
    s = '%d.%06d' % divmod(us, US) if us >= 0 else '-' + '%d.%06d' % divmod(-us, US)
    return s.rstrip('0').rstrip('.') or '0'


class Path:
    """one entry's path over its window, exact integers: q0 the entry's mid sum (bid_px + ask_px), sign +1 when the value rises with the
    mid, fee the owner's fee; closes[k] the mid sum in force at e + k minutes (k = 0 to W); hi_t, hi_q the moments (us after e) and mid
    sums of its new highs (the entry's first), lo_t, lo_q of its new lows (card rule 10)"""
    __slots__ = ('e', 'W', 'sign', 'q0', 'fee', 'closes', 'hi_t', 'hi_q', 'lo_t', 'lo_q')

    def __init__(self, e, W, sign, q0, fee, closes, hi_t, hi_q, lo_t, lo_q):
        self.e, self.W, self.sign, self.q0, self.fee = e, W, sign, q0, fee
        self.closes, self.hi_t, self.hi_q, self.lo_t, self.lo_q = closes, hi_t, hi_q, lo_t, lo_q

    def v(self, q):
        """the value in points at mid sum q, exact"""
        return self.sign * Fraction(int(q) - self.q0, self.q0) * 100 - self.fee   # M:r8_points_net_of_fee_fade_and_mirror

    def readout(self, at='m'):
        """the read-out of card part 2 (the EDGES at column): the close; p+<s> the value at e + s (s whole minutes); max, min; tmax, tmin"""
        if at.startswith('p+'):
            s = Decimal(at[2:])
            if s % 60 or not 0 <= s <= self.W * 60:
                raise ValueError('no minute value at %s in a %d-minute path' % (at, self.W))
            return r6(self.v(self.closes[int(s) // 60]))
        if at == 'max':
            return r6(self.v(self.hi_q[-1]))
        if at == 'min':
            return r6(self.v(self.lo_q[-1]))
        if at == 'tmax':
            return secs(int(self.hi_t[-1]))
        if at == 'tmin':
            return secs(int(self.lo_t[-1]))
        return r6(self.v(self.closes[-1]))                                   # M:r10_close_is_the_value_at_e_plus_W

    def blob(self):
        """the path as bytes, for the same-bytes test (T5)"""
        h = '%d|%d|%d|%d|%s|' % (self.e, self.W, self.sign, self.q0, self.fee)
        return h.encode() + b''.join(np.ascontiguousarray(a, np.int64).tobytes() for a in (self.closes, self.hi_t, self.hi_q, self.lo_t, self.lo_q))


def needed(e, W):
    """the days a value of window W minutes at e reads: its day; D-1 when e is within 30 s after 00:00; D+1 when e + W is at or after 24:00"""
    D = day_of(e); a = d0_us(D); out = [D]
    if e - a <= GAP:
        out.insert(0, shift(D, -1))                                          # M:r4_d_minus_1_within_30s_after_midnight
    if W and e + W * MIN >= a + DAYUS:
        out.append(shift(D, 1))                                              # M:r4_d_plus_1_at_or_after_24h
    return out


class Book:
    """one coin's rows of the days read, as one (card rule 5): the state table K (the distinct moments a good row stands from, sorted),
    S (the row in force from each), the mid sums, the good rows' own moments, the bad rows' stamps"""

    def __init__(self, mod, coin, sym, days, store, packs, expected):
        self.present = {}; T, A, Q, G, pps = [], [], [], [], []
        for D in days:
            pk = reader(mod, coin, sym, D, store, packs, expected).pack(D)   # M:r16_checksum_stops_the_run
            self.present[D] = pk['meta']['status'] != 'NO_FILE'               # M:r9_no_file
            T.append(pk['t']); A.append(pk['arr']); Q.append(pk['bid_px'] + pk['ask_px']); G.append(~pk['bad'])   # M:r6_mid_sum_bid_plus_ask M:r5_bad_never_stands
            pps.append(int(pk['meta']['pp']) if len(pk['t']) else 0)
        self.pp = max(pps) if pps else 0
        Q = [q * 10 ** (self.pp - p) for q, p in zip(Q, pps)]                 # one price scale for the days read as one
        t, a, q, g = (np.concatenate(x) if x else np.zeros(0, np.int64) for x in (T, A, Q, G))
        g = g.astype(bool); tg, ag, self.qg = t[g], a[g], q[g].astype(np.int64)
        self.kg = np.maximum(tg, ag)                                         # M:r5_stands_when_stamped_and_received
        o = np.argsort(self.kg, kind='stable'); ks = self.kg[o]; pm = np.maximum.accumulate(o) if len(o) else o
        last = np.flatnonzero(np.r_[ks[1:] != ks[:-1], True]) if len(ks) else np.zeros(0, np.int64)
        self.K = ks[last]; self.S = pm[last]                                 # M:r5_last_row_in_file_order_stands
        self.QS = self.qg[self.S]
        self.bad_t = np.sort(t[~g]); self.bad_none = {D for D, x, gg in zip(days, T, G) if np.any((~gg) & (x < 0))}


_RD = {}


def reader(mod, coin, sym, D, store, packs, expected):
    """the reader of (coin, D): the first packs folder holding a fresh pack, else the last (where the reader builds it)"""
    fs = packs if isinstance(packs, (list, tuple)) else [packs or os.path.join(PT.PACKS, mod.PACK_DIR)]
    src = mod.path_of(store or mod.STORE, sym, D); pick = fs[-1]
    for f in fs[:-1]:
        if os.path.exists(src) and mod.pack_fresh(os.path.join(f, sym, '%s.npz' % D), src):
            pick = f; break
    k = (mod.STREAM, sym, pick, store, id(expected))
    if k not in _RD:
        cls = mod.BookTickerReader if mod is BT else mod.QuotesReader
        _RD[k] = cls(coin, store=store or mod.STORE, expected=expected, symbol=sym, packs=pick)
    return _RD[k]


def read(B, e, W):
    """(reason, i0, b) of a value of window W minutes at e: i0 the state in force at e, b one past the last state at or before e + W"""
    if not all(B.present.get(D, False) for D in needed(e, W)):
        return 'NO_FILE', None, None                                         # M:r9_no_file_first_not_stale
    i0 = int(np.searchsorted(B.K, e, side='right')) - 1
    if i0 < 0:
        return 'FEED_HOLE', None, None                                       # M:r7_no_row_in_force
    kj = int(B.kg[B.S[i0]])
    if e - kj > GAP:
        return 'FEED_HOLE', None, None                                       # M:r7_entry_row_at_most_30s_old
    end = e + W * MIN; a = int(np.searchsorted(B.K, kj, side='left')); b = int(np.searchsorted(B.K, end, side='right'))
    seg = B.K[a:b]
    if (len(seg) > 1 and int(np.max(np.diff(seg))) > GAP) or end - int(seg[-1]) > GAP:
        return 'FEED_HOLE', None, None                                       # M:r9_silent_over_30s_inside_the_span
    return None, i0, b


def records(Kw, Qw, e):
    """(t, q) of the new highs and of the new lows of the mid sum over the states (the entry's first)"""
    up = np.maximum.accumulate(Qw); dn = np.minimum.accumulate(Qw)
    pu = np.r_[0, np.flatnonzero(up[1:] > up[:-1]) + 1]; pd = np.r_[0, np.flatnonzero(dn[1:] < dn[:-1]) + 1]
    tt = Kw - e; tt[0] = 0
    return (tt[pu], Qw[pu]), (tt[pd], Qw[pd])                                # M:r10_new_highs_and_new_lows


def flags_of(B, e, W, coin, off):
    end = e + W * MIN; f = []
    lo = int(np.searchsorted(B.bad_t, e - GAP, side='left')); hi = int(np.searchsorted(B.bad_t, end, side='right'))
    if hi > lo or any(D in B.bad_none for D in needed(e, W)):
        f.append('BAD_INPUT:' + coin)                                        # M:r12_bad_row_inside_the_span_flags
    if off:
        f.append('OFF_ROSTER:' + coin)                                       # M:r4_off_roster_flag
    return ','.join(sorted(f))


def fire_values(B, F, fee_, off, suffix):
    """{name: row} of one fire on one stream (card rules 3 and 5 to 14)"""
    e, side, coin, fid = F['e'], F['side'], F['coin'], F['fid']; out = {}
    rs, i0, b = read(B, e, 0)
    if rs:
        out['S01' + suffix] = (fid, e, None, e, rs == 'FEED_HOLE', rs, '')  # M:r14_entry_as_of_e
    else:
        q0 = int(B.QS[i0])
        out['S01' + suffix] = (fid, e, Decimal(q0) / Decimal(2 * 10 ** B.pp), e, False, None, flags_of(B, e, 0, coin, off))   # M:r7_entry_price_mid
    for s in PATHS:
        W = int(s['window_min']); sign = side if s['entry'] == 'fade' else -side    # M:r3_fade_the_side_ride_the_mirror
        end = e + W * MIN; rs, i0, b = read(B, e, W)
        if rs:
            out[s['setting'] + suffix] = (fid, end, None, end, rs == 'FEED_HOLE', rs, '')   # M:r14_as_of_known_at_end_of_window
            continue
        Kw = np.r_[e, B.K[i0 + 1:b]].astype(np.int64); Qw = np.r_[B.QS[i0], B.QS[i0 + 1:b]].astype(np.int64)
        mi = np.searchsorted(B.K, e + np.arange(W + 1, dtype=np.int64) * MIN, side='right') - 1
        closes = B.QS[mi].astype(np.int64)                                   # M:r10_value_at_each_whole_minute
        (ut, uq), (dt_, dq) = records(Kw, Qw, e)
        hi, lo = ((ut, uq), (dt_, dq)) if sign > 0 else ((dt_, dq), (ut, uq))
        P = Path(e, W, sign, int(B.QS[i0]), fee_, closes, hi[0], hi[1], lo[0], lo[1])
        out[s['setting'] + suffix] = (fid, end, P, end, False, None, flags_of(B, e, W, coin, off))
    return out


def coin_job(job):
    """every fire of one coin: ({fid: {name: row}}, {source: sha16})"""
    coin, sym, off, fires, store, packs, expected, fee_ = job
    days = sorted({D for F in fires for D in needed(F['e'], 240)})          # M:r4_days_read
    res = {F['fid']: {} for F in fires}; src = {}
    for kind, mod, suffix in STREAMS:
        pk = packs.get(kind) if isinstance(packs, dict) else (os.path.join(packs, mod.PACK_DIR) if isinstance(packs, str) else None)
        B = Book(mod, coin, sym, days, store, pk, expected)
        for F in fires:
            res[F['fid']].update(fire_values(B, F, fee_, off, suffix))
        for k, r in list(_RD.items()):
            if k[1] == sym and k[0] == mod.STREAM:
                src.update({os.path.basename(p): h for p, h in r.sources.items()})
                for D in days:
                    r.forget(D)
        del B
    for F in fires:
        if F['kind'] == 'positions':
            res[F['fid']]['S06'] = (F['fid'], F['res'], 1, F['res'], False, None, '')   # M:r13_filled_1_for_a_card_known_at_resolved_t
        else:
            res[F['fid']]['S06'] = (F['fid'], F['e'], None, F['e'], False, 'NO_CARD', '')  # M:r13_no_card_for_a_trigger
    return res, src


def manifest(src, ro, dials, fires):
    lines = ['%s@%s' % (n, h) for n, h in src.items()] + ['%s@%s' % (n, h) for n, h in fires.get('sources', {}).items()] + \
            ['%s@%s' % (os.path.basename(DIALS), dials)] + (['%s@%s' % (os.path.basename(ro[0]), ro[1])] if ro else [])
    return ''.join(x + '\n' for x in sorted(set(lines)))


def _run(D, fires, store, forensics, packs, expected, workers):
    ro = roster(D, forensics); fee_, dials = fee(); sy = ro[2] if ro else {}
    by = {}
    for F in fires['rows']:
        by.setdefault(F['coin'], []).append(F)
    jobs = [(c, sy.get(c, c + 'USDT'), c not in sy, fs, store, packs, expected, fee_) for c, fs in sorted(by.items())]   # M:r4_else_coin_usdt_off_roster
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    rows, src = {}, {}
    for r, s in got:
        rows.update(r); src.update(s)
    return rows, manifest(src, ro, dials, fires)


def day(D, fires, store=None, forensics=PT.FOR, packs=None, expected=None, workers=1):
    """every setting of every fire given, the quotes beside: ({name: [row]}, manifest), rows in the order of the fires given"""
    rows, man = _run(D, fires, store, forensics, packs, expected, workers)
    names = [s['setting'] for s in SET] + [s['setting'] + '.quotes_off' for s in SET if s['setting'] != 'S06']
    return {n: [rows[F['fid']][n] for F in fires['rows']] for n in names}, man


def at(e_us, fire, fires, store=None, forensics=PT.FOR, packs=None, expected=None, workers=1):
    """the read at the moment e of one fire (a row of fires['rows']): ({name: row}, manifest)"""
    one = dict(fires, rows=[fire]); D = day_of(fire['e'])
    rows, man = _run(D, one, store, forensics, packs, expected, 1)
    out = {}
    for n, r in rows[fire['fid']].items():
        out[n] = (r[0], e_us, None, e_us, False, 'NOT_YET', '') if e_us < r[3] else r   # M:r14_not_yet_before_known_at
    return out, man


def stamp_rows(name, rows, manifest_text, D, entries=None):
    """the 8 stamps of each row; entries {fid: e_us} gives age_at_entry (e less as_of: negative for hindsight)"""
    src = [('SOURCE_TRUTH_PATH_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    out = []
    for fid, P, v, ka, st, rs, fl in rows:
        out.append(ST.stamp('%s:%s' % (name, fid), v, PRODUCER, src, P, ka, (entries or {}).get(fid), GAP // US, st, rs,
                            [x for x in fl.split(',') if x]))
    return out
