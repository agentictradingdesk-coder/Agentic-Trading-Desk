#!/usr/bin/env python3
"""equality_scenario_v1.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; DESIGN_live_layer_V1_2 5.1; ARCHITECTURE.md 12.4): ONE planted
run of the live layer's service (the shadow, its engine, alarms, indicators, flow, bands, the follower, the seal child, the bands' table
child) found in a home, its outputs into OUT, so two editions (V1.1: tree/team/LIVELAYER/code/; V1.2 on: code/) can be compared byte for
byte by equality_gate_v1.py. One process per run (both editions use the same module names); no network.
THE SAME PATHS: the home is copied to one fixed folder, BASE/home (BASE = /tmp/ll_eq, env LL_EQ_BASE), and the world is BASE/world, so
the paths inside pickles, settings and logs are equal by construction. A BASE left by an earlier run is moved aside (BASE_used/<n>), never
removed. One run at a time.
THE WORLD AND THE FEED: tests/ll/kit_v1.py (the exact planted kit of tree/: Sim, trade_row, liq_row, planted; X, Y, Z; a GAP mark, NA
rows, late rows, a twin, a 30 s stall, a 16 min liq silence, bursts; A1 rosters with Z from the planted Monday; a BUILT lab-day root with a
PCT24 table, a newer one planted at 00:02).
FIXED CLOCKS (this process only): time.time_ns / time.time = the step instant; time.perf_counter = a counter (+1 ms a call), so every
STATUS timing field is a fixed number; resource.getrusage = 0 (the STATUS peak RSS); PYTHONHASHSEED=0 (the run re-executes itself when
it is not). The children get LL_FIXED_TIME_NS (tests/ll/kit/loaded_hook). A forked checkpoint child, a seal child and a bands' table child
are each waited for before the next step, and a slot's file time is set to its step instant (the shadow reads it as 'the last sign of
life': DOWNTIME rows): the run is the same however fast the machine is.
THE RUN: COLD at 23:50:00; steps every 250 ms; at 23:58:10 the state is copied to OUT/at_kill (the cross-edition start) and a new Shadow
starts WARM from its slot (the kill); the seal child for day 20261025 after 00:05; the end at 00:20:00.
  --warm-from <OUT of another run>: the feed is written from 23:50 as above, but no shadow runs until 23:58:10; then that run's
  at_kill state is copied in and a Shadow of THIS home starts WARM from the other edition's slot (the install and the way back, DESIGN
  5.1 'Cross-edition WARM').
OUT: world/ (state: slots, tx, warm_up, downtime, seal snapshot and logs; out: the sealed live day; spill; pct_cache), SHADOW_LOG.txt
(every line; full run only), SHADOW_LOG_WARM.txt (from the WARM start), at_kill/ (full run only), LOADED.tsv (every module of this
process inside the home: name, path relative to the home, sha16) and children/LOADED_<role>.tsv (the seal and table children),
CLASSES.tsv (the module.class names inside each pickle of world/state, never imported: D2), CODE_SHA.tsv (the engine's code_files with
the sha16 of each file in its seal's folder: D4), RUN.json (edition, entry, mode).
USE: python3 -B equality_scenario_v1.py <home> <OUT> [--warm-from <OUT2>]   (OUT must not exist; exit 0 = the run went as planted)"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get('LL_EQ_BASE', '/tmp/ll_eq')
SKIP = shutil.ignore_patterns('__pycache__', '.twins', '_moved_aside_*', '*.pre_HELPER_*', '*.pre_*_20*', '.serena', 'days', 'fixtures')   # V1.4.1: not the release seed days (the planted world has its own)


def fresh_base():
    if os.path.exists(BASE):
        k = 1
        while os.path.exists('%s_used/%d' % (BASE, k)):
            k += 1
        os.makedirs('%s_used' % BASE, exist_ok=True)
        os.rename(BASE, '%s_used/%d' % (BASE, k))                 # moved aside, never removed
    os.makedirs(BASE)


def copy_tree(src, dst):
    """files with their times (copy2): the shadow reads a slot's file time"""
    if os.path.isdir(src):
        shutil.copytree(src, dst, copy_function=shutil.copy2, dirs_exist_ok=True)


