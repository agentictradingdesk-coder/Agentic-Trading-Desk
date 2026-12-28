#!/usr/bin/env python3
"""pk_build_v4.py (PK, 5 Oct 2026). PAPER F258. Edition 4 of the packs builder (v3 with roster() calling v1's roster, kept as ROSTER1 before the patch; v3 recursed; v2 with NEED2 calling v1's NEED, kept as NEED1; v2 recursed): pk_build_v1.py (imported, unchanged, its one() builds each
coin's pack through the reader's own pack()) with the lookbacks v1 missed, read from the producers' code: A6's chain reads the trades and
liquidations (v7) of D-15 (trade_minutes and print_minutes read dd-1 for dd = D-14); E1 (and Z3 through E1P.day) reads the Hyperliquid
derivative ticker of D-22 to D, and D-23 for the carry, for every coin on the rosters of D-22 to D (HIST_DAYS = 22, _run); Z2 reads the news
of D-2 (Stamps). A (reader, day) that a v1 job already built gets only the coins v1 did not build, after the v1 marker, and its marker is
DONE/<reader>_<D>_v2; a (reader, day) no v1 job built gets every coin and the marker DONE/<reader>_<D>. GO2_<P>: every (reader, day) that
producer day P reads is complete for every coin it reads.
  python3 pk_build_v4.py <reader> <YYYYMMDD> <workers> [ROOT]      |      python3 pk_build_v4.py go2 - 0 [ROOT]"""
import datetime, os, sys, time
import pk_build_v1 as K

shift = K.shift
NEED1 = K.NEED
ROSTER1 = K.roster
_ROS = {}


def roster(D, forensics):
    k = (K.monday(D), forensics)
    if k not in _ROS:
        _ROS[k] = ROSTER1(D, forensics)
    return _ROS[k]


def NEED2(reader, P):
    out = NEED1(reader, P)
    if reader in ('trades_v1', 'liquidations_v7'):        # A6: trade_minutes / print_minutes of the chain day D-14 read D-15
        out = out + [(shift(P, -15), P)]
    if reader == 'hl_derivative_ticker_v1':                # E1 and Z3: D-23 to D, the coins of the rosters of D-22 to D
        out = out + [(shift(P, -k), shift(P, -j)) for k in range(0, 24) for j in range(0, 23)]
    if reader == 'news_v1':                                # Z2: D-2, D-1, D
        out = out + [(shift(P, -2), None)]
    return out


K.NEED = NEED2
K.roster = roster
HB = K.HB if os.path.isdir(os.path.dirname(K.HB)) else os.path.expanduser('~/mnt/WDBLACK/judge_scratch/hb/PK.txt')


def hb(line):
    with open(HB, 'a') as f:
        f.write('%s %s\n' % (K.utc(), line))


def marker_syms(p):
    out = set()
    for l in open(p):
        x = l.rstrip('\n').split('\t')
        if len(x) >= 3 and not l.startswith('#') and x[0] != 'coin':
            out.add(x[1])
    return out


_CF = {}


def coins2(reader, D, forensics):
    if (reader, D) not in _CF:
        _CF[(reader, D)] = [('NEWS', 'NEWSUSDT')] if reader == 'news_v1' else K.coins_for(reader, D, forensics)
    return _CF[(reader, D)]


def complete(root, reader, D, forensics):
    m1 = os.path.join(root, 'DONE', '%s_%s' % (reader, D))
    if os.path.exists(m1 + '_v2'):
        return True
    if not os.path.exists(m1):
        return False
    if reader == 'news_v1':
        return True
    return {s for c, s in coins2(reader, D, forensics)} <= marker_syms(m1)


def go2_check(root, forensics):
    wrote = []
    for P in K.PDAYS:
        g = os.path.join(root, 'DONE', 'GO2_%s' % P)
        if os.path.exists(g):
            continue
        need = sorted({(r, d) for r in K.READERS for d, _ in NEED2(r, P)})
        if all(complete(root, r, d, forensics) for r, d in need):
            try:
                with open(g, 'x') as f:
                    f.write('GO2 %s: %d reader-days complete for every coin read, at %s\n%s\n' % (P, len(need), K.utc(),
                            '\n'.join('%s_%s' % x for x in need)))
                hb('GO2 %s written (%d reader-days complete for every coin the 33 producers read)' % (P, len(need))); wrote.append(P)
            except FileExistsError:
                pass
    return wrote


