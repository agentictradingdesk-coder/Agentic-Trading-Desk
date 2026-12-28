"""test_livelayer_v1_engine_v16_warmdup.py (BUILD1 for LIVE4's ask (2), 12:06:32Z; a NEW file, written before any fix). flow.on_trade
runs BEFORE the engine's id dedupe (the producers count a repeated id), so a WARM restore that hands the engine a trade it already
holds would reach flow twice. On the planted world of test_livelayer_v1_flow_v1 (3 coins, day D3), engine v16 with flow on:
  W1 a checkpoint at 03:00, restored into a new engine, fed from 03:00 on (no overlap): flow_store after 03:05 = the unbroken run
  W2 the same restore fed from 02:59 on (60 s of rows the checkpoint already holds, as a transport re-add can): flow_store after 03:05
     = the unbroken run, and the flow block's repeat count equals the unbroken run's (a re-added row is NOT a new repeat)
  MUTANT (--mutant no_refed_guard, livelayer_v1_flow_v1): the re-fed guard off must FAIL W2 (it did before the fix: 656 rows)
USE: python3 -B test_livelayer_v1_engine_v16_warmdup.py [--mutant no_refed_guard]"""
import os, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'code'))
import test_livelayer_v1_flow_v1 as T
import test_livelayer_v1_engine_v16_flow as V
US, MIN = T.US, T.MIN
res = []


def ok(n, c, t):
    res.append(bool(c)); print('%s %s %s' % (n, 'PASS' if c else 'FAIL', t), flush=True)


def main(mutant=None):
    t0 = time.time()
    if mutant:
        import livelayer_v1_flow_v1 as FLM; FLM.MUTANT[mutant] = True
    tmp = tempfile.mkdtemp(prefix='b1wd_'); T.world(tmp)
    os.environ['LIVELAYER_TARDIS_TRADES'] = 'trades_{symbol}_{date}.csv.gz'; os.environ['LIVELAYER_TARDIS_LIQ'] = 'liquidations_{symbol}_{date}.csv.gz'
    import livelayer_v1_tardis_v2 as TD, livelayer_v1_engine_v16 as E16
    coins = {c: (c + 'USDT', None) for c in T.COINS}; days = [T.D3]
    start = T.d0(T.D3); D0 = start; cut = start + 3 * 3600 * US; end = start + 6 * 3600 * US
    full = TD.Replay(tmp, coins, days, mode='key').run(V.engine(E16, start, flow=True), start, end)
    ref = V.store_rows(full, D0); keys = [k for k in ref if k[2] > cut + 5 * MIN]
    for name, lead in (('W1', 0), ('W2', 60 * US)):
        ea = TD.Replay(tmp, coins, days, mode='key').run(V.engine(E16, start, flow=True), start, cut)
        eb = V.engine(E16, start, flow=True); eb.restore(ea.checkpoint())
        eb = TD.Replay(tmp, coins, days, mode='key').run(eb, cut - lead, end)
        got = V.store_rows(eb, D0)
        bad = [k for k in keys if got.get(k) != ref[k]]
        dups = (full.flow.counts['dup'], eb.flow.counts['dup']); print('  %s refed skipped %d' % (name, eb.flow.counts.get('refed', 0)))
        ok(name, not bad and len(keys) > 1000 and (lead == 0 or dups[0] == dups[1]),
           'fed from cut - %d s: %d of %d later rows equal; repeats unbroken %d, restored %d' % (lead // US, len(keys) - len(bad), len(keys), dups[0], dups[1]))
        for k in bad[:4]:
            print('  DIFF %s got %s ref %s' % (k, got.get(k), ref[k]))
    print('temp root %s (kept); %.0f s' % (tmp, time.time() - t0))
    print('WARMDUP ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    m = sys.argv[sys.argv.index('--mutant') + 1] if '--mutant' in sys.argv else None
    rc = main(m)
    if m:
        print('MUTANT %s %s' % (m, 'CAUGHT' if rc else 'MISSED')); sys.exit(0 if rc else 1)
    sys.exit(rc)
