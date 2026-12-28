#!/usr/bin/env python3
"""prod_C1_v5.py (CLK for the JUDGE, 7 Oct 2026 13:3xZ, DRAFT; FOR CLK 12:31:06Z and 13:23:53Z SPEED: a peak of 6 GB at most, the output
byte-identical). PAPER F258. EDITION 5 = edition 4 (prod_C1_v4.py, installed) with the same values from less memory, no rule changed (pool
8834: 16.4 GB; one coin, ETH of 20 Jul, 4,594 MB; the parent holds every coin's results and then the rows): (1) day(..., budget_mb) runs
the coins through pool_budget_v2 (heaviest first, at most budget_mb of expected peaks at once, one coin per process; budget_mb None: Pool.map
as edition 4); (2) day() makes its rows with _rows_free, which lets each coin's own results go once their rows are made (the market's
results kept until the market rows are made); _rows is unchanged for the producers that import it (C5, C2). Every other line is edition 4's.
EDITION 4: prod_C1_v4.py (CLK for the JUDGE, 6 Oct 2026, board p4). PAPER F258. EDITION 4 = edition 3 (prod_C1_v3.py 9e8be90c7710975f) + RULE 18 of
CARD_C1_V10.md, the clock (the owner, 5 Oct 2026, ruling 3 B, 1j 17:10Z; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv
b2fe2847661005db): day(D) gives each setting at every step of its own clock, SETTINGS_C1_V3.tsv step_s: S01 and S08 every 5 s (the 17,280
moments 00:00:00 to 23:59:55), S02 and S09 every 30 s (the 2,880 moments 00:00:00 to 23:59:30), each with its quotes variant beside, every
other setting at the 1,440 minute ends as before; a step's value is the setting's value at that moment (the window ends there, for the
minute-end settings S08 and S09 too); every minute end is a step of every clock and its row is edition 3's; at(e) is unchanged.
Nothing else changes. EDITION 3: prod_C1_v3.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prod_C1_v2.py (886a2386d3473095) for registers/CARD_C1_V7.md and
SETTINGS_C1_V2.tsv: S25 g_ret_60s (rule 16: the coin's mid return over the 60 s ending at e, a fraction, 8 decimals; a fire-second setting
like S01 to S07, in day() at the minute ends and in at() at e) and, in at() only, S25.engine_off (rule 17: the engine's flow.ret_60s of
the coin's fire at e, read through prod_reader_fire_list_v1.py, unrounded; NO_FILE, NO_FIRE, NO_FIELD); at() takes fid= to name the fire.
No other line changed. Edition 2's docstring follows.
prod_C1_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prod_C1_v1.py e06d875acb82843a for CARD_C1_V5.md: the owner's ruling 5 of 5 Oct 2026 keeps
N.mid_slope_10s_bps and N.mid_slope_30s_bps as S08 and S09, the mid's return over 10 s and 30 s in basis points; no line of code changed). PAPER F258. STEP 2 (build): THE PRODUCER OF C1 price_return, written from its
card registers/CARD_C1_V5.md (part 3, rules 1 to 15, the rules of CARD_C1_V2.md) and its settings registers/SETTINGS_C1_V1.tsv (24 settings), nothing else. The
return of the mid of the top of book over a window ending at a moment, for a roster coin (S01 to S14), for BTC (S15 to S21) or the
market median (S22 to S24), in percent (S08, S09 in basis points). It reads only through prod_reader_book_ticker_v2.py (the quotes
variant through prod_reader_quotes_v2.py) and stamps through prod_stamper_v2.py. No clock, no randomness, no file written by itself
(the readers keep their packs: of a planted store inside it, <store>/_packs).
  day(D)            every setting at each of the 1,440 minute ends of D: per roster coin, for BTC and the market, with the variants
                    beside, switched off: <setting>.quotes_off, and for the market <setting>.strict_off and <setting>.coverage
  at(e_us, coin)    the read at a moment e: a minute-end setting gives the last full minute, with the window ending at e beside
                    (<setting>.fire_second_off); a fire-second setting gives the window ending at e; for the coin named, BTC and the market
Both return ({name: [row]} or {name: row}, the source manifest); a row is (coin, BTC or MARKET, as_of_us, value or None, known_at_us,
stale, empty_reason, flags); a value is a Decimal rounded once (rule 8); stamp_rows() turns rows into the 8 stamps. Every rule is one
line marked '# M:r<n>_<name>' (n = the card's rule number). A day of BTC's book_ticker is 1.6 GB in memory: run real days on the runner."""
import csv, datetime, hashlib, os, sys
from fractions import Fraction
from decimal import Decimal
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_book_ticker_v2 as RB
import prod_reader_quotes_v2 as RQ
import prod_reader_fire_list_v1 as RF
import prod_stamper_v2 as ST
import pool_budget_v2 as PB
US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_C1_V3.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
AGE_US = 30 * US                                                                           # M:r4_known_within_30s
STEP = {s['setting']: int(s['step_s']) for s in SET}                                       # M:r18_step_of_each_setting
assert all(v in (5, 30, 60) for v in STEP.values()) and all(STEP[s['setting']] == 60 for s in SET if s['scope'] == 'market'), STEP
GRID_US = min(STEP.values()) * US                                                          # M:r18_every_step_is_on_the_finest
assert all((v * US) % GRID_US == 0 for v in STEP.values())
ORDER = ('NO_FILE', 'BOOK_HOLE')                                                           # M:r5_reason_order
STALE_REASONS = {'BOOK_HOLE'}                                                              # M:r4_hole_is_stale
STALE_S = 30
UNIT = {'pct': (100, 6), 'bps': (10_000, 4), 'frac': (1, 8)}                               # M:r6_percent_or_bps M:r8_places M:r16_fraction_8_places
STREAMS = {'B': (RB.BookTickerReader, 'book_ticker_v2'), 'Q': (RQ.QuotesReader, 'quotes_v2')}
PRODUCER = [os.path.abspath(__file__), RB.THIS, RQ.THIS, RF.THIS, os.path.abspath(ST.__file__), SETTINGS]
ENG_TYPES = ('CUSUM', 'CUSUM_W30', 'CUSUM_W40')                                              # M:r17_engine_cusum_types


