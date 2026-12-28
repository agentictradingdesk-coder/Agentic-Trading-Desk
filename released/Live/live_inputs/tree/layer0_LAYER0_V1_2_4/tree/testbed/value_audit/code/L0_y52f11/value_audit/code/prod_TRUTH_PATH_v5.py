#!/usr/bin/env python3
"""prod_TRUTH_PATH_v5.py (ARC for the JUDGE, 7 Oct 2026, board spA, PLAN_v98 goal 11). PAPER F258. EDITION 5 = edition 4
(prod_TRUTH_PATH_v4.py 9544f3f6109adf50, imported whole and checked by its sha16 at import: fire_rows(), l0b(), grid() and, through it,
editions 3, 2 and 1) with ONE change, MEMORY ONLY: the Book of card rule 5 is built lean (LeanBook): the same arithmetic on the same
elements in the same order, day by day on each pack's good rows only (kg = the later of stamp and arrival, per day), each day's pack
dropped from its reader (reader.forget(D)) as soon as its good rows are taken, every temporary freed once used (the mid sums joined only
after the sort), and the freed pages given back to the system after each day and each Book (relief(): libmalloc's
malloc_zone_pressure_relief; macOS otherwise keeps them in the RSS the build samples): no whole-length mid sum of the bad rows, no
concatenation of all rows before the good ones are chosen, no qg kept after QS. A subset of a concatenation is the concatenation of the subsets; (bid + ask) then
the one price scale, per row, as edition 1 does. The attributes the readers use (present, pp, K, S, kg, QS, bad_t, bad_none) hold the
same values. day() and at() are edition 1's steps (_run, coin_job, day, at, line for line) with LeanBook in place of Book; every value,
row, flag, order, stamp and manifest line unchanged (jobs 8879 and 8883: the same digest of every coin's rows and sources on 21 Jul,
peaks ETH 8,527 -> 6,712 MB, SOL 4,100 -> 3,045, HYPE 2,774 -> 2,118, XRP 2,484 -> 1,651; job 8979, this LeanBook with relief():
ETH max RSS 10,043 (Book) -> 3,146 MB, memory footprint 2,482 MB, the same digest 408d44c2185db5d8).
  fire_rows, l0b, grid   edition 4's
  day, at                edition 1's steps on LeanBook (this module's coin_job, so a spawned worker imports this edition)
  stamp_rows(...)        edition 1's 8 stamps, the producer stamp naming this edition's files"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_TRUTH_PATH_v4 as E4
import prod_stamper_v2 as ST
WRAPS = ('prod_TRUTH_PATH_v4.py', '9544f3f6109adf50')
if ST.sha16(E4.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not the proven %s' % (WRAPS[0], ST.sha16(E4.__file__), WRAPS[1]))
E3, E2, E1, FF = E4.E3, E4.E2, E4.E1, E4.FF
SET, SETTINGS, Path, MIN, r6, STREAMS, GAP = E4.SET, E4.SETTINGS, E4.Path, E4.MIN, E4.r6, E4.STREAMS, E4.GAP
PRODUCER = [os.path.abspath(__file__)] + list(E4.PRODUCER)
fire_rows, l0b, grid, TICK, OWN = E4.fire_rows, E4.l0b, E4.grid, E4.TICK, E4.OWN
day_of, roster, shift, reader, needed, secs = E1.day_of, E1.roster, E1.shift, E1.reader, E1.needed, E1.secs


def relief():
    """give the freed pages back to the system (macOS libmalloc keeps freed large blocks as reusable pages, counted in the RSS the build
    samples: job 8959, ETH 21 Jul, 2,853 MB in use against 6,803 MB RSS); elsewhere nothing. No value depends on it."""
    if sys.platform == 'darwin':
        try:
            import ctypes
            ctypes.CDLL('/usr/lib/libSystem.B.dylib').malloc_zone_pressure_relief(None, 0)
        except Exception:
            pass


class LeanBook:
    """edition 1's Book (one coin's rows of the days read, as one: card rule 5), the same values, built lean"""

    def __init__(self, mod, coin, sym, days, store, packs, expected):
        self.present = {}; pps = []
        KG, QG, BT = [], [], []; self.bad_none = set()
        for D in days:
            rd = reader(mod, coin, sym, D, store, packs, expected); pk = rd.pack(D)   # M:r16_checksum_stops_the_run
            self.present[D] = pk['meta']['status'] != 'NO_FILE'                    # M:r9_no_file
            pps.append(int(pk['meta']['pp']) if len(pk['t']) else 0)
            g = ~pk['bad']; x = pk['t']                                             # M:r5_bad_never_stands
            if np.any((~g) & (x < 0)):
                self.bad_none.add(D)
            KG.append(np.maximum(x[g], pk['arr'][g])); BT.append(x[~g])             # M:r5_stands_when_stamped_and_received (day by day)
            QG.append(pk['bid_px'][g] + pk['ask_px'][g]); del g, x, pk              # M:r6_mid_sum_bid_plus_ask
            rd.forget(D); relief()                                                  # one day's pack in memory at a time
        self.pp = max(pps) if pps else 0
        self.kg = np.concatenate(KG) if KG else np.zeros(0, np.int64); del KG
        o = np.argsort(self.kg, kind='stable'); ks = self.kg[o]
        pm = np.maximum.accumulate(o) if len(o) else o; del o
        last = np.flatnonzero(np.r_[ks[1:] != ks[:-1], True]) if len(ks) else np.zeros(0, np.int64)
        self.K = ks[last]; del ks
        self.S = pm[last]; del pm, last                                            # M:r5_last_row_in_file_order_stands
        QG = [q * 10 ** (self.pp - p) for q, p in zip(QG, pps)]                     # one price scale for the days read as one
        qg = (np.concatenate(QG) if QG else np.zeros(0, np.int64)).astype(np.int64); del QG
        self.QS = qg[self.S]; del qg
        self.bad_t = np.sort(np.concatenate(BT)) if BT else np.zeros(0, np.int64); del BT
        relief()


def coin_job(job):
    """every fire of one coin: ({fid: {name: row}}, {source: sha16}); edition 1's coin_job with LeanBook"""
    coin, sym, off, fires, store, packs, expected, fee_ = job
    days = sorted({D for F in fires for D in needed(F['e'], 240)})                 # M:r4_days_read
    res = {F['fid']: {} for F in fires}; src = {}
    for kind, mod, suffix in STREAMS:
        pk = packs.get(kind) if isinstance(packs, dict) else (os.path.join(packs, mod.PACK_DIR) if isinstance(packs, str) else None)
        B = LeanBook(mod, coin, sym, days, store, pk, expected)
        for F in fires:
            res[F['fid']].update(E1.fire_values(B, F, fee_, off, suffix))
        for k, r in list(E1._RD.items()):
            if k[1] == sym and k[0] == mod.STREAM:
                src.update({os.path.basename(p): h for p, h in r.sources.items()})
                for D in days:
                    r.forget(D)
        del B; relief()
    for F in fires:
        if F['kind'] == 'positions':
            res[F['fid']]['S06'] = (F['fid'], F['res'], 1, F['res'], False, None, '')   # M:r13_filled_1_for_a_card_known_at_resolved_t
        else:
            res[F['fid']]['S06'] = (F['fid'], F['e'], None, F['e'], False, 'NO_CARD', '')  # M:r13_no_card_for_a_trigger
    return res, src


