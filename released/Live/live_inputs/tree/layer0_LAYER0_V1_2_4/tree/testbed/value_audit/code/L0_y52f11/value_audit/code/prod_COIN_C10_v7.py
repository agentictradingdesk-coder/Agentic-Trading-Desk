#!/usr/bin/env python3
"""prod_COIN_C10_v7.py (ARC for the JUDGE, 7 Oct 2026, board spX, PLAN_v98 goal 11; FOR ARC 12:52:20Z 'the lean Top (6 GB)'). PAPER F258.
EDITION 7 = edition 6 (prod_COIN_C10_v6.py 80ffb4d89b37914d, imported whole and checked by its sha16 at import: l0b(), stamp_rows() and,
through it, edition 5's every rule) with ONE change, MEMORY ONLY: the leader's top of book (card rule 7, class Top: D-1's file then D's, in
file order) is built lean (LeanTop): each day's pack read, its columns taken (stamp, arrival, bad, bid + ask) and the pack dropped from its
reader before the next day is read (edition 5 held both days' whole packs until the Top was built); the state tables of rule 7 (the key-
sorted prefix maximum of the good rows, of the bad rows, of each day's good rows) hold only the rows they select, sorted the same way (a
stable sort of the selected keys in file order is the first part of edition 5's stable sort of the keys with every other row at BIG, and a
lookup at a moment under BIG never reaches that part), their positions int32, each temporary freed as soon as it is used; the day of each row int8; the freed pages given back to
the system after each day and each Top (relief(): libmalloc's malloc_zone_pressure_relief; macOS otherwise keeps them in the RSS the
build samples). last(), at(), mid(), way(), read_one() and every value unchanged. group_job, run, day and at are edition 5's, line for
line, with LeanTop in place of Top (this module's own group_job, so a spawned worker imports this edition).
  day(D, kind='engine', ...), at(e_us, coin, side, ...)   edition 5's steps on LeanTop
  l0b(out, pk, kind='engine'), stamp_rows(...)             edition 6's (the producer stamp naming this edition's files)"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_COIN_C10_v6 as E6
import prod_stamper_v2 as ST
WRAPS = ('prod_COIN_C10_v6.py', '80ffb4d89b37914d')
if ST.sha16(E6.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not the proven %s' % (WRAPS[0], ST.sha16(E6.__file__), WRAPS[1]))
E0 = E6.E0
FF, SET, SETTINGS = E6.FF, E6.SET, E6.SETTINGS
PRODUCER = [os.path.abspath(__file__)] + list(E6.PRODUCER)
RD, RB, RQ, PT, US, MIN, BIG, QUOTE_MIN_US = E0.RD, E0.RB, E0.RQ, E0.PT, E0.US, E0.MIN, E0.BIG, E0.QUOTE_MIN_US
REFUSED = E0.REFUSED                                                                    # rule 15, edition 5's
standing_key = E0.standing_key                                                           # rule 7, edition 5's (a break of the prover replaces it here)


def relief():
    """give the freed pages back to the system (macOS); elsewhere nothing. No value depends on it."""
    if sys.platform == 'darwin':
        try:
            import ctypes
            ctypes.CDLL('/usr/lib/libSystem.B.dylib').malloc_zone_pressure_relief(None, 0)
        except Exception:
            pass


def table(key, sel):
    """rule 7's state table of the rows sel selects: (their keys sorted, the prefix maximum of their file positions), as edition 5's
    np.argsort(np.where(sel, key, BIG), stable) restricted to the rows it selects; each temporary freed as soon as it is used"""
    idx = np.flatnonzero(sel); kk = key[idx]
    arg = np.argsort(kk, kind='stable'); ks = kk[arg]; del kk
    order = idx[arg]; del idx, arg
    pm = np.maximum.accumulate(np.where(ks < BIG, order, -1)); del order                 # M:r7_last_row_in_file_order
    out = (ks, pm.astype(np.int32)); del pm
    relief()
    return out


class LeanTop(E0.Top):
    """edition 5's Top (one coin's top of book of D-1 and D in file order, D-1's file first: the in_force rule), the same values, built lean"""

    def __init__(self, R, name, coin, sym, D, store=None, packs=None, expected=None):
        rd = R(coin, store=store or PT.STORE, expected=expected, symbol=sym, packs=E0.sub(packs, name)); self.d0 = RD.d0_us(D)
        self.has = {}; T, A, B, M, K, pps = [], [], [], [], [], []
        for k, day in ((-1, RD.prev_day(D)), (0, D)):
            pk = rd.pack(day); self.has[k] = pk['meta']['status'] != 'NO_FILE'           # M:r7_no_file
            if self.has[k]:
                T.append(pk['t'].astype(np.int64)); A.append(pk['arr'].astype(np.int64)); B.append(np.array(pk['bad'], bool))
                M.append(pk['bid_px'].astype(np.int64) + pk['ask_px'].astype(np.int64)); pps.append(pk['meta']['pp']); K.append((k, len(pk['t'])))
            del pk; rd.forget(day); relief()                                              # edition 7: one day's pack in memory at a time
        self.sources = dict(rd.sources)
        pp = max(pps or [0]); self.den = 2 * 10 ** pp
        self.mid2 = np.concatenate([m * (10 ** (pp - p)) for m, p in zip(M, pps)]) if M else np.zeros(0, np.int64); del M
        t = np.concatenate(T) if T else np.zeros(0, np.int64); del T
        a = np.concatenate(A) if A else np.zeros(0, np.int64); del A
        self.t, self.a = t, a
        self.day = np.concatenate([np.full(n, k, np.int8) for k, n in K]) if K else np.zeros(0, np.int8)
        bad = np.concatenate(B) if B else np.zeros(0, bool); del B
        whole = (t >= 0) & (a >= 0); key = standing_key(t, a)                        # M:r7_stands_when_stamped_and_received
        gd = whole & ~bad
        self.S = {'good': table(key, gd), 'bad': table(key, whole & bad)}
        del whole, bad
        self.Sd = {dd: table(key, gd & (self.day == dd)) for dd in (-1, 0)}
        del gd, key
        relief()