def day_start(D):
    return RB.d0_us(D)


def day_of(us):
    return datetime.datetime.fromtimestamp(us // US, datetime.timezone.utc).strftime('%Y%m%d')


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                           # M:r11_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r11_roster_symbols


def window_start(s, e):
    if s['window_s'] == 'day':
        return day_start(day_of(e))                                                         # M:r3_day_from_midnight
    return e - int(s['window_s']) * US                                                      # M:r3_start_e_minus_w


def half_away(n, d):
    """n / d (d > 0) rounded to a whole number, a tie away from 0"""
    q = (2 * abs(n) + d) // (2 * d)                                                         # M:r8_tie_away_from_zero
    return q if n >= 0 else -q


def shown(q, places):
    return Decimal(q).scaleb(-places)                                                       # M:r8_never_minus_zero


def standing(pk, taus):
    """rule 2 on one file: for each tau the index of the last good row in file order stamped at or before tau and received by tau,
    -1 when none: the good rows ordered by max(stamp, arrival) (stable), the largest file index among those with that key <= tau"""
    if pk['meta']['status'] != 'OK' or len(pk['t']) == 0:
        return np.full(len(taus), -1, np.int64)
    good = np.flatnonzero(~pk['bad'])                                                       # M:r2_bad_row_never_stands
    if len(good) == 0:
        return np.full(len(taus), -1, np.int64)
    key = np.maximum(pk['t'][good], pk['arr'][good])                                        # M:r2_stamped_and_received_by_tau
    if not bool(np.all(key[1:] >= key[:-1])):
        o = np.argsort(key, kind='stable'); good, key = good[o], key[o]
    pm = np.maximum.accumulate(good)                                                        # M:r2_last_in_file_order
    pos = np.searchsorted(key, np.asarray(taus, np.int64), side='right') - 1
    return np.where(pos >= 0, pm[np.maximum(pos, 0)], -1).astype(np.int64)


class Tops:
    """one coin's tops of one stream at the moments asked, read one day at a time through the stream reader (rules 1, 2, 4, 5)"""

    def __init__(self, coin, sym, stream, store=None, packs=None, expected=None):
        R, pd_ = STREAMS[stream]
        store = store or PT.STORE
        packs = packs or (os.path.join(store, '_packs', pd_) if os.path.abspath(store) != os.path.abspath(PT.STORE) else None)
        self.rd = R(coin, store=store, expected=expected, symbol=sym, packs=packs)          # M:r15_checksum

    def get(self, taus):
        """{tau: (reason, S, pp, stamp, arrival)}: S = best bid + best ask in units of 10^-pp (the mid is S / 2 / 10^pp)"""
        taus = sorted(set(int(x) for x in taus)); byday = {}
        for x in taus:
            byday.setdefault(day_of(x), []).append(x)
        out, carry, days = {}, {}, sorted(byday)
        for k, d in enumerate(days):
            pk = self.rd.pack(d); st = pk['meta']['status']
            arr_t = byday[d] + (byday.get(shift(d, 1), []))
            j = standing(pk, arr_t) if st != 'NO_FILE' else np.full(len(arr_t), -1, np.int64)
            res = {}
            for x, i in zip(arr_t, j):
                res[x] = ('NO_FILE',) if st == 'NO_FILE' else (None if i < 0 else
                         ('', int(pk['bid_px'][i]) + int(pk['ask_px'][i]), pk['meta']['pp'], int(pk['t'][i]), int(pk['arr'][i])))
            self.rd.forget(d); del pk
            for x in byday[d]:
                out[x] = res[x]                                                             # M:r2_file_of_tau_day
            carry[shift(d, 1)] = {x: res[x] for x in byday.get(shift(d, 1), [])}
        for d in days:
            need = [x for x in byday[d] if out[x] is None]
            if not need:
                continue
            if d in carry:
                fb = carry[d]
            else:
                pk = self.rd.pack(shift(d, -1)); st = pk['meta']['status']
                j = standing(pk, need) if st != 'NO_FILE' else np.full(len(need), -1, np.int64)
                fb = {x: (('NO_FILE',) if st == 'NO_FILE' else (None if i < 0 else
                      ('', int(pk['bid_px'][i]) + int(pk['ask_px'][i]), pk['meta']['pp'], int(pk['t'][i]), int(pk['arr'][i]))))
                      for x, i in zip(need, j)}
                self.rd.forget(shift(d, -1)); del pk
            for x in need:
                out[x] = fb[x] if fb[x] is not None else ('BOOK_HOLE',)                    # M:r2_fallback_day_before
        for x, r in out.items():
            if r[0] == '' and x - r[3] > AGE_US:
                out[x] = ('BOOK_HOLE',)                                                     # M:r4_older_than_30s_is_hole
        return out

    def sources(self):
        return dict(self.rd.sources)


def ret(te, ts, unit):
    """rules 5 to 8: (reason or None, shown Decimal or None, exact Fraction or None, known_at or None) of the window from ts to te"""
    rs = [r for r in ORDER if r in (te[0], ts[0])]
    if rs:
        return rs[0], None, None, None                                                      # M:r7_empty_with_reason
    mult, places = UNIT[unit]
    num = te[1] * 10 ** ts[2] - ts[1] * 10 ** te[2]; den = ts[1] * 10 ** te[2]             # M:r6_return_exact
    q = half_away(num * mult * 10 ** places, den)                                           # M:r8_round_once
    return None, shown(q, places), Fraction(num * mult, den), max(te[4], ts[4])            # M:r13_known_at_later_arrival


def own(points, sid, d0):
    """rule 18: the points of setting sid's own clock in the day call (d0 given); every point in the call at a moment (d0 None)"""
    return points if d0 is None else [P for P in points if (P - d0) % (STEP[sid] * US) == 0]   # M:r18_own_step


def coin_job(job):
    """one coin: every setting it serves at each point of its own clock, book and quotes: ({(setting, stream): [ret()]}, sources)"""
    coin, sym, points, store, packs, expected, on_roster, d0 = job
    sets = [s for s in SET if (on_roster and s['scope'] in ('coin', 'market')) or (coin == 'BTC' and s['scope'] == 'BTC')]
    pts = {s['setting']: own(points, s['setting'], d0) for s in sets}
    taus = {P for s in sets for P in pts[s['setting']]} | {window_start(s, P) for s in sets for P in pts[s['setting']]}
    out, src = {}, {}
    for S in 'BQ':
        tp = Tops(coin, sym, S, store, packs, expected); top = tp.get(taus)
        for s in sets:
            out[(s['setting'], S)] = [ret(top[P], top[window_start(s, P)], s['unit']) for P in pts[s['setting']]]   # M:r18_value_at_the_step M:r18_quotes_at_its_base_step
        src.update(tp.sources())
    return coin, out, src


def coin_row(who, P, r):
    reason, val, fr, ka = r
    if reason is not None:
        return (who, P, None, P, reason in STALE_REASONS, reason, '')                      # M:r7_never_zero_when_empty
    return (who, P, val, ka, False, None, '')


def market_rows(P, res, unit):
    """res = [(coin, ret())] of the roster coins: (value, strict, coverage) rows of the market at P (rules 9, 13, 14)"""
    cnt = [(c, r) for c, r in res if r[0] is None]; left = {c: r[0] for c, r in res if r[0] is not None}
    common = lambda v: (lambda s: s.pop() if len(s) == 1 else 'ALL_COINS_EMPTY')(set(v))   # M:r9_common_reason
    if not cnt:
        e = ('MARKET', P, None, P, all(v in STALE_REASONS for v in left.values()), common(left.values()), '')   # M:r9_empty_none_counted
        return e, e, ('MARKET', P, 0, P, False, None, '')
    v = sorted(r[2] for c, r in cnt); n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2                          # M:r9_median_mean_of_two_middle
    mult, places = UNIT[unit]
    val = ('MARKET', P, shown(half_away(med.numerator * 10 ** places, med.denominator), places), max(r[3] for c, r in cnt), False, None, '')   # M:r9_round_once
    strict = ('MARKET', P, None, P, False, common(left.values()), '') if left else val    # M:r14_strict_variant
    return val, strict, ('MARKET', P, len(cnt), P, False, None, '')                        # M:r14_coverage


EST_K, EST_B = 13, 300                                                                     # edition 5: MB of peak per MB of book_ticker pack read, plus a base


def _run(points, ro, store, packs, workers, expected, d0=None, budget_mb=None):
    coins = [(c, s) for c, s in (ro[2] if ro else [])]
    jobs = [(c, s, points, store, packs, expected, True, d0) for c, s in coins]
    if 'BTC' not in [c for c, s in coins]:
        jobs.append(('BTC', 'BTCUSDT', points, store, packs, expected, False, d0))         # M:r10_btc_whatever_the_roster
    if budget_mb and workers > 1 and len(jobs) > 1:
        D = day_of(min(points)); est = [PB.est_mb(packs or PT.PACKS, j[1], (shift(D, -1), D), EST_K, EST_B) for j in jobs]
        got = PB.run(coin_job, jobs, workers, budget_mb, est)                               # edition 5: the memory budget
    elif workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    files = {}
    for c, o, f in got:
        files.update(f)
    return got, files, [c for c, s in coins]


def manifest(ro, files):
    lines = ['%s@%s' % (os.path.basename(p), h) for p, h in files.items()] + (['%s@%s' % (os.path.basename(ro[0]), ro[1])] if ro else [])
    text = ''.join(l + '\n' for l in sorted(set(lines)))
    return text, hashlib.sha256(text.encode()).hexdigest()[:16]


def _rows(points, ro, got, rcoins, d0=None):
    """{name: [row]} of every setting at each point of its own clock, its quotes beside, the market with strict and coverage"""
    out = {}
    for c, o, f in got:
        for (sid, S), rs in o.items():
            s = next(x for x in SET if x['setting'] == sid)
            if s['scope'] == 'market':
                continue
            who = 'BTC' if s['scope'] == 'BTC' else c
            name = sid if S == 'B' else sid + '.quotes_off'                                # M:r14_quotes_variant
            out.setdefault(name, []).extend(coin_row(who, P, r) for P, r in zip(own(points, sid, d0), rs))   # M:r18_rows_at_every_step
    for s in [x for x in SET if x['scope'] == 'market']:
        sid = s['setting']
        for S in 'BQ':
            name = sid if S == 'B' else sid + '.quotes_off'
            for k, P in enumerate(own(points, sid, d0)):
                if ro is None:
                    e = ('MARKET', P, None, P, False, 'NO_ROSTER', '')                      # M:r11_market_no_roster
                    v, st, cov = e, e, e
                else:
                    v, st, cov = market_rows(P, [(c, o[(sid, S)][k]) for c, o, f in got if c in rcoins], s['unit'])
                out.setdefault(name, []).append(v)
                if S == 'B':
                    out.setdefault(sid + '.strict_off', []).append(st); out.setdefault(sid + '.coverage', []).append(cov)
    return out


def _rows_free(points, ro, got, rcoins, d0=None):
    """edition 5: _rows, letting each coin's own results go once their rows are made (the market's kept for the market rows)"""
    out = {}
    for c, o, f in got:
        for (sid, S), rs in list(o.items()):
            s = next(x for x in SET if x['setting'] == sid)
            if s['scope'] == 'market':
                continue
            who = 'BTC' if s['scope'] == 'BTC' else c
            name = sid if S == 'B' else sid + '.quotes_off'                                # M:r14_quotes_variant
            out.setdefault(name, []).extend(coin_row(who, P, r) for P, r in zip(own(points, sid, d0), rs))   # M:r18_rows_at_every_step
            del o[(sid, S)], rs                                                            # edition 5: this coin's results let go
    for s in [x for x in SET if x['scope'] == 'market']:
        sid = s['setting']
        for S in 'BQ':
            name = sid if S == 'B' else sid + '.quotes_off'
            for k, P in enumerate(own(points, sid, d0)):
                if ro is None:
                    e = ('MARKET', P, None, P, False, 'NO_ROSTER', '')                      # M:r11_market_no_roster
                    v, st, cov = e, e, e
                else:
                    v, st, cov = market_rows(P, [(c, o[(sid, S)][k]) for c, o, f in got if c in rcoins], s['unit'])
                out.setdefault(name, []).append(v)
                if S == 'B':
                    out.setdefault(sid + '.strict_off', []).append(st); out.setdefault(sid + '.coverage', []).append(cov)
    return out


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, budget_mb=None):
    """every setting at each step of its own clock in D (rule 18; 60 s: the 1,440 minute ends): ({name: [row]}, manifest text)"""
    d0 = day_start(D); points = [d0 + k * GRID_US for k in range(DAY // GRID_US)]              # M:day_call_1440_minute_ends M:r18_steps_of_D
    ro = roster(D, forensics); got, files, rcoins = _run(points, ro, store, packs, workers, expected, d0, budget_mb)
    return _rows_free(points, ro, got, rcoins, d0), manifest(ro, files)[0]               # edition 5


def engine_value(e_us, coin, fid=None, forensics=PT.FOR, store=None, expected=None):
    """rule 17: S25.engine_off, the engine's flow.ret_60s of the coin's fire at e: (Decimal as written or None, reason or None)"""
    import json
    store = store or PT.STORE
    packs = os.path.join(store, '_packs', 'fire_list_v1') if os.path.abspath(store) != os.path.abspath(PT.STORE) else None
    rd = RF.FireListReader(for_root=forensics, packs=packs, expected=expected)                 # M:r17_through_the_fire_list_reader
    pk = rd.pack('engine', day_of(e_us))                                                       # M:r15_r17_checksum_stops_the_run
    if not pk['meta']['has']:
        return None, 'NO_FILE'                                                                 # M:r17_no_engine_file
    cs, tts, mds = pk['meta']['coins'], pk['meta']['trigger_types'], pk['meta']['modes']
    rows = [i for i in range(len(pk['t'])) if int(pk['t'][i]) == e_us and not pk['bad'][i] and not pk['dup'][i]
            and cs[pk['coin'][i]] == coin and tts[pk['trigger_type'][i]] in ENG_TYPES and mds[pk['mode'][i]] == 'EXHAUSTION'
            and (fid is None or str(pk['fid'][i]) == fid)]                                     # M:r17_the_coin_fire_at_e
    if not rows:
        return None, 'NO_FIRE'                                                                 # M:r17_no_fire
    o = pk['raw_off']
    for i in rows:                                                                             # M:r17_first_in_file_order
        r = json.loads(bytes(pk['raw'][o[i]:o[i + 1]]).decode('utf-8'), parse_float=Decimal, parse_int=Decimal)
        fl = r.get('flow')
        if isinstance(fl, dict) and isinstance(fl.get('ret_60s'), Decimal):
            return fl['ret_60s'], None                                                         # M:r17_unrounded_as_written
    return None, 'NO_FIELD'                                                                    # M:r17_no_flow_ret_60s


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, fid=None):
    """the read at the moment e for the coin named, BTC and the market: ({name: row}, manifest text)"""
    D = day_of(e_us); d0 = day_start(D); m_r = e_us - (e_us - d0) % MIN                      # M:r12_last_full_minute
    ro = roster(D, forensics); points = [m_r, e_us]
    got, files, rcoins = _run(points, ro, store, packs, workers, expected)
    rows = _rows(points, ro, got, rcoins); out = {}
    for s in SET:
        sid = s['setting']; who = 'MARKET' if s['scope'] == 'market' else ('BTC' if s['scope'] == 'BTC' else coin)
        for name in [sid, sid + '.quotes_off'] + ([sid + '.strict_off', sid + '.coverage'] if s['scope'] == 'market' else []):
            mine = [r for r in rows.get(name, []) if r[0] == who]
            if s['scope'] == 'coin' and ro is None:
                out[name] = (coin, e_us, None, e_us, False, 'NO_ROSTER', '')                    # M:r11_coin_no_roster
                continue
            if not mine:
                continue
            if s['window_ends_at'] == 'fire second':
                out[name] = mine[1]                                                        # M:r12_fire_second_window
            else:
                out[name] = mine[0]                                                        # M:r12_minute_end_record
                if not name.endswith('.quotes_off'):
                    out[sid + '.fire_second_off'] = mine[1]
                else:
                    out[sid + '.quotes_off.fire_second_off'] = mine[1]
    if coin is not None and 'S25' in out:
        v, rs = engine_value(e_us, coin, fid, forensics, store, expected)
        out['S25.engine_off'] = (coin, e_us, v, e_us, False, rs, '')                          # M:r17_engine_variant_at_only
    return out, manifest(ro, files)[0]


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_C1_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), None if v is None else str(v), PRODUCER, src, P, ka, entry_us, STALE_S, st, rs,
                     [x for x in fl.split(',') if x]) for who, P, v, ka, st, rs, fl in rows]


if __name__ == '__main__':
    import time
    t0 = time.time(); out, man = day(sys.argv[1], workers=int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    print('C1', sys.argv[1], sum(len(v) for v in out.values()), 'rows', '%.1f s' % (time.time() - t0))