def _run(D, fires, store, forensics, packs, expected, workers):
    ro = roster(D, forensics); fee_, dials = E1.fee(); sy = ro[2] if ro else {}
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
    return rows, E1.manifest(src, ro, dials, fires)


def day(D, fires, store=None, forensics=E1.PT.FOR, packs=None, expected=None, workers=1):
    """every setting of every fire given, the quotes beside: ({name: [row]}, manifest), rows in the order of the fires given"""
    rows, man = _run(D, fires, store, forensics, packs, expected, workers)
    names = [s['setting'] for s in SET] + [s['setting'] + '.quotes_off' for s in SET if s['setting'] != 'S06']
    return {n: [rows[F['fid']][n] for F in fires['rows']] for n in names}, man


def at(e_us, fire, fires, store=None, forensics=E1.PT.FOR, packs=None, expected=None, workers=1):
    """the read at the moment e of one fire (a row of fires['rows']): ({name: row}, manifest)"""
    one = dict(fires, rows=[fire]); D = day_of(fire['e'])
    rows, man = _run(D, one, store, forensics, packs, expected, 1)
    out = {}
    for n, r in rows[fire['fid']].items():
        out[n] = (r[0], e_us, None, e_us, False, 'NOT_YET', '') if e_us < r[3] else r   # M:r14_not_yet_before_known_at
    return out, man


def stamp_rows(*a, **k):
    pr = ';'.join('%s@%s' % (os.path.basename(p), ST.code_sha16(p)) for p in PRODUCER)
    return [dict(s, producer=pr) for s in E1.stamp_rows(*a, **k)]
