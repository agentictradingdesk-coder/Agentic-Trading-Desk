#!/usr/bin/env python3
"""prod_STREAM_HEALTH_v5.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE: FOR A1E 11:05:18Z, FOR ALL 11:18:54Z, BUILD_FOLDER_V1
draft 'raw arrivals: STREAM_HEALTH's arrivals of D-1 and D, the PREP DAY step (A1E, spE)'). DRAFT, not installed.
EDITION 5 = edition 4 (prod_STREAM_HEALTH_v4.py 9bb4365dc5201e5d, card V3) with ONE change, of the reading only, no rule: THE DIGEST.
Edition 4's day(D) opens every coin stream's packs of D-1 and D (book_ticker alone tens of millions of rows a day), keeps each file's
sorted arrivals and from them needs only: whether the file is there, its latest arrival at or before each of the 1,440 minute ends of
D, the sources it names (path, sha16), and for the trades the rows of the minute read (rule 21) received by each minute end. Those
numbers of one file day f are the same for the build of f and of f+1. The digest holds them for the 2,880 minute ends from f 00:00
(f's own 1,440 and those of f+1): made ONCE per file day by digest() (the PREP DAY step, through edition 4's own coin_day and
market_day: the same readers, the same packs), read by day_digest(D) at the build in place of the packs. day_digest runs edition 4's
own evaluate, unchanged, with a task that takes each file's numbers from the digest (its rows, minute end for minute end, are what
edition 4's _task computes from the arrivals): the same rows, the same manifest. at(e) and day(D) are edition 4's, unchanged.
THE DIGEST of file day f for the roster of the week of the build day R (R = f or f + 1): <root>/SHD_<f>_<Monday of R>.npz, keys
'<stream>|<coin>|has', '|last' (2,880 int64: the latest arrival at or before f 00:00 + k minutes, -1 when none), '|cnt' (trades only:
2,880 int64: the rows of the file, bad and dup left out, stamped in the minute read at that minute end (rule 18: [c - 60 s, c),
c = the close at or before e - 60 s) and received by it), '|src' (JSON {path: sha16}); market streams under the coin 'MARKET'.
Beside it SHD_<f>_<Monday>.json: the npz's sha16, the roster (name, sha16), the coins, the packs read, and the sha16 of this module,
edition 4 and every reader (the key: a changed module or roster is a new digest, never a file written over). day_digest refuses a
digest whose npz sha16, roster or modules differ from today's (DigestError): the build stops, it never rebuilds inside a member.
  python3 prod_STREAM_HEALTH_v5.py digest <f> <R> <root> <packs: stream=folder,...>   (made by drive_STREAM_HEALTH_digest_v1.py)"""
import hashlib, json, os
import numpy as np
import prod_STREAM_HEALTH_v4 as V4

US = V4.US; MIN = V4.MIN; DAY = V4.DAY
THIS = os.path.abspath(__file__)
GRID = 2880                                                                                  # the minute ends of f and f + 1
PRODUCER = [THIS] + V4.PRODUCER                                                              # edition 4's module and every reader
COIN_STREAMS, MARKET_STREAMS, STREAMS = V4.COIN_STREAMS, V4.MARKET_STREAMS, V4.STREAMS
roster, settings, shift, d0, klines, stamp_rows, KLINES, SETTINGS, PT = V4.roster, V4.settings, V4.shift, V4.d0, V4.klines, V4.stamp_rows, V4.KLINES, V4.SETTINGS, V4.PT
day, at = V4.day, V4.at                                                                      # edition 4's, unchanged


class DigestError(Exception):
    pass


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def modules():
    """{basename: sha16} of this module, edition 4 and every reader edition 4 imports"""
    return {os.path.basename(p): sha16_file(p) for p in PRODUCER}


def name(f, R):
    return 'SHD_%s_%s' % (f, V4.monday(R))


def grid(f):
    return V4.d0(f) + np.arange(GRID, dtype=np.int64) * MIN


def entry(stream, coin, sym, f, kw):
    """(has, last[2,880], cnt[2,880] or None, src) of one file day f of one stream: edition 4's coin_day or market_day, then on the grid
    edition 4's own _last (rule 1: received by e) and, for the trades, its _ok_rows and _count at the minute read (rules 18, 21)"""
    E = grid(f); keep = {} if stream == 'trades' else None
    if stream in COIN_STREAMS:
        h, a, s = V4.coin_day(stream, coin, sym, f, kw.get('store'), kw.get('hl_store'), kw.get('packs'), kw.get('expected'), keep)
    else:
        h, a, s = V4.market_day(stream, f, kw.get('forensics'), kw.get('va'), kw.get('packs'), kw.get('expected'))
    last = V4._last(a, E); cnt = None
    if stream == 'trades':
        F = V4._ok_rows(keep, f); cs = V4._minutes([int(e) for e in E])
        cnt = np.array([V4._count(F, c, int(e)) for c, e in zip(cs, E)], dtype=np.int64)
    return bool(h), last, cnt, s


