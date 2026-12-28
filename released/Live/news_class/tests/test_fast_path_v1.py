"""test_fast_path_v1.py (BUILD1, 23 Oct 2026; NEWS_SPEED_FIX_V1 item 4, LIVE5-143251). The fast path inside coins_of equals the slow path:
  P1 on 5 real days of stored GDELT packs (all three files: crypto, macro, political; LIVE5's packs, read only), every title: coins_of
     with FAST on = with FAST off, per title; the per-day sha16 of the outputs equal; the time of each printed
  P2 planted titles that must take the FULL path (a symbol field, '(XPL)', 'XPLUSDT', a bare ticker, a coin phrase) give their coins with
     FAST on; a plain title gives []
  MUTANT (--mutant no_phrase): the fast test without the phrase alternation must FAIL P1 or P2
USE: python3 -B test_fast_path_v1.py [--mutant no_phrase]"""
import glob, hashlib, json, os, sys, time
HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'code'); sys.path.insert(0, HERE)   # V1.2: the code is in code/
import numpy as np
import news_class as NC
PACKS = '${DATA_DRIVE}/judge_scratch/work_LIVE5/packs/news_v3'
ROSTERS = '${DATA_DRIVE}/judge_scratch/work_ARCH/roots/root_year52r/volat-agent/forensics/knowledge/roster'
res = []


def ok(n, c, t=''):
    res.append(bool(c)); print('%s %s %s' % (n, 'PASS' if c else 'FAIL', t), flush=True)


def roster_for(D):
    fs = sorted(f for f in os.listdir(ROSTERS) if f.startswith('ROSTER_') and f.endswith('.csv') and f[7:15] <= str(D))
    cs = set()
    for l in open(os.path.join(ROSTERS, fs[-1])):
        p = l.rstrip('\n').split(',')
        if not l.startswith('#') and len(p) > 4 and p[1] and p[1] != 'coin':   # the rank column is empty in these rosters
            cs.add(p[1])
    return cs


def main(mutant=None):
    S = NC._default_settings()
    if mutant == 'no_phrase':
        import nc_l3_classify as C3                                          # V1.2: coins_of and its fast path live in nc_l3_classify
        real = C3._fast_rx
        C3._fast_rx = lambda S_, ros: (real(S_, ros)[0], None)
    days = sorted({os.path.basename(f)[:8] for f in glob.glob(PACKS + '/gdelt_filtered/*.npz')})
    pick = [days[i] for i in (1, len(days) // 4, len(days) // 2, 3 * len(days) // 4, len(days) - 2)]
    allok = True; tot = 0; t_slow = t_fast = 0.0; lines = []
    for D in pick:
        ros = roster_for(D); titles = []
        for k in ('gdelt_filtered', 'gdelt_macro', 'gdelt_political'):
            fs = glob.glob('%s/%s/%s_*.npz' % (PACKS, k, D))
            if fs:
                titles += [str(x) for x in np.load(fs[0])['title']]
        NC.FAST['on'] = False; a = time.perf_counter(); slow = [NC.coins_of(S, t, '', ros) for t in titles]; t_slow += time.perf_counter() - a
        NC.FAST['on'] = True; a = time.perf_counter(); fast = [NC.coins_of(S, t, '', ros) for t in titles]; t_fast += time.perf_counter() - a
        h = lambda o: hashlib.sha256(json.dumps(o).encode()).hexdigest()[:16]
        eq = slow == fast; allok &= eq; tot += len(titles)
        lines.append('%s %d titles, %d with a coin, sha16 slow %s fast %s' % (D, len(titles), sum(1 for x in slow if x), h(slow), h(fast)))
    for l in lines:
        print('  ' + l)
    ok('P1', allok and tot > 10000 and all(int(l.split(' with a coin')[0].split()[-1]) > 0 for l in lines), '5 days %s, %d titles, all equal %s; coins_of slow %.1f s, fast %.1f s' % (pick, tot, allok, t_slow, t_fast))
    ros = {'XPL', 'BTC', 'SUI'}; NC.FAST['on'] = True
    cases = [('Plasma XPL listed', '', 'XPL'), ('New token (XPL) rallies', '', 'XPL'), ('XPLUSDT perpetual launch', '', 'XPL'),
             ('Bitcoin jumps', '', 'BTC'), ('market update', 'XPL', 'XPL'), ('weather in Paris today', '', None)]
    got = [(t, [c for c, _, _ in NC.coins_of(S, t, sy, ros)]) for t, sy, _ in cases]
    good = all((w is None and g == []) or (w in g) for (t, g), (_, _, w) in zip(got, cases))
    ok('P2', good, got)
    print('FASTPATH ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    m = sys.argv[sys.argv.index('--mutant') + 1] if '--mutant' in sys.argv else None
    rc = main(m)
    if m:
        print('MUTANT %s %s' % (m, 'CAUGHT' if rc else 'MISSED')); sys.exit(0 if rc else 1)
    sys.exit(rc)
