"""test_a02n_v5.py (LIVE4, 26 Nov 2026): the A02N setting of livelayer_v1_alarms_v5, on REAL live inputs (lab_days_live A1.S01/S02 of
BTC ETH SOL HYPE ZEC, two days each; the sealed live column j+1 is research column j, so arrays move one step back).
N1 the old settings: v5's A01, card_G3_Q15 and main_G2_Q30 fires = v4's, row for row (the addition changes nothing else).
N2 the new setting: v5's a02n_G1_Q30 fires = the research N0 of a02_redesign_fires_v6.coin_fires on the same arrays (coin, step, side).
N3 restart: a v4 state taken in the middle of day D loads into v5; the run goes on; v5 then fires a02n only for episodes that start after
   the load, and the old settings' fires after the load equal v4's.
N4 the live set: v5 require('live') passes with the three settings (engine v17 LIVE_ALARMS).
usage: python3 -B tests/ll/test_a02n_v5.py [D ...]   (default 20261115 20261124)"""
import os, sys, datetime, importlib.util
import numpy as np
HOME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(HOME, 'code'))
sys.path.insert(0, os.path.join(HOME, 'tree', 'team', 'LAB3', 'code')); sys.path.insert(0, '${HOME_DIR}/volat_lab/ONE_PLACE/code')   # lab3: this home's copy (units forbid the dev tree); the research function a02_redesign_fires_v6 from ONE_PLACE/code (test only)
import lab3.days as LD
A4 = importlib.import_module('livelayer_v1_alarms_v4'); A5 = importlib.import_module('livelayer_v1_alarms_v5')
import a02_redesign_fires_v6 as V6
C5 = ['BTC', 'ETH', 'SOL', 'HYPE', 'ZEC']; lv = LD.Days('${HOME_DIR}/volat_store/lab_days_live', 'live'); fails = []
US = 1_000_000


def arrays(D):
    d0 = datetime.datetime.strptime(D, '%Y%m%d'); days = [(d0 + datetime.timedelta(days=k)).strftime('%Y%m%d') for k in (-1, 0, 1)]
    out = {}
    for code in ('A1.S01', 'A1.S02'):
        a = [np.asarray(lv.read(code, 'v', [d], C5)[0], float) for d in days]
        x = np.concatenate(a, axis=1); out[code] = np.concatenate([x[:, 1:], np.full((len(C5), 1), np.nan)], axis=1)
    t0 = int(d0.replace(tzinfo=datetime.timezone.utc).timestamp()); return out, t0 - 86400, 17280, 2 * 17280


def run(M, X, g0, n, load_at=None, state=None):
    m = M.AlarmModule(dict(coins=C5, start_us=g0 * US - 5 * US, metrics=False))
    for j in range(n):
        if load_at is not None and j == load_at: m.load(state)
        k = g0 // 5 + j + 1; tk = k * 5 * US
        for i, c in enumerate(C5):
            s1, s2 = X['A1.S01'][i, j], X['A1.S02'][i, j]; st = not (np.isfinite(s1) and np.isfinite(s2))
            m.on_a1(c, k, tk, None if np.isnan(s1) else s1, None if np.isnan(s2) else s2, st, tk, tk, 1)
    return m


key = lambda f: (f['alarm'], f['setting'], f['coin'], f['as_of_us'] // US, f['side'])
for D in (sys.argv[1:] or ['20261115', '20261124']):
    X, g0, kd, kn = arrays(D)
    m4 = run(A4, X, g0, kn); m5 = run(A5, X, g0, kn)
    f4 = {key(f) for f in m4.fires() if f['as_of_us'] // US >= g0 + 86400}; f5 = [f for f in m5.fires() if f['as_of_us'] // US >= g0 + 86400]
    old5 = {key(f) for f in f5 if f['setting'] != 'a02n_G1_Q30'}
    ok1 = f4 == old5; print('N1', D, 'v4 fires', len(f4), 'v5 old settings', len(old5), 'PASS' if ok1 else 'FAIL'); ok1 or fails.append('N1 ' + D)
    n5 = {(f['coin'], f['as_of_us'] // US, f['side']) for f in f5 if f['setting'] == 'a02n_G1_Q30'}
    rn = set()
    for i, c in enumerate(C5):
        for r in V6.coin_fires(m5.A01, m5.A02, X['A1.S01'][i], X['A1.S02'][i], np.zeros(0, np.int64), np.zeros(0), kd, kn, g0 + 86400):
            if r["candidate"] == "N0": rn.add((c, r["t"] + 5, r["side"]))          # this harness numbers step j as k = g0/5 + j + 1 (time = the step end), research as t0 + 5 j: +5 s
    ok2 = n5 == rn; print('N2', D, 'live a02n', len(n5), 'research N0', len(rn), 'equal', len(n5 & rn), 'PASS' if ok2 else 'FAIL')
    if not ok2:
        print('   only live', sorted(n5 - rn)[:5], 'only research', sorted(rn - n5)[:5]); fails.append('N2 ' + D)
    mid = kd + 8640; m4a = run(A4, X, g0, mid); st = m4a.state()
    m5b = run(A5, X, g0, kn, load_at=mid, state=st); m4b = run(A4, X, g0, kn)
    after = lambda fs, s: {key(f) for f in fs if f['as_of_us'] // US >= g0 + mid * 5 and (s is None or f['setting'] != s)}
    ok3 = after(m5b.fires(), 'a02n_G1_Q30') == after(m4b.fires(), None)
    print('N3', D, 'v4 state loads into v5; old settings after the load equal', 'PASS' if ok3 else 'FAIL'); ok3 or fails.append('N3 ' + D)
try:
    A5.AlarmModule(dict(coins=C5, start_us=0, metrics=False, require={'A01': ['card'], 'A02': ['card_G3_Q15', 'main_G2_Q30', 'a02n_G1_Q30']})); print('N4 PASS')
except Exception as e:
    print('N4 FAIL', e); fails.append('N4')
print('RESULT', 'ALL PASS' if not fails else 'FAIL %s' % fails); sys.exit(1 if fails else 0)
