#!/usr/bin/env python3
"""prod_C7_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C7 market_dial, written from its card
registers/CARD_C7_V1.md (12 rules) and settings registers/SETTINGS_C7_V1.tsv (8 settings). Each coin's top at the whole-second samples,
the 30 s known rule and the files (the card's rule 1 = C4 rules 1 to 5) are taken from the proven prod_C4_v1.py (its top()); it reads
only through prod_reader_book_ticker_v2.py (quotes beside through prod_reader_quotes_v2.py) and stamps through prod_stamper_v2.py. No
clock, no randomness, no file written by itself.
  day(D)          every setting at the 1,440 minute ends of D for the market, S01 to S07 with <S>.quotes_off beside
  at(e_us, coin)  the read at a moment e: the last full minute, with the window ending at e beside (<S>.fire_second_off)
Both return ({name: [row]} or {name: row}, the manifest); a row is (MARKET, as_of_us, value or None, known_at_us, stale, empty_reason,
flags), the value a str (percent) rounded once to 6 decimals and written without trailing zeros. S08 dial_pct30d is empty NO_HISTORY
(rule 9). Every rule is one line marked '# M:r<n>_<name>'."""
import csv, datetime, hashlib, os, sys
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_C4_v1 as C4
BT, ST, PT = C4.BT, C4.ST, C4.PT
US, MIN, DAY, DS = C4.US, C4.MIN, C4.DAY, C4.DS
STALE_S = 30; WMAX = 7200
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_C7_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
DIALS = [(s['setting'], int(s['window_s'])) for s in SET if s['kind'] == 'dial']        # M:r3_windows
PRODUCER = [os.path.abspath(__file__), os.path.abspath(C4.__file__), BT.THIS, C4.QT.THIS, os.path.abspath(ST.__file__), SETTINGS]


