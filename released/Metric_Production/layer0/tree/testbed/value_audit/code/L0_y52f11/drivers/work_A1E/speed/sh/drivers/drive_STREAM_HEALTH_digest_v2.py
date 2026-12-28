#!/usr/bin/env python3
"""drive_STREAM_HEALTH_digest_v2.py (= drive_STREAM_HEALTH_digest_v1.py ab32c6e29cbc7765 with ONLY the import order: code/ first, the draft folder last, so that once installed the edition is read from code/). drive_STREAM_HEALTH_digest_v1.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE). DRAFT. THE PREP DAY STEP of STREAM_HEALTH:
the digests a build of day R reads (prod_STREAM_HEALTH_v5.py: SHD_<f>_<Monday of R> for f = R-1 and R), each made once; a digest
already there (its json and npz) is checked and kept, never made again or written over. The packs as the day driver chooses them
(drive_STREAM_HEALTH_day_v5.py resolve: --ro when every roster coin's pack of R-1 and R is fresh there, else --own, where the readers
build). --check: every entry against an independent read (the day driver's T3 readers: the arrivals with numpy straight from the
pack files and the raw logs, never through the readers or the producer; on the grid with numpy's searchsorted; the trades' minute
counts by bincount as the driver's recompute_s06): the digest is written only when 0 entries differ.
  python3 drive_STREAM_HEALTH_digest_v1.py <R> --ro <root> --own <root> --out <digest root> [--check] [--days R-1,R]"""
import argparse, json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = next(p for p in ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code',
                        os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')) if os.path.isdir(p))
SH3 = next(p for p in ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_A1E/sh3/final/install/drivers',
                       os.path.expanduser('~/mnt/WDBLACK/judge_scratch/work_A1E/sh3/final/install/drivers')) if os.path.isdir(p))
sys.path.insert(0, CODE); sys.path.append(os.path.join(HERE, '..', 'code')); sys.path.insert(1, SH3)   # v2: the code folder first (an installed edition), the draft's own folder last
US = 1_000_000; MIN = 60 * US; DAY = 86400 * US


def check(V5, DRV, f, R, root, packs, store, hs, va):
    """every entry of the digest against the independent read: [differences]"""
    g, meta = V5.load(f, R, root); E = V5.grid(f); diffs = []; P = V5.V4
    ro = P.roster(R)[2]
    def lastof(a):
        i = np.searchsorted(a, E, side='right') - 1
        return np.where(i >= 0, a[np.maximum(i, 0)] if len(a) else 0, -1).astype(np.int64)
    for s in P.COIN_STREAMS + P.MARKET_STREAMS:
        for c, sym in (ro if s in P.COIN_STREAMS else [('MARKET', None)]):
            has, a = DRV.arrivals_t3(P, packs, s, c, sym, f, store, hs, va) if sym else DRV.market_t3(s, f, va)
            pre = '%s|%s|' % (s, c)
            if bool(g[pre + 'has']) != bool(has):
                diffs.append('%s has: digest %s, read %s' % (pre, bool(g[pre + 'has']), has))
            if not np.array_equal(g[pre + 'last'], lastof(a)):
                k = int(np.argmax(g[pre + 'last'] != lastof(a)))
                diffs.append('%s last at grid %d: digest %d, read %d' % (pre, k, int(g[pre + 'last'][k]), int(lastof(a)[k])))
            if s == 'trades':
                cnt = np.zeros(V5.GRID, np.int64); p = os.path.join(packs['trades'], sym[:-4], f + '.npz')
                if has and os.path.exists(p):
                    z = np.load(p, allow_pickle=False)
                    ok = ~z['bad'].astype(bool) & ~z['dup'].astype(bool); t = z['t'].astype(np.int64)[ok]; a2 = z['arr'].astype(np.int64)[ok]
                    j = (t - E[0]) // MIN                                                    # the minute of the stamp from f 00:00
                    k = j + 2; sel = (k >= 0) & (k < V5.GRID); k = k[sel]                    # read at the minute end 2 minutes after its start
                    sel2 = a2[sel] <= E[0] + k * MIN                                         # received by that minute end
                    cnt += np.bincount(k[sel2], minlength=V5.GRID)
                if not np.array_equal(g[pre + 'cnt'], cnt):
                    k = int(np.argmax(g[pre + 'cnt'] != cnt))
                    diffs.append('%s cnt at grid %d: digest %d, read %d' % (pre, k, int(g[pre + 'cnt'][k]), int(cnt[k])))
    return diffs


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('R'); ap.add_argument('--ro', required=True); ap.add_argument('--own', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--check', action='store_true'); ap.add_argument('--days')
    a = ap.parse_args(); t0 = time.time()
    import prod_STREAM_HEALTH_v5 as V5, drive_STREAM_HEALTH_day_v5 as DRV, prod_reader_trades_v1 as TR
    P = V5.V4; store = TR.STORE; hs = os.path.join(os.path.dirname(store), 'hyperliquid'); va = os.path.dirname(P.PT.FOR)
    print('drive_STREAM_HEALTH_digest_v2.py@%s; %s; build day %s' % (V5.sha16_file(__file__), json.dumps(V5.modules(), sort_keys=True), a.R), flush=True)
    packs, rep = DRV.resolve(a.R, a.ro, a.own, P)
    print('\n'.join(rep), flush=True)
    for f in (a.days.split(',') if a.days else [P.shift(a.R, -1), a.R]):
        n = V5.name(f, a.R); t1 = time.time()
        if os.path.exists(os.path.join(a.out, n + '.json')):
            V5.load(f, a.R, a.out); print('DIGEST %s: there, checked (npz sha16, roster, modules)' % n, flush=True)
        else:
            stage = os.path.join(a.out, '_stage', '%s_%d' % (n, os.getpid()))              # left in place, empty, once moved (nothing removed)
            meta = V5.digest(f, a.R, stage, packs, store=store, hl_store=hs, va=va)
            print('DIGEST %s: made in %.1f s, npz %s, %d coins' % (n, time.time() - t1, meta['npz_sha16'], len(meta['coins'])), flush=True)
            if a.check:
                d = check(V5, DRV, f, a.R, stage, packs, store, hs, va)
                print('CHECK %s: %d differences%s' % (n, len(d), (': ' + '; '.join(d[:8])) if d else ''), flush=True)
                if d:
                    raise SystemExit('NOT MOVED: %s differs from the independent read' % n)
            for x in ('.npz', '.json'):
                src, dst = os.path.join(stage, n + x), os.path.join(a.out, n + x)
                if os.path.exists(dst):
                    raise SystemExit('%s exists' % dst)
                os.rename(src, dst)
    print('DONE %s in %.1f s' % (a.R, time.time() - t0))


if __name__ == '__main__':
    main()