def main(a):
    if len(a) not in (2, 4) or (len(a) == 4 and a[2] != '--warm-from'):
        print(__doc__); return 2
    home, out = os.path.abspath(a[0]), os.path.abspath(a[1]); warm_from = os.path.abspath(a[3]) if len(a) == 4 else None
    if os.environ.get('PYTHONHASHSEED') != '0':
        env = dict(os.environ, PYTHONHASHSEED='0')
        os.execve(sys.executable, [sys.executable, '-B', os.path.abspath(__file__)] + a, env)
    if os.path.exists(out):
        print('REFUSED: OUT exists: %s' % out); return 2
    if warm_from and not os.path.isdir(os.path.join(warm_from, 'at_kill')):
        print('REFUSED: no at_kill state in %s' % warm_from); return 2
    sys.path.insert(1, HERE)
    import kit_v1 as KIT
    ed, entry_rel = KIT.edition(home)
    fresh_base()
    H = os.path.join(BASE, 'home'); W = os.path.join(BASE, 'world'); CH = os.path.join(BASE, 'children')
    shutil.copytree(home, H, ignore=SKIP, symlinks=True)
    os.makedirs(CH)
    KIT.make_world(W, H)
    KIT.service_env(W, H)                                          # V1.4: no LIVELAYER_LAB_DAYS for a V1.4 home
    os.environ.update(LL_LOADED_DIR=CH, LL_LOADED_HOME=H, LL_FIXED_TIME_NS=str(KIT.D0 + 300 * KIT.NS),
                      PYTHONPATH=os.pathsep.join([os.path.join(HERE, 'kit', 'loaded_hook')] + [p for p in os.environ.get('PYTHONPATH', '').split(os.pathsep) if p]))
    entry = os.path.join(H, entry_rel)
    sys.path[:] = [os.path.dirname(entry)] + [p for p in sys.path if p not in ('', HERE, os.path.dirname(os.path.abspath(__file__)))]

    import resource, time
    CUR = [KIT.T0]; PC = [0]

    def perf():
        PC[0] += 1
        return PC[0] / 1000.0

    class RU(object):
        ru_maxrss = 0
    time.time_ns = lambda: CUR[0]
    time.time = lambda: CUR[0] / 1e9
    time.perf_counter = perf
    resource.getrusage = lambda who: RU()

    SH = __import__(os.path.basename(entry_rel)[:-3])                     # the entry's chain by name, from the entry's folder (sys.path[0])
    s = KIT.settings(W, H, sys.executable)
    import inspect                                                 # V1.4.1: a planted world opts out of the strict start by name (old editions have no such word)
    kw = {'strict': False} if 'strict' in inspect.signature(SH.Shadow.__init__).parameters else {}
    logs = []; warm_at = [None]
    box = [None]
    if warm_from is None:
        box[0] = SH.Shadow(s, KIT.T0, log=logs.append, **kw)
    K = KIT.load_kit(H)
    MK = KIT.feed_marks(K)                                         # the Router's GAP marks (FEED's code), sys.path put back after
    ev, mark = KIT.events(K)
    feed = s['feed_root']
    sim = K.Sim(feed, KIT.T0)
    mk = MK.Marks(feed, clock_ns=lambda: sim.W[0]); put = [False]
    slots = [os.path.join(s['state_dir'], 'shadow_ckpt_%s.pkl' % x) for x in 'AB']

    def mtimes():
        return [os.stat(p).st_mtime_ns if os.path.exists(p) else None for p in slots]

    def settle(sh, w, before):
        """the children of this step done before the next one; a slot written in it carries the step's instant as its file time"""
        if getattr(sh, 'ck_pid', None) is not None:
            sh._reap(block=True)
        for ss in sh.seal_state.values():
            if ss.get('state') == 'RUNNING':
                ss['task'].wait(1800) if ss.get('task') is not None else ss['proc'].wait()   # V1.4.1: the live kit's SpawnTask
        b = getattr(sh.engine, 'bands', None)
        ch = getattr(b, '_child', None) if b is not None else None
        if ch is not None and ch[1].poll() is None:
            ch[1].wait()
        tk = getattr(b, '_task', None) if b is not None else None
        if tk is not None and tk.state == 'RUNNING':
            tk.wait(1800)
        for p, m0, m1 in zip(slots, before, mtimes()):
            if m1 is not None and m1 != m0:
                os.utime(p, ns=(w, w))

    def on_step(w):
        if not put[0] and w >= mark[3]:                            # the Router marks the GAP when the trade after it arrives
            mk.add('GAP', 'trade', mark[0], mark[1], mark[2], mark[2] - mark[1] + 1, 'planted'); put[0] = True
        if w == KIT.T_PCT:
            KIT.plant_pct(H, os.path.join(W, 'lab_days'), 20261025)
        if (w - KIT.T0) % KIT.STEP_NS:
            return
        CUR[0] = w
        if w == KIT.T_KILL:
            if warm_from is None:
                for k in ('state', 'spill', 'out', 'pct_cache'):
                    copy_tree(os.path.join(W, k), os.path.join(out, 'at_kill', k))
            else:
                for k in ('state', 'spill', 'out', 'pct_cache'):
                    copy_tree(os.path.join(warm_from, 'at_kill', k), os.path.join(W, k))
            warm_at[0] = len(logs)
            box[0] = SH.Shadow(s, w, log=logs.append, **kw)              # the kill: a new process' Shadow, WARM from the newest slot
        if box[0] is None:
            return
        before = mtimes()
        box[0].step(w)
        settle(box[0], w, before)

    os.makedirs(out)
    sim.run(ev, KIT.T1, on_step=on_step, stall=KIT.STALL); sim.close()
    box[0].wait_seals()
    for k in ('state', 'out', 'spill', 'pct_cache'):
        copy_tree(os.path.join(W, k), os.path.join(out, 'world', k))
    copy_tree(CH, os.path.join(out, 'children'))
    if warm_from is None:
        with open(os.path.join(out, 'SHADOW_LOG.txt'), 'w') as f:
            f.write(''.join('%s\n' % x for x in logs))
    with open(os.path.join(out, 'SHADOW_LOG_WARM.txt'), 'w') as f:
        f.write(''.join('%s\n' % x for x in logs[warm_at[0]:]))
    with open(os.path.join(out, 'LOADED.tsv'), 'w') as f:
        f.write('module\tfile\tsha16\n' + ''.join('%s\t%s\t%s\n' % r for r in KIT.loaded_rows(H)))
    with open(os.path.join(out, 'CLASSES.tsv'), 'w') as f:
        f.write('pickle\tnames\n')
        for dp, dn, fs in sorted(os.walk(os.path.join(W, 'state'))):
            dn.sort()
            for n in sorted(fs):
                if n.endswith('.pkl'):
                    p = os.path.join(dp, n)
                    f.write('%s\t%s\n' % (os.path.relpath(p, W), ' '.join(KIT.pickle_names(open(p, 'rb').read()))))
    e = box[0].engine; sd = os.path.dirname(os.path.abspath(sys.modules['livelayer_v1_seal_v9'].__file__))
    with open(os.path.join(out, 'CODE_SHA.tsv'), 'w') as f:
        f.write('file\tsha16\n' + ''.join('%s\t%s\n' % (c, KIT.sha16_file(os.path.join(sd, c))) for c in sorted(e.code_files)))
    import json
    with open(os.path.join(out, 'RUN.json'), 'w') as f:
        json.dump(dict(edition=ed, entry=entry_rel, mode='warm_from' if warm_from else 'full', base=BASE,
                       seal_dir=os.path.relpath(sd, H)), f, sort_keys=True, indent=1)
    seals = {d: x['state'] for d, x in box[0].seal_state.items()}
    ok = seals == {'20261025': 'SEALED'} and any('WARM from' in str(x) for x in logs[warm_at[0]:warm_at[0] + 1])
    print('SCENARIO %s: edition %s (%s), %s, %d log lines, seals %s, into %s' % (
        'DONE' if ok else 'UNEXPECTED', ed, entry_rel, 'cross WARM from ' + warm_from if warm_from else 'COLD, kill, WARM', len(logs), seals, out))
    return 0 if ok else 3


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
