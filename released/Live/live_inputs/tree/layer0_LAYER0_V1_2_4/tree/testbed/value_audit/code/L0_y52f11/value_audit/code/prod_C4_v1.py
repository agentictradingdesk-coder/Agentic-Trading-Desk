#!/usr/bin/env python3
"""prod_C4_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C4 volatility, written from its card
registers/CARD_C4_V1.md (17 rules, part 3) and its settings registers/SETTINGS_C4_V1.tsv (11 settings), nothing else. It reads the top
of the book only through prod_reader_book_ticker_v2.py (quotes beside, switched off, through prod_reader_quotes_v2.py) and stamps
through prod_stamper_v2.py. No clock, no randomness, no file written by itself (the readers build their packs): same inputs, same rows.
  day(D)          every setting at each of the 1,440 minute ends of D: S01 to S05 per roster coin, S06 to S11 for BTC, with the variants
                  beside, switched off: <S>.quotes_off (S01 to S10), <S>.step60_off (S01 to S05, S10), <S>.step1_off (S06 to S09),
                  <S>.plain_off (S04, S05, S10)
  at(e_us, coin)  the read at a moment e: a fire-second setting's window ends at e; S08 and S09 give the last full minute with the
                  window ending at e beside (<S>.fire_second_off); S01 to S05 for the coin named, S06 to S11 for BTC
Both return ({name: [row]} or {name: row}, the source manifest); a row is (coin, as_of_us, value or None, known_at_us, stale,
empty_reason, flags): the value is the decimal rounded once to 6 places and written without trailing zeros (a str, '0.995033', '1').
The windows are read on a grid of whole-second samples (rule 4); their sums in blocks of 60 samples aligned to the window ends, the same
function for day() and at(). packs: the root of the readers' packs (default paths_v1.PACKS); packs_new: a root where a pack that is not
already fresh under packs is built (so a run never rebuilds a shared pack in place). Every rule is one line marked '# M:r<n>_<name>'."""
import csv, datetime, hashlib, math, os, sys
from decimal import Decimal, ROUND_HALF_UP
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_book_ticker_v2 as BT
import prod_reader_quotes_v2 as QT
import prod_stamper_v2 as ST
US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US; DS = 86_400
KNOWN_US = 30 * US                                                                       # M:r3_known_30s
STALE_S = 30
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_C4_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
SP = {s['setting']: s for s in SET}
COIN_SET = [s['setting'] for s in SET if s['scope'] == 'coin']                          # M:r11_coin_settings
BTC_SET = [s['setting'] for s in SET if s['scope'] == 'BTC']                            # M:r11_btc_settings
STREAMS = {'bt': (BT, BT.BookTickerReader), 'q': (QT, QT.QuotesReader)}                  # M:r16_quotes_beside
PRODUCER = [os.path.abspath(__file__), BT.THIS, QT.THIS, os.path.abspath(ST.__file__), SETTINGS]
Q6 = Decimal('0.000001')


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                      # M:r11_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r11_binance_symbol


def fmt(d):
    s = format(d.normalize(), 'f')
    return '0' if s in ('0', '-0') else s                                                # M:r8_zero_without_sign


def r6(x):
    return fmt(Decimal(x).quantize(Q6, rounding=ROUND_HALF_UP))                          # M:r6_round_once_half_up


def r6q(num, den):
    """the exact quotient num / den (ints, den > 0) rounded once to 6 decimals, half away from 0"""
    n = (abs(num) * 2_000_000 + den) // (2 * den)                                        # M:r8_exact_half_away
    return fmt(Decimal(n if num >= 0 else -n).scaleb(-6))


def reader(key, coin, sym, d, store, packs, packs_new, expected):
    mod, cls = STREAMS[key]
    rd = cls(coin, store=store, expected=expected, symbol=sym, packs=os.path.join(packs, mod.PACK_DIR))
    if packs_new:
        p = mod.path_of(store, sym, d)
        if os.path.exists(p) and not mod.pack_fresh(os.path.join(packs, mod.PACK_DIR, sym, '%s.npz' % d), p):
            rd = cls(coin, store=store, expected=expected, symbol=sym, packs=os.path.join(packs_new, mod.PACK_DIR))
    return rd


