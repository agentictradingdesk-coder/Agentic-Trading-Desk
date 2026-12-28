#!/usr/bin/env python3
"""drive_WORDS_KEEPS_v6.py (WRD7 for the JUDGE lane, 6 Oct 2026, EDITION 6 = edition 5 (29afd5c4467a2704, jobs 8599, 8600, 8607)
with every producer through code/edition_loader_v1.py (EL.load: A1, LEVELS for the A1mkt name, Y3, SIDE, TRUTH_PATH, C1, C4: the newest
row of registers/PRODUCER_EDITIONS.tsv; FOR WRD7 21:42:06Z); edition 5 = edition 2 (b3eba2bc774de5eb, jobs 8591, 8592) with FS by
prod_SIDE_v2, TP by prod_TRUTH_PATH_v4 (FOR WRD7 21:36:16Z) and compare by content; edition 2, board 1k: the clean rebuild of 20 and 21 Jul on the 37 coins; the
JUDGE's work order 18:17Z, FOR E1R 18:17:21Z (G), FOR WRD7 19:19:57Z: the ROSTER RULE). PAPER F258. EDITION 2 = drive_WORDS_KEEPS_v1.py
(e106998899e50d87, never run) + the keeps tp, c1btc and c4btc, the c1btc and c4btc checks against the parts C1 and C4, and the mode
'compare'. THE KEEPS WORDS READS OUTSIDE ITS l0b ROOT (work_WRD7/inputs_WORDS_v6.py 70b92078ae2e06b2 lines 28 to 31, 110 to 143, 238 to
288; CLK's work_CLK/drivers/inputs_WORDS_v7.py the same), MADE ON THE ROSTER OF VOLAT_FOR BY THE EDITIONS IN FORCE
(registers/L0B_EDITIONS_E1_DRAFT_V3.tsv: A1 prod_A1_v3, Y3 prod_Y3_v4, C1 prod_C1_v4, C4 prod_C4_v1; the fires by prod_SIDE_v2 rule 1 (edition 3) as
work_WRD/keep_FS_v1.py f5c0718738b39690; TRUTH_PATH edition 4 as work_WRD/keep_TP_v1.py e8ee5ee8ff963321 did with edition 1, its day() edition 1's). No value is made here: every value is the producer's.
  a1     A1mkt_<D>_<key>.pkl.gz = ({'S12': rows, 'S13': rows}, A1's manifest): A1's MARKET rows S12, S13 of D (sums over the roster);
         key = prod_LEVELS_v1.A1Source(workers=8).key, the name inputs_WORDS_v6.a1_days computes in the same environment (it holds
         VOLAT_FOR: a keep made on one roster never takes another roster's name)
  y3     Y3_<D>.pkl.gz = prod_Y3_v4.day(D) whole (out, manifest), as work_WRD/h5/keep_fires_v2.py f800fbdd94bc1b54 'y3' kept it
  fs     FS_<D>.pkl.gz = dict(D, has, fires, side) as keep_FS_v1.py: the engine list's CUSUM EXHAUSTION fires and prod_SIDE_v2.day S01, S02
  c1f    C1F_<D>.pkl.gz = ({'S25': {fid: row}, 'S25.engine_off': {fid: row}}, manifest) as keep_fires_v2.py 'c1f', with C1 edition 4
         (at() unchanged from edition 3): S25 at every fire of D (one _run on the fires' points; a coin off the roster has no row, as
         at()), S25.engine_off where S25 is given; checked against C1.at() on the first 3 fires and on every roster fire left without a row
  tp     TP_<D>.pkl.gz = dict(D, fires, rows {'S01', 'S03'}, man, modules) as keep_TP_v1.py (prod_TRUTH_PATH_v4.day, edition 1's day, on the engine CUSUM
         EXHAUSTION fires of D, neither bad nor repeated; it reads the roster: line 297, a coin off it takes <coin>USDT and is marked)
  c1btc  C1btc_<D>.pkl.gz = ({S15 to S21 and their '.quotes_off': BTC rows at the 1,440 minute ends}, manifest): C1 edition 4's own BTC
         job (prod_C1_v4.coin_job of BTC, the BTC settings alone, rule r10: BTC whatever the roster)
  c4btc  C4btc_<D>.pkl.gz = ({S06 to S11 and their variants: BTC rows}, manifest): C4 edition 1's own BTC job (prod_C4_v1.coin_job of
         BTC, BTC_SET alone, rule r11)
MODES
  prep <D> <OUT> [workers]   the pool's prep row (kind prep, style script; argv 'prep {D} {PKL}/wrd_keeps'; env VOLAT_PACKS and VOLAT_FOR;
                             job_links mklinks:-2:1; needs A1,Y3,C1,C4): every keep of D; the rows of a1, y3, c1btc and c4btc are checked
                             equal, in the writer's text (l0b_write_v1._row), to the part of the version being built under
                             l0b_write_v1.root_dir()/<D>/: A1.tsv.gz (S12, S13), Y3.tsv.gz (S22 to S26 and their '.present_off'; a fire
                             row's coin is its fid's coin), C1.tsv.gz and C4.tsv.gz (the BTC names of the keep); the day builder forces that
                             root in this process (day_build_v33.py lines 1322 to 1330), outside a pool it is volat_l0b; a part missing or
                             one row different stops (rc 3) before any keep of the day is written
  days <D1,D2,...> <OUT> <what> [workers] [--check-root R]   the keeps named in what (a comma list) of each day; with --check-root the
                             checks against R/<D> (rc 3 as prep); without, no part is read (a day with no part on this roster)
  compare <D1,...> <what> <NEW root> <OLD root> <REPORT.tsv>   each keep of NEW (at its place in the WRD_SD shape) against the keep
                             WORDS reads today under OLD (the first of inputs_WORDS_v6's places holding it; A1mkt: any key),
                             unpickled, name by name and row by row (rows matched by their first two fields; a fire keep by fid): one
                             report row per (keep, name): EQUAL or DIFF with the counts (rows only on one side, values, stamps, flags)
                             and an example; the manifests line by line; nothing else written
Writes: OUT/<place>/<keep> for each keep, the place WORDS reads it under WRD_SD (REL: work_WD1/keep20 for A1mkt and C4btc,
work_WRD/keeps for FS and TP, work_WRD/keeps/y3, c1f, c1btc), so a links root links each file at its own path (gzip with mtime 0, so the same keep gives the same bytes; opened 'xb'; a file there already with the same
bytes is left as it is and said, with other bytes it is a STOP, rc 4) and OUT/KEEPS_<mode>_<D>.tsv (file, sha16, rows, check, seconds, roster);
nothing else but the readers' own packs in VOLAT_PACKS, which must be set and not on the Mac's internal disk (else a STOP, rc 2)."""
import gzip, hashlib, io, os, pickle, sys, time
CODE = os.environ.get('WRD_CODE', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')
if CODE not in sys.path:
    sys.path.insert(0, CODE)
Y3W = tuple(x for s in ('S22', 'S23', 'S24', 'S25', 'S26') for x in (s, s + '.present_off'))
WHAT = ('a1', 'y3', 'fs', 'c1f', 'tp', 'c1btc', 'c4btc')
PARTS = {'a1': 'A1', 'y3': 'Y3', 'c1btc': 'C1', 'c4btc': 'C4'}


def P(*a):
    print(' '.join(str(x) for x in a), flush=True)


def sha16b(b):
    return hashlib.sha256(b).hexdigest()[:16]


def blob(obj):
    """the keep's bytes: pickle protocol 4 in gzip with mtime 0 (the same object gives the same bytes)"""
    bio = io.BytesIO()
    with gzip.GzipFile(fileobj=bio, mode='wb', compresslevel=1, mtime=0) as gz:
        gz.write(pickle.dumps(obj, protocol=4))
    return bio.getvalue()


def put(path, b):
    """a new file with the bytes b ('xb'); the same bytes there already: left; other bytes there: STOP rc 4"""
    if os.path.exists(path):
        old = open(path, 'rb').read()
        if old == b:
            return 'there already, the same bytes'
        P('STOP: %s is there with other bytes (%s, new %s)' % (path, sha16b(old), sha16b(b))); sys.exit(4)
    with open(path, 'xb') as fh:
        fh.write(b)
    return 'written'


def rows_of(obj):
    """the row count of a keep (for the summary)"""
    if isinstance(obj, dict) and 'fires' in obj:
        return len(obj['fires'])
    o = obj[0]
    return sum(len(v) for v in o.values())


def keep_a1(D, workers):
    import edition_loader_v1 as EL; A = EL.load('A1')                     # edition 6: every producer through the loader (FOR WRD7 21:42:06Z)
    LV1 = EL.load('LEVELS')                                               # the A1mkt name: the one computation WORDS's inputs make
    key = LV1.A1Source(workers=8).key                                     # the name inputs_WORDS_v6.a1_days computes
    out, man = A.day(D, workers=workers)
    got = ({s: out[s] for s in ('S12', 'S13')}, man); del out
    z = A.RD.day_start_us(D)
    for s in ('S12', 'S13'):
        rs = got[0][s]
        if len(rs) != 1440 or any(r[0] != 'MARKET' or r[1] != z + k * 60_000_000 for k, r in enumerate(rs)):
            P('STOP: A1 %s of %s holds %d rows, not the 1,440 MARKET minute ends' % (s, D, len(rs))); sys.exit(5)
    return 'A1mkt_%s_%s.pkl.gz' % (D, key), got, {s: got[0][s] for s in ('S12', 'S13')}


def keep_y3(D):
    import edition_loader_v1 as EL; Y = EL.load('Y3')
    out, man = Y.day(D)
    return 'Y3_%s.pkl.gz' % D, (out, man), {n: out[n] for n in Y3W}


def keep_fs(D):
    """keep_FS_v1.py's box by SIDE edition 2 (S01, S02 of day(); rule 13: each row carries fid=<fid>), the packs from VOLAT_PACKS"""
    import paths_v1 as PT
    import prod_reader_fire_list_v1 as FL
    import edition_loader_v1 as EL; S = EL.load('SIDE')                   # FOR WRD7 21:36:16Z and 21:42:06Z
    rd = FL.FireListReader(for_root=PT.FOR); F = S.Fires(rd, 'engine', D)
    pk = rd.pack('engine', D); idx = {str(pk['fid'][i]): i for i in range(len(pk['t'])) if not pk['dup'][i]}
    tts = pk['meta']['trigger_types'] if len(pk['t']) else []
    fires = []
    for f in F.rows:
        i = idx[f['fid']]; raw = rd.raw_row('engine', D, i); keep = {}
        l1 = raw.get('l1') if isinstance(raw.get('l1'), dict) else {}; fl_ = raw.get('flow') if isinstance(raw.get('flow'), dict) else {}
        l15 = raw.get('l15') if isinstance(raw.get('l15'), dict) else {}
        for k, src, key in (('regime_v2', l1, 'regime_v2'), ('flow_regime', fl_, 'regime'), ('l15_state', l15, 'state'), ('ret_60s', fl_, 'ret_60s')):
            if key in src and src[key] is not None:
                keep[k] = src[key]
        fires.append(dict(fid=f['fid'], coin=f['coin'], t=f['t'], tt=tts[pk['trigger_type'][i]], raw=keep))
    so, sm = S.day(D)
    box = dict(D=D, has=F.has, fires=fires, side=({'S01': so['S01'], 'S02': so['S02']}, sm))
    return 'FS_%s.pkl.gz' % D, box, None


def keep_c1f(D, fires, workers, check=3):
    """keep_fires_v2.py c1f with C1 edition 4; fires: the FS fires of D (fid, coin, t)"""
    import edition_loader_v1 as EL; C1 = EL.load('C1')
    d0 = C1.day_start(D); MIN = C1.MIN
    pts = sorted({x for f in fires for x in (f['t'] - (f['t'] - d0) % MIN, f['t'])})
    ro = C1.roster(D)
    got, files, rcoins = C1._run(pts, ro, None, None, workers, None); rows = C1._rows(pts, ro, got, rcoins)
    man = C1.manifest(ro, files)[0]
    idx = {(r[0], r[1]): r for r in rows.get('S25', [])}
    S25, ENG = {}, {}
    for f in fires:
        r = idx.get((f['coin'], f['t']))
        if r is None:
            continue
        S25[f['fid']] = r
        v, rs = C1.engine_value(f['t'], f['coin'], f['fid'])
        ENG[f['fid']] = (f['coin'], f['t'], v, f['t'], False, rs, '')
    rset = set(rcoins); off = [f for f in fires if f['coin'] not in rset]
    miss = [f for f in fires if f['fid'] not in S25 and f['coin'] in rset]
    P('C1F %s: %d fires, %d points, %d roster coins; S25 given %d (empty %d), engine given %d (empty %d); %d fires off the roster (no row, '
      'as at()): %s' % (D, len(fires), len(pts), len(rset), len(S25), sum(1 for r in S25.values() if r[2] is None), len(ENG),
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


def keep_tp(D, workers):
    """keep_TP_v1.py's keep by TRUTH_PATH edition 4 (its fire_rows and day are edition 1's through editions 2 and 3), the packs from VOLAT_PACKS (the readers build a missing pack there)"""
    import paths_v1 as PT
    import prod_reader_fire_list_v1 as FL
    import edition_loader_v1 as EL; TP = EL.load('TRUTH_PATH')            # FOR WRD7 21:36:16Z and 21:42:06Z
    cus = ('CUSUM', 'CUSUM_W30', 'CUSUM_W40'); flp = os.path.join(PT.PACKS, 'fire_list_v1')
    pk = FL.FireListReader(for_root=PT.FOR, packs=flp).pack('engine', D)
    tt, md = pk['meta']['trigger_types'], pk['meta']['modes']
    exh = set(str(pk['fid'][i]) for i in range(len(pk['t']))
              if not pk['bad'][i] and not pk['dup'][i] and tt[pk['trigger_type'][i]] in cus and md[pk['mode'][i]] == 'EXHAUSTION')
    fires = TP.fire_rows('engine', D, packs=flp)
    fx = dict(fires, rows=[F for F in fires['rows'] if F['fid'] in exh])
    d0 = (TP.d0_us if hasattr(TP, 'd0_us') else TP.E1.d0_us)(D); fx['rows'] = [F for F in fx['rows'] if d0 <= F['e'] < d0 + 86400 * 1000000]
    packs = {'BT': [os.path.join(PT.PACKS, 'book_ticker_v2')], 'QU': [os.path.join(PT.PACKS, 'quotes_v2')]}
    if not fx['rows']:
        rows, man = {'S01': [], 'S03': []}, ''
    else:
        out, man = TP.day(D, fx, packs=packs, workers=workers)
        rows = {'S01': out['S01'], 'S03': out['S03']}
    mods = {os.path.basename(m): sha16b(open(m, 'rb').read()) for m in list(getattr(TP, 'PRODUCER', [TP.__file__])) + [
            os.path.join(CODE, x) for x in ('prod_reader_fire_list_v1.py', 'prod_reader_book_ticker_v2.py', 'prod_reader_quotes_v2.py')]}
    emp = {}
    for r in rows['S03']:
        if r[2] is None:
            emp[r[5]] = emp.get(r[5], 0) + 1
    P('TP %s: %d EXHAUSTION fires of the day, S03 empty %s' % (D, len(fx['rows']), emp))
    return 'TP_%s.pkl.gz' % D, dict(D=D, fires=fx['rows'], rows=rows, man=man, modules=mods), None


def keep_c1btc(D):
    """C1 edition 4's own BTC job: the BTC settings (S15 to S21, the quotes beside) at the 1,440 minute ends of D"""
    import edition_loader_v1 as EL; C1 = EL.load('C1')
    d0 = C1.day_start(D); pts = [d0 + k * C1.MIN for k in range(1440)]
    c, o, files = C1.coin_job(('BTC', 'BTCUSDT', pts, None, None, None, False, d0))
    rows = {}
    for S in 'BQ':
        for s in C1.SET:
            sid = s['setting']
            if s['scope'] != 'BTC' or (sid, S) not in o:
                continue
            rows[sid if S == 'B' else sid + '.quotes_off'] = [C1.coin_row('BTC', p, r) for p, r in zip(C1.own(pts, sid, d0), o[(sid, S)])]
    if not rows or any(len(v) != 1440 for v in rows.values()):
        P('STOP: C1 BTC rows of %s: %s' % (D, {k: len(v) for k, v in rows.items()})); sys.exit(5)
    return 'C1btc_%s.pkl.gz' % D, (rows, C1.manifest(None, files)[0]), rows


def keep_c4btc(D):
    """C4 edition 1's own BTC job: BTC_SET (S06 to S11, their variants) at the 1,440 minute ends of D"""
    import paths_v1 as PT
    import edition_loader_v1 as EL; C4 = EL.load('C4')
    c, o, files = C4.coin_job(('BTC', 'BTCUSDT', D, False, True, PT.STORE, PT.PACKS, None, None))
    if not o or any(len(v) != 1440 for v in o.values()):
        P('STOP: C4 BTC rows of %s: %s' % (D, {k: len(v) for k, v in o.items()})); sys.exit(5)
    return 'C4btc_%s.pkl.gz' % D, (o, C4.manifest(None, files)[0]), o


def fid_coins(D):
    """every fid of the engine list of D -> its coin (a Y3 fire row is keyed by its fid; the part writes the fire's coin)"""
    import paths_v1 as PT
    import prod_reader_fire_list_v1 as FL
    pk = FL.FireListReader(for_root=PT.FOR).pack('engine', D); cs = pk['meta']['coins']
    return {str(pk['fid'][i]): cs[pk['coin'][i]] for i in range(len(pk['t']))}


def check(kind, D, root, mine, fcoin):
    """every row of the keep, in the writer's text, against the part of the same producer in root/<D>: 'EQUAL <n> rows' or STOP rc 3"""
    import l0b_write_v1 as W
    prod = PARTS[kind]; p = os.path.join(root, D, prod + '.tsv.gz')
    if not os.path.exists(p):
        P('STOP: no part %s to check the %s keep of %s against' % (p, prod, D)); sys.exit(3)
    part = {n: [] for n in mine}
    with gzip.open(p, 'rt') as f:
        banner = f.readline().rstrip('\n'); f.readline()
        for line in f:
            n = line.split('\t', 1)[0]
            if n in part:
                part[n].append(tuple(line.rstrip('\n').split('\t')))
    bad = 0; n = 0
    for nm in sorted(mine):
        rs = mine[nm]
        if kind == 'y3':
            if any(r[0] not in fcoin for r in rs):
                P('STOP: a Y3 fid of %s is not in the engine list' % D); sys.exit(3)
            rs = [(fcoin[r[0]],) + tuple(r[1:]) for r in rs]
        a = sorted(W._row(nm, r) for r in rs); b = sorted(part[nm]); n += len(a)
        if a != b:
            sa, sb = set(a), set(b); bad += len(sa ^ sb)
            P('DIFF %s %s %s: keep %d rows, part %d; only in the keep %s; only in the part %s' % (prod, D, nm, len(a), len(b),
              sorted(sa - sb)[:2], sorted(sb - sa)[:2]))
    if bad:
        P('STOP: the %s keep of %s differs from the part %s (%s) in %d rows; nothing written' % (prod, D, p, banner, bad)); sys.exit(3)
    return 'EQUAL %d rows to %s (%s)' % (n, p, banner.split('producer ')[-1])


NAMES = {'a1': 'A1mkt_%s_*.pkl.gz', 'y3': 'Y3_%s.pkl.gz', 'fs': 'FS_%s.pkl.gz', 'c1f': 'C1F_%s.pkl.gz', 'tp': 'TP_%s.pkl.gz',
         'c1btc': 'C1btc_%s.pkl.gz', 'c4btc': 'C4btc_%s.pkl.gz'}


def rowsof(v):
    """rows as tuples: a list of rows as they are, a {key: row} as (key,) + row"""
    if isinstance(v, dict):
        return [(k,) + (tuple(r) if isinstance(r, (tuple, list)) else (r,)) for k, r in v.items()]
    return [tuple(r) if isinstance(r, (tuple, list)) else (r,) for r in v]


def mtext(m):
    m = m[0] if isinstance(m, tuple) else m
    return m if isinstance(m, str) else repr(m)


def flat(name, obj):
    """a keep as ({name: [row]}, manifest text), for compare"""
    if name.startswith('FS_'):
        so, sm = obj['side']
        out = {'fires': [(f['fid'], f['coin'], f['t'], f['tt'], repr(sorted(f['raw'].items()))) for f in obj['fires']],
               'has': [(repr(obj['has']),)]}
        out.update({'side.' + n: rowsof(v) for n, v in so.items()})
        return out, mtext(sm)
    if name.startswith('TP_'):
        out = {'fires': [(F['fid'], repr(sorted(F.items()))) for F in obj['fires']]}
        out.update({n: rowsof(v) for n, v in obj['rows'].items()})
        return out, mtext(obj['man'])
    o, man = obj
    return {n: rowsof(v) for n, v in o.items()}, mtext(man)


REL = {'a1': 'work_WD1/keep20', 'y3': 'work_WRD/keeps/y3', 'fs': 'work_WRD/keeps', 'c1f': 'work_WRD/keeps/c1f', 'tp': 'work_WRD/keeps',
       'c1btc': 'work_WRD/keeps/c1btc', 'c4btc': 'work_WD1/keep20'}
OLD = {'a1': ('work_WD1/keep20', 'words2_keep', 'words_job5016/keep'), 'y3': ('work_WRD/keeps/y3',), 'fs': ('work_WRD/keeps',),
       'c1f': ('work_WRD/keeps/c1f',), 'tp': ('work_WRD/keeps',), 'c1btc': ('work_WRD/keeps/c1btc', 'work_WD1/keep20', 'words2_keep'),
       'c4btc': ('work_WD1/keep20', 'words2_keep')}                       # the places inputs_WORDS_v6 lines 28 to 31 search, in its order


def found(root, dirs, pat):
    """the first file matching pat in root/<dir> for dir in dirs (inputs_WORDS_v6.find's order); None if none"""
    import glob
    for d in dirs:
        g = sorted(glob.glob(os.path.join(root, d, pat)))
        if g:
            return g[0]
    return None


def norm(x):
    """a value as plain data, so two keeps compare by content (edition 3: a TRUTH_PATH Path by its blob(), the bytes of its T5)"""
    if hasattr(x, 'blob') and callable(x.blob):
        return ('PATH_BLOB', x.blob())
    if isinstance(x, (tuple, list)):
        return tuple(norm(y) for y in x)
    if isinstance(x, dict):
        return tuple(sorted((repr(k), norm(v)) for k, v in x.items()))
    if hasattr(x, 'tobytes') and hasattr(x, 'dtype'):
        return ('ND', str(x.dtype), tuple(x.shape), x.tobytes())
    return x


def cmp_rows(a, b):
    """two lists of row tuples: (only_new, only_old, value, stamp, flag, example); rows matched by their first two fields; values by norm()"""
    a = [norm(r) for r in a]; b = [norm(r) for r in b]
    ka, kb = {}, {}
    for r in a:
        ka.setdefault(r[:2], []).append(r)
    for r in b:
        kb.setdefault(r[:2], []).append(r)
    on = oo = dv = ds = df = 0; ex = ''
    for k in set(ka) | set(kb):
        x, y = sorted(ka.get(k, []), key=repr), sorted(kb.get(k, []), key=repr)
        if len(x) != len(y):
            on += max(0, len(x) - len(y)); oo += max(0, len(y) - len(x)); ex = ex or 'key %r: new %d rows, old %d' % (k, len(x), len(y))
        for r, s in zip(x, y):
            if r == s:
                continue
            if len(r) > 2 and len(s) > 2 and r[2] != s[2]:
                dv += 1
            elif len(r) > 3 and len(s) > 3 and r[3] != s[3]:
                ds += 1
            else:
                df += 1
            ex = ex or 'new %r old %r' % (r[:8], s[:8])
    return on, oo, dv, ds, df, ex[:400]


def compare(days, what, new, old, rep):
    """each keep of the new root against the keep WORDS reads today under the old root (the same name, A1mkt: any key)"""
    out = ['day\tkeep\tname\tverdict\trows_new\trows_old\tonly_new\tonly_old\tvalue_diff\tstamp_diff\tflag_diff\tnew_file\told_file\texample']
    tot = {}
    for D in days:
        for w in what:
            pat = NAMES[w] % D; pn = found(new, (REL[w],), pat); po = found(old, OLD[w], pat)
            if pn is None or po is None:
                out.append('\t'.join([D, w, '-', 'MISSING', '', '', '', '', '', '', '', pn or '-', po or '-', 'a side has no keep']))
                tot['MISSING'] = tot.get('MISSING', 0) + 1; continue
            fn, mn = flat(os.path.basename(pn), load(pn)); fo, mo = flat(os.path.basename(po), load(po))
            for nm in sorted(set(fn) | set(fo)):
                a, b = fn.get(nm, []), fo.get(nm, [])
                on, oo, dv, ds, df, ex = cmp_rows(a, b)
                v = 'EQUAL' if not (on or oo or dv or ds or df) else 'DIFF'
                tot[v] = tot.get(v, 0) + 1
                out.append('\t'.join(str(x) for x in [D, w, nm, v, len(a), len(b), on, oo, dv, ds, df, pn, po, ex.replace('\t', ' ')]))
            la, lb = mn.splitlines(), mo.splitlines()
            v = 'EQUAL' if sorted(la) == sorted(lb) else 'DIFF'                # edition 3: the same lines in any order (a manifest sorted by full path)
            tot['manifest ' + v] = tot.get('manifest ' + v, 0) + 1
            ex = ('the same lines, another order' if la != lb else '') if v == 'EQUAL' else 'only new %s; only old %s' % (sorted(set(la) - set(lb))[:3], sorted(set(lb) - set(la))[:3])
            out.append('\t'.join(str(x) for x in [D, w, '_manifest', v, len(la), len(lb), len(set(la) - set(lb)), len(set(lb) - set(la)),
                                                  '', '', '', pn, po, ex.replace('\t', ' ')[:400]]))
            P('COMPARE %s %s: %s' % (D, w, ' '.join(r.split('\t')[2] + '=' + r.split('\t')[3] for r in out[-len(set(fn) | set(fo)) - 1:])))
    with open(rep, 'x') as fh:
        fh.write('\n'.join(out) + '\n')
    P('COMPARE DONE: %s; report %s sha16 %s' % (tot, rep, sha16b(open(rep, 'rb').read())))


def load(p):
    """a keep as WORDS loads it (inputs_WORDS_v6.load)"""
    with gzip.open(p, 'rb') as f:
        return pickle.load(f)


def main():
    a = sys.argv[1:]
    if len(a) < 3 or a[0] not in ('prep', 'days', 'compare') or (a[0] == 'days' and len(a) < 4) or (a[0] == 'compare' and len(a) < 6):
        P(__doc__); sys.exit(2)
    if a[0] == 'compare':
        what = a[2].split(',')
        if any(w not in WHAT for w in what):
            P('STOP: what %r is not a list of %s' % (what, ','.join(WHAT))); sys.exit(2)
        compare(a[1].split(','), what, a[3], a[4], a[5]); return
    vp = os.environ.get('VOLAT_PACKS', '')
    if not vp or os.path.abspath(vp).startswith('/Users/'):
        P('STOP: VOLAT_PACKS is %r: the readers would build packs on the Mac internal disk' % vp); sys.exit(2)
    import paths_v1 as PT
    import l0b_write_v1 as W
    import edition_loader_v1 as EL; Y = EL.load('Y3')
    mode = a[0]
    if mode == 'prep':
        days, out, what = [a[1]], a[2], list(WHAT); workers = int(a[3]) if len(a) > 3 else 2; root = W.root_dir()
    else:
        days, out, what = a[1].split(','), a[2], a[3].split(',')
        workers = int(a[4]) if len(a) > 4 and not a[4].startswith('--') else 2
        root = a[a.index('--check-root') + 1] if '--check-root' in a else None
    if not what or any(w not in WHAT for w in what):
        P('STOP: what %r is not a list of %s' % (what, ','.join(WHAT))); sys.exit(2)
    me = os.path.abspath(__file__)
    P('KEEPS %s %s: days %s, keeps %s, workers %d; VOLAT_FOR %s; VOLAT_PACKS %s; parts checked in %s; code %s; driver %s %s' % (
      mode, time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), ','.join(days), ','.join(what), workers, PT.FOR, vp, root or '-', CODE,
      me, sha16b(open(me, 'rb').read())))
    for D in days:
        t0 = time.time(); keeps = []; fsb = None; ro = Y.roster(D)
        rtxt = '%s@%s %d coins' % (os.path.basename(ro[0]), ro[1], len(ro[2])) if ro else 'NO_ROSTER'
        for w in WHAT:
            if w not in what:
                continue
            t1 = time.time()
            if w == 'a1':
                name, obj, chk = keep_a1(D, workers)
            elif w == 'y3':
                name, obj, chk = keep_y3(D)
            elif w == 'fs':
                name, obj, chk = keep_fs(D); fsb = obj
            elif w == 'c1f':
                if fsb is None:
                    fsb = keep_fs(D)[1]
                name, obj, chk = keep_c1f(D, fsb['fires'], workers)
            elif w == 'tp':
                name, obj, chk = keep_tp(D, workers)
            elif w == 'c1btc':
                name, obj, chk = keep_c1btc(D)
            else:
                name, obj, chk = keep_c4btc(D)
            keeps.append([w, name, obj, chk, time.time() - t1, '-'])
            P('MADE %s %s: %s in %.1f s' % (w, D, name, time.time() - t1))
        if root:
            fcoin = None
            for k in keeps:
                if k[0] in PARTS:
                    if k[0] == 'y3' and fcoin is None:
                        fcoin = fid_coins(D)
                    k[5] = check(k[0], D, root, k[3], fcoin); P('CHECK %s %s: %s' % (k[0], D, k[5]))
        lines = ['file\tsha16\trows\tcheck\tseconds\twrite\troster']
        for w, name, obj, chk, sec, ck in keeps:
            b = blob(obj); rel = os.path.join(REL[w], name); os.makedirs(os.path.join(out, REL[w]), exist_ok=True)
            st = put(os.path.join(out, rel), b)
            lines.append('\t'.join([rel, sha16b(b), str(rows_of(obj)), ck, '%.1f' % sec, st, rtxt]))
            P('KEEP %s %s: %s sha16 %s, %d rows, check %s, %s' % (w, D, os.path.join(out, rel), sha16b(b), rows_of(obj), ck, st))
        sb = ('\n'.join(lines) + '\n').encode(); k = 1
        sp = os.path.join(out, 'KEEPS_%s_%s.tsv' % (mode, D))
        while os.path.exists(sp) and open(sp, 'rb').read() != sb:
            k += 1; sp = os.path.join(out, 'KEEPS_%s_%s_%d.tsv' % (mode, D, k))
        if not os.path.exists(sp):
            with open(sp, 'xb') as fh:
                fh.write(sb)
        P('DAY %s done in %.1f s: %d keeps, roster %s, summary %s' % (D, time.time() - t0, len(keeps), rtxt, sp))
    P('KEEPS DONE %s: %d days' % (mode, len(days)))


if __name__ == '__main__':
    main()
