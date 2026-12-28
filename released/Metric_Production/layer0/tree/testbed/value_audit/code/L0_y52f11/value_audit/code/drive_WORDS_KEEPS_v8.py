#!/usr/bin/env python3
"""drive_WORDS_KEEPS_v8.py (ARC for the JUDGE, 7 Oct 2026, board spA: PREP_WORDS_KEEPS, 171 s and 10.5 GB on 21 Jul). PAPER F258. EDITION 8 (= the draft edition 7 797e51aa4b4685a5, never run, with d0 None in the c1f jobs as edition 6 runs
C1._run: every point at a moment) =
WRD7's edition 6 (work_WRD7/keeps37/drive_WORDS_KEEPS_v6.py 719b626b3d1f7a4d, imported whole and checked by its sha16: every mode, keep,
check, place and byte rule) with TWO keeps made with less work, their rows the same:
  a1   (edition 6: A1.day(D) whole, 32.6 s, to keep two names) the rows of S12 and S13 read from A1's BUILT PART of D under the root the day
       builder forces (l0b_write_v1.root_dir(): the version being built), each value read back as inputs_WORDS_v8.num reads an l0b value
       (an integer, else a Decimal, else the word), as_of and known_at int, stale True for '1', the empty reason or None, the flags string,
       in time order: on 20 and 21 Jul r7 these rows equal edition 6's keeps object for object (type and value). The manifest of the keep
       is then the part's line ('A1.tsv.gz <D> file <sha16> text <sha16> edition <edition>@<sha16>'), not A1.day()'s list of files: WORDS
       writes no manifest in its rows.
  c1f  (edition 6: C1._run on every fire point for EVERY roster coin and BTC, 118.7 s) C1's own coin_job (unchanged) run only for the roster
       coins that have a fire on D, each on its own fires' points (the minute start and t of each), and S25 taken from each coin's rows as
       C1._rows builds them (coin_row at own(points, 'S25') zipped with the coin's values): a coin's value at a point is its top of book at
       that point and the window start, the same whatever other points or coins are run (C1 coin_job, Tops.get). The engine_value rows, the
       at() check on the first 3 fires and on every roster fire left without a row, and the off-roster rule are edition 6's. The manifest:
       C1.manifest(ro, the files of the coins run).
  python3 drive_WORDS_KEEPS_v8.py <edition 6's arguments>"""
import gzip, hashlib, os, sys, time
V6 = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_WRD7/keeps37/drive_WORDS_KEEPS_v6.py'; V6_SHA16 = '719b626b3d1f7a4d'
if hashlib.sha256(open(V6, 'rb').read()).hexdigest()[:16] != V6_SHA16:
    raise SystemExit('STOP: %s is not the proven edition 6 %s' % (V6, V6_SHA16))
import importlib.util
_spec = importlib.util.spec_from_file_location('drive_WORDS_KEEPS_v6', V6); K6 = importlib.util.module_from_spec(_spec)
sys.modules['drive_WORDS_KEEPS_v6'] = K6; _spec.loader.exec_module(K6)
P = K6.P


def num(s):
    """inputs_WORDS_v8.num: '' None; an integer; a decimal; else the word"""
    from decimal import Decimal, InvalidOperation
    if s == '':
        return None
    t = s[1:] if s[:1] == '-' else s
    if t.isdigit():
        return int(s)
    try:
        return Decimal(s)
    except InvalidOperation:
        return s


def keep_a1(D, workers):
    import edition_loader_v1 as EL, l0b_write_v1 as W
    A = EL.load('A1'); LV1 = EL.load('LEVELS'); key = LV1.A1Source(workers=8).key
    p = os.path.join(W.root_dir(), D, 'A1.tsv.gz'); mp = os.path.join(W.root_dir(), D, 'parts', 'A1.manifest.tsv')
    if not os.path.exists(p) or not os.path.exists(mp):
        P('STOP: no built A1 part of %s under %s' % (D, W.root_dir())); sys.exit(3)
    data = open(p, 'rb').read(); fsha = hashlib.sha256(data).hexdigest()[:16]; text = gzip.decompress(data); del data
    tsha = hashlib.sha256(text).hexdigest()[:16]; h, v = [l.rstrip('\n').split('\t') for l in open(mp)][:2]; m = dict(zip(h, v))
    lines = text.decode('utf-8').split('\n'); del text
    ban = lines[0].split('; '); ed = ban[2].split(' ') if len(ban) > 2 else []
    if len(ed) != 4 or ed[1] != 'A1' or ed[2] != os.path.basename(A.__file__) or ed[3] != W.sha16(A.__file__) or ban[3] != 'day %s' % D or tsha != m.get('text_sha16'):
        P('STOP: %s is not the in-force A1 edition\'s part of %s (text %s, manifest %s): %s' % (p, D, tsha, m.get('text_sha16'), lines[0])); sys.exit(3)
    rows = {'S12': [], 'S13': []}
    for l in lines[2:]:
        if not l:
            continue
        n, _, rest = l.partition('\t')
        if n in rows:
            c, a, val, k, st, rs, fl = rest.split('\t')
            rows[n].append((c, int(a), num(val), int(k) if k else None, st == '1', rs or None, fl))
    z = A.RD.day_start_us(D)
    for s in ('S12', 'S13'):
        rows[s].sort(key=lambda r: r[1]); rs = rows[s]
        if len(rs) != 1440 or any(r[0] != 'MARKET' or r[1] != z + k * 60_000_000 for k, r in enumerate(rs)):
            P('STOP: A1 %s of %s holds %d rows, not the 1,440 MARKET minute ends' % (s, D, len(rs))); sys.exit(5)
    man = 'A1.tsv.gz %s file %s text %s edition %s@%s\n' % (D, fsha, tsha, ed[2], ed[3])
    got = (rows, man)
    return 'A1mkt_%s_%s.pkl.gz' % (D, key), got, {s: rows[s] for s in ('S12', 'S13')}