def _apply(pk, taus, fday, t, arr, px, pp, di, only):
    """the last good row of this file, in file order, stamped at or before and received by each sample (rule 1)"""
    good = ~pk['bad']; gi = np.flatnonzero(good)
    if len(gi) == 0:
        return
    v = np.maximum(pk['t'][gi], pk['arr'][gi])
    if len(v) < 2 or bool(np.all(v[1:] >= v[:-1])):
        p = np.searchsorted(v, taus, 'right') - 1
        row = gi[np.maximum(p, 0)]; hit = p >= 0                                        # M:r1_in_force_sorted
    else:
        o = np.argsort(v, kind='stable'); vs = v[o]; best = np.maximum.accumulate(gi[o])
        p = np.searchsorted(vs, taus, 'right') - 1
        row = best[np.maximum(p, 0)]; hit = p >= 0                                      # M:r1_in_force_last_in_file_order
    if only is not None:
        hit &= only
    r = row[hit]
    fday[hit] = di; t[hit] = pk['t'][r]; arr[hit] = pk['arr'][r]                        # M:r1_later_file_wins
    px[hit] = pk['bid_px'][r] + pk['ask_px'][r]; pp[hit] = pk['meta']['pp']             # M:r2_mid_exact


def top(key, coin, sym, D, taus, store, packs, packs_new, expected):
    """the top in force at each sample of taus on one stream: dict(fday (-9 none), t, arr, num (2 x mid x 10^S), known, there, bads)"""
    n = len(taus); fday = np.full(n, -9, np.int8); t = np.zeros(n, np.int64); arr = np.zeros(n, np.int64)
    px = np.zeros(n, np.int64); pp = np.zeros(n, np.int64); there, bads, sources = {}, [], {}
    for di, only in ((-1, None), (0, None), (-2, 'fill')):
        if only == 'fill':
            only = fday == -9
            if not only.any():
                continue                                                                 # M:r5_day_before_only_when_needed
        d = shift(D, di)
        rd = reader(key, coin, sym, d, store, packs, packs_new, expected)
        pk = rd.pack(d)                                                                  # M:r15_checksum
        there[di] = pk['meta']['status'] != 'NO_FILE'                                    # M:r5_missing_or_part
        sources.update(rd.sources)
        if there[di] and len(pk['t']):
            _apply(pk, taus, fday, t, arr, px, pp, di, only)
            b = np.flatnonzero(pk['bad']); bads += list(zip(pk['t'][b].tolist(), pk['arr'][b].tolist()))
        rd.forget(d); del pk
    S = int(pp.max()) if n else 0
    num = px * np.power(10, S - pp)                                                      # M:r2_one_scale
    known = (fday != -9) & (taus - t <= KNOWN_US)                                        # M:r3_known
    return dict(fday=fday, t=t, arr=arr, num=num, known=known, there=there, bads=bads, sources=sources)


class Grid:
    """one stream's samples (whole seconds) and the sums the windows read, in blocks of 60 samples aligned to the end E"""

    def __init__(self, T, taus, d0, E):
        self.T, self.taus, self.E = T, taus, E
        num = T['num']; n = len(num)
        self.dd = (taus - d0) // DAY
        self.unk = np.concatenate([[0], np.cumsum(~T['known'])])                         # M:r4_every_sample
        a, b = num[:-1], num[1:]; ch = (a != b) & (a > 0) & (b > 0)
        r2 = np.zeros(n); q = (b[ch].astype(np.float64) / a[ch].astype(np.float64)).tolist()
        r2[np.flatnonzero(ch) + 1] = [x * x for x in map(math.log, q)]                  # M:r6_log_returns
        J = E // 60; self.J = J; lo = E - 60 * J + 1
        blk = r2[lo:E + 1].reshape(J, 60).tolist()
        self.bsum = [math.fsum(x) for x in blk]                                          # M:r6_fsum
        R = np.arange(lo + 59, E + 1, 60); A, B = num[R - 60], num[R]
        c60 = (A != B) & (A > 0) & (B > 0); s60 = np.zeros(J)
        s60[c60] = [x * x for x in map(math.log, (B[c60].astype(np.float64) / A[c60].astype(np.float64)).tolist())]
        self.s60 = s60.tolist()                                                          # M:r16_step60
        self.p60 = np.concatenate([[0], np.cumsum(np.abs(B - A))]).tolist()              # M:r8_path_60s
        self.p1 = np.concatenate([[0], np.cumsum(np.abs(np.diff(num)))]).tolist()        # M:r16_step1_path
        self.bmax = T['arr'][lo:E + 1].reshape(J, 60).max(axis=1).tolist()                # M:r13_known_at_blocks
        self.bad = np.array(T['bads'], dtype=np.int64).reshape(-1, 2)
        self.cache = {}

    def win(self, i, W):
        """the reason the window of W s ending at sample i has no value (rules 4 and 5), else None"""
        lo = i - W; d1, d2 = int(self.dd[lo]), int(self.dd[i]); need = list(range(d1, d2 + 1))
        if int(self.T['fday'][lo]) != d1:
            need = [d1 - 1] + need                                                       # M:r5_day_before_first_moment
        if any(not self.T['there'].get(d, False) for d in need):
            return 'NO_FILE'                                                             # M:r5_no_file_before_hole
        if self.unk[i + 1] - self.unk[lo] > 0:
            return 'TOP_HOLE'                                                            # M:r4_known_every_sample
        return None

    def q(self, i, W, step):
        k = (i, W, step)
        if k not in self.cache:
            m = (self.E - i) // 60; n = W // 60
            self.cache[k] = math.fsum((self.bsum if step == 1 else self.s60)[self.J - m - n:self.J - m])   # M:r6_sum_of_squares
        return self.cache[k]

    def er(self, i, W, step, signed):
        num = self.T['num']
        if step == 60:
            m = (self.E - i) // 60; n = W // 60; path = self.p60[self.J - m] - self.p60[self.J - m - n]   # M:r8_path
        else:
            path = self.p1[i] - self.p1[i - W]                                           # M:r16_step1
        net = int(num[i]) - int(num[i - W])                                              # M:r8_net
        if path == 0:
            return None, 'NO_MOVE'                                                       # M:r8_no_move
        return r6q(net if signed else abs(net), path), None                              # M:r8_abs_or_signed

    def ka(self, i, W):
        m = (self.E - i) // 60; n = W // 60
        return max(int(self.T['arr'][i - W]), max(self.bmax[self.J - m - n:self.J - m]))  # M:r13_latest_arrival

    def flagged(self, i, W):
        b = self.bad
        if not len(b):
            return False
        e, s = int(self.taus[i]), int(self.taus[i - W])
        return bool(((b[:, 0] >= s) & (b[:, 0] <= e) & (b[:, 1] <= e)).any())             # M:r12_bad_row_in_window