def main():
    import hashlib
    import paths_v1 as PT
    reader, D, workers = sys.argv[1], sys.argv[2], int(sys.argv[3])
    root = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != '-' else K.ROOT0
    if reader == 'go2':
        print('GO2 written:', go2_check(root, PT.FOR)); return 0
    if reader not in K.READERS:
        raise SystemExit('unknown reader %s' % reader)
    t0 = time.time(); mod = K.READERS[reader][0]
    msha = hashlib.sha256(open(os.path.join(K.CODE, mod + '.py'), 'rb').read()).hexdigest()[:16]
    want = coins2(reader, D, PT.FOR)
    m1 = os.path.join(root, 'DONE', '%s_%s' % (reader, D))
    if os.path.exists(m1):
        have = marker_syms(m1) if reader != 'news_v1' else {'NEWSUSDT'}
        todo = [(c, s) for c, s in want if s not in have]; mk = m1 + '_v2'
    else:
        have = set(); todo = list(want); mk = m1
    if os.path.exists(mk):
        print('the marker %s is there already' % mk); go2_check(root, PT.FOR); return 0
    ymd = '%s-%s-%s' % (D[:4], D[4:6], D[6:])

    def size(s):
        p = '%s/%s_%s_%s.csv.gz' % (PT.STORE, K.STREAM.get(reader, 'x'), s, ymd)
        return os.path.getsize(p) if os.path.exists(p) else 0
    todo.sort(key=lambda cs: -size(cs[1]))
    cal = reader == 'news_v1' and D == '20260720'
    jobs = [(reader, D, root, c, s, cal) for c, s in todo]
    print('PK2 %s %s: %d coins wanted, %d in the v1 marker, %d to build, %d workers, root %s, module %s %s, marker %s' % (reader, D,
          len(want), len(have), len(jobs), workers, root, mod, msha, mk), flush=True)
    res = []
    pr = lambda r: print('\t'.join(str(x) for x in (r[0], r[1], r[2], r[4], r[5], ';'.join(r[3]), r[6])), flush=True)
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(min(workers, len(jobs))) as p:
            for r in p.imap_unordered(K.one, jobs, chunksize=1):
                res.append(r); pr(r)
    else:
        for j in jobs:
            r = K.one(j); res.append(r); pr(r)
    secs = round(time.time() - t0, 1); bad = [r for r in res if r[2] == 'FAILED']
    n = sum(len([p for p in r[3] if p.endswith('.npz')]) for r in res); b = sum(r[4] for r in res)
    nop = [r[0] for r in res if not r[3]]
    print('PK2 %s %s: %d packs, %d bytes, %d coins built, %d without a pack (%s), %d failed, %.1f s' % (reader, D, n, b, len(res), len(nop),
          ','.join(nop), len(bad), secs), flush=True)
    if bad:
        hb('%s %s FAILED %d of %d coins: %s' % (reader, D, len(bad), len(res), '; '.join('%s %s' % (r[0], r[6][:120]) for r in bad[:3])))
        return 3
    os.makedirs(os.path.dirname(mk), exist_ok=True)
    with open(mk, 'x') as f:
        f.write('# PK2 marker %s %s: %d packs built now, %d bytes, %d coins built now (%d without a pack, the reader says why), %d coins in all '
                '(%d in the v1 marker); %.1f s with %d workers; module %s %s; pk_build_v4.py; root %s; written %s\n' % (reader, D, n, b, len(res),
                len(nop), len(want), len([1 for c, s in want if s in have]), secs, workers, mod, msha, root, K.utc()))
        f.write('coin\tsymbol\tstatus\tbytes\tseconds\tpacks\n')
        for r in sorted(res):
            f.write('%s\t%s\t%s\t%d\t%.1f\t%s\n' % (r[0], r[1], r[2], r[4], r[5], ';'.join(r[3])))
        for c, s in want:
            if s in have:
                f.write('%s\t%s\tIN_V1_MARKER\t0\t0.0\t-\n' % (c, s))
    hb('%s %s DONE %d packs %.1f MB (%s; %d coins built, %d without a pack: %s; %d coins in all; %.0f s, %d workers)' % (reader, D, n,
       b / 1e6, os.path.basename(mk), len(res), len(nop), ','.join(nop) or '-', len(want), secs, workers))
    K.go_check(root)
    go2_check(root, PT.FOR)
    return 0


if __name__ == '__main__':
    sys.exit(main())