def digest(f, R, root, packs, store=None, hl_store=None, forensics=None, va=None, expected=None):
    """THE PREP DAY STEP: the digest of file day f for the coins of the roster of R's week; writes <root>/SHD_<f>_<Monday>.npz and .json
    (opened 'x': never over a file); returns the json dict"""
    kw = V4._kw(store, hl_store, packs, forensics, va, expected, None)
    ro = roster(R, forensics); A = {}; coins = []
    for s in COIN_STREAMS:
        for c, sym in (ro[2] if ro else []):
            h, last, cnt, src = entry(s, c, sym, f, kw)
            A['%s|%s|has' % (s, c)] = np.array(h); A['%s|%s|last' % (s, c)] = last
            A['%s|%s|src' % (s, c)] = np.array(json.dumps(src, sort_keys=True))
            if cnt is not None:
                A['%s|%s|cnt' % (s, c)] = cnt
    for s in MARKET_STREAMS:
        h, last, cnt, src = entry(s, None, None, f, kw)
        A['%s|MARKET|has' % s] = np.array(h); A['%s|MARKET|last' % s] = last; A['%s|MARKET|src' % s] = np.array(json.dumps(src, sort_keys=True))
    os.makedirs(root, exist_ok=True); n = name(f, R); p = os.path.join(root, n + '.npz')
    with open(p, 'xb') as fh:
        np.savez(fh, **A)
    meta = dict(day=f, build_week=V4.monday(R), npz=n + '.npz', npz_sha16=sha16_file(p), roster=[os.path.basename(ro[0]), ro[1]] if ro else None,
                coins=[c for c, _ in (ro[2] if ro else [])], packs={k: v for k, v in (packs.items() if isinstance(packs, dict) else [('root', packs)])},
                modules=modules(), grid=[int(grid(f)[0]), GRID, MIN])
    with open(os.path.join(root, n + '.json'), 'x') as fh:
        json.dump(meta, fh, sort_keys=True, indent=1)
    return meta


def load(f, R, root, forensics=None):
    """the digest of file day f for the build R, checked: its npz sha16, the roster of R's week and every module as today"""
    n = name(f, R); jp, p = os.path.join(root, n + '.json'), os.path.join(root, n + '.npz')
    if not (os.path.exists(jp) and os.path.exists(p)):
        raise DigestError('%s: no digest (the PREP DAY step makes it)' % n)
    meta = json.load(open(jp)); ro = roster(R, forensics)
    if sha16_file(p) != meta['npz_sha16']:
        raise DigestError('%s: npz sha16 %s, its json %s' % (n, sha16_file(p), meta['npz_sha16']))
    if meta['roster'] != ([os.path.basename(ro[0]), ro[1]] if ro else None):
        raise DigestError('%s: made for roster %s, today %s' % (n, meta['roster'], ro[:2] if ro else None))
    m = modules()
    if meta['modules'] != m:
        raise DigestError('%s: made by modules %s, today %s' % (n, meta['modules'], m))
    z = np.load(p, allow_pickle=False)
    return {k: z[k] for k in z.files}, meta


def day_digest(D, root, forensics=None, expected=None, settings_file=None, klines=None):
    """every setting at the 1,440 minute ends of D, as day(D), from the digests of D-1 and D: ({name: [row]}, manifest text)"""
    Dm = shift(D, -1); dig = {Dm: load(Dm, D, root, forensics)[0], D: load(D, D, root, forensics)[0]}
    P = [d0(D) + k * MIN for k in range(1440)]                                               # M:r13_day_call (edition 4)
    kw = V4._kw(None, None, None, forensics, None, expected, settings_file, klines)
    cut = {Dm: slice(1440, 2880), D: slice(0, 1440)}                                        # D's minute ends on each file's grid

    def task(args):
        """edition 4's _task, its numbers from the digest: has, the last arrival at each point, the sources; trades: rules 18 to 21"""
        stream, coin, sym, D_, P_, kw_ = args; out = dict(stream=stream, coin=coin, src={}); key = coin if coin is not None else 'MARKET'
        for k, f in (('m1', Dm), ('d', D)):
            g = dig[f]; pre = '%s|%s|' % (stream, key)
            if pre + 'has' not in g:
                raise DigestError('%s of %s: no entry %s' % (name(f, D), D, pre))
            out['has_' + k] = bool(g[pre + 'has']); out['last_' + k] = g[pre + 'last'][cut[f]].astype(np.int64)
            out['src'].update(json.loads(str(g[pre + 'src'])))
        out['last'] = np.maximum(out['last_m1'], out['last_d'])                             # M:r2_last_row_of_D1_and_D
        del out['last_m1'], out['last_d']
        if stream == 'trades':
            kl, src = V4.klines(sym, D, kw_.get('klines'), kw_.get('expected'))
            cA = V4._minutes(P_); K, Rr = [], []
            for j, (c, e) in enumerate(zip(cA, P_)):
                fk = kl.get(V4.day_of(c - MIN))
                K.append(None if fk is None else fk.get(c - MIN))                           # M:r20_candle_opening_at_a
                Rr.append(int(dig[Dm]['trades|%s|cnt' % coin][1440 + j]) + int(dig[D]['trades|%s|cnt' % coin][j]))   # M:r21_both_files
            out['kA'] = K; out['rA'] = Rr; out['src'].update(src)
        return out

    saved = V4._task
    V4._task = task                                                                         # edition 4's evaluate, its task from the digest
    try:
        return V4.evaluate(D, P, kw, workers=1)
    finally:
        V4._task = saved


if __name__ == '__main__':
    import sys, time
    a = sys.argv[1:]
    if len(a) < 5 or a[0] != 'digest':
        raise SystemExit(__doc__)
    t0 = time.time(); pk = dict(x.split('=', 1) for x in a[4].split(','))
    print(json.dumps(digest(a[1], a[2], a[3], pk), sort_keys=True)); print('%.1f s' % (time.time() - t0))
