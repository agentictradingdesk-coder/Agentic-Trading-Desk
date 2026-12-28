#!/usr/bin/env python3
"""prod_C12_v4.py (CLK for the JUDGE, 7 Oct 2026 11:3xZ, DRAFT; FOR CLK 11:05:18Z SPEED: the memory first, the output byte-identical). PAPER F258.
EDITION 4 = edition 3 (prod_C12_v3.py f0138edb15d9f820) with ONE function rewritten for memory, no rule changed: changes() reads one day
at a time and one column at a time (the change mask built column by column, the first row of D against the last good row of D-1 at their
common scale), instead of stacking the four columns of both days at one scale (on BTC of 21 Jul, edition 3's one-coin peak was 8.2 GB, in
changes()). The same changes for the same rows: a change between two rows of one day does not depend on the day's scale, and two rows of
two days are compared at their common scale exactly. And day(..., budget_mb) runs the coins through pool_budget_v2 (heaviest first, at
most budget_mb of expected peaks at once; budget_mb None: Pool.map as edition 3). Every other line is edition 3's.
EDITION 3: prod_C12_v3.py (CLK for the JUDGE, 6 Oct 2026, board p4). PAPER F258. EDITION 3 = edition 2 (prod_C12_v2.py 88c8ec8e7a8b5eb8) + RULE 13 of
CARD_C12_V4.md, the clock (the owner, 5 Oct 2026, ruling 3 B, 1j 17:10Z; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv
b2fe2847661005db): day(D) gives each setting at every step of its own clock, SETTINGS_C12_V3.tsv step_s: S01 every 5 s (the 17,280 moments
00:00:00 to 23:59:55), S02 every 30 s (the 2,880 moments 00:00:00 to 23:59:30), each with its quotes variant beside; a step's value is the
setting's value with the window ending there; the day's samples run to 23:59:55; every minute end is a step of both clocks and its row is
edition 2's; at(e) is unchanged. Nothing else changes. EDITION 2: prod_C12_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prod_C12_v1.py cfddc722c57a7ef3 with S03 to S13 dropped by the owner's ruling 5 of 5 Oct 2026: SETTINGS_C12_V2.tsv, rule 7 and its two lines gone; S01, S02 and every other line unchanged). PAPER F258. STEP 2 (build): THE PRODUCER OF C12 impulse_pullback, written from its card
registers/CARD_C12_V2.md (rules 1 to 6 and 8 to 12; rule 7 dropped) and settings registers/SETTINGS_C12_V2.tsv (2 settings: S01 and S02 the tick
rates). The top in force at the window's samples, the 30 s known rule and the files (the card's rule 4 = C4
rules 3 to 5) are taken from the proven prod_C4_v1.py (its top()); the changes of the top are read from every row of the coin's
book_ticker packs (quotes beside) through prod_reader_book_ticker_v2.py and prod_reader_quotes_v2.py; stamps through prod_stamper_v2.py.
No clock, no randomness, no file written by itself.
  day(D)          every setting at the 1,440 minute ends of D for each roster coin, S01 and S02 with <S>.quotes_off beside
  at(e_us, coin)  the read at a moment e for the coin named: every window ends at e
Both return ({name: [row]} or {name: row}, the manifest); a row is (coin, as_of_us, value or None, known_at_us, stale, empty_reason,
flags), the value a str rounded once to 6 decimals and written without trailing zeros. Every rule is one line marked '# M:r<n>_<name>'."""
import csv, datetime, hashlib, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_C4_v1 as C4
import pool_budget_v2 as PB
BT, ST, PT = C4.BT, C4.ST, C4.PT
US, MIN, DAY, DS = C4.US, C4.MIN, C4.DAY, C4.DS
STALE_S = 30
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_C12_V3.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
SP = {s['setting']: s for s in SET}
RATE = [s['setting'] for s in SET if s['kind'] == 'tick rate']                            # M:r3_s01_s02
STEP = {s['setting']: int(s['step_s']) for s in SET}                                       # M:r13_step_of_each_setting
assert all(v in (5, 30, 60) for v in STEP.values()), STEP
PRODUCER = [os.path.abspath(__file__), os.path.abspath(C4.__file__), BT.THIS, C4.QT.THIS, os.path.abspath(ST.__file__), SETTINGS]