def ev(G, i, sid, step=None, plain=False):
    """(value or None, reason or None, known_at_us, flagged) of setting sid at sample i of grid G"""
    s = SP[sid]; kind = s['kind']; w = int(s['window_s']); base = int(s['base_s']) if s['base_s'] else 0
    if kind == 'implied vol':
        return None, 'NO_READER', None, False                                            # M:r10_no_reader
    W = base or w
    rs = G.win(i, W)                                                                     # M:r7_base_window
    if rs:
        return None, rs, None, False
    if kind == 'rv':
        v = r6(100 * math.sqrt(G.q(i, w, step or 1)))                                    # M:r6_rv_percent
    elif kind in ('ER', 'ER signed'):
        v, rs = G.er(i, w, step or 60, kind == 'ER signed')
        if rs:
            return None, rs, None, False
    else:
        ql, qs = G.q(i, base, step or 1), G.q(i, w, step or 1)
        if ql == 0:
            return None, 'NO_MOVE', None, False                                          # M:r7_r9_no_move
        v = r6(math.sqrt(qs / ql) if plain else math.sqrt((qs / w) / (ql / base)))       # M:r7_r9_per_unit_of_time M:r16_plain
    return v, None, G.ka(i, W), G.flagged(i, W)


VARS = {'rv': ('quotes', 'step60'), 'rv ratio': ('quotes', 'step60', 'plain'), 'ER': ('quotes', 'step1'),
        'ER signed': ('quotes', 'step1'), 'vol ratio': ('quotes', 'step60', 'plain'), 'implied vol': ()}   # M:r16_variants


def row(who, P, r):
    v, rs, ka, fl = r
    if rs is not None:
        return (who, P, None, P, rs == 'TOP_HOLE', rs, '')                               # M:r4_stale M:r12_empty_no_flag M:r13_empty_at_e
    return (who, P, v, ka, False, None, 'BAD_ROW:%s' % who if fl else '')


def evals(Gb, Gq, i, sid, who, P):
    out = {sid: row(who, P, ev(Gb, i, sid))}
    for vn in VARS[SP[sid]['kind']]:
        r = ev(Gq, i, sid) if vn == 'quotes' else ev(Gb, i, sid, step=60) if vn == 'step60' else ev(Gb, i, sid, step=1) if vn == 'step1' else ev(Gb, i, sid, plain=True)
        out['%s.%s_off' % (sid, vn)] = row(who, P, r)
    return out


