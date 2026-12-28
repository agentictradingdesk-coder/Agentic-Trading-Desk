"""process tests of the A/B split (TEST2 for LIVE4's ask 15:48:37Z; DESIGN_FEED_AB_SPLIT_V1 89983212 sec 4 + LAB1 14:15:45Z SHOULDs), on the
fake exchange through feedkit_harness_v1 (impl live4). Written FIRST: they FAIL on today's code (no --role).
CONTRACT (beside test_feed_v2_absplit.py's): 'record --settings S --role a|b' runs one role of the same settings (settings 'ab_split': true);
each role takes its own lock (<lock_path> for a, <lock_path>.b for b) and writes its own health file (health_b_<D>.jsonl for b); the
merged view of a stream-hour is feed_v2_read.read_live_hour (A + B parts, first arrival).
Cases (python3 -B test_feed_v2_absplit_proc.py --impl live4 --case <name> [--mutant out]):
  sigstop_a   A stopped (SIGSTOP) 60 s while B runs: the merged RAW (websocket) aggTrade ids have no hole and no twin (the design's
              done-when). NOTE 24 Oct: on the fake exchange a 60 s SIGSTOP loses nothing even on A alone (the frames wait in TCP), so its
              out mutant does not discriminate; kill_a carries the teeth.
  kill_a      A killed 60 s while B runs: merged raw ids no hole, no twin; out mutant a_only (A's parts only) MUST fail (A's raw hole shows).
  b_dead      B killed and left dead 10 min: A records alone, never waits (no A row gap over 5 s), its ids continuous.
  restarts    A restarted alone, then B alone, then both: merged ids continuous, no twin.
  b_rss       B's RSS from health_b_<D>.jsonl stays under 400 MB over 60 s at 40 trades/s (design: about 250 MB)."""
import argparse, glob, os, signal, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.environ.get('FEED_CODE') or os.path.join(HERE, '..', 'code'))   # FEED_CODE: a wip build
from feedkit_harness_v1 import main, continuity, utc_hour

CASE = None


def start_role(ctx, role, tag):
    cmd = ctx.impl.cmd('record', SETTINGS=ctx.settings_path) + ['--role', role]
    log = open(os.path.join(ctx.root, '%s_%s.log' % (tag, role)), 'w')
    p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=ctx.run_env(ctx.settings_path), start_new_session=True)
    p.log_path = log.name; ctx.procs.append(p)
    return p


def merged_ids(ctx, coin, a_only=False, ws_only=False):
    """ws_only: the RAW websocket ids only (src 'ws'); REST fills of a hole are left out, so a hole the split did not cover shows"""
    import feed_v2_read as R
    out = []
    for d in sorted(glob.glob(os.path.join(ctx.rec_root, 'live', 'hour=*'))):
        h = os.path.basename(d)[5:]
        if a_only:
            parts = R.live_parts(ctx.rec_root, h, 'aggTrade')
            tabs = [R.read_segment(p)[0] for p in parts]
            rows = [r for t in tabs if t is not None for r in t.select(['symbol', 'a', 'src']).to_pylist()]
        else:
            t, _ = R.read_live_hour(ctx.rec_root, h, 'aggTrade')
            rows = [] if t is None else t.select(['symbol', 'a', 'src']).to_pylist()
        out += [r['a'] for r in rows if r['symbol'] == coin and (not ws_only or r['src'] == 'ws')]
    return out


def setup(ctx, tps=40):
    import json
    fx = ctx.fake(trades_per_s=tps); ctx.write_settings(list(fx.coins))
    s = json.load(open(ctx.settings_path)); s['ab_split'] = True                 # the split switch (settings_prod: ab_split true)
    with open(ctx.settings_path, 'w') as f:
        json.dump(s, f)
    return fx


def b_first_ids(ctx, coin):
    """the first id B recorded: continuity is judged from there (the 3 s start probe of A runs before B starts and leaves a gap no B could cover)"""
    import feed_v2_read as R
    ids = []
    for d in sorted(glob.glob(os.path.join(ctx.rec_root, 'live', 'hour=*'))):
        for p in R.live_parts(ctx.rec_root, os.path.basename(d)[5:], 'aggTrade', role='b'):
            t = R.read_segment(p)[0]
            if t is not None:
                ids += [r['a'] for r in t.select(['symbol', 'a']).to_pylist() if r['symbol'] == coin]
    return min(ids) if ids else None


def score(ctx, fx, a_only=False, ws_only=False):
    miss = dup = 0
    for coin in fx.coins:
        ids = merged_ids(ctx, coin, a_only, ws_only); lo = b_first_ids(ctx, coin)
        ids = [x for x in ids if lo is None or x >= lo]
        m, d, _, _ = continuity(ids, lo=lo); miss += m; dup += d
    return miss, dup