def keep_c1f(D, fires, workers, check=3):
    import edition_loader_v1 as EL; C1 = EL.load('C1')
    d0 = C1.day_start(D); MIN = C1.MIN
    ro = C1.roster(D); rset = [c for c, s in (ro[2] if ro else [])]; sym = dict(ro[2]) if ro else {}
    mine = {}
    for f in fires:
        if f['coin'] in sym:
            mine.setdefault(f['coin'], set()).update((f['t'] - (f['t'] - d0) % MIN, f['t']))
    jobs = [(c, sym[c], sorted(mine[c]), None, None, None, True, None) for c in rset if c in mine]   # d0 None: every point at a moment, as edition 6's C1._run(pts, ...)
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(C1.coin_job, jobs, chunksize=1)
    else:
        got = [C1.coin_job(j) for j in jobs]
    files = {}; idx = {}
    for (c, o, fl), j in zip(got, jobs):
        files.update(fl)
        rs = o[('S25', 'B')]
        for Pt, r in zip(C1.own(j[2], 'S25', None), rs):
            row = C1.coin_row(c, Pt, r); idx[(row[0], row[1])] = row
    man = C1.manifest(ro, files)[0]
    S25, ENG = {}, {}
    for f in fires:
        r = idx.get((f['coin'], f['t']))
        if r is None:
            continue
        S25[f['fid']] = r
        v, rs = C1.engine_value(f['t'], f['coin'], f['fid'])
        ENG[f['fid']] = (f['coin'], f['t'], v, f['t'], False, rs, '')
    off = [f for f in fires if f['coin'] not in set(rset)]
    miss = [f for f in fires if f['fid'] not in S25 and f['coin'] in set(rset)]
    P('C1F %s (edition 8): %d fires, %d roster coins with a fire run (%d points), %d roster coins; S25 given %d (empty %d), engine given %d (empty %d); %d fires off the roster (no row, '
      'as at()): %s' % (D, len(fires), len(jobs), sum(len(j[2]) for j in jobs), len(rset), len(S25), sum(1 for r in S25.values() if r[2] is None), len(ENG),
                       sum(1 for r in ENG.values() if r[2] is None), len(off), ','.join(sorted({f['coin'] for f in off})) or '-'))
    bad = 0
    for f in fires[:check] + miss:
        o, m = C1.at(f['t'], f['coin'], workers=workers, fid=f['fid'])
        if o.get('S25') != S25.get(f['fid']) or o.get('S25.engine_off') != ENG.get(f['fid']):
            bad += 1; P('CHECK %s: at() %r %r, batch %r %r' % (f['fid'], o.get('S25'), o.get('S25.engine_off'), S25.get(f['fid']), ENG.get(f['fid'])))
    P('CHECK C1F %s: at() on the first %d fires and the %d roster fires without a row: %s' % (D, min(check, len(fires)), len(miss),
      'EQUAL' if not bad else 'DIFFER (%d)' % bad))
    if bad:
        P('STOP: the batch differs from at(); nothing written'); sys.exit(5)
    return 'C1F_%s.pkl.gz' % D, ({'S25': S25, 'S25.engine_off': ENG}, man), None


K6.keep_a1 = keep_a1; K6.keep_c1f = keep_c1f


def main():
    P('KEEPS EDITION 8 %s: edition 6 %s with keep_a1 (the A1 part) and keep_c1f (the fire coins only)' % (
      hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:16], V6_SHA16))
    K6.main()


if __name__ == '__main__':
    main()
