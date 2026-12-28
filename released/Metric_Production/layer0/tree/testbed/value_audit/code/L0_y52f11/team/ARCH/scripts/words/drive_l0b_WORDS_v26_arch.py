#!/usr/bin/env python3
"""drive_l0b_WORDS_v26_arch.py (ARCH, 12 Oct 2026; LAYERS 02:08:32Z (2): YES, for the home L0_v5j). PAPER F258. EDITION 26 = edition 25
(drive_l0b_WORDS_v25_arch.py 5c9d935250cd5ac7) with ONLY THE THREE EXACT SHORTCUTS of words_fast_v1.py (224a4cae7e868006: those of
bed_words_arch_v9 e170f08f1a259cfa, whose layer 0.5 WORDS made the rows of 11268, 2a7c7cdce92cf770, in job 11335 and in the 7 Oct
pass 11341) in each of the four processes: part() installs them on the module of W.machine (prod_WORDS_v12) right after its import:
(1) utc_day kept by its UTC day and RD.day_start_us by D; (2) a closed fade's value (its close at 240) kept by its fid (fid =
<COIN>_<unix second>: one fire); (3) the mean's Fraction sum over the least common denominator (the same Fraction). words_fast_v1.py
is read from beside this file (or WRD_FAST_DIR) and run from the very bytes whose sha16 is checked (else STOP), in main() and in each
process; each process says its counts (FAST <tag> ...), never in the rows; WRD_FAST=0 leaves them out: edition 25 exactly (a control).
Every other line edition 25's. EDITION 25 FOLLOWS.
drive_l0b_WORDS_v25_arch.py (ARCH, 11 Oct 2026: ARCH makes the WORDS fix, BED reviews).
PAPER F258. EDITION 25 = edition 24 (BED's drive_l0b_WORDS_v24.py 6c39c229541441e5) with ONLY: (1) LAYERS' inputs_WORDS_v13.py
dc12bc7123cc0fae (the newest keep row decides; LAYERS job 10836, units 13 of 13) in place of inputs_WORDS_v12.py, from its Mac home
team/LAYERS/scripts/words_pop (WRD_INPUTS_DIR), its sha16 checked in main() (else STOP); (2) NEVER A HANG: each process runs part()
inside part_safe() (a STOP, SystemExit or error comes back to the parent as a row), run_pool() waits at most WRD_POOL_TIMEOUT_S seconds
(default 3600) for the four, and a process that stopped, failed or died ends the member with one STOP line naming it (v24: a
process's SystemExit was lost by Pool.map and the member hung: 26 Sep r11, job 10823). Every other line edition 24's. EDITION 24 FOLLOWS.
drive_l0b_WORDS_v24.py (BED for the JUDGE, 8 Oct 2026). PAPER F258. EDITION 24 = edition 23 (drive_l0b_WORDS_v23.py f84478e7294aafdf)
with ONLY prod_WORDS_v18.py in place of prod_WORDS_v17.py (L05's module pinned in the producer's code by its constant path and sha16,
so the import guard names it; the driver's N10 defaults name that same file and sha16). EDITION 23 FOLLOWS.
drive_l0b_WORDS_v23.py (BED for the JUDGE, 8 Oct 2026; the JUDGE 20:59:35Z: ONE VERSION A DAY). PAPER F258. EDITION 23 = edition 22
(drive_l0b_WORDS_v22.py 85811e7005446eb1) with ONLY prod_WORDS_v17.py in place of prod_WORDS_v16.py (inputs edition 6) and its
fourth process calling n10_day(D, WRD_N10_ROOT, WRD_L0B): D read through the row's links root WRD_L0B (in a pool <WRD_L0B>/<D> is the
version being built, read after the needs by each part's own manifest; the days before D through WRD_N10_ROOT by their SEAL); WRD_L0B
unset: D's sealed final as edition 22. EDITION 22 FOLLOWS.
drive_l0b_WORDS_v22.py (LAYERS for the JUDGE, 8 Oct 2026; N10). PAPER F258. EDITION 22 = edition 21 (drive_l0b_WORDS_v21.py
2ebd5de6d259bf16, test 10125 PASS on 13 Sep) with ONLY the N10 pins as the driver's own defaults, so the day command's pool (which passes
no N10_* key) runs it as 10125 did: N10_MODULE = ${DATA_DRIVE}/judge_scratch/work_L05/code/words_rules_l05_v3.py, N10_MODULE_SHA16 =
d84b37e5ae81e800 (prod_WORDS_v16 checks the file by it, else STOP), N10_FILL_ROOT = ${DATA_DRIVE}/judge_scratch/work_LV5/fill,
WRD_N10_ROOT = ${DATA_DRIVE}/volat_l0b; each set before any import, only when the environment does not set it (a test may). Every
other line edition 21's. EDITION 21 FOLLOWS.
drive_l0b_WORDS_v21.py (LAYERS for the JUDGE, 8 Oct 2026; N10). PAPER F258. EDITION 21 = edition 20 (drive_l0b_WORDS_v20.py
b69855727cb6f7fd, never installed) with ONLY prod_WORDS_v16.py (inputs_n10_v5: the fires-base populations from the fills, the folder
chosen by D's sealed counts; job 10120 on 4 Aug: every floor filled and EQUAL to D's) in place of prod_WORDS_v14.py; the fill root
N10_FILL_ROOT comes from the job (default ${DATA_DRIVE}/judge_scratch/work_LV5/fill). Every other line edition 20's. EDITION 20 FOLLOWS.
drive_l0b_WORDS_v20.py (LAYERS for the JUDGE, 8 Oct 2026; N10). PAPER F258. EDITION 20 = edition 19 (drive_l0b_WORDS_v19.py
e8120b453c597615: inputs_WORDS_v12, the population hand-in) with THE MINUTE EDITION OF THE MARKET WORDS: the producer is
prod_WORDS_v14.py (edition 13 whole + n10_day), and a FOURTH process runs n10_day(D, WRD_N10_ROOT) (the module's families at D's
1,440 minute ends, from D's sealed final); its rows are merged by prod_WORDS_v14.merge (edition 13's MOVING names replaced, values only;
MOVING.firenorm_off kept; any other overlap STOPS); its manifest lines join the part's manifest. N10_MODULE and N10_MODULE_SHA16 (the
module, by sha16) and WRD_N10_ROOT (the finals' root, default ${DATA_DRIVE}/volat_l0b) come from the job. COUNT lines for the
module's families too. Every other step edition 19's. EDITION 19 FOLLOWS.
drive_l0b_WORDS_v19.py (LAYERS for the JUDGE, 8 Oct 2026, FOR LAYERS 12:25:04Z). EDITION 19 = edition 18 (drive_l0b_WORDS_v18.py
de02f3ebe1640cfc, never installed) with ONLY inputs_WORDS_v12.py (POP_NO_KEEP, no stop) in place of v11. EDITION 18 FOLLOWS.
drive_l0b_WORDS_v18.py (LAYERS for the JUDGE, 8 Oct 2026, FOR LAYERS 12:14:15Z, rule K). PAPER F258. EDITION 18 = edition 17
(work_WRD7/guard/drive_l0b_WORDS_v17.py 136b68fb3ed05ea4) with ONLY inputs_WORDS_v11.py (work_LAYERS/words_pop: the POP days given their own
Y2 S10 and C1F S25) in place of inputs_WORDS_v10.py; its folder the default WRD_INPUTS_DIR. Every other line edition 17's. EDITION 17 FOLLOWS.
drive_l0b_WORDS_v17.py (WRD7 for the JUDGE, 7 Oct 2026, FOR WRD7 17:13:27Z GO (d): EDITION 17 = edition 16 (7c3dcedc8a0b128e, T5 job 9320 SAME) with only inputs_WORDS_v10.py in place of v9 (the same guard, edition 8 by a plain import the builder's import guard can name). EDITION 16 = edition 15 (579cff12589fd33c, installed row 131) with ONLY the inputs builder inputs_WORDS_v9.py (the miss guard, beside this file in work_WRD7/guard; every value of 20 and 21 Jul edition 8's). EDITION 15 = edition 14 (c8c44421ef633bf1, installed row 130) with ONLY the
keep's name: a second build of a day by the same producer (20 Jul r8 after r7) finds WORDS7_<D>_<sha16>_build.pkl.gz there and the 'xb'
open would stop the member after its work; the keep then takes the first free name <...>_build_<n>.pkl.gz (n = 2, 3, ...); nothing else. EDITION 14: FOR WRD7 12:31:06Z and 13:13:14Z: WORDS 154 s on the longest chain -> 60 s;
PAPER F258). A SPEED EDITION of work_ARC/im_ed/drivers/drive_l0b_WORDS_v13.py (83829f18a902f1a6): the same producer prod_WORDS_v13.py and the
same inputs builder inputs_WORDS_v8.py, the same rows, part text, keep and writer; ONLY the order of the work (measured, jobs 9046, 9057:
inputs 6.6 s without the populations, 33.3 s with; day() of MOVING 28.7 s, of the other market families and CODES 14.0 s, of the fire
families 5.0 s; day() run twice for T5, 43 s more):
  (1) day() is run in THREE processes at once, each on its own families (producer.day(D, inputs, families=...), the producer's own
      parameter, CARD rule 25): MOVING; every other market family with CODES; every fire family (the only part that needs the 14
      populations); each process builds its inputs with the same builder (the market ones without the populations: IB.build(D, W, pop=False));
      the rows by name are merged (the names of the three are disjoint), the manifest is the sorted set of the three manifests' lines
      (= the whole's: job 9046 3,030 lines EQUAL, digest 0dfbb002173b3ad8 both);
  (2) day() once: T5 (day() twice, the same digest) is the edition's test (20 and 21 Jul r7: the part text equal to the built part's),
      not repeated in every build: the part's t5_recorded is the register's recorded digest when the argv gives it, else none (NO_T5).
Every other step as edition 13: T4 (each row stamped), the counts, the form check, the keep in work_WRD7/runs, the l0b part.
  python3 drive_l0b_WORDS_v14.py <D> t45|build [t5_recorded]   |   python3 drive_l0b_WORDS_v14.py <D> test <root>"""