def run(ctx, mutant):
    fx = setup(ctx)
    probe = start_role(ctx, 'a', 'probe'); time.sleep(3)                      # both roles must start and stay up first
    if probe.poll() is not None:
        return False, dict(role_a_exit=probe.returncode, log=os.path.basename(probe.log_path), why='record --role a did not run')
    ctx.term(probe); time.sleep(2)
    if CASE == 'sigstop_a':
        fx.jitter_ms = 1                     # the fake exchange then sends each frame as its own task: a stopped reader (A) no longer blocks
                                             # the sends to B (with jitter 0 it awaits each socket in turn: a harness artifact, 24 Oct)
        a = start_role(ctx, 'a', 'rec'); b = start_role(ctx, 'b', 'rec'); time.sleep(6)
        os.killpg(a.pid, signal.SIGSTOP); time.sleep(60); os.killpg(a.pid, signal.SIGCONT); time.sleep(10)
        ctx.term(a); ctx.term(b)
        miss, dup = score(ctx, fx, a_only=(mutant == 'a_only'), ws_only=True)               # the design's claim: no RAW (websocket) id hole
        allm, alld = score(ctx, fx, a_only=(mutant == 'a_only'))
        return miss == 0 and dup == 0, dict(raw_ws_missing_ids=miss, dup_ids=dup, with_rest_fills_missing=allm, view='A parts only' if mutant == 'a_only' else 'merged')
    if CASE == 'kill_a':                     # A killed for 60 s (its sockets gone, as when Binance cut both of one process at 12:11Z 23 Oct)
        fx.jitter_ms = 1
        a = start_role(ctx, 'a', 'rec'); b = start_role(ctx, 'b', 'rec'); time.sleep(6)
        ctx.kill9(a); time.sleep(60); a = start_role(ctx, 'a', 'rec2'); time.sleep(12)
        ctx.term(a); ctx.term(b)
        miss, dup = score(ctx, fx, a_only=(mutant == 'a_only'), ws_only=True)
        return miss == 0 and dup == 0, dict(raw_ws_missing_ids=miss, dup_ids=dup, view='A parts only' if mutant == 'a_only' else 'merged')
    if CASE == 'b_dead':
        a = start_role(ctx, 'a', 'rec'); b = start_role(ctx, 'b', 'rec'); time.sleep(6)
        ctx.kill9(b); t_kill = time.time(); time.sleep(600); ctx.term(a)
        import feed_v2_read as R
        walls = []
        for d in sorted(glob.glob(os.path.join(ctx.rec_root, 'live', 'hour=*'))):
            for p in R.live_parts(ctx.rec_root, os.path.basename(d)[5:], 'aggTrade'):
                t = R.read_segment(p)[0]
                if t is not None: walls += [w for w in t.column('recv_wall_ns').to_pylist() if w > t_kill * 1e9]
        walls.sort(); gap = max((y - x for x, y in zip(walls, walls[1:])), default=10**12) / 1e9
        miss, dup = score(ctx, fx)
        return gap <= 5 and miss == 0 and dup == 0 and a.returncode in (0, -15, None), dict(max_a_row_gap_s=round(gap, 2), missing_ids=miss, dup_ids=dup)
    if CASE == 'restarts':
        a = start_role(ctx, 'a', 'rec'); b = start_role(ctx, 'b', 'rec'); time.sleep(6)
        ctx.term(a); time.sleep(5); a = start_role(ctx, 'a', 'rec2'); time.sleep(8)
        ctx.term(b); time.sleep(5); b = start_role(ctx, 'b', 'rec2'); time.sleep(8)
        ctx.term(a); ctx.term(b); time.sleep(5); a = start_role(ctx, 'a', 'rec3'); b = start_role(ctx, 'b', 'rec3'); time.sleep(8)
        ctx.term(a); ctx.term(b)
        miss, dup = score(ctx, fx)
        return miss == 0 and dup == 0, dict(missing_ids=miss, dup_ids=dup)
    if CASE == 'b_rss':
        a = start_role(ctx, 'a', 'rec'); b = start_role(ctx, 'b', 'rec'); time.sleep(70); ctx.term(a); ctx.term(b)
        rows = ctx.health_rows(os.path.join(ctx.health, 'health_b_*.jsonl'))
        rss = max((float(r.get('rss_mb') or 0) for r in rows), default=None)
        return rss is not None and rss < 400, dict(b_health_rows=len(rows), b_rss_mb_max=rss)
    raise SystemExit('unknown case %r' % CASE)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(add_help=False); ap.add_argument('--case', required=True); k, rest = ap.parse_known_args()
    CASE = k.case; sys.argv = [sys.argv[0]] + rest
    bars = {'sigstop_a': '0 missing, 0 twice over a 60 s SIGSTOP of A', 'kill_a': '0 raw ws ids missing, 0 twice over A dead 60 s (out mutant a_only must FAIL)', 'b_dead': 'A never waits (row gap <= 5 s), 0 missing, 0 twice',
            'restarts': '0 missing, 0 twice over A, B and both restarts', 'b_rss': 'B rss < 400 MB'}
    raise SystemExit(main('ABSPLIT', CASE, 'DESIGN_FEED_AB_SPLIT_V1 sec 4; LAB1 14:15:45Z', bars.get(CASE, '?'), run, out_mutant='a_only'))
