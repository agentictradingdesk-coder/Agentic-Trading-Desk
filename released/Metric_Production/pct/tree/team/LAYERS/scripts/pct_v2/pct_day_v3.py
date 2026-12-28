"""pct_day_v3.py (LAYERS, 30 Oct 2026; team/LAYERS/notes/stage2_v1/PLAN_DROP_FIRES_V1.md: the engine's fires
and Y3 dropped) = pct_day_v2.py e2816a4a6a503936 with ONE change, --prods=G1,G2,..: the B groups of table PCT24 are the B rules'
producers named there (each must be one of them, else refused before anything): the stage of a group not named is refused (--group),
and the write reads the staged rows of the named groups only. Without --prods: v2 exactly (every B rules producer). The pct tool V1.1
names its BGROUPS (Y3 out: no BASE.Y3 after layer 0 V1.2). v2's header follows.
pct_day_v2.py (LAYERS, 21 Oct 2026; LAB1 19:21:01Z (4b), EDGE2 asleep) = team/PCTMAKER/code/pct_day.py 676b1f6ca5455ac8 with ONE change,
THE SPLIT BASE DAY: PCT24 is made when part BASE or any BASE.<G> part is on D (pct_maker_v2 reads each group through lab3.parts.part_of),
and the base bands are BAND.<part> of every base part on D: BAND.BASE (one BASE) or BAND.BASE.<G> for each BASE.<G> (lab3.tb.read_band
serves a code from BAND.<its value part>, its value part being BASE.<G> on a split day; inputs D/BASE.<G> and D/PCT, as tb writes them).
pct_maker_v2 from this folder; band_maker from team/PCTMAKER/code (unchanged). v1's header follows.
pct_day.py (EDGE2, kanban 6.19): THE production command of the % tables maker for one day D of a lab_days root (ARCH 14.4 order:
PCT of D after every graded part through D, then the BAND parts). make_day(root, D) writes
  1. PART PCT of D: table PCTX from every ruled X1.<G> part present on D (pct_maker.make_pct_day: its window D-1..D-W read from the
     same root), plus table PCT24 when the B rules and producers are given and part BASE is on D;
  2. BAND.<PART> for every X1.<G> part on D whose group has a % rule (band_maker.make_band_day on table PCTX), and BAND.BASE on
     table PCT24 when PCT24 was made.
Named, never silent: a part with no % rule (FLOWX until its rule row, ARCH 14.13 S6) is NOT_BUILT; no ruled X1 part on D: PCT is
NOT_BUILT; a built part is never written again: SKIP built (rebuild=True writes a new one, the writer moves the old aside, named).
The purpose is 'build', fixed here (the makers' own constant), never an argument. Returns {'pct': ..., 'band': {part: ...}}.
Tests first: tests/test_pct_day_v1.py. Command (a runner job, analyst venv): python3 -B pct_day.py [--expect=G1,G2] [--pct24] <root> <lab code dir> <D> [<D> ...]
(rc 3 on a refused day; --pct24: table PCT24 and BAND.BASE too, B rules = prod_FIFTHS_v11.Rules() from PYTHONPATH, testbed/value_audit/code;
edition 4: the PCT24 rows of all the days given are made first, each B name's days read once in date order; --windows=14,30 names them;
edition 5: --stage=<dir> --group=P stages B group P's rows of the days (one process a producer); --stage=<dir> alone writes PCT from them)"""
import importlib.util, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PCT_HOME = os.environ.get('PCT_HOME') or os.path.normpath(os.path.join(HERE, '..', '..', '..', 'PCTMAKER', 'code'))   # v2: band_maker's home


def _load(name, home=HERE):
    sp = importlib.util.spec_from_file_location(name, os.path.join(home, name + '.py'))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


PM = _load('pct_maker_v2'); BM = _load('band_maker', PCT_HOME)   # v2


def _isbase(p):
    return p == 'BASE' or p.startswith('BASE.')


def base_parts(parts):
    """v2: the base parts on D: [BASE], or every BASE.<G> of a split day"""
    return ['BASE'] if 'BASE' in parts else sorted(p for p in parts if p.startswith('BASE.'))
PURPOSE = PM.PURPOSE
assert PURPOSE == BM.PURPOSE == 'build'


def _parts(root, D):
    from lab3 import days as DY
    d = os.path.join(root, 'day=%s' % D)
    if not os.path.isdir(d):
        return []
    return sorted(p for p in os.listdir(d) if '.tmp_' not in p and '.aside_' not in p and not p.startswith('.') and DY.is_part(d, p))