def group_job(job):
    """the followers led by one coin: its two Tops built once, every follower's rows (edition 5's, LeanTop)"""
    lead, sym, items, D, store, packs, expected, DL = job; tops = {}; src = {}
    need = any(ld[0] is None and ld[1] != c and f[2] - ld[3] >= QUOTE_MIN_US for f, c, ld in items)
    if lead is not None and need:
        tops = {False: LeanTop(RB.BookTickerReader, 'book_ticker_v2', lead, sym, D, store, packs, expected),
                True: LeanTop(RQ.QuotesReader, 'quotes_v2', lead, sym, D, store, packs, expected)}   # M:r14_quotes_beside
        src.update(tops[False].sources); src.update(tops[True].sources)
    out = []
    for (who, c, tf, side), c_, ld in items:
        tl = ld[3]; e = tl - tl % MIN if tl is not None else None                          # M:r10_minute_end_at_or_before_t_l
        dl = {q: DL.get((q, lead, e), (None, 'NO_ROSTER', e, ())) for q in (False, True)}  # M:r10_no_row_off_the_roster
        out.append(E0.rows_of(who, c, tf, side, ld, tops, dl))
    del tops; relief()
    return out, src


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


def day(D, kind='engine', inputs=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """one row per follower fire of the list on D (rule 13): ({name: [row]}, manifest text)"""
    pk, L, sym, DL, man = E0.build(D, kind, inputs, store, packs, forensics, workers, expected)
    items = [(f, f[1], E0.leader(L, f[2])) for f in E0.followers(pk, kind)]
    res, src = run(items, D, store, packs, expected, workers, sym, DL)
    out = {n: [] for n in E0.NAMES + [s + '.quotes_off' for s in E0.BOOK]}
    for r in res:
        for nm, row in r.items():
            out[nm].append(row)
    return out, E0.manifest(man, src)


def at(e_us, coin, side, kind='engine', inputs=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the same rules for a fire (coin, side 'up' or 'down') at the moment e (rule 13): ({name: row}, manifest text)"""
    D = E0.datetime.datetime.fromtimestamp(e_us // E0.US, E0.datetime.timezone.utc).strftime('%Y%m%d')
    pk, L, sym, DL, man = E0.build(D, kind, inputs, store, packs, forensics, workers, expected)
    f = (coin, coin, e_us, 1 if side == 'up' else -1)
    res, src = run([(f, coin, E0.leader(L, e_us))], D, store, packs, expected, 1, sym, DL)
    return res[0], E0.manifest(man, src)


def l0b(out, pk, kind='engine'):
    return E6.l0b(out, pk, kind)


def stamp_rows(*a, **k):
    pr = ';'.join('%s@%s' % (os.path.basename(p), ST.code_sha16(p)) for p in PRODUCER)
    return [dict(s, producer=pr) for s in E0.stamp_rows(*a, **k)]
