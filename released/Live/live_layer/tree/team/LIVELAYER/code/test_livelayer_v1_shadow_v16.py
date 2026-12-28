"""test_livelayer_v1_shadow_v16.py (BUILD1, 23 Oct 2026) = test_livelayer_v1_shadow_v15.py on shadow v16 + S19 PAPER IN THE SHADOW: a planted card
file (pinned by sha16) follows 3 planted A02 fires put into the engine's fire list at 100, 200 and 300 s: the ledger holds SIGNAL, ENTRY,
EXIT for each, every fill = the first planted trade of the coin stamped after the decision; killed at 250 s and WARM again = uninterrupted
(the open trade rides the slot); a card file whose sha16 is not the named one, or whose text holds a network import (LAB1 MUST 08:11:30Z), gives 'PAPER REFUSED' and
the shadow runs on; the start line
says 'PAPER on (1 cards, planted)'. v15 text follows.
test_livelayer_v1_shadow_v15.py (BUILD1, 23 Oct 2026) = test_livelayer_v1_shadow_v14.py on shadow v15 (engine v14) + S18 INDICATORS IN THE
SHADOW: with engine ind true the start line says IND on; over 10 planted minutes every coin gets one indicator row a minute end; a WARM
restart keeps the block (rows after it = the uninterrupted run's; an engine v13 checkpoint restored into v14 is test E4 of
indicators/test_livelayer_v1_engine_v14_ind.py); a changed producer gives 'IND REFUSED' and the shadow runs on. v14 text follows.
test_livelayer_v1_shadow_v14.py (BUILD1, 23 Oct 2026) = test_livelayer_v1_shadow_v13.py on shadow v14 + S17 DOWNTIME MARKS (the owner 06:45Z):
  (a) PLANNED: the --downtime command writes the note and a begin row; a start 600 s after the last checkpoint (past max_gap_s 120) is WARM
      (planned_max_gap_s), names 'DOWNTIME END planned: <reason>; down 600 s', moves the note to closed/, adds the end row;
  (b) UNPLANNED: no note, 600 s: COLD and 'end unplanned: down 600 s'; (c) SHORT: no note, 30 s: WARM and 'end short: down 30 s';
  (d) UNKNOWN: no slot: 'end unknown'; (e) a planned stop longer than planned_max_gap_s: COLD, still named planned with its N;
  (f) the command refuses an empty reason (exit 2), and the running shadow is never touched by it.
Mutants (S17m): the WARM gate kept at max_gap_s for a planned stop -> (a) FAILS; the note not moved -> the next start is wrongly 'planned'.
v13 text follows.
test_livelayer_v1_shadow_v13.py (BUILD1, 23 Oct 2026) = test_livelayer_v1_shadow_v12.py on shadow v13 + S16 CUT SPILL FILE: a spill file cut mid-write is not adopted: moved aside (kept), the RAM hour spilled again whole; the spill writes go through .tmp. v12 text follows.
test_livelayer_v1_shadow_v12.py (BUILD1, 23 Oct 2026) = test_livelayer_v1_shadow_v11.py on shadow v12 + S15 SPILLED HOUR ON RESTART: a checkpoint holds hour H of alarm metrics unspilled; the process then spills H (the file on disk); a WARM restart adopts the file (no rewrite, no crash, H not in RAM), where shadow v11 raises FileExistsError. v11 text follows.
test_livelayer_v1_shadow_v11.py (BUILD1, 23 Oct 2026) = test_livelayer_v1_shadow_v10.py on shadow v11 + S14 FORKED CHECKPOINT: the minute checkpoint returns while its child still writes; the child writes a slot a WARM start uses (values equal, S2 runs with the fork too); a second minute while the first child runs is skipped and counted. v10 text follows.
test_livelayer_v1_shadow_v10.py (BUILD1, 23 Oct 2026) = test_livelayer_v1_shadow_v9.py on shadow v10 + S13 SPILL FOLDER (after a WARM restore the settings' spill_dir wins) + S12 W CAP: an hour whose p99 is 26 s (a planted stall hour) gives w 5 s with the cap, 26 s without it; under the floor still 2 s. v9 text follows.
test_livelayer_v1_shadow_v9.py (BUILD1, 22 Oct 2026) = test_livelayer_v1_shadow_v8.py on shadow v9 + S11 W FLOOR: with w_floor_us 2 s and an hour whose p99 is under it, the engine's w is 2 s; with no floor it is the p99 (v8). v8 text follows.
test_livelayer_v1_shadow_v8.py (BUILD1, 22 Oct 2026) = test_livelayer_v1_shadow_v7.py on shadow v8 + S9 ROSTER SWITCH: an engine whose old roster holds X
only and whose new roster (from D+1) holds X and Y: Y gets no A1 on D and A1 on D+1, X equal to an engine on the old roster alone on D; the
switch survives a checkpoint and restore; a shadow COLD start names it set, a WARM restart names it kept; the seal sources name old: and new:
files. S10 V7 SLOT: shadow v8 starts WARM from a shadow v7 checkpoint slot. v7 text follows.
test_livelayer_v1_shadow_v7.py (BUILD1, 22 Oct 2026) = test_livelayer_v1_shadow_v6.py on shadow v7 (engine v11). v6 text follows.
test_livelayer_v1_shadow_v6.py (BUILD1, 22 Oct 2026) = test_livelayer_v1_shadow_v5.py on shadow v6 (engine v10). v5 text follows.
test_livelayer_v1_shadow_v5.py (BUILD1, 22 Oct 2026) = test_livelayer_v1_shadow_v4.py on shadow v5 (engine v9) + S8 RAM ALARM (footprint over ram_alarm_mb). v4 text follows.
test_livelayer_v1_shadow_v4.py (BUILD1, 22 Oct 2026) = test_livelayer_v1_shadow_v3.py on shadow v4 (step timing on the STATUS line,
LAB1 M3) + S7 TIMING: a status line names steps, compute p99 and max, over 1 s, delay max, checkpoint max. v3 text follows.
test_livelayer_v1_shadow_v3.py (BUILD1, 22 Oct 2026) = test_livelayer_v1_shadow_v2.py on shadow v3 (engine v8, feed_v5 on the 4th fsync column,
the settings 'env') + S6 ENV (LAB1 MUST 16:13:03Z): a settings file without one of LIVELAYER_C22, LIVELAYER_SCOUT_ALARMS, LIVELAYER_LAB3,
LIVELAYER_FEED_CODE, with an unknown env key, or naming a folder that does not exist is REFUSED; a whole one starts, sets the four in the
process and feed_code. Every settings file here carries the env of this run (S1-S5 unchanged otherwise). v2 text follows.
test_livelayer_v1_shadow_v2.py (BUILD1, 22 Oct 2026) = test_livelayer_v1_shadow_v1.py on shadow v2 (engine v7, feed_v4; the day sealed by a
CHILD process at nice 10 from a seal snapshot, LAB1 15:30:27Z): S3 reads the child's parts back; S5 SEAL FAILURE: a refused snapshot is
retried once and then named SEAL FAILED, the loop never stops. v1 text follows.
test_livelayer_v1_shadow_v1.py (BUILD1, 22 Oct 2026): BUILD1's small tests of the shadow runner livelayer_v1_shadow_v1 on REAL live
segments written by LIVE4's own SegmentWriter (the planted feed of test_livelayer_v1_feed_v2), a planted clock, temp roots. Seconds.
  S1 RUN: the shadow over 10 planted minutes = engine v6 fed the same rows in key order (adapter (a)'s way): every PRICE bin and A1 step
  S2 WARM RESTART: killed 10 s after a checkpoint, restarted from its slot: the follower resumes at its offsets (no row twice, none lost),
     the values used before the checkpoint come back from the transport; PRICE (bins and the sealed part's sha16s) and every A1 value equal
     the uninterrupted run; only the A1 steps closed between that checkpoint and the kill carry known_at = the restart (computed again)
  S3 DAY END: across midnight, day D is sealed once at 00:05 (+ seal_at_s), into the out root, read back by lab3 Days('check'); a later
     step does not seal it again
  S5 SEAL FAILURE: a refused snapshot is retried once, then SEAL FAILED is named; the loop goes on
  S4 SETTINGS: an unknown key is refused (SETTINGS ERROR), a missing feed_root too; a stale slot (older than max_gap_s) gives a COLD start
USE: python3 -B test_livelayer_v1_shadow_v1.py   (env LIVELAYER_FEED_CODE, LIVELAYER_E_PX2, LIVELAYER_LAB3)"""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import test_livelayer_v1_feed_v5 as K                 # the planted feed kit (Sim, planted, expect) of the adapter (b) tests
import livelayer_v1_shadow_v16 as SH, livelayer_v1_engine_v14 as EN
ENV = {k: os.environ[k] for k in SH.ENV_ALLOWED if os.environ.get(k)}

