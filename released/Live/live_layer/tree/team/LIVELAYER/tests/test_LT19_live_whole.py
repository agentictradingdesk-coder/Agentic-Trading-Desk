"""L-T19 A LIVE START IS WHOLE OR REFUSED (LAB1 MUST 13:08:07Z, ruling 13:28:13Z; LAB1 yes 14:08:49Z; V3 716edd7f s2 L2, L3). WHAT IT
PROVES: an engine started live (cfg live = True) runs only with every live alarm on, as the cards and the pins say (C0 by c22
7e2a11d3, A01 card, A02 both settings card_G3_Q15 = G3 D0.10 Q15 s and main_G2_Q30 = G2 D0.10 Q30 s, SCOUT's two files and c22's four by
sha16); with any one of them off, changed or not the pinned file, the start itself RAISES and names the gap: never a silent live run.
PLANTED: coin X, 21 Oct 00:00:01Z, 10 minutes of trades and liquidations, a roster file with X; six starts:
  control           every alarm on, pinned files: must START and write values (PRICE >= 190 bins);
  C0 off            no c22;
  A02 one setting   only card_G3_Q15;
  A02 changed       both tags, card_G3_Q15 with Q 30 s instead of 15 s (the same name, another setting: BUILD2's text 'or its
                    settings differ');
  SCOUT pin wrong   cfg scout_alarms = a copy of SCOUT's folder with one comment line added to a01_onset_v2.py;
  c22 pin wrong     cfg c22 = a copy of the frozen package with one comment line added to cusum/trigger.py.
PASS: the control starts and runs, and each of the 5 gaps refuses at start. MUTANT: require_ignored (a live start never refuses)."""
import os, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lt_common_v3 as LC, planted_v2 as P, oracle_v3 as O

T0 = P.D21 + P.US; T1 = T0 + 600 * P.US


def check(make, label):
    tr = P.trades('X', T0, T1, 191, rate=2.0); lq = P.liqs('X', T0, T1, 192)
    res = []
    with tempfile.TemporaryDirectory() as td:
        rd = os.path.join(td, 'roster'); os.makedirs(rd)
        with open(os.path.join(rd, 'ROSTER_%s.csv' % O.monday(P.D21)), 'w') as f:
            f.write('coin,binance_symbol\nX,XUSDT\n')
        sc = os.path.join(td, 'scout'); shutil.copytree(O.SCOUT, sc, ignore=shutil.ignore_patterns('__pycache__'))
        with open(os.path.join(sc, 'a01_onset_v2.py'), 'a') as f:
            f.write('\n# TEST2 L-T19: one line more, so the sha16 is not the pinned one\n')
        cz = os.path.join(td, 'c22'); shutil.copytree(LC.C22, cz, ignore=shutil.ignore_patterns('__pycache__'))
        with open(os.path.join(cz, 'cusum', 'trigger.py'), 'a') as f:
            f.write('\n# TEST2 L-T19: one line more, so the sha16 is not the pinned one\n')
        base = dict(coins=['X'], start_us=T0, w_us={'trade': 250_000, 'liq': 250_000}, c22=LC.C22, live=True, a1_roster=rd,
                    scout_alarms=O.SCOUT, a02=list(O.A02_SETTINGS))
        card, main = [s for s in O.A02_SETTINGS if s[0] == 'card_G3_Q15'][0], [s for s in O.A02_SETTINGS if s[0] == 'main_G2_Q30'][0]
        gaps = (('C0 off', {'c22': None}), ('A02 one setting', {'a02': [card]}),
                ('A02 changed', {'a02': [(card[0], card[1], card[2], 30), main]}),
                ('SCOUT pin wrong', {'scout_alarms': sc}), ('c22 pin wrong', {'c22': cz}))
        for name, ch in (('control', {}),) + gaps:
            cfg = dict(base); cfg.update(ch); cfg = {k: v for k, v in cfg.items() if v is not None}
            try:
                e = make(cfg)
            except (Exception, SystemExit) as x:
                res.append((name, True, '%s: %s' % (type(x).__name__, str(x)[:70]), 0)); continue
            n = 0
            if name == 'control':
                P.deliver(e, {'trade': tr, 'liq': lq}, T0, T1, tick_us=P.US)
                n = sum(1 for v in e.values() if v['code'] == 'PRICE')
            res.append((name, False, 'started', n))
    ctl = res[0]; refused = [r for r in res[1:] if r[1]]; started = [r[0] for r in res[1:] if not r[1]]
    ok = (not ctl[1]) and ctl[3] >= 190 and len(refused) == len(res) - 1
    return ok, 'control %s (PRICE %d); gaps refused %d of %d%s' % (
        'REFUSED ' + ctl[2] if ctl[1] else 'started', ctl[3], len(refused), len(res) - 1,
        '; STARTED: ' + ', '.join(started) if started else '')


if __name__ == '__main__':
    if not LC.c22_ok():
        print('L-T19 SKIP no c22 at %s (set LIVELAYER_C22)' % LC.C22); sys.exit(2)
    ok = LC.run('L-T19', check, ['require_ignored'])
    sys.exit(0 if ok else 1)