def changes(key, coin, sym, D, store, packs, packs_new, expected):
    """the changes of the top on one stream, D-1's and D's files in file order: (stamps, arrivals) of the ticks, the bad rows (rule 1);
    edition 4: one day and one column at a time"""
    ts, ars, bads, prev = [], [], [], None
    for di in (-1, 0):
        d = C4.shift(D, di); rd = C4.reader(key, coin, sym, d, store, packs, packs_new, expected); pk = rd.pack(d)   # M:r10_checksum
        if pk['meta']['status'] != 'NO_FILE' and len(pk['t']):
            g = ~pk['bad']; pp, qp = int(pk['meta']['pp']), int(pk['meta']['qp']); n = int(g.sum())
            if n:
                ch = np.zeros(n, bool); first, last = [], []
                for col in ('bid_px', 'ask_px', 'bid_qty', 'ask_qty'):
                    c = pk[col][g]
                    ch[1:] |= c[1:] != c[:-1]                                                # M:r1_change_against_good_row_before
                    first.append(int(c[0])); last.append(int(c[-1])); del c
                if prev is not None:
                    lv, lpp, lqp = prev; P, Q = max(lpp, pp), max(lqp, qp)                   # M:r1_four_numbers_one_scale
                    sc = lambda v, j, p, q: v * 10 ** ((P - p) if j < 2 else (Q - q))
                    ch[0] = any(sc(lv[j], j, lpp, lqp) != sc(first[j], j, pp, qp) for j in range(4))
                ts.append(pk['t'][g][ch]); ars.append(pk['arr'][g][ch]); prev = (last, pp, qp)
            b = np.flatnonzero(pk['bad']); bads += list(zip(pk['t'][b].tolist(), pk['arr'][b].tolist()))
        rd.forget(d); del pk
    if not ts:
        return np.zeros(0, np.int64), np.zeros(0, np.int64), bads
    return np.concatenate(ts), np.concatenate(ars), bads