NS, MS, US = K.NS, K.MS, K.US
res = []


def ok(name, cond, txt):
    res.append(bool(cond)); print('%s %s %s' % (name, 'PASS' if cond else 'FAIL', txt), flush=True)


def write_roster(d):
    p = os.path.join(d, 'ROSTER_20261019.csv')
    open(p, 'w').write('# planted\ncoin,binance_symbol\nX,XUSDT\nY,YUSDT\n')
    return p


def settings(tmp, name, **kw):
    s = dict(feed_root=os.path.join(tmp, name, 'feed'), roster_csv=write_roster(tmp), out_root=os.path.join(tmp, name, 'out'),
             state_dir=os.path.join(tmp, name, 'state'), poll_s=0.25, ckpt_s=60, status_s=600, seal_at_s=300,
             engine=dict(alarms='none', w_us={'trade': 2 * US, 'liq': 2 * US}))
    s['w_default_us'] = 2 * US; s['env'] = dict(ENV)
    s.update(kw)
    return s


def drive(sim, ev, t1, sh_box, logs, kill_at=None, restart=None):
    """run the planted writers to t1; the shadow steps every 250 ms; at kill_at the shadow object is dropped (no close, no checkpoint)
    and restart() makes a new one"""
    def step(W):
        if (W - sim.t0) % (250 * MS) == 0:
            if kill_at is not None and W == kill_at:
                sh_box[0] = restart(W)
            sh_box[0].step(W)
    sim.run(ev, t1, on_step=step)


class Sim2(K.Sim):
    def __init__(self, root, t0):
        K.Sim.__init__(self, root, t0); self.t0 = t0