def win(T, taus, d0, i, W):
    """a coin's reason to be out of the window of W s ending at sample i (rule 1 = C4 rules 3 to 5), else None"""
    lo = i - W; dd = lambda k: int((taus[k] - d0) // DAY); d1, d2 = dd(lo), dd(i); need = list(range(d1, d2 + 1))
    if int(T['fday'][lo]) != d1:
        need = [d1 - 1] + need                                                               # M:r1_day_before
    if any(not T['there'].get(d, False) for d in need):
        return 'NO_FILE'                                                                     # M:r1_no_file_first
    if not bool(T['known'][lo:i + 1].all()):
        return 'TOP_HOLE'                                                                    # M:r1_top_hole
    return None


def coin_ranges(T, taus, d0, ends):
    """{W: [(reason or None, range Fraction or None, known_at, flagged)]} of one coin at the sample indices ends (rules 1, 2, 7, 8)"""
    num = T['num']; out = {}
    bad = np.array(T['bads'], dtype=np.int64).reshape(-1, 2)
    for sid, W in DIALS:
        res = []
        for i in ends:
            rs = win(T, taus, d0, i, W)
            if rs:
                res.append((rs, None, None, False)); continue
            w = num[i - W:i + 1]; hi, lo = int(w.max()), int(w.min())                        # M:r2_high_low
            e, s = int(taus[i]), int(taus[i - W])
            fl = bool(((bad[:, 0] >= s) & (bad[:, 0] <= e) & (bad[:, 1] <= e)).any()) if len(bad) else False   # M:r8_bad_row
            res.append((None, Fraction((hi - lo) * 100, lo), int(T['arr'][i - W:i + 1].max()), fl))   # M:r2_percent_of_low M:r7_known_at
        out[sid] = res
    return out


def market(rows, coins, P):
    """the dial row at P from the coins' (reason, range, known_at, flagged) (rules 3, 4, 8)"""
    ins = [(r[1], r[2], c, r[3]) for c, r in zip(coins, rows) if r[0] is None]
    if not ins:
        rs = sorted(set(r[0] for r in rows))
        common = rs[0] if len(rs) == 1 else 'ALL_COINS_EMPTY'                                 # M:r4_common_reason
        return ('MARKET', P, None, P, bool(rs) and all(x == 'TOP_HOLE' for x in rs), common, '')   # M:r4_stale
    v = sorted(x[0] for x in ins); n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2                           # M:r3_median_mean_of_two
    fl = ','.join(sorted('BAD_ROW:%s' % c for _, _, c, f in ins if f))                       # M:r8_flag_counted_coins
    return ('MARKET', P, C4.r6q(med.numerator, med.denominator), max(x[1] for x in ins), False, None, fl)   # M:r3_round_once


def coin_job(job):
    coin, sym, D, tl, ends, store, packs, packs_new, expected = job
    d0 = BT.d0_us(D); out, src = {}, {}; allt = np.concatenate(tl)
    for key in ('bt', 'q'):                                                                  # M:r11_quotes_beside
        T = C4.top(key, coin, sym, D, allt, store, packs, packs_new, expected); src.update(T['sources']); o, res = 0, []
        for t, en in zip(tl, ends):
            sl = slice(o, o + len(t)); o += len(t)
            Tp = dict(T, fday=T['fday'][sl], t=T['t'][sl], arr=T['arr'][sl], num=T['num'][sl], known=T['known'][sl])
            res.append(coin_ranges(Tp, t, d0, en))
        out[key] = res
    return coin, out, src


def _run(ro, D, tl, ends, store, packs, packs_new, workers, expected):
    jobs = [(c, s, D, tl, ends, store, packs, packs_new, expected) for c, s in ro[2]]       # M:r5_roster_coins
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(min(workers, len(jobs))) as p:
            return p.map(coin_job, jobs, chunksize=1)
    return [coin_job(j) for j in jobs]


def _rows(got, g, key, Ps, suffix=''):
    out = {}
    coins = [c for c, o, s in got]
    for sid, W in DIALS:
        out[sid + suffix] = [market([o[key][g][sid][k] for c, o, s in got], coins, P) for k, P in enumerate(Ps)]
    return out


def day(D, store=None, packs=None, packs_new=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    store = store or PT.STORE; packs = packs or PT.PACKS
    d0 = BT.d0_us(D); ro = C4.roster(D, forensics); Ps = [d0 + MIN * k for k in range(1440)]
    out, files = {}, {}
    if ro is None:
        for sid, W in DIALS:
            for n in (sid, sid + '.quotes_off'):
                out[n] = [('MARKET', P, None, P, False, 'NO_ROSTER', '') for P in Ps]          # M:r4_no_roster
        out['S08'] = [('MARKET', P, None, P, False, 'NO_ROSTER', '') for P in Ps]
        return out, C4.manifest(ro, files)[0]
    taus = d0 - WMAX * US + US * np.arange(WMAX + 86_340 + 1, dtype=np.int64)              # M:r12_minute_ends_of_D
    got = _run(ro, D, [taus], [[WMAX + 60 * k for k in range(1440)]], store, packs, packs_new, workers, expected)
    for c, o, s in got:
        files.update(s)
    out.update(_rows(got, 0, 'bt', Ps)); out.update(_rows(got, 0, 'q', Ps, '.quotes_off'))
    out['S08'] = [('MARKET', P, None, P, False, 'NO_HISTORY', '') for P in Ps]              # M:r9_no_history
    return out, C4.manifest(ro, files)[0]


def at(e_us, coin=None, store=None, packs=None, packs_new=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e: ({name: row}, manifest text)"""
    store = store or PT.STORE; packs = packs or PT.PACKS
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = BT.d0_us(D); m_r = e_us - (e_us - d0) % MIN                                         # M:r6_last_full_minute
    ro = C4.roster(D, forensics); out, files = {}, {}
    if ro is None:
        for sid, W in DIALS:
            for n, P in ((sid, m_r), (sid + '.quotes_off', m_r), (sid + '.fire_second_off', e_us)):
                out[n] = ('MARKET', P, None, P, False, 'NO_ROSTER', '')
        out['S08'] = ('MARKET', m_r, None, m_r, False, 'NO_ROSTER', '')
        return out, C4.manifest(ro, files)[0]
    mk = lambda x: x - WMAX * US + US * np.arange(WMAX + 1, dtype=np.int64)
    got = _run(ro, D, [mk(m_r), mk(e_us)], [[WMAX], [WMAX]], store, packs, packs_new, workers, expected)
    for c, o, s in got:
        files.update(s)
    out.update({k: v[0] for k, v in _rows(got, 0, 'bt', [m_r]).items()})
    out.update({k: v[0] for k, v in _rows(got, 0, 'q', [m_r], '.quotes_off').items()})
    out.update({k: v[0] for k, v in _rows(got, 1, 'bt', [e_us], '.fire_second_off').items()})   # M:r6_fire_second_beside
    out['S08'] = ('MARKET', m_r, None, m_r, False, 'NO_HISTORY', '')
    out['S08.fire_second_off'] = ('MARKET', e_us, None, e_us, False, 'NO_HISTORY', '')
    return out, C4.manifest(ro, files)[0]


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through the stamper; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_C7_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