def ruled_groups(rules):
    """the groups with at least one name in a % table (RulesX or any object with .rule {(G, name): row} and table_names(G))"""
    return sorted({g for (g, n) in rules.rule if rules.table_names(g)})


def _built(root, D):
    """(the parts of D the built PCT was made from, its table names) from its index; (set(), set()) when there is none"""
    import json
    p = os.path.join(root, 'day=%s' % D, 'PCT', 'index.json')
    if not os.path.exists(p):
        return set(), set()
    ix = json.load(open(p))
    used = {k.split('/', 1)[1] for k in ix.get('inputs', {}) if k.split('/', 1)[0] == D}
    return used, set(ix.get('tables', {}))


def make_day(root, D, rules=None, lab=None, b_rules=None, b_prods=(), none_values=None, reason_grades=None, rebuild=False, log=None,
             expect=None, expect_pct24=None, b_pre=None):
    """expect: the groups wanted on D (default every ruled group); expect_pct24: PCT24 wanted (default when B rules and producers
    are given). LAB1 09:28:23Z item 1: a wanted one missing on D = PARTIAL (rc 3, nothing written); none of them yet = NOT_BUILT
    (rc 3); a built PCT is SKIPped only when it holds every wanted group and table, else it is rebuilt (the old one aside) and every
    BAND of D is made again (they were graded on the old PCT)."""
    D = str(int(D)); log = log or (lambda *a: None)
    if rules is None:
        LX = PM._lx(); rules = LX.RulesX(lab)
    if none_values is None or reason_grades is None:
        from lab3 import bands as LB, reader as RDR
        none_values = LB.load_none_values() if none_values is None else none_values
        reason_grades = LB.PRD3.load_reason_grades(RDR.REASON_GRADES) if reason_grades is None else reason_grades
    ruled = ruled_groups(rules); parts = _parts(root, D)
    wanted = list(ruled if expect is None else expect)
    want24 = bool(b_rules is not None and b_prods) if expect_pct24 is None else bool(expect_pct24)
    b_on = bool(b_rules is not None and b_prods and base_parts(parts))   # v2: a split day too
    missing = ['X1.' + G for G in wanted if 'X1.' + G not in parts] + (['PCT24 (part BASE and the B rules)'] if want24 and not b_on else [])
    out = {'pct': None, 'band': {}, 'rc': 0}
    if missing:
        none_yet = len(missing) == len(wanted) + int(want24)
        out['pct'] = ('NOT_BUILT no ruled X1 part on %s' % D) if none_yet else ('PARTIAL missing %s on %s: nothing written' % (', '.join(missing), D))
        out['rc'] = 3
        log('PCT %s: %s' % (D, out['pct'])); return out
    used, tables = _built(root, D)
    holds = 'PCT' in parts and all('X1.' + G in used for G in wanted) and (not want24 or 'PCT24' in tables)
    new_pct = rebuild or not holds
    if new_pct:
        PM.make_pct_day(root, D, {G: rules for G in wanted}, b_rules=b_rules if want24 else None, b_prods=b_prods if want24 else (), b_pre=b_pre if want24 else None)
        out['pct'] = 'WROTE'
    else:
        out['pct'] = 'SKIP built'
    log('PCT %s: %s (groups %s%s)' % (D, out['pct'], wanted, ', PCT24' if want24 else ''))
    targets = [p for p in parts if p.startswith('X1.')] + (base_parts(parts) if want24 else [])   # v2
    for part in targets:
        if not _isbase(part) and part[3:] not in ruled:
            out['band'][part] = 'NOT_BUILT no %% rule for %s in OFFICIAL_RULES (ARCH 14.13 S6)' % part
        elif not _isbase(part) and part[3:] not in wanted:
            out['band'][part] = 'NOT_WANTED %s (not in expect)' % part
        elif 'BAND.' + part in parts and not new_pct:
            out['band'][part] = 'SKIP built'
        else:
            BM.make_band_day(root, D, part, none_values, reason_grades, set(ruled), table='PCT24' if _isbase(part) else 'PCTX')
            out['band'][part] = 'WROTE'
        log('BAND.%s %s: %s' % (part, D, out['band'][part]))
    return out


def run_stage_days(root, days, stage, b_prods, make, read=None, log=print):
    """edition 5b (LAB3; LAB1 15:55:36Z: J20260874 killed at 3,800 MB in 12 s, every day's staged rows of every producer held at once):
    in date order, D's staged PCT24 rows are read and sha-checked (PM.stage_read) right before D's PCT is made (make(D, rows)), then
    dropped. A StageMissing or StageStale on D stops the run, named, rc 3 (earlier days stay written); a refused day (its rc) stops it too."""
    read = read or PM.stage_read
    for D in days:
        t0 = time.perf_counter()
        try:
            bp = read(stage, D, b_prods, root=root)
        except (PM.StageMissing, PM.StageStale) as e:
            log('PCT %s: PARTIAL %s' % (D, e)); return 3
        r = make(D, bp)
        bp = None
        log('DAY %s %.1f s %s' % (D, time.perf_counter() - t0, r))
        if r['rc']:
            return r['rc']
    return 0