def engine_a(ev, t0_ns, t1_ns, coins=('X', 'Y')):
    tr, lq = K.expect(ev)
    e = EN.Engine(dict(coins=list(coins), start_us=t0_ns // 1000, w_us={'trade': 2 * US, 'liq': 2 * US}, alarms='none'))
    tr.sort(key=lambda r: (r['t_ex_us'], r['symbol'], r['id'])); lq.sort(key=lambda r: r['t_recv_us'])
    now = t0_ns // 1000; i = j = 0
    while now <= t1_ns // 1000:
        a = i
        while i < len(tr) and tr[i]['t_ex_us'] < now:
            i += 1
        b = j
        while j < len(lq) and lq[j]['t_recv_us'] < now:
            j += 1
        e.feed('trade', tr[a:i], now); e.feed('liq', lq[b:j], now); e.advance(now); now += 250_000
    return e


def index_shas(root, day):
    """the sha16 of every value file in each sealed part's index (lab3 one format)"""
    import json
    out = {}
    d = os.path.join(root, 'day=%s' % day)
    for part in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        ix = os.path.join(d, part, 'index.json')
        if os.path.isfile(ix):
            j = json.load(open(ix))
            out[part] = sorted((code, sorted(r['files'].items())) for code, r in j['readings'].items())
    return out


def main():
    tmp = tempfile.mkdtemp(prefix='b1shadow_'); logs = []; log = logs.append
    H0 = K.H0
    # S1 RUN
    s1 = settings(tmp, 's1'); ev = K.planted(H0 + 1 * NS, H0 + 600 * NS, seed=21)
    sim = Sim2(s1['feed_root'], H0); box = [SH.Shadow(s1, H0, log=log)]
    drive(sim, ev, H0 + 640 * NS, box, logs); sim.close()
    ea = engine_a(ev, H0, H0 + 640 * NS); eb = box[0].engine
    inside = lambda t: H0 // 1000 < t <= (H0 + 600 * NS) // 1000
    pa_ = [x[:4] + x[6:] for x in ea.out.iter_px() if inside(x[2])]; pb = [x[:4] + x[6:] for x in eb.out.iter_px() if inside(x[2])]
    aa = [x[:5] + x[6:] for x in ea.out.iter_a1() if inside(x[2])]; ab = [x[:5] + x[6:] for x in eb.out.iter_a1() if inside(x[2])]
    ok('S1', pa_ == pb and aa == ab and len(pa_) > 300 and 'COLD' in logs[0],
       'shadow = engine (a): PRICE %s of %d, A1 %s of %d; start: %s' % (pa_ == pb, len(pa_), aa == ab, len(aa), logs[0][:60]))

    # S2 + S3: across midnight; one run uninterrupted, one killed at 23:58:10 (after the 23:58:00 checkpoint... and 10 s more) and restarted
    D0 = 1792627200 * NS                                   # 2026-10-22 00:00:00Z
    t_start = D0 - 600 * NS; t_end = D0 + 420 * NS; kill = D0 - 110 * NS
    ev = K.planted(t_start + NS, t_end, seed=23)
    runs = {}
    for name, k in (('s2u', None), ('s2k', kill)):
        s = settings(tmp, name, ckpt_s=60); lg = []
        sim = Sim2(s['feed_root'], t_start); box = [SH.Shadow(s, t_start, log=lg.append)]
        drive(sim, ev, t_end, box, lg, kill_at=k, restart=(lambda W, s=s, lg=lg: SH.Shadow(s, W, log=lg.append)))
        sim.close(); box[0].wait_seals(); runs[name] = (box[0], lg, s)
    shu, lgu, su = runs['s2u']; shk, lgk, sk = runs['s2k']
    warm = [l for l in lgk if l.startswith('SHADOW START')]
    pu = [x[:4] + x[6:] for x in shu.engine.out.iter_px()]; pk = [x[:4] + x[6:] for x in shk.engine.out.iter_px()]
    iu = index_shas(su['out_root'], '20261021'); ik = index_shas(sk['out_root'], '20261021')
    sealed_u = [l for l in lgu if l.startswith('SEALED')]; sealed_k = [l for l in lgk if l.startswith('SEALED')]
    # the steps closed after the last checkpoint before the kill were computed again at the restart: same values, known at the restart
    # (as used: a value not persisted before a crash is known when it is computed again); every other step equal in value AND known_at
    au = {(x[0], x[1]): x for x in shu.engine.out.iter_a1()}; ak = {(x[0], x[1]): x for x in shk.engine.out.iter_a1()}
    val_eq = sorted(au) == sorted(ak) and all(au[q][3:5] + au[q][6:] == ak[q][3:5] + ak[q][6:] for q in au)
    kn_diff = [q for q in au if au[q][5] != ak[q][5]]
    redo_ok = all(ak[q][5] == kill // 1000 and kill - 70 * NS <= au[q][2] * 1000 <= kill for q in kn_diff)
    same_px = iu.get('PRICE') == ik.get('PRICE')
    ok('S2', len(warm) == 2 and 'WARM' in warm[1] and pu == pk and val_eq and redo_ok and 0 < len(kn_diff) <= 2 * 14 and same_px
       and shk.engine.counts['dup_ids'] == 0,
       'starts %s; PRICE after the restart = uninterrupted: %s (%d bins), sealed PRICE equal by sha16 %s; A1 values equal %s (%d steps), %d steps recomputed at the restart (all between the last checkpoint and the kill: %s); dup trade ids %d' % (
           [w[13:60] for w in warm], pu == pk, len(pu), same_px, val_eq, len(au), len(kn_diff), redo_ok, shk.engine.counts['dup_ids']))
    # S3 DAY END (from the uninterrupted run): one seal of 21 Oct, at or after 00:05Z, read back by lab3
    sys.path.insert(0, os.environ.get('LIVELAYER_LAB3', ''))
    from lab3 import days as DY, bins as BN
    B = DY.Days(su['out_root'], 'check')
    off, arr = BN.read_bins(B, 20261021, ['X', 'Y'])
    n_bins = int(off[-1]); te_last = int(arr['te'][int(off[1]) - 1]) if int(off[1]) > 0 else -1
    shu.step(t_end + 60 * NS); shu.wait_seals(); again = [l for l in lgu if l.startswith('SEALED')]
    ok('S3', len(sealed_u) == 1 and len(again) == 1 and n_bins > 0 and te_last == D0 // 1000,
       '%s; PRICE read back %d bins of 21 Oct (X last te %d = 00:00Z %s); a later step sealed again: %s' % (
           sealed_u[0][:80] if sealed_u else 'NOT SEALED', n_bins, te_last, te_last == D0 // 1000, len(again) > 1))
    # S4 SETTINGS
    r4 = []
    for bad in (dict(settings(tmp, 's4'), colour='red'), {k: v for k, v in settings(tmp, 's4b').items() if k != 'feed_root'}):
        try:
            SH.Shadow(bad, H0, log=log); r4.append('started')
        except ValueError as ex:
            r4.append(str(ex)[:40])
    lg4 = []; s4 = settings(tmp, 's1')                     # s1's state: its newest slot is 10 min old at H0 + 1,300 s
    SH.Shadow(s4, H0 + 1300 * NS, log=lg4.append)
    ok('S4', all(x.startswith('SETTINGS ERROR') for x in r4) and 'COLD' in lg4[0], 'refused: %s; a stale slot: %s' % (r4, lg4[0][:50]))
    # S5 SEAL FAILURE: a snapshot of another version is refused by the child (rc 3), retried once, then SEAL FAILED on the log
    import pickle
    bad = os.path.join(tmp, 'bad_seal.pkl'); pickle.dump(dict(version='other', day='20261021'), open(bad, 'wb'))
    lg5 = []; s5 = settings(tmp, 's5'); sh5 = SH.Shadow(s5, H0, log=lg5.append)
    sh5.seal_state['20261021'] = dict(snap=bad, tries=0, state='START'); sh5._start_child('20261021')
    for _ in range(3):
        sh5.wait_seals()
    st5 = sh5.seal_state['20261021']
    ok('S5', st5['state'] == 'FAILED' and st5['tries'] == 2 and any(l.startswith('SEAL FAILED 20261021') for l in lg5)
       and 'SEAL REFUSED' in open(st5['log']).read(),
       'child refused the snapshot: tries %d, state %s; %s' % (st5['tries'], st5['state'], [l[:60] for l in lg5 if 'SEAL' in l]))
    # S6 ENV (LAB1 MUST 16:13:03Z)
    r6 = []
    no_c22 = dict(ENV); no_c22.pop('LIVELAYER_C22')
    for name, env in (('no C22', no_c22), ('unknown key', dict(ENV, LIVELAYER_COLOUR='/tmp')), ('no folder', dict(ENV, LIVELAYER_LAB3=os.path.join(tmp, 'nowhere')))):
        try:
            SH.Shadow(settings(tmp, 's6x', env=env), H0, log=log); r6.append((name, 'started'))
        except ValueError as ex:
            r6.append((name, str(ex)[:60]))
    for k in ENV:
        os.environ.pop(k, None)                            # the settings alone must set them
    lg6 = []; sh6 = SH.Shadow(settings(tmp, 's6', feed_code=None), H0, log=lg6.append)
    good = all(os.environ.get(k) == v for k, v in ENV.items()) and sh6.s['feed_code'] == ENV['LIVELAYER_FEED_CODE']
    ok('S6', all(x[1].startswith('SETTINGS ERROR env') for x in r6) and good and 'SHADOW START livelayer_v1_shadow_v16' in lg6[0],
       'refused: %s; whole env: started, env set %s, feed_code from env %s' % (r6, good, sh6.s['feed_code'] == ENV['LIVELAYER_FEED_CODE']))
    # S7 TIMING (LAB1 M3): a status line of a planted run carries the step timing
    lg7 = []; sh7 = SH.Shadow(settings(tmp, 's7'), H0, log=lg7.append)
    for k in range(40):
        sh7.step(H0 + k * 250 * MS)
    sh7.status(H0 + 40 * 250 * MS); st7 = [l for l in lg7 if l.startswith('STATUS')][-1]
    ok('S7', 'steps 40, compute p99' in st7 and 'over 1 s 0' in st7 and 'checkpoint max' in st7, 'status: ...%s' % st7[st7.find('steps 40'):][:120])
    # S8 RAM ALARM: a limit under the footprint gives the ALARM RAM line after the status
    lg8 = []; sh8 = SH.Shadow(settings(tmp, 's8', ram_alarm_mb=1), H0, log=lg8.append); sh8.status(H0)
    ok('S8', lg8[-1].startswith('ALARM RAM') and 'footprint' in lg8[-2], 'last lines: %s | %s' % (lg8[-2][-80:], lg8[-1]))
    # S9 ROSTER SWITCH
    import livelayer_v1_roster_switch_v1 as RS, livelayer_v1_a1_v3 as A1B, pickle
    D0 = 1792540800 * NS                                                   # 21 Oct 00:00Z
    ro, rn = tempfile.mkdtemp(prefix='b1s9o_'), tempfile.mkdtemp(prefix='b1s9n_')
    open(os.path.join(ro, 'ROSTER_20261019.csv'), 'w').write('coin,binance_symbol\nX,XUSDT\n')
    open(os.path.join(rn, 'ROSTER_20261019.csv'), 'w').write('coin,binance_symbol\nX,XUSDT\nY,YUSDT\n')
    ev9 = K.planted(D0 - 1800 * NS, D0 + 1800 * NS, seed=9); tr9, lq9 = K.expect(ev9)
    tr9.sort(key=lambda r: (r['t_ex_us'], r['symbol'], r['id'])); lq9.sort(key=lambda r: r['t_recv_us'])

    def eng(switch):
        e = EN.Engine(dict(coins=['X', 'Y'], start_us=(D0 - 1800 * NS) // 1000, w_us={'trade': 2 * US, 'liq': 2 * US}, alarms='none', a1_roster=ro))
        if switch:
            RS.apply(e, dict(from_day='20261021', dir=rn))
        now = (D0 - 1800 * NS) // 1000; i = j = 0; blob = None
        while now <= (D0 + 1800 * NS) // 1000:
            a = i
            while i < len(tr9) and tr9[i]['t_ex_us'] < now:
                i += 1
            b = j
            while j < len(lq9) and lq9[j]['t_recv_us'] < now:
                j += 1
            e.feed('trade', tr9[a:i], now); e.feed('liq', lq9[b:j], now); e.advance(now)
            if switch and now == D0 // 1000 - 600 * US:
                blob = e.checkpoint(); e = EN.Engine(dict(coins=['X', 'Y'], start_us=0, alarms='none', a1_roster=ro)); e.restore(blob)
            now += 250_000
        return e
    e_old, e_sw = eng(False), eng(True)
    d22 = D0 // 1000
    y_d = sum(1 for x in e_sw.out.iter_a1() if x[0] == 'Y' and x[2] < d22); y_n = sum(1 for x in e_sw.out.iter_a1() if x[0] == 'Y' and x[2] >= d22)
    xo = {x[1]: x for x in e_old.out.iter_a1() if x[0] == 'X'}                    # by step k (the restored engine's outputs start at the restore)
    xs = [x for x in e_sw.out.iter_a1() if x[0] == 'X']
    x_eq = all(x == xo[x[1]] for x in xs if x[2] < d22) and sum(1 for x in xs if x[2] < d22) > 100   # before the switch: every field equal
    x_val = all(x[3:5] == xo[x[1]][3:5] for x in xs if x[2] >= d22)                  # after it: the dollars equal (rule 16 over roster(D) may move)
    kept_type = isinstance(e_sw.a1.roster, RS.SwitchRoster)
    r9 = tempfile.mkdtemp(prefix='b1s9r_'); e_sw.seal('20261021', r9)
    import json
    srcs = json.load(open(os.path.join(r9, 'day=20261021', 'A1', 'index.json')))['sources']
    srcs = srcs if isinstance(srcs, dict) else eval(srcs)
    lgA = []; s9 = settings(tmp, 's9', a1_roster_dir=ro, a1_roster_switch=dict(from_day='20261021', dir=rn))
    shA = SH.Shadow(s9, H0, log=lgA.append); shA.checkpoint(H0 + 10 * NS)
    lgB = []; SH.Shadow(s9, H0 + 20 * NS, log=lgB.append)
    ok('S9', y_d == 0 and y_n > 100 and x_eq and kept_type and 'old:ROSTER_20261019.csv' in srcs and 'new:ROSTER_20261019.csv' in srcs
       and 'SWITCH set' in lgA[0] and 'WARM' in lgB[0] and 'SWITCH kept' in lgB[0],
       'Y A1 rows on 20 Oct %d, on 21 Oct %d; X equal to the old roster %s; switch kept through a restore %s; seal sources %s; starts: %s | %s' % (
           y_d, y_n, x_eq, kept_type, sorted(k for k in srcs if 'ROSTER' in k), lgA[0][lgA[0].find('A1 ROSTER'):][:60], lgB[0][lgB[0].find('A1 ROSTER'):][:40]))
    # S10 V7 SLOT: shadow v7 writes a checkpoint; shadow v8 (with the switch) starts WARM from it (the install restart keeps the day)
    import livelayer_v1_shadow_v7 as SH7
    s10 = settings(tmp, 's10', a1_roster_dir=ro); lg7 = []; sh7 = SH7.Shadow(s10, H0, log=lg7.append); sh7.checkpoint(H0 + 10 * NS)
    lg10 = []; SH.Shadow(dict(s10, a1_roster_switch=dict(from_day='20261021', dir=rn)), H0 + 30 * NS, log=lg10.append)
    ok('S10', 'WARM' in lg10[0] and 'SWITCH set' in lg10[0], 'v7 slot then v8: %s' % lg10[0][lg10[0].find('v8:'):][:140])
    # S11 W FLOOR: a follower whose last whole hour gives a p99 under 2 s; a step with and without the floor
    sh11 = SH.Shadow(settings(tmp, 's11', w_floor_us=2 * US), H0, log=log); sh11b = SH.Shadow(settings(tmp, 's11b'), H0, log=log)
    for sh_ in (sh11, sh11b):
        sh_.fol.w_for = lambda s, now: 1_489_000 if s == 'trade' else 841_000
        sh_.step(H0 + 5 * NS)
    ok('S11', sh11.engine.w == {'trade': 2 * US, 'liq': 2 * US} and sh11b.engine.w == {'trade': 1_489_000, 'liq': 841_000},
       'floor 2 s: w %s; no floor: w %s' % (sh11.engine.w, sh11b.engine.w))
    # S12 W CAP: a stall hour (p99 26 s) with and without the 5 s cap; a calm hour under the floor stays 2 s
    out12 = []
    for name, kw, p99 in (('cap', dict(w_floor_us=2 * US, w_cap_us=5 * US), 26_000_000), ('nocap', dict(w_floor_us=2 * US), 26_000_000),
                          ('calm', dict(w_floor_us=2 * US, w_cap_us=5 * US), 400_000)):
        sh_ = SH.Shadow(settings(tmp, 's12' + name, **kw), H0, log=log)
        sh_.fol.w_for = lambda s, now, p=p99: p
        sh_.step(H0 + 5 * NS); out12.append(sh_.engine.w['trade'])
    ok('S12', out12 == [5 * US, 26 * US, 2 * US], 'w with cap %s, without %s, calm hour %s (us)' % tuple(out12))
    # S13 SPILL FOLDER: a shadow checkpointed with spill folder A, restored WARM with settings naming folder B: the engine spills to B only
    sA, sB = os.path.join(tmp, 's13spillA'), os.path.join(tmp, 's13spillB')
    sh13 = SH.Shadow(settings(tmp, 's13', spill_dir=sA), H0, log=log); sh13.checkpoint(H0 + 10 * NS)
    sh13b = SH.Shadow(settings(tmp, 's13', spill_dir=sB), H0 + 20 * NS, log=log)
    ok('S13', sh13b.engine.mstore.spill == sB and sh13b.engine.cfg['spill_dir'] == sB and 'WARM' in sh13b.start_kind,
       'restored engine spill folder %s (settings %s), start %s' % (os.path.basename(str(sh13b.engine.mstore.spill)), os.path.basename(sB), sh13b.start_kind[:4]))
    # S14 FORKED CHECKPOINT
    import time as _t, pickle as _pk
    sh14 = SH.Shadow(settings(tmp, 's14'), H0, log=log)
    for k in range(8):
        sh14.step(H0 + k * 250 * MS)
    t_a = _t.perf_counter(); p14 = sh14.checkpoint(H0 + 2 * NS, sync=False); t_call = _t.perf_counter() - t_a
    running = sh14.ck_pid is not None
    sh14.checkpoint(H0 + 3 * NS, sync=False); skipped = sh14.ck_n['skipped']      # the first child may still run: skipped, or a new child
    sh14._reap(block=True); ok_n = sh14.ck_n['ok']
    st14 = _pk.load(open(p14, 'rb'))
    lg14 = []; sh14b = SH.Shadow(settings(tmp, 's14'), H0 + 20 * NS, log=lg14.append)
    ok('S14', running and ok_n >= 1 and sh14.ck_n['failed'] == 0 and st14['version'] == SH.VERSION and 'WARM' in lg14[0],
       'checkpoint call %.4f s, child running after it %s, children ok %d skipped %d failed %d; slot loads (%s); restart: %s' % (
           t_call, running, ok_n, skipped, sh14.ck_n['failed'], st14['version'], lg14[0][lg14[0].find("v13:"):][:60]))
    # S15 SPILLED HOUR ON RESTART (live 23 Oct 06:00Z)
    import livelayer_v1_shadow_v11 as SH11
    out15 = {}
    for name, mod in (('v13', SH), ('v11', SH11)):
        sp15 = os.path.join(tmp, 's15spill' + name); s15 = settings(tmp, 's15' + name, spill_dir=sp15)
        a15 = mod.Shadow(s15, H0, log=log); h0 = H0 // 3600 // NS - 1
        a15.engine.mstore.add([dict(code='C0', coin='X', k=1, side=1, v=1.0, as_of_us=(h0 * 3600 + 10) * US, known_at_us=(h0 * 3600 + 10) * US)])
        a15.checkpoint(H0 + 10 * NS)                                     # hour h0 held, unspilled, in the slot
        a15.engine.mstore.spill_before(h0 + 1)                           # then the process spills it (the roll)
        f15 = os.path.join(sp15, 'METRICS_ALARMS_%d.npz' % h0); size0 = os.path.getsize(f15)
        lgx = []
        try:
            b15 = mod.Shadow(s15, H0 + 20 * NS, log=lgx.append)
            for k in range(4):
                b15.step(H0 + 20 * NS + k * 250 * MS)
            b15.engine.mstore.spill_before(h0 + 1)                       # what _drain does each step with a live alarm module
            out15[name] = ('ok', h0 not in b15.engine.mstore.hours, any(h == h0 for h, _ in b15.engine.mstore.spilled), os.path.getsize(f15) == size0, lgx[0])
        except FileExistsError as ex:
            out15[name] = ('FileExistsError', None, None, os.path.getsize(f15) == size0, '')
    v = out15['v13']
    ok('S15', v[0] == 'ok' and v[1] and v[2] and v[3] and 'adopted' in v[4] and out15['v11'][0] == 'FileExistsError',
       'v13: %s, hour not in RAM %s, listed spilled %s, file unchanged %s, start: ...%s; v11 on the same files: %s' % (
           v[0], v[1], v[2], v[3], v[4][v[4].find('adopted') - 20:][:50], out15['v11'][0]))
    # S16 CUT SPILL FILE: the file on disk is cut (half its bytes); the WARM start moves it aside and spills the RAM hour again
    sp16 = os.path.join(tmp, 's16spill'); s16 = settings(tmp, 's16', spill_dir=sp16)
    a16 = SH.Shadow(s16, H0, log=log); h1 = H0 // 3600 // NS - 1
    a16.engine.mstore.add([dict(code='C0', coin='X', k=1, side=1, v=2.0, as_of_us=(h1 * 3600 + 10) * US, known_at_us=(h1 * 3600 + 10) * US)])
    a16.checkpoint(H0 + 10 * NS); a16.engine.mstore.spill_before(h1 + 1)
    f16 = os.path.join(sp16, 'METRICS_ALARMS_%d.npz' % h1); raw = open(f16, 'rb').read(); open(f16, 'wb').write(raw[:len(raw) // 2])
    lg16 = []; b16 = SH.Shadow(s16, H0 + 20 * NS, log=lg16.append); b16.engine.mstore.spill_before(h1 + 1)
    aside = os.listdir(os.path.join(sp16, '_aside')) if os.path.isdir(os.path.join(sp16, '_aside')) else []
    import livelayer_v1_out_v3 as O3
    ok('S16', len(aside) == 1 and O3.spill_loads(f16) and any('SPILL FILE CUT' in l for l in lg16) and not any(f.endswith('.tmp') for f in os.listdir(sp16)),
       'aside %s; the hour spilled again whole %s; no .tmp left %s' % (aside, O3.spill_loads(f16), not any(f.endswith('.tmp') for f in os.listdir(sp16))))
    # S17 DOWNTIME MARKS
    s17 = {}
    def run17(name, gap_s, planned, pmax=7200, slot=True):
        s = settings(tmp, name, ckpt_fork=False, planned_max_gap_s=pmax); lg = []
        if slot:
            a = SH.Shadow(s, H0, log=lg.append); a.checkpoint(H0 + 10 * NS)
            for p in a.slots:
                if os.path.isfile(p):
                    os.utime(p, ns=(H0 + 10 * NS, H0 + 10 * NS))           # the slot's file time = the planted checkpoint time
        if planned:
            lg.append(SH.downtime_begin(s, '  macOS   update ', H0 + 15 * NS))
        b = SH.Shadow(s, H0 + 10 * NS + gap_s * NS, log=lg.append)
        tsv = open(os.path.join(s['state_dir'], 'downtime', 'DOWNTIME_V1.tsv')).read().splitlines()
        closed = os.listdir(os.path.join(s['state_dir'], 'downtime', 'closed')) if os.path.isdir(os.path.join(s['state_dir'], 'downtime', 'closed')) else []
        return b, lg, tsv, closed, s
    b, lg, tsv, closed, sa = run17('s17a', 600, True)
    dl = [l for l in lg if l.startswith('DOWNTIME')]
    a_ok = ('WARM' in b.start_kind and 'planned_max_gap_s' in b.start_kind and dl[-2] == 'DOWNTIME BEGIN planned: macOS update at %s' % SH.utc(H0 + 15 * NS)
            and dl[-1].startswith('DOWNTIME END planned: macOS update; down 600 s') and len(closed) == 1
            and not os.path.exists(os.path.join(sa['state_dir'], 'downtime', 'OPEN.json')) and tsv[-2].startswith('begin\tplanned')
            and tsv[-1].startswith('end\tplanned') and '\t600\tmacOS update\tWARM' in tsv[-1])
    b2 = SH.Shadow(sa, H0 + 10 * NS + 640 * NS, log=lg.append)                 # the note was closed: the next start is not planned again
    a2_ok = not lg[-1].startswith('DOWNTIME END planned')
    bb, lgb, tsvb, _, _ = run17('s17b', 600, False)
    b_ok = 'COLD' in bb.start_kind and lgb[-1].startswith('DOWNTIME END unplanned: down 600 s') and tsvb[-1].startswith('end\tunplanned')
    bc, lgc, tsvc, _, _ = run17('s17c', 30, False)
    c_ok = 'WARM' in bc.start_kind and lgc[-1].startswith('DOWNTIME END short: down 30 s')
    bd, lgd, tsvd, _, _ = run17('s17d', 30, False, slot=False)
    d_ok = 'COLD' in bd.start_kind and lgd[-1].startswith('DOWNTIME END unknown: no checkpoint') and tsvd[-1].startswith('end\tunknown')
    be, lge, tsve, _, _ = run17('s17e', 900, True, pmax=600)
    e_ok = 'COLD' in be.start_kind and lge[-1].startswith('DOWNTIME END planned: macOS update; down 900 s') and lge[-1].endswith('COLD)')
    import subprocess, json
    sf = os.path.join(tmp, 's17f.json'); json.dump(settings(tmp, 's17f'), open(sf, 'w'))
    pf = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'livelayer_v1_shadow_v16.py'), '--downtime', '--settings', sf, '--reason', ' '],
                        capture_output=True, text=True)
    pg = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'livelayer_v1_shadow_v16.py'), '--downtime', '--settings', sf, '--reason', 'install v14'],
                        capture_output=True, text=True)
    f_ok = pf.returncode == 2 and 'REFUSED' in pf.stdout and pg.returncode == 0 and pg.stdout.startswith('DOWNTIME BEGIN planned: install v14')
    ok('S17', a_ok and a2_ok and b_ok and c_ok and d_ok and e_ok and f_ok,
       'planned %s (%s), note closed so the next start is %s; unplanned %s; short %s; unknown %s; planned too long COLD %s; command %s (%s | %s)' % (
           a_ok, dl[-1][:70], lg[-1][13:30], b_ok, c_ok, d_ok, e_ok, f_ok, pf.stdout.strip()[:50], pg.stdout.strip()[:60]))
    # S18 INDICATORS IN THE SHADOW
    ev18 = K.planted(H0 + 1 * NS, H0 + 600 * NS, seed=27)
    runs18 = {}
    for name, k in (('s18u', None), ('s18k', H0 + 310 * NS)):
        s = settings(tmp, name, ckpt_fork=False, engine=dict(alarms='none', w_us={'trade': 2 * US, 'liq': 2 * US}, ind=True)); lg = []
        sim = Sim2(s['feed_root'], H0); box = [SH.Shadow(s, H0, log=lg.append)]
        drive(sim, ev18, H0 + 640 * NS, box, lg, kill_at=k, restart=(lambda W, s=s, lg=lg: SH.Shadow(s, W, log=lg.append)))
        sim.close(); runs18[name] = (box[0], lg)
    u18, lu = runs18['s18u']; k18, lk = runs18['s18k']
    def rows18(e):
        out = {}
        for d, seg in e.ind_store.items():
            for c, x in seg.items():
                for i in range(len(x['P'])):
                    out[(c, x['P'][i])] = (x['v0'][i], x['why0'][i], x['v1'][i], x['v2'][i], x['why2'][i])
        return out
    ru, rk = rows18(u18.engine), rows18(k18.engine)
    nmin = len({P for c, P in ru})
    same = sorted(ru) == sorted(rk) and all((a == b) or all((x != x and y != y) or x == y for x, y in zip(a, b)) for a, b in ((ru[q], rk[q]) for q in ru))
    on = 'IND on (producer pinned 2ad9df92f9f4f82f)' in lu[0]
    warm18 = any('WARM' in l and 'IND on' in l for l in lk)
    # a changed producer: the shadow runs, IND REFUSED named
    import shutil
    fake = os.path.join(tmp, 's18_prod_NAUTILUS_v4.py'); shutil.copy(EN.IND_DIR and __import__('livelayer_v1_ind_v2').PRODUCER_DEFAULT, fake)
    open(fake, 'a').write('\n# planted\n')
    s18r = settings(tmp, 's18r', ckpt_fork=False, engine=dict(alarms='none', w_us={'trade': 2 * US, 'liq': 2 * US}, ind={'producer': fake})); lr = []
    sh18r = SH.Shadow(s18r, H0, log=lr.append); sh18r.step(H0 + 5 * NS)
    refused = 'IND REFUSED: REFUSED indicators' in lr[0] and sh18r.engine.ind is None
    ok('S18', on and nmin >= 9 and len(ru) == 2 * nmin and same and warm18 and refused,
       'IND on in the start line %s; %d minute ends x 2 coins, killed at 310 s and WARM again (%s): rows equal %s; changed producer: %s' % (
           on, nmin, warm18, same, lr[0][lr[0].find('IND'):][:90]))
    # S19 PAPER IN THE SHADOW
    import hashlib, json
    cardp = os.path.join(tmp, 'card_s19.py')
    open(cardp, 'w').write("CARD = dict(name='S19', version=1, alarm='A02', setting=None, size_usd=1000.0, stop_bp=500.0, max_open=5, "
                           "one_per_coin_s=60, wait_max_s=60, side=lambda f: f['side'], skip=lambda f, v, t: None, wait=lambda f, v, t: None, "
                           "trigger=lambda n, f, v, t: False, exit=lambda pos, v, t: 'TIME' if t - pos['t_fill'] >= 120000000 else None)\n")
    costp = os.path.join(tmp, 'costs_s19.tsv'); hrs = range(24)
    open(costp, 'w').write('coin\thour_utc\tcost_bp\n' + ''.join('%s\t%d\t20.0\n' % (c, h) for c in ('X', 'Y') for h in hrs))
    sh16 = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
    ev19 = K.planted(H0 + 1 * NS, H0 + 600 * NS, seed=29)
    PLAN = [dict(alarm='A02', setting='T', coin=c, side=sd, as_of_us=(H0 + k * NS) // 1000 - 2 * US, write_us=(H0 + k * NS) // 1000)
            for k, c, sd in ((100, 'X', 1), (200, 'Y', -1), (300, 'X', -1))]
    def inject(sh):
        e = sh.engine; orig = e.advance
        def adv(now):
            r = orig(now)
            for f in PLAN:
                if f['write_us'] <= now and not any(g.get('write_us') == f['write_us'] and g['coin'] == f['coin'] for g in e._fired):
                    e._fired.append(dict(f))
            return r
        e.advance = adv
        return sh
    runs19 = {}
    lawp = os.path.join(tmp, 'card_s19_law.py'); open(lawp, 'w').write('import socket\n' + open(cardp).read())
    for name, k, card_sha, cp_ in (('s19u', None, sh16(cardp), cardp), ('s19k', H0 + 250 * NS, sh16(cardp), cardp), ('s19r', None, '0' * 16, cardp),
                                   ('s19l', None, sh16(lawp), lawp)):
        pdir = os.path.join(tmp, name, 'paper')
        s = settings(tmp, name, ckpt_fork=False, paper=dict(cards=[dict(path=cp_, sha16=card_sha)], ledger_dir=pdir, costs=costp,
                                                              costs_sha16=sh16(costp), planted=1)); lg = []
        sim = Sim2(s['feed_root'], H0); box = [inject(SH.Shadow(s, H0, log=lg.append))]
        drive(sim, ev19, H0 + 640 * NS, box, lg, kill_at=k, restart=(lambda W, s=s, lg=lg: inject(SH.Shadow(s, W, log=lg.append))))
        sim.close(); runs19[name] = (box[0], lg)
    tr19, _ = K.expect(ev19)
    def first_after(coin, t):
        c = sorted((r['t_ex_us'], i, r['px']) for i, r in enumerate(tr19) if r['coin'] == coin and r['t_ex_us'] > t)
        return (c[0][0], c[0][2]) if c else None
    u, lu = runs19['s19u']; kk, lk = runs19['s19k']; rr, lr = runs19['s19r']
    rows = u.paper.rows if u.paper else []
    kinds = [r['kind'] for r in rows]
    fills = [(r['t_fill'], r['px']) == first_after(r['coin'], r['t_decided']) for r in rows if r['kind'] in ('ENTRY', 'EXIT')]
    keyf = lambda r: tuple(r[c] for c in ('kind', 'coin', 'side', 't_decided', 't_fill', 'px', 'reason', 'gross_bp', 'net_bp'))
    same = kk.paper is not None and [keyf(r) for r in kk.paper.rows] == [keyf(r) for r in rows]
    on = 'PAPER on (1 cards, planted)' in lu[0]
    refused = rr.paper is None and 'PAPER REFUSED: REFUSED paper: card' in lr[0]
    ll_, lgl = runs19['s19l']; lawref = ll_.paper is None and 'imports the network' in lgl[0]
    ok('S19', kinds.count('SIGNAL') == 3 and kinds.count('ENTRY') == 3 and kinds.count('EXIT') == 3 and all(fills) and len(fills) == 6 and same
       and on and refused and lawref, 'card with a network import refused %s; rows %s; fills = first planted trade after the decision %d of %d; killed at 250 s and WARM = uninterrupted %s; '
       'start %s; wrong card sha16: %s' % (lawref, kinds, sum(fills), len(fills), same, on, lr[0][lr[0].find('PAPER'):][:70]))
    print('temp root %s (kept for reading; never removed by this test)' % tmp)
    print('ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    sys.exit(main())
