# sh1_common_fid_v5.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258.
# = work_A1E/sh1_common_fid_v4.py (613e6ec126411fc3) with ONLY: A1 through code/edition_loader_v1.py 175ef84d1e97c41a (A = EL.load('A1')) in a1_inputs
# and a1_at_chunk; the input layer prod_SHAPE_INPUT_v3 (9 imports); the 8 A1 settings kept at their minute-end rows in a1_inputs and in
# P1's read of the built A1 file (A1 edition 5, prod_A1_v3, writes S01, S02 every 5 s and S03, S04, S07 every 30 s; the shapes read A1 at
# the minute ends: prod_SHAPE_INPUT Series refuses any other row); kind_modules(K): the producer through EL.load('SHAPE_<K>') and its
# prover prove_SHAPE_<K>_v3, by constant names, in place of importlib.import_module by a built name; the edition named in the banner is
# the file the loader gave. Values unchanged. v4's header follows.
# sh1_common_fid_v4.py (A1E for the JUDGE, 6 Oct 2026, board 1k: the clean rebuild). PAPER F258. = work_A1E/sh1_common_fid_v3.py (168acda94cbd9d8e)
# with ONLY the A1 file of P1 INPUTS (input_check) taken from the BUILD ROOT: l0b_write_v1.root_dir()/<D>/A1.tsv.gz, the l0b root this process
# writes into. Inside a pool member, code/day_build_v33.py (818335d4e0393219, run15 lines 1328 to 1330) forces that root in the member's own
# process to the version being built (volat_l0b/_r2roots/<D>_<tag>, its one entry <D> a link to ../../<D>_<tag>; line 1486) or to the test
# root (line 1380); outside a pool it is volat_l0b (l0b_write_v1.ROOTS), the folder v3 read (L0B). One line added: P1 prints the A1 file it
# reads and its real path. The A1 the shapes are cut from is unchanged: computed inside the job (prod_A1_v2 day and at); the file is P1's gate.
# WORK is this file's folder (work_A1E) unless the caller sets C.WORK. v3's header follows.
# sh1_common_fid_v3.py (A1E for the JUDGE, 6 Oct 2026, board PLAN_v54 item 2f). PAPER F258. = work_FID/sh1_common_fid_v2.py (7bc7ac363ab9cb95)
# with ONLY A1 computed through A1's edition in force, prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16, the stale stamp), in its
# 3 places: a1_inputs (A1's day() of D and D-1), a1_at_chunk (A1's at() at each fire) and the header line naming them; so P1 INPUTS
# (input_check: every field of the 8 A1 settings, stale included, against the built A1 file) meets A1's own file on a day with a rule 16
# minute (registers/A1_EDITION_USE_V1.md 8cb0638a01931ed5). WORK is this file's folder (work_A1E) unless the caller sets C.WORK. FID's header follows.
# sh1_common_fid_v2.py (FID, the JUDGE lane, 5 Oct 2026): SH1's sh1_common_v1.py (896c8f760e10e792) with the shapes' edition 2
# (prod_SHAPE_<KIND>_v2: the fire id form, its card's new rule): every fire's row written by edition 2's fire_row(F, r) (the fid after the
# flags) in place of the inline (coin, e) + r[2:]; the FIDMAP named by the job; a root for the writer and its read-back. Nothing else
# changed: every check P1 to P5 runs as SH1 ran it. SH1's header follows.
# sh1_common_v1.py (SH1, the JUDGE lane, 5 Oct 2026). PAPER F258. Package SH1, the owner's ruling 4 of 5 Oct 2026 (OWNER_RULINGS_20261005_RULED_V1
# 8efd890e7bcba100: "THE SHAPES IN THE BUILT DAYS: A. At the fires only (one row per fire)"). The common part of the five drivers
# work_SH1/drive_l0b_SHAPE_<KIND>.py (SLOPE, TURN, BURST, TENURE, PCTL24H). No value is made here: every value is the producer's at().
# THE FIRES (ruling 1): the engine's recorded CUSUM EXHAUSTION triggers of D (trigger CUSUM, CUSUM_W30 or CUSUM_W40, mode EXHAUSTION,
#   neither bad nor repeated), read through prod_reader_fire_list_v1.py as Y3 and TRUTH_PATH do (17 Sep 213, 20 Jul 115: another count
#   stops the job), in the list's order; each fire's fid, coin, e_us, side in work_SH1/FIDMAP_SHAPE_<KIND>_<D>.tsv (new).
# THE INPUTS: the 8 the cards name (CARD_SHAPE_<KIND> part 2): A1 S01 to S06 (coin inputs, the fire second) and S12, S13 (market inputs,
#   the minute end), by their input names through prod_SHAPE_INPUT_v1.a1_setting; computed inside the job as the shapes' tests did
#   (prove_SHAPE_<KIND>_v1.real_rows and a1_fire): A1's day() of D and of D-1 (prod_A1_v2.day(D, workers=4)) and, for the kinds with a
#   fire value (BURST, TENURE, PCTL24H), A1's at(t, coin) at each fire (a pool of workers over the fires, each A1 at() with workers=1).
#   Packs: links to the shared packs_l0b (reader_v6, D-3 to D) in this job's own new folder work_SH1/packs_<job>_<KIND>_<D>; VOLAT_PACKS
#   points at it before any producer is imported; a pack missing there is built into that folder only (the WDBLACK).
# THE PROOF before the write (a fault stops the job: nothing written):
#   P1 INPUTS: A1's rows of D of the 8 settings, in the writer's form, equal the built day's A1 file (l0b <D>/A1.tsv.gz) line for line.
#   P2 T5: per input, the shape's day(D) hashed as its tests hashed it (prove_SHAPE_<KIND>_v1.digest): 20260917 equal to the recorded T5
#      (work_SH1/RECORDED_T5_SHAPES_20260917.tsv a26ec0912e7b3588, 40 hashes); 20260720 none is recorded (NO_T5): printed.
#   P3 T3 AT THE FIRES: every at() row against the recompute the tests used for a read at e: SLOPE and TURN the day() row of the last full
#      minute (every name, variants too); BURST, TENURE and PCTL24H the reading's row (prove_SHAPE_<KIND>_v1.fr_row on the newest
#      oracle_SHAPE_<KIND>, the fire value the input's own read at t) for every setting; the variants beside are the producer's only.
#      And the producer handed one coin's rows gives the rows it gives on every coin's rows (3 fires per coin input).
#   P4 SECOND RUN: A1's days, the fire values and the shape rows computed again from the start: the written text the same hash.
#   P5 STAMPS: every row through the producer's stamp_rows (entry = the fire's t): 0 with a value beside a reason or known_at after as_of.
# THE ROWS (l0b <D>/SHAPE_<KIND>.tsv.gz, through l0b_write_v1.write_day_file only): one row per fire, input and name of the producer's
#   at(): name 'A1.<input setting>.<shape setting>[.<variant>]' (the input first, as HEALTH v5 names its rows); coin the fire's coin (the
#   bare symbol, as Y3); as_of_us the fire's t (as Y3); value, known_at_us, stale, empty_reason, flags the producer's. A coin input gives no
#   row at a fire whose coin A1 gives no row for (a coin off A1's roster: the cards' part 2, 'a coin the input gives no row for gets no row').
#   t5_hash: sha16 of the 8 day() hashes joined 'input=hash;' in the cards' order; t5_recorded the same of the recorded ones, or None.
import datetime, gzip, hashlib, os, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
if not os.path.isdir(CODE):
    CODE = os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')