def grids(coin, sym, D, taus_list, store, packs, packs_new, expected):
    d0 = BT.d0_us(D); allt = np.concatenate(taus_list); out, src = {}, {}
    for key in ('bt', 'q'):
        T = top(key, coin, sym, D, allt, store, packs, packs_new, expected); src.update(T['sources']); gs, o = [], 0
        for tl in taus_list:
            sl = slice(o, o + len(tl)); o += len(tl)
            Tp = dict(T, fday=T['fday'][sl], t=T['t'][sl], arr=T['arr'][sl], num=T['num'][sl], known=T['known'][sl])
            gs.append(Grid(Tp, tl, d0, len(tl) - 1))
        out[key] = gs
    return out, src


def coin_job(job):
    """one coin's rows at the 1,440 minute ends of D: its S01 to S05 when it is a roster coin, S06 to S11 when it is BTC"""
    coin, sym, D, on_roster, btc, store, packs, packs_new, expected = job
    d0 = BT.d0_us(D); taus = d0 - DAY + US * np.arange(DS + 86_340 + 1, dtype=np.int64)  # M:r17_minute_ends_of_D
    G, src = grids(coin, sym, D, [taus], store, packs, packs_new, expected)
    Gb, Gq = G['bt'][0], G['q'][0]; out = {}
    sets = (COIN_SET if on_roster else []) + (BTC_SET if btc else [])
    for k in range(1440):
        i = DS + 60 * k; P = int(taus[i])
        for sid in sets:
            for name, r in evals(Gb, Gq, i, sid, coin, P).items():
                out.setdefault(name, []).append(r)
    return coin, out, src


def _jobs(ro, D, store, packs, packs_new, expected):
    coins = ro[2] if ro else []
    jobs = [(c, s, D, True, c == 'BTC', store, packs, packs_new, expected) for c, s in coins]
    if not any(c == 'BTC' for c, s in coins):
        jobs.append(('BTC', 'BTCUSDT', D, False, True, store, packs, packs_new, expected))   # M:r11_btc_with_or_without_roster
    return sorted(jobs, key=lambda j: j[0] != 'BTC')


def manifest(ro, files):
    lines = ['%s@%s' % (os.path.basename(p), h) for p, h in files.items()] + (['%s@%s' % (os.path.basename(ro[0]), ro[1])] if ro else [])
    text = ''.join(l + '\n' for l in sorted(set(lines)))
    return text, hashlib.sha256(text.encode()).hexdigest()[:16]


def day(D, store=None, packs=None, packs_new=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    store = store or PT.STORE; packs = packs or PT.PACKS
    ro = roster(D, forensics); jobs = _jobs(ro, D, store, packs, packs_new, expected)
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(min(workers, len(jobs))) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    out, files = {}, {}
    for c, o, f in got:
        files.update(f)
        for name, rs in o.items():
            out.setdefault(name, []).extend(rs)
    return out, manifest(ro, files)[0]


def at(e_us, coin=None, store=None, packs=None, packs_new=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named and for BTC: ({name: row}, manifest text)"""
    store = store or PT.STORE; packs = packs or PT.PACKS
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = BT.d0_us(D); m_r = e_us - (e_us - d0) % MIN                                     # M:r14_last_full_minute
    tl = [e_us - DAY + US * np.arange(DS + 1, dtype=np.int64)]
    if m_r != e_us:
        tl.append(m_r - DAY + US * np.arange(DS + 1, dtype=np.int64))
    ro = roster(D, forensics); coins = dict(ro[2]) if ro else {}; out, files = {}, {}
    want = {}
    if coin and coin in coins:
        want[coin] = [coins[coin], True, coin == 'BTC']
    if 'BTC' in want:
        want['BTC'][2] = True
    else:
        want['BTC'] = [coins.get('BTC', 'BTCUSDT'), False, True]
    for c, (sym, on_roster, btc) in want.items():
        G, src = grids(c, sym, D, tl, store, packs, packs_new, expected); files.update(src)
        Ge = (G['bt'][0], G['q'][0]); Gm = (G['bt'][-1], G['q'][-1])
        for sid in (COIN_SET if on_roster else []) + (BTC_SET if btc else []):
            if SP[sid]['window_ends_at'] == 'fire second':
                out.update(evals(Ge[0], Ge[1], DS, sid, c, e_us))                         # M:r14_fire_second_window
            else:
                out.update(evals(Gm[0], Gm[1], DS, sid, c, m_r))                          # M:r14_minute_end_record
                out[sid + '.fire_second_off'] = row(c, e_us, ev(Ge[0], DS, sid))
    if coin and ro is None:
        for sid in COIN_SET:
            out[sid] = (coin, e_us, None, e_us, False, 'NO_ROSTER', '')                  # M:r11_coin_no_roster
    return out, manifest(ro, files)[0]


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through the stamper; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_C4_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