if __name__ == '__main__':
    import time
    a = sys.argv[1:]
    for p in (os.environ.get('LAB3_DIR'),):
        if p:
            sys.path.insert(0, p)
    expect, b_rules, b_prods, windows, stage, group = None, None, (), (14, 30), None, None
    only = None                                       # v3: --prods=G1,G2,..
    while a and a[0].startswith('--'):
        if a[0].startswith('--expect='):
            expect = [g for g in a[0].split('=', 1)[1].split(',') if g]
        elif a[0] == '--pct24':                       # table PCT24 too: the B rules of prod_FIFTHS_v11 (on PYTHONPATH), its producers
            import prod_FIFTHS_v11 as PF
            b_rules = PF.Rules(); b_prods = tuple(b_rules.prods)
        elif a[0].startswith('--windows='):           # the B windows, a list (the owner names it; default 14,30)
            windows = tuple(int(w) for w in a[0].split('=', 1)[1].split(',') if w)
        elif a[0].startswith('--stage='):             # edition 5: PCT24 rows by producer, staged (cuts only), PCT written whole from them
            stage = a[0].split('=', 1)[1]
        elif a[0].startswith('--group='):             # with --stage: ONLY stage B group P's PCT24 rows of the days (no part written)
            group = a[0].split('=', 1)[1]
        elif a[0].startswith('--prods='):             # v3: the B groups of PCT24, named (each one of the B rules producers)
            only = [g for g in a[0].split('=', 1)[1].split(',') if g]
        else:
            raise SystemExit('unknown option %s' % a[0])
        a = a[1:]
    if only is not None:                              # v3: before anything is read or written
        if b_rules is None or not only:
            raise SystemExit('--prods=G1,G2,.. needs --pct24 and at least one group')
        bad = [g for g in only if g not in b_rules.prods]
        if bad or len(set(only)) != len(only):
            raise SystemExit('--prods: %s not B rules producers, or named twice (the B rules producers: %s)' % (' '.join(bad) or '-', ' '.join(b_rules.prods)))
        b_prods = tuple(p for p in b_prods if p in only)
    root, lab, days = a[0], a[1], a[2:]
    rc = 0; pre = None
    if group is not None:
        if stage is None or b_rules is None or group not in b_prods:
            raise SystemExit('--group=P needs --pct24, --stage=<dir> and P one of the B rules producers')
        from lab3 import days as DYG
        t0 = time.perf_counter(); n = PM.stage_group(DYG.Days(root, PURPOSE), stage, group, days, b_rules, windows)
        print('STAGED %s %s..%s rows %s %.1f s' % (group, days[0], days[-1], n, time.perf_counter() - t0), flush=True)
        sys.stdout.flush(); os._exit(0)
    if b_rules is not None and stage is not None:           # edition 5b: one day's staged rows at a time (run_stage_days)
        say = lambda s: print(s, flush=True)
        rc = run_stage_days(root, days, stage, b_prods, lambda D, bp: make_day(root, D, lab=lab, log=say, expect=expect, b_rules=b_rules,
                            b_prods=b_prods, b_pre=bp), log=say)
        sys.stdout.flush(); os._exit(rc)
    elif b_rules is not None:                                 # edition 4: every B name's days read once for the whole range, in date order
        from lab3 import days as DYR
        t0 = time.perf_counter(); rdr = DYR.Days(root, PURPOSE)
        rng = {P: PM.pct24_range(rdr, P, days, b_rules, windows) for P in b_prods}
        pre = {int(D): {P: rng[P][int(D)] for P in b_prods} for D in days}
        print('PCT24 RANGE %s..%s %d producers %.1f s' % (days[0], days[-1], len(b_prods), time.perf_counter() - t0), flush=True)
    for D in days:
        t0 = time.perf_counter()
        r = make_day(root, D, lab=lab, log=lambda s: print(s, flush=True), expect=expect, b_rules=b_rules, b_prods=b_prods,
                     b_pre=pre[int(D)] if pre else None)
        print('DAY %s %.1f s %s' % (D, time.perf_counter() - t0, r), flush=True)
        if r['rc']:
            rc = r['rc']; break                       # days go in date order: a refused day stops the run, named
    sys.stdout.flush(); os._exit(rc)