WORK = '${DATA_DRIVE}/volat_year_20250910/work/work_A1E'   # L0_v1: the data stays on the WDBLACK (this was the file's own folder)
SHARED = '${DATA_DRIVE}/volat_year_20250910/packs'
if not os.path.isdir(SHARED):
    SHARED = os.path.expanduser('~/mnt/WDBLACK/judge_scratch/packs_l0b')
L0B = '${DATA_DRIVE}/volat_year_20250910/l0b'
if not os.path.isdir(L0B):
    L0B = os.path.expanduser('~/mnt/WDBLACK/volat_l0b')
if CODE not in sys.path:
    sys.path.insert(0, CODE)
RULED_FIRES = {'20260917': 213, '20260720': 115}
CUSUM = ('CUSUM', 'CUSUM_W30', 'CUSUM_W40')
TESTS = ['ef_liq_long_5s', 'ef_liq_short_5s', 'ef_liq_long_30s', 'ef_liq_short_30s', 'ef_liq_long_60s', 'ef_liq_short_60s',
         'ef_dl_liq_min_usd', 'ef_dl_liq_min_short_usd']
FIRE_KINDS = ('BURST', 'TENURE', 'PCTL24H')
US = 1000000; MIN = 60 * US


def P(*a):
    print(*a, flush=True)