import gzip, hashlib, os, pickle, sys, time
for _k, _v in (('N10_MODULE', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_L05/code/words_rules_l05_v3.py'), ('N10_MODULE_SHA16', 'd84b37e5ae81e800'),
               ('N10_FILL_ROOT', '${DATA_DRIVE}/volat_year_20250910/fill'), ('WRD_N10_ROOT', '${DATA_DRIVE}/volat_year_20250910/l0b')):
    os.environ.setdefault(_k, _v)                                                         # edition 22: the N10 pins, before any import
CODE = os.environ.get('WRD_CODE', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code')
INB = os.environ.get('WRD_INPUTS_DIR', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/team/LAYERS/scripts/words_pop')  # edition 25: inputs_WORDS_v13.py, LAYERS' Mac home (edition 19: v12; it imports edition 10 from work_WRD7/guard, sha16 checked)
IB_SHA16 = 'd201a4640597c5cc'                                                           # edition 25: inputs_WORDS_v13.py, checked in main()
POOL_TIMEOUT_S = int(os.environ.get('WRD_POOL_TIMEOUT_S') or 3600)                      # edition 25: the most run_pool() waits
WF_SHA16 = '224a4cae7e868006'                                                            # edition 26: words_fast_v1.py, checked where it is read
WF_PATH = os.path.join(os.environ.get('WRD_FAST_DIR') or os.path.dirname(os.path.abspath(__file__)), 'words_fast_v1.py')   # edition 26: beside this file
FAST_ON = os.environ.get('WRD_FAST', '1') != '0'                                         # edition 26: WRD_FAST=0 is edition 25 exactly (a control)
sys.path.insert(0, CODE); sys.path.insert(1, INB)
KEEPOUT = '${DATA_DRIVE}/volat_year_20250910/work/work_WRD7/runs'


def digest(out):
    """prove_WORDS_v2.digest, the same lines (edition 13's)"""
    h = hashlib.sha256()
    for name in sorted(out):
        h.update(name.encode()); h.update(repr(out[name]).encode())
    return h.hexdigest()[:16]


def fast_module():
    """edition 26: words_fast_v1 from WF_PATH, run from the very bytes whose sha16 is checked (else STOP); once a process"""
    m = sys.modules.get('words_fast_v1')
    if m is not None and getattr(m, '_WF_SHA16', None) == WF_SHA16:
        return m
    b = open(WF_PATH, 'rb').read()
    if hashlib.sha256(b).hexdigest()[:16] != WF_SHA16:
        sys.exit('STOP: %s is not words_fast_v1 %s' % (WF_PATH, WF_SHA16))
    import types
    m = types.ModuleType('words_fast_v1'); m.__file__ = WF_PATH; m._WF_SHA16 = WF_SHA16
    exec(compile(b, WF_PATH, 'exec'), m.__dict__)
    sys.modules['words_fast_v1'] = m
    return m


def fast_said(tag):
    """edition 26: this process's shortcut counts, said (never in the rows)"""
    WF = sys.modules.get('words_fast_v1')
    if FAST_ON and WF is not None:
        print('FAST %s pid %d: utc_day %d, day_start_us %d, closed fades %d (%d kept), means %d' % (tag, os.getpid(), WF.DAYMEMO['ud'][0],
              WF.DAYMEMO['ds'][0], WF.FAST['closed'][0], WF.FAST['closed'][1], WF.FAST['mean'][0]), flush=True)


def part(job):
    """one process: (tag, out, manifest, the builder's notes, seconds of the inputs, seconds of day())"""
    D, tag, fams, pop = job
    import prod_WORDS_v18 as W, inputs_WORDS_v13 as IB
    if FAST_ON:
        fast_module().install(W)                                                           # edition 26: the three exact shortcuts in this process
    if tag == 'N10':                                                                       # edition 20: the module's families
        t1 = time.time(); out, man = W.n10_day(D, os.environ.get('WRD_N10_ROOT', '${DATA_DRIVE}/volat_year_20250910/l0b'), os.environ.get('WRD_L0B'))   # edition 23
        return tag, out, ''.join(l + '\n' for l in man), [], 0.0, time.time() - t1
    t0 = time.time(); inp = IB.build(D, W, pop=pop); ti = time.time() - t0
    t1 = time.time(); out, man = W.day(D, inputs=inp, families=fams); td = time.time() - t1
    return tag, out, man, list(IB.LOG), ti, td


def part_safe(job):
    """edition 25: part() in its process; a STOP (SystemExit) or any error comes back to the parent as ('STOP', tag, text), never lost"""
    try:
        r = ('OK',) + tuple(part(job)); fast_said(job[1])                                  # edition 26: the counts said
        return r
    except SystemExit as e:
        return ('STOP', job[1], 'SystemExit: %s' % (e,))
    except BaseException:
        import traceback
        return ('STOP', job[1], traceback.format_exc()[-1500:])


def last_line(s):
    """edition 25: the last non-empty line of a process's STOP text"""
    x = [l for l in (s or '').strip().splitlines() if l.strip()]
    return x[-1].strip() if x else '?'


def run_pool(jobs, n=4, timeout=None):
    """edition 25: the processes of edition 20 (MOVING, MARKET, FIRE, N10), at most POOL_TIMEOUT_S seconds; a process that stopped,
    failed or died ends the member with one STOP line naming it; else part()'s rows in the order of jobs"""
    from multiprocessing import Pool
    t = POOL_TIMEOUT_S if timeout is None else timeout
    with Pool(n) as p:
        try:
            got = p.map_async(part_safe, jobs, chunksize=1).get(t)
        except Exception as e:
            sys.exit('STOP: the WORDS processes did not all return in %d s (%s): a process died or hung' % (t, type(e).__name__))
    stops = [g for g in got if g[0] != 'OK']
    for g in stops:
        print('PROCESS %s STOPPED: %s' % (g[1], last_line(g[2])), flush=True)
    if stops:
        sys.exit('STOP: %d of %d WORDS processes stopped: %s' % (len(stops), len(got), '; '.join('%s: %s' % (g[1], last_line(g[2])[:300]) for g in stops)))
    return [g[1:] for g in got]


def main():
    D, mode = sys.argv[1], sys.argv[2]; rec = sys.argv[3] if len(sys.argv) > 3 and mode != 'test' else None
    troot = sys.argv[3] if mode == 'test' else None
    if mode not in ('t45', 'build', 'test') or (mode == 'test' and not troot):
        sys.exit('usage: drive_l0b_WORDS_v26_arch.py <D> t45|build [t5_recorded] | <D> test <root>')
    import prod_WORDS_v18 as W, inputs_WORDS_v13 as IB
    if hashlib.sha256(open(IB.__file__, 'rb').read()).hexdigest()[:16] != IB_SHA16:                    # edition 25
        sys.exit('STOP: %s is not inputs_WORDS_v13 %s' % (IB.__file__, IB_SHA16))
    ed = os.path.abspath(W.__file__); sha = hashlib.sha256(open(ed, 'rb').read()).hexdigest()[:16]
    print('PRODUCER %s %s; inputs builder %s' % (ed, sha, hashlib.sha256(open(IB.__file__, 'rb').read()).hexdigest()[:16]), flush=True)
    if FAST_ON:
        fast_module()                                                                      # edition 26: STOP here when the file is not the pinned one
    print('FAST %s' % ('words_fast_v1 %s %s: installed in each of the four processes' % (WF_PATH, WF_SHA16) if FAST_ON else 'OFF (WRD_FAST=0): edition 25 exactly'), flush=True)   # edition 26
    fam = {f['setting']: f for f in W.load()}
    mk = [s for s, f in fam.items() if f['scope'] != 'fire']; fi = [s for s, f in fam.items() if f['scope'] == 'fire']
    jobs = [(D, 'MOVING', ['MOVING'], False), (D, 'MARKET', [s for s in mk if s != 'MOVING'] + ['CODES'], False), (D, 'FIRE', fi, True),
            (D, 'N10', [], False)]                                                       # edition 20: the fourth process
    t0 = time.time()
    got = run_pool(jobs)                                                                   # edition 25: never a hang
    tday = time.time() - t0; out = {}; lines = set(); notes = []; n10 = None
    for tag, o, m, lg, ti, td in got:
        if tag == 'N10':
            n10 = o; lines |= set(m.splitlines(True))
            print('PART N10 %s: day() %.1f s, %d names' % (D, td, len(o)), flush=True); continue
        if set(o) & set(out):
            sys.exit('STOP: two processes wrote the same name: %s' % sorted(set(o) & set(out))[:3])
        out.update(o); lines |= set(m.splitlines(True))
        if tag == 'FIRE':
            notes = lg
        print('PART %s %s: the inputs %.1f s, day() %.1f s, %d names' % (tag, D, ti, td, len(o)), flush=True)
    out = W.merge(out, n10)                                                                # edition 20: the module's families in
    man = ''.join(sorted(lines)); h = digest(out)
    print('DAY WORDS %s: %d rows, %d names; three processes %.1f s; digest %s' % (D, sum(len(v) for v in out.values()), len(out), tday, h), flush=True)
    bad = 0; nst = 0
    for n, rows in out.items():
        for r in rows:
            if len(r) != 7 or not isinstance(r[0], str):
                sys.exit('STOP: a row of %s is not in the writer form: %r' % (n, r[:2]))
            k = sum(1 for x in (r[6] or '').split(',') if x.startswith('fid='))
            if (r[0] != 'MARKET') != (k == 1) or k > 1:
                bad += 1
                if bad <= 5:
                    print('FORM %s: %r' % (n, r), flush=True)
        st = W.stamp_rows(n, rows, man, D); nst += len(st)
    print('T4 WORDS %s: %d rows stamped, 0 refused; fire id form: %d rows wrong' % (D, nst, bad), flush=True)
    for s, f in list(fam.items()) + [(F, dict(scope='market n10')) for F in sorted({n.split('/')[0].split('.')[0] for n in n10}) if F not in fam]:
        cnt = {}
        for r in out.get(s, []):
            w = r[2] if r[2] is not None else 'EMPTY:%s' % r[5]; cnt[w] = cnt.get(w, 0) + 1
        print('COUNT %s (%s, %d rows): %s' % (s, f['scope'], len(out.get(s, [])), '; '.join('%s %d' % kv for kv in sorted(cnt.items(), key=lambda x: -x[1]))), flush=True)
    os.makedirs(KEEPOUT, exist_ok=True)
    p = os.path.join(KEEPOUT, 'WORDS7_%s_%s_%s.pkl.gz' % (D, sha, mode))
    if mode == 'test':
        p = os.path.join(troot, 'WORDS7_%s_%s_test.pkl.gz' % (D, sha))
    base, n = p[:-len('.pkl.gz')], 1
    while os.path.exists(p):                                                               # edition 15: never the same name twice
        n += 1; p = '%s_%d.pkl.gz' % (base, n)
    with gzip.open(p, 'xb', compresslevel=1) as f:
        pickle.dump(dict(out=out, man=man, notes=notes, digest=h, producer=sha), f, protocol=4)
    print('KEPT %s sha16 %s' % (p, hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]), flush=True)
    if bad:
        sys.exit('STOP: %d rows break the fire id form' % bad)
    if mode == 'build':
        from l0b_write_v1 import write_day_file
        info = write_day_file(D, 'WORDS', ed, out, seconds=round(tday, 1), t5_hash=h, t5_recorded=rec)
        print(info, flush=True)
    if mode == 'test':
        import l0b_write_v2 as W2
        me = os.path.abspath(__file__); msha = hashlib.sha256(open(me, 'rb').read()).hexdigest()[:16]
        W2.configure(job=os.environ.get('WRD7_JOB', ''), driver=me, command=os.environ.get('WRD7_JOBFILE', ''), settings=W.SETTINGS)
        print('TEST PART: driver %s %s, command %s test %s' % (me, msha, D, troot), flush=True)
        info = W2.write_day_file(D, 'WORDS', ed, out, seconds=round(tday, 1), t5_hash=h, t5_recorded=rec, root=troot)
        print(info, flush=True)
    print('WALL WORDS %s: %.1f s from the start of day() to the part' % (D, time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