def win(T, taus, d0, i, W):
    """the reason a window of W s ending at sample i has no value (rule 4 = C4 rules 3 to 5), else None"""
    lo = i - W; dd = lambda k: int((taus[k] - d0) // DAY); d1, d2 = dd(lo), dd(i); need = list(range(d1, d2 + 1))
    if int(T['fday'][lo]) != d1:
        need = [d1 - 1] + need                                                               # M:r4_day_before
    if any(not T['there'].get(d, False) for d in need):
        return 'NO_FILE'                                                                     # M:r4_no_file_first
    if not bool(T['known'][lo:i + 1].all()):
        return 'TOP_HOLE'                                                                    # M:r4_top_hole
    return None


def rates(T, taus, d0, ends, tk, bad, W):
    """(value or None, reason, known_at, flagged) at each sample index of ends (rules 2 to 6)"""
    tt, aa = tk; o = np.argsort(tt, kind='stable'); tt, aa = tt[o], aa[o]
    bt = np.array([x for x, y in bad], np.int64); ba = np.array([y for x, y in bad], np.int64)
    out = []
    for i in ends:
        rs = win(T, taus, d0, i, W); e = int(taus[i])
        if rs:
            out.append((None, rs, None, False)); continue
        lo, hi = np.searchsorted(tt, e - W * US, 'right'), np.searchsorted(tt, e, 'right')  # M:r2_after_start_up_to_e
        sel = aa[lo:hi] <= e                                                                 # M:r2_received_by_e
        n = int(sel.sum()); ka = int(T['arr'][i - W:i + 1].max())
        if n:
            ka = max(ka, int(aa[lo:hi][sel].max()))                                         # M:r6_known_at
        fl = bool(((bt > e - W * US) & (bt <= e) & (ba <= e)).any()) if len(bt) else False  # M:r5_bad_row
        out.append((C4.r6q(n, W), None, ka, fl))                                             # M:r3_per_second
    return out


def row(who, P, r):
    v, rs, ka, fl = r
    if rs is not None:
        return (who, P, None, P, rs == 'TOP_HOLE', rs, '')                                   # M:r5_no_flag_empty M:r6_empty_at_e
    return (who, P, v, ka, False, None, 'BAD_ROW:%s' % who if fl else '')


def coin_rows(coin, sym, D, taus, ends, store, packs, packs_new, expected):
    """{name: [row]} of one coin at the samples ends of taus (the same function for day() and at())"""
    d0 = BT.d0_us(D); out, src = {}, {}
    for key, suffix in (('bt', ''), ('q', '.quotes_off')):                                   # M:r11_quotes_beside
        T = C4.top(key, coin, sym, D, taus, store, packs, packs_new, expected); src.update(T['sources'])
        t, a, bad = changes(key, coin, sym, D, store, packs, packs_new, expected)
        for sid in RATE:
            es = ends[sid] if isinstance(ends, dict) else ends                                 # M:r13_own_steps_of_the_setting
            res = rates(T, taus, d0, es, (t, a), bad, int(SP[sid]['window_s']))
            out[sid + suffix] = [row(coin, int(taus[i]), r) for i, r in zip(es, res)]           # M:r13_value_at_the_step M:r13_quotes_at_its_base_step
    return out, src


def coin_job(job):
    coin, sym, D, store, packs, packs_new, expected = job
    d0 = BT.d0_us(D); taus = d0 - 30 * US + US * np.arange(30 + 86_395 + 1, dtype=np.int64)  # M:r12_minute_ends_of_D M:r13_samples_to_23_59_55
    ends = {sid: [30 + STEP[sid] * k for k in range(86400 // STEP[sid])] for sid in RATE}     # M:r13_steps_of_D
    out, src = coin_rows(coin, sym, D, taus, ends, store, packs, packs_new, expected)
    return coin, out, src


EST_K, EST_B = 13, 300                                                                     # edition 4: MB of peak per MB of book_ticker pack read, plus a base


def day(D, store=None, packs=None, packs_new=None, forensics=PT.FOR, workers=1, expected=None, budget_mb=None):
    """every setting at each step of its own clock in D (rule 13), per roster coin: ({name: [row]}, manifest text)"""
    store = store or PT.STORE; packs = packs or PT.PACKS
    ro = C4.roster(D, forensics)
    jobs = [(c, s, D, store, packs, packs_new, expected) for c, s in (ro[2] if ro else [])]   # M:r8_roster_coins
    jobs = sorted(jobs, key=lambda j: j[0] != 'BTC')
    if budget_mb and workers > 1 and len(jobs) > 1:
        est = [PB.est_mb(packs, j[1], (C4.shift(D, -1), D), EST_K, EST_B) for j in jobs]
        got = PB.run(coin_job, jobs, workers, budget_mb, est)                               # edition 4: the memory budget
    elif workers > 1 and len(jobs) > 1:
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
    return out, C4.manifest(ro, files)[0]


def at(e_us, coin=None, store=None, packs=None, packs_new=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named: ({name: row}, manifest text)"""
    store = store or PT.STORE; packs = packs or PT.PACKS
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    ro = C4.roster(D, forensics); coins = dict(ro[2]) if ro else {}; out, files = {}, {}
    if ro is None and coin:
        for s in SET:
            out[s['setting']] = (coin, e_us, None, e_us, False, 'NO_ROSTER', '')            # M:r8_no_roster
    elif coin in coins:
        taus = e_us - 30 * US + US * np.arange(31, dtype=np.int64)                          # M:r9_window_ends_at_e
        o, files = coin_rows(coin, coins[coin], D, taus, [30], store, packs, packs_new, expected)
        out = {k: v[0] for k, v in o.items()}
    return out, C4.manifest(ro, files)[0]


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through the stamper; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_C12_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