def plus(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def make_links(D, J, K):
    """the shared reader_v6 packs of D-3 to D linked into this job's own new folder"""
    links = os.path.join(WORK, 'packs_%s_%s_%s' % (J, K, D)); os.makedirs(links)
    days = set(plus(D, k) for k in (-3, -2, -1, 0)); n = 0; seen = set()
    src = os.path.join(SHARED, 'reader_v6'); os.makedirs(os.path.join(links, 'reader_v6'))
    for sub in sorted(os.listdir(src)):
        sp = os.path.join(src, sub)
        if not os.path.isdir(sp):
            continue
        dp = os.path.join(links, 'reader_v6', sub); os.makedirs(dp)
        for f in sorted(os.listdir(sp)):
            if f[:8] in days and f.endswith('.npz') and '.tmp' not in f:
                os.symlink(os.path.join(sp, f), os.path.join(dp, f)); n += 1; seen.add(f[:8])
    return links, n, sorted(days - seen)


def self_built(links):
    got = []
    for dp, ds, fs in os.walk(links):
        for f in fs:
            p = os.path.join(dp, f)
            if f.endswith('.npz') and not os.path.islink(p):
                got.append(os.path.relpath(p, links))
    return sorted(got)


def fire_list(D, packs):
    """the engine's CUSUM EXHAUSTION triggers of D, neither bad nor repeated, in the list's order (ruling 1)"""
    import paths_v1 as PT
    import prod_reader_fire_list_v1 as FL
    rd = FL.FireListReader(for_root=PT.FOR, packs=packs); pk = rd.pack('engine', D)
    tt, md = pk['meta']['trigger_types'], pk['meta']['modes']; coins = rd.names('engine', D, 'coin'); F = []
    for i in range(len(pk['t'])):
        if not pk['bad'][i] and not pk['dup'][i] and tt[pk['trigger_type'][i]] in CUSUM and md[pk['mode'][i]] == 'EXHAUSTION':
            F.append(dict(fid=str(pk['fid'][i]), coin=str(coins[i]), e=int(pk['t'][i]), side=int(pk['dir'][i]), tt=str(tt[pk['trigger_type'][i]])))
    return F, dict(rd.sources), len(pk['t'])


def kind_modules(K):
    """v5: the producer of a kind through the one loader (its newest passed edition) and its prover edition 3, each by a constant name
    (DB2's import guard names every load)"""
    if CODE not in sys.path:
        sys.path.insert(0, CODE)
    import edition_loader_v1 as EL
    if K == 'SLOPE':
        import prove_SHAPE_SLOPE_v3 as PV
        return EL.load('SHAPE_SLOPE'), PV
    if K == 'TURN':
        import prove_SHAPE_TURN_v3 as PV
        return EL.load('SHAPE_TURN'), PV
    if K == 'BURST':
        import prove_SHAPE_BURST_v3 as PV
        return EL.load('SHAPE_BURST'), PV
    if K == 'TENURE':
        import prove_SHAPE_TENURE_v3 as PV
        return EL.load('SHAPE_TENURE'), PV
    if K == 'PCTL24H':
        import prove_SHAPE_PCTL24H_v3 as PV
        return EL.load('SHAPE_PCTL24H'), PV
    raise ValueError('no shape kind %r' % K)


def a1_inputs(D, workers=4):
    """the 8 test inputs: A1's day rows of D and D-1 and the manifest text, as prove_SHAPE_<KIND>_v1.real_rows keeps them"""
    import edition_loader_v1 as EL
    A = EL.load('A1')                                                               # v5: A1 through the one loader
    import prod_SHAPE_INPUT_v3 as I
    t0 = time.time(); out, man = A.day(D, workers=workers); outp, manp = A.day(I.shift(D, -1), workers=workers)
    keep = {inp: (I.minute_rows(out[I.a1_setting(inp)[0]]), I.minute_rows(outp[I.a1_setting(inp)[0]]), I.manifest(inp, man, manp)) for inp in TESTS}   # v5: the minute ends
    n = sum(len(v) for v in out.values()); np_ = sum(len(v) for v in outp.values())
    del out, outp
    return keep, round(time.time() - t0, 1), n, np_


def input_check(D, keep):
    """P1: A1's rows of D of the 8 settings in the writer's form against the built day's A1 file, line for line"""
    import l0b_write_v1 as W
    import prod_SHAPE_INPUT_v3 as I
    sids = {I.a1_setting(inp)[0]: inp for inp in TESTS}
    mine = [W._row(s, r) for s in sids for r in keep[sids[s]][0]]
    mine.sort(key=lambda t: (t[0], t[1], int(t[2]) if t[2] else -1))
    built = []
    path = os.path.join(W.root_dir(), D, 'A1.tsv.gz')                # v4: the build root (a pool member's forced writer root); v3: L0B
    P('P1 A1 FILE %s (real path %s)' % (path, os.path.realpath(path)))
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        banner = f.readline().rstrip('\n'); f.readline()
        for line in f:
            t = tuple(line.rstrip('\n').split('\t'))
            if t[0] in sids and int(t[2]) % MIN == 0:                                       # v5: the minute-end rows (A1 edition 5 writes 5 s and 30 s rows too)
                built.append(t)
    diff = sum(1 for a, b in zip(mine, built) if a != b) + abs(len(mine) - len(built))
    first = [(a, b) for a, b in zip(mine, built) if a != b][:3]
    return len(mine), len(built), diff, first, banner


def recorded(D):
    p = os.path.join(os.path.dirname(WORK), 'work_SH1', 'RECORDED_T5_SHAPES_20260917.tsv'); rec = {}   # FID: SH1's recorded T5 file, read only
    if D != '20260917':
        return rec
    for l in open(p):
        f = l.rstrip('\n').split('\t')
        if len(f) >= 4 and f[2] == D:
            rec[(f[0], f[1])] = f[3]
    return rec


def joined(hs):
    return hashlib.sha256(''.join('%s=%s;' % (inp, hs[inp]) for inp in TESTS).encode()).hexdigest()[:16]


def a1_at_chunk(job):
    """the fire values of some fires: A1's at(t, coin) (workers=1), the rows of the 8 settings (prove_SHAPE_<KIND>_v1 a1_fire)"""
    fires = job
    if CODE not in sys.path:
        sys.path.insert(0, CODE)
    import edition_loader_v1 as EL
    A = EL.load('A1')                                                               # v5: A1 through the one loader
    import prod_SHAPE_INPUT_v3 as I
    sids = [I.a1_setting(inp)[0] for inp in TESTS]; res = []
    for e, coin in fires:
        got = A.at(e, coin=coin)[0]
        res.append({s: got.get(s) for s in sids})
    return res


def fire_values(fires, workers):
    from multiprocessing import Pool
    jobs = [[(F['e'], F['coin']) for F in fires[k::workers]] for k in range(workers)]
    with Pool(workers) as p:
        got = p.map(a1_at_chunk, jobs, chunksize=1)
    out = [None] * len(fires)
    for k in range(workers):
        for j, v in zip(range(k, len(fires), workers), got[k]):
            out[j] = v
    return out


def by_coin(rows):
    d = {}
    for r in rows or []:
        d.setdefault(r[0], []).append(r)
    return d


def shape_at(K, SH, F, inp, rows, rows_prev, mt, fv):
    if K in FIRE_KINDS:
        return SH.at(F['e'], F['coin'], inp, rows, rows_prev, fv, mt)[0]
    return SH.at(F['e'], F['coin'], inp, rows, rows_prev, mt)[0]


def fire_rows(K, SH, fires, keep, fvals, subset_check=0):
    """the producer's at() at each fire for each input: ({l0b name: [row]}, [(fire index, input, name, producer row)], subset faults)"""
    import prod_SHAPE_INPUT_v3 as I
    out = {}; per = []; sub_bad = sub_n = 0
    for inp in TESTS:
        sid = I.a1_setting(inp)[0]; rows, rows_prev, mt = keep[inp]
        market = I.whos(rows) == ['MARKET']
        bc, bp = (None, None) if market else (by_coin(rows), by_coin(rows_prev))
        for j, F in enumerate(fires):
            fv = fvals[j].get(sid) if K in FIRE_KINDS else None
            r_, rp_ = (rows, rows_prev) if market else (bc.get(F['coin'], []), bp.get(F['coin'], []))
            got = shape_at(K, SH, F, inp, r_, rp_, mt, fv)
            if not market and j < subset_check:
                sub_n += 1; sub_bad += got != shape_at(K, SH, F, inp, rows, rows_prev, mt, fv)
            for name in sorted(got):
                r = got[name]
                out.setdefault('A1.%s.%s' % (sid, name), []).append(SH.fire_row(F, r))   # FID: edition 2's fire_row, the fid after the flags
                per.append((j, inp, name, r))
    return out, per, (sub_n, sub_bad)


def day_index(out, need):
    ix = {}
    for name, rs in out.items():
        for r in rs:
            if (r[0], r[1]) in need:
                ix.setdefault((r[0], r[1]), {})[name] = r
    return ix


def m0_of(e, D):
    import prod_SHAPE_INPUT_v3 as I
    d0 = I.d0_of(D)
    return e - (e - d0) % MIN


def t3_minute(K, D, fires, per, dix):
    """P3 for SLOPE and TURN: at every fire and input, the at() rows equal the day() rows of the last full minute m0 (the same names,
    the same rows; no at() row where the day has none)"""
    import prod_SHAPE_INPUT_v3 as I
    got = {}; n = bad = 0; ex = []
    for j, inp, name, r in per:
        got.setdefault((j, inp), {})[name] = r
    for j, F in enumerate(fires):
        m0 = m0_of(F['e'], D)
        for inp in TESTS:
            names = got.get((j, inp), {})
            who = 'MARKET' if I.a1_setting(inp)[1] == 'market' else F['coin']
            want = dix[inp].get((who, m0), {})
            for name in sorted(set(names) | set(want)):
                n += 1
                if names.get(name) != want.get(name):
                    bad += 1; ex.append((F['fid'], inp, name, names.get(name), want.get(name)))
    return n, bad, ex[:5]


def absent_check(fires, per, keep):
    """a coin input gives no row at a fire exactly when A1 gives no row of D for the fire's coin; a market input always gives rows"""
    import prod_SHAPE_INPUT_v3 as I
    have = set((j, inp) for j, inp, name, r in per); n = bad = 0; off = set()
    for inp in TESTS:
        market = I.a1_setting(inp)[1] == 'market'; coins = set(r[0] for r in keep[inp][0])
        for j, F in enumerate(fires):
            exp = market or F['coin'] in coins; n += 1
            if not exp:
                off.add(F['fid'])
            bad += exp != ((j, inp) in have)
    return n, bad, len(off)


def t3_fire(K, PV, SH, D, fires, per, keep, fvals):
    """P3 for BURST, TENURE, PCTL24H: every setting's at() row equals the reading's row (the tests' fr_row), the fire value fr"""
    import prod_SHAPE_INPUT_v3 as I
    sets = set(s['setting'] for s in SH.SET); n = bad = var = 0; ex = []; cur = None
    for j, inp, name, r in per:
        if name not in sets:
            var += 1; continue
        if inp != cur:
            rows, rows_prev, mt = keep[inp]; PV.FRX = {'rows': (rows, rows_prev)}; key = rows; cur = inp
        F = fires[j]; fr = fvals[j][I.a1_setting(inp)[0]]; m0 = m0_of(F['e'], D)
        want = PV.fr_row(key, name, r[0], m0, F['e'], fr)
        n += 1
        if r != want:
            bad += 1; ex.append((F['fid'], inp, name, r, want))
    return n, bad, var, ex[:5]


def stamps(K, SH, D, fires, per, keep):
    """P5: the 8 stamps of every row (entry = the fire's t)"""
    n = bad = 0
    for j, inp, name, r in per:
        x = SH.stamp_rows('ES.%s__%s:%s' % (inp, K, name), [r], keep[inp][2], D, entry_us=fires[j]['e'])[0]
        n += 1; bad += ((x['value'] is None) != (x['empty_reason'] is not None)) or x['known_at'] > x['as_of']
    return n, bad


def text_hash(producer, edition, D, out):
    """the text the writer writes for these rows (banner, header, the rows in its sort), hashed as it hashes it"""
    import l0b_write_v1 as W
    rows = [W._row(n, r) for n in out for r in out[n]]
    rows.sort(key=lambda t: (t[0], t[1], int(t[2]) if t[2] else -1))
    banner = '# era TARDIS; l0b builder %s; producer %s %s %s; day %s' % (W.BUILDER_SHA16, producer, os.path.basename(edition), W.sha16(edition), D)
    h = hashlib.sha256()
    for line in [banner, '\t'.join(W.HEADER)] + ['\t'.join(t) for t in rows]:
        h.update((line + '\n').encode('utf-8'))
    return h.hexdigest()[:16], len(rows)


def tally(out):
    t = {}
    for name, rs in out.items():
        for r in rs:
            k = (name, 'VALUE' if r[2] is not None else r[5])
            t[k] = t.get(k, 0) + 1
    return t


def compare_fidmap(D, fires):
    p = '${DATA_DRIVE}/volat_year_20250910/work/work_P2A/FIDMAP_Y3_%s.tsv' % D
    if not os.path.exists(p):
        p = os.path.expanduser('~/mnt/WDBLACK/judge_scratch/work_P2A/FIDMAP_Y3_%s.tsv' % D)
    if not os.path.exists(p):
        return 'Y3 FIDMAP not found'
    y = set(tuple(l.rstrip('\n').split('\t')) for l in list(open(p))[1:])
    m = set((F['fid'], F['coin'], str(F['e']), str(F['side'])) for F in fires)
    return 'Y3 FIDMAP %s: %d fires, these %d: %s' % (os.path.basename(p), len(y), len(m), 'THE SAME' if y == m else 'DIFFERENT (%d only in Y3, %d only here)' % (len(y - m), len(m - y)))


def write_fidmap(K, D, fires):
    p = os.path.join(WORK, 'FIDMAP_SHAPE_%s_%s.tsv' % (K, D))
    with open(p, 'x') as f:
        f.write('fid\tcoin\te_us\tside\ttrigger_type\n')
        for F in fires:
            f.write('%s\t%s\t%s\t%s\t%s\n' % (F['fid'], F['coin'], F['e'], F['side'], F['tt']))
    return p
def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def main(K, D, J, fire_workers=6, root=None):
    t00 = time.time(); faults = []
    P('SH1 %s %s job %s: start %s' % (K, D, J, utc()))
    links, n, miss = make_links(D, J, K); os.environ['VOLAT_PACKS'] = links
    P('PACKS: %d links to the shared reader_v6 packs of %s to %s in %s; days with no shared pack: %s' % (n, plus(D, -3), D, links, miss or 'none'))
    SH, PV = kind_modules(K)                                                             # v5: by constant names
    import prod_SHAPE_INPUT_v3 as I
    import paths_v1 as PT
    import l0b_write_v1 as W
    if PT.PACKS != links:
        sys.exit('STOP: paths_v1.PACKS is %s, not the links folder' % PT.PACKS)
    PV.PRODM = SH; producer = 'SHAPE_%s' % K; edition = os.path.abspath(SH.__file__)     # v5: the edition the loader gave
    P('EDITION %s %s; input layer %s; settings %s; prover %s' % (os.path.basename(edition), W.sha16(edition), W.sha16(I.THIS), W.sha16(SH.SETTINGS), W.sha16(PV.__file__)))
    fires, srcs, nrows = fire_list(D, os.path.join(links, 'fire_list'))
    P('FIRES %s: %d CUSUM EXHAUSTION triggers (ruled %s) of %d engine rows; sources %s' % (D, len(fires), RULED_FIRES.get(D), nrows, ['%s@%s' % (os.path.basename(p), h) for p, h in srcs.items()]))
    if len(fires) != RULED_FIRES.get(D):
        sys.exit('STOP: %d fires, the ruling says %s' % (len(fires), RULED_FIRES.get(D)))
    P('FIRES against %s' % compare_fidmap(D, fires))
    P('FIDMAP %s' % write_fidmap(K, '%s_%s' % (D, J), fires))
    rec = recorded(D)
    # PASS 1
    t1 = time.time(); keep, sa, na, npa = a1_inputs(D)
    P('A1 %s and %s: %d and %d rows in %.1f s; the 8 inputs %s' % (D, plus(D, -1), na, npa, sa, ['%s=%s:%d+%d' % (inp, I.a1_setting(inp)[0], len(keep[inp][0]), len(keep[inp][1])) for inp in TESTS]))
    m, b, d, first, banner = input_check(D, keep)
    P('P1 INPUTS %s: %d rows of the 8 A1 settings, the built A1 file %d (%s): %d differ %s' % (D, m, b, banner, d, first))
    if d:
        faults.append('P1 inputs differ from the built A1 file')
    hs = {}; dix = {}; need = set()
    for F in fires:
        m0 = m0_of(F['e'], D); need.add((F['coin'], m0)); need.add(('MARKET', m0))
    for inp in TESTS:
        rows, rows_prev, mt = keep[inp]; ta = time.time(); out = SH.day(D, inp, rows, rows_prev, mt)[0]
        hs[inp] = PV.digest(out); r = rec.get((K, inp))
        P('P2 T5 %s %s %s: day() %d rows in %.1f s, hash %s, recorded %s: %s' % (K, D, inp, sum(len(v) for v in out.values()), time.time() - ta, hs[inp], r, 'NO_T5' if not r else ('EQUAL' if r == hs[inp] else 'DIFFERENT')))
        if r and r != hs[inp]:
            faults.append('P2 T5 differs for %s' % inp)
        if K not in FIRE_KINDS:
            dix[inp] = day_index(out, need)
        del out
    t5h = joined(hs); t5r = joined(dict((inp, rec[(K, inp)]) for inp in TESTS)) if rec else None
    P('P2 T5 %s %s: joined computed %s, recorded %s: %s' % (K, D, t5h, t5r, 'NO_T5' if not t5r else ('EQUAL' if t5h == t5r else 'DIFFERENT')))
    tf = time.time(); fvals = fire_values(fires, fire_workers) if K in FIRE_KINDS else [{} for F in fires]
    if K in FIRE_KINDS:
        P('FIRE VALUES: A1 at(t, coin) at %d fires in %.1f s (%d workers)' % (len(fires), time.time() - tf, fire_workers))
    rows1, per, sub = fire_rows(K, SH, fires, keep, fvals, subset_check=3); s1 = round(time.time() - t1, 1)
    P('ROWS pass 1: %d rows, %d names, %d producer reads; one coin\'s rows against every coin\'s: %d reads, %d differ' % (sum(len(v) for v in rows1.values()), len(rows1), len(per), sub[0], sub[1]))
    if sub[1]:
        faults.append('the producer gives other rows on one coin\'s rows')
    a = absent_check(fires, per, keep)
    P('ABSENT: %d fire-inputs, %d disagree (a coin input gives no row exactly when A1 has no row of the coin); fires of coins off A1\'s roster: %d' % a)
    if a[1]:
        faults.append('absent rows disagree')
    if K in FIRE_KINDS:
        n3, b3, v3, ex = t3_fire(K, PV, SH, D, fires, per, keep, fvals)
        P('P3 T3 AT THE FIRES %s %s: %d setting rows against the reading (fr_row), %d differ; %d variant rows (the producer only) %s' % (K, D, n3, b3, v3, ex))
    else:
        n3, b3, ex = t3_minute(K, D, fires, per, dix)
        P('P3 T3 AT THE FIRES %s %s: %d rows (every name) against the day() row of the last full minute, %d differ %s' % (K, D, n3, b3, ex))
    if b3:
        faults.append('P3 T3 differs')
    n5, b5 = stamps(K, SH, D, fires, per, keep)
    P('P5 STAMPS: %d rows stamped, %d bad' % (n5, b5))
    if b5:
        faults.append('P5 stamps')
    th1, nr1 = text_hash(producer, edition, D, rows1)
    P('TALLY %s' % sorted(tally(rows1).items()))
    P('TEXT pass 1: %d rows, text %s (%.1f s)' % (nr1, th1, s1))
    del keep, fvals, per, dix
    t2 = time.time(); keep2, sa2, _, _ = a1_inputs(D)
    fv2 = fire_values(fires, fire_workers) if K in FIRE_KINDS else [{} for F in fires]
    rows2, per2, _ = fire_rows(K, SH, fires, keep2, fv2); th2, nr2 = text_hash(producer, edition, D, rows2)
    P('P4 SECOND RUN: %d rows, text %s against %s: %s (%.1f s)' % (nr2, th2, th1, 'THE SAME TEXT' if th2 == th1 else 'DIFFERENT', time.time() - t2))
    if th2 != th1:
        faults.append('P4 second run differs')
    del keep2, fv2, per2, rows2
    if faults:
        P('FAULTS %s' % faults); P('SELF-BUILT PACKS %s' % self_built(links)); sys.exit('STOP: %d faults; nothing written' % len(faults))
    info = W.write_day_file(D, producer, edition, rows1, seconds=s1, t5_hash=t5h, t5_recorded=t5r, root=root)
    P(info)
    if info['text_sha16'] != th1:
        sys.exit('STOP: the written text %s is not the computed %s' % (info['text_sha16'], th1))
    P('READBACK %s' % (W.check(D, producer, root=root),))
    P('SELF-BUILT PACKS %s' % (self_built(links) or 'none'))
    P('VERDICT %s %s %s rows %d file_sha16 %s text_sha16 %s (%.0f s)' % (D, producer, info['verdict'], info['rows'], info['file_sha16'], info['text_sha16'], time.time() - t00))
