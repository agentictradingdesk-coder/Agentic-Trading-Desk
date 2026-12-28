#!/usr/bin/env python3
"""test_live_trim_v1.py (UI2 V2.47, UI seat, 27 Nov 2026): the nightly trim of ui2_live_hist/_old and of the Live cache (u2_readers/live_trim.py)
and the keeper's daily call (u2_livehist.trim_once), on planted folders only, seconds.
T1 _old days 7 or more days old go, 6 and 2 stay; T2 an _old day with a note in it stays (SKIP_UNKNOWN); T3 a sealed cache day: kinds with a
sealed store are deleted, ml.bin and a kind without a sealed store move to _kept/<D>, the day folder is gone; T4 no sealed day: untouched;
T5 days under 7 and today untouched; T6 PRICE without index.json: px moves, never deleted; T7 keep_days below 2 is raised to 2 (today and yesterday stay, the day before goes); T8 a _kept clash
leaves the day and its file in place; T9 the trim runs only in the keeper of the settings file's own Live cache, with a whole number;
T10 a linked day or kind is never followed; T11 the keeper writes 'trim off' when the setting is absent and trims when it is the live cache.
USE: python3 -B test_live_trim_v1.py <home>     exit 0 = all PASS"""
import json, os, shutil, sys, tempfile
HOME = sys.argv[1]
sys.path.insert(0, os.path.join(HOME, 'code'))
import u2_readers.live_trim as T
RES = []
def check(n, ok, info=''):
    RES.append(bool(ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', n, ' ' + str(info) if not ok else ''))
def put(p, n=10):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b'x' * n)
W = tempfile.mkdtemp(prefix='trim_v1_')
TODAY = '20261127'
HI = os.path.join(W, 'hist'); C = os.path.join(W, 'cache'); S = os.path.join(W, 'sealed')
for d in ('20261101', '20261120', '20261121', '20261125'):
    put(os.path.join(HI, '_old', 'day=' + d, 'coin', 'BTC.bin'), 100); put(os.path.join(HI, '_old', 'day=' + d, 'coin', 'codes.tsv'))
    put(os.path.join(HI, '_old', 'day=' + d, 'inputs', 'state.json'))
put(os.path.join(HI, '_old', 'day=20261102', 'coin', 'BTC.bin'), 50); put(os.path.join(HI, '_old', 'day=20261102', 'REVIEW_note.md'))
got = T.trim_hist_old(HI, TODAY, 7)
left = sorted(os.listdir(os.path.join(HI, '_old')))
check('T1 _old: 7 or more days old go, 6 and 2 stay', ('20261101', 120, 'DELETED') in got and ('20261120', 120, 'DELETED') in got and left == ['day=20261102', 'day=20261121', 'day=20261125'], (got, left))
check('T2 a day holding a note stays', ('20261102', 0, 'SKIP_UNKNOWN') in got and os.path.isfile(os.path.join(HI, '_old', 'day=20261102', 'REVIEW_note.md')))
# cache: 20261110 sealed full; 20261111 no sealed; 20261112 sealed without index.json and without FLOW_LIVE; 20261121 too young; 20261127 today
for d in ('20261110', '20261111', '20261112', '20261121', '20261127'):
    for k in ('px', 'a1', 'a1band', 'flow', 'ind'):
        put(os.path.join(C, d, k, 'BTC.bin'), 1000)
    put(os.path.join(C, d, 'ml.bin'), 7)
put(os.path.join(C, '20261110', 'odd.txt'), 3)
for st in ('A1', 'BAND_LIVE', 'FLOW_LIVE', 'IND_LIVE'):
    put(os.path.join(S, 'day=20261110', st, 'x.lz4'))
put(os.path.join(S, 'day=20261110', 'PRICE', 'index.json'))
for st in ('A1', 'IND_LIVE', 'PRICE'):
    put(os.path.join(S, 'day=20261112', st, 'x.lz4'))
for d in ('20261121', '20261127'):
    put(os.path.join(S, 'day=' + d, 'PRICE', 'index.json'))
got = {x[0]: x for x in T.trim_cache(C, S, TODAY, 7)}
k10 = sorted(os.listdir(os.path.join(C, '_kept', '20261110'))) if os.path.isdir(os.path.join(C, '_kept', '20261110')) else []
check('T3 sealed day: sealed kinds deleted, ml.bin and unknown kept, day gone', got.get('20261110') == ('20261110', 5000, ['ml.bin', 'odd.txt'], 'TRIMMED')
      and not os.path.exists(os.path.join(C, '20261110')) and k10 == ['ml.bin', 'odd.txt'], (got.get('20261110'), k10))
check('T4 no sealed day: untouched', got.get('20261111') == ('20261111', 0, [], 'NO_SEALED') and sorted(os.listdir(os.path.join(C, '20261111'))) == ['a1', 'a1band', 'flow', 'ind', 'ml.bin', 'px'])
check('T5 under 7 days and today untouched', '20261121' not in got and '20261127' not in got and len(os.listdir(os.path.join(C, '20261121'))) == 6 and len(os.listdir(os.path.join(C, '20261127'))) == 6)
k12 = sorted(os.listdir(os.path.join(C, '_kept', '20261112')))
check('T6 no index.json or no store: moved, never deleted', got.get('20261112', (0, 0))[1] == 2000 and k12 == ['a1band', 'flow', 'ml.bin', 'px']
      and os.path.getsize(os.path.join(C, '_kept', '20261112', 'px', 'BTC.bin')) == 1000, (got.get('20261112'), k12))
put(os.path.join(S, 'day=20261126', 'PRICE', 'index.json')); put(os.path.join(C, '20261126', 'px', 'BTC.bin')); put(os.path.join(HI, '_old', 'day=20261126', 'coin', 'BTC.bin'))
T.trim_cache(C, S, TODAY, 0); T.trim_hist_old(HI, TODAY, 1)
check('T7 keep below 2 raised to 2: yesterday stays', os.path.isfile(os.path.join(C, '20261126', 'px', 'BTC.bin')) and os.path.isdir(os.path.join(HI, '_old', 'day=20261126')) and not os.path.isdir(os.path.join(HI, '_old', 'day=20261125')))
put(os.path.join(C, '20261111', 'ml.bin'), 7); put(os.path.join(S, 'day=20261111', 'PRICE', 'index.json')); put(os.path.join(C, '_kept', '20261111', 'ml.bin'), 99)
got = {x[0]: x for x in T.trim_cache(C, S, TODAY, 7)}
check('T8 a _kept clash leaves the day and its file', got.get('20261111', ('',) * 4)[3] == 'KEPT_CLASH' and os.path.getsize(os.path.join(C, '20261111', 'ml.bin')) == 7
      and os.path.getsize(os.path.join(C, '_kept', '20261111', 'ml.bin')) == 99, got.get('20261111'))
sf = os.path.join(W, 'settings.json'); json.dump({'paths': {'U2_LIVE_CACHE': C}}, open(sf, 'w'))
r = [T.live_keeper_only({})[0], T.live_keeper_only({'U2_TRIM_KEEP_DAYS': '7', 'U2_SETTINGS_FILE': sf, 'U2_LIVE_CACHE': C})[0],
     T.live_keeper_only({'U2_TRIM_KEEP_DAYS': '7', 'U2_SETTINGS_FILE': sf, 'U2_LIVE_CACHE': os.path.join(W, 'clone')})[0],
     T.live_keeper_only({'U2_TRIM_KEEP_DAYS': 'seven', 'U2_SETTINGS_FILE': sf, 'U2_LIVE_CACHE': C})[0],
     T.live_keeper_only({'U2_TRIM_KEEP_DAYS': '1', 'U2_SETTINGS_FILE': sf, 'U2_LIVE_CACHE': C})[0]]
check('T9 only the live cache, only a whole number', r == [None, 7, None, None, 2], r)
OUT = os.path.join(W, 'outside'); put(os.path.join(OUT, 'px', 'BTC.bin'), 5); put(os.path.join(OUT, 'keep.bin'), 5)
os.symlink(OUT, os.path.join(C, '20261103')); put(os.path.join(S, 'day=20261103', 'PRICE', 'index.json'))
os.makedirs(os.path.join(C, '20261104')); os.symlink(os.path.join(OUT, 'px'), os.path.join(C, '20261104', 'px')); put(os.path.join(S, 'day=20261104', 'PRICE', 'index.json'))
os.symlink(OUT, os.path.join(HI, '_old', 'day=20261105'))
T.trim_cache(C, S, TODAY, 7); T.trim_hist_old(HI, TODAY, 7)
check('T10 links never followed', os.path.isfile(os.path.join(OUT, 'px', 'BTC.bin')) and os.path.isfile(os.path.join(OUT, 'keep.bin')) and os.path.islink(os.path.join(C, '20261103'))
      and os.path.islink(os.path.join(C, '_kept', '20261104', 'px')))
import u2_livehist as K
D = os.path.join(W, 'keeperdir'); os.makedirs(D)
saved = {k: os.environ.get(k) for k in ('U2_TRIM_KEEP_DAYS', 'U2_SETTINGS_FILE', 'U2_LIVE_CACHE', 'U2_LAB_DAYS_LIVE')}
for k in saved:
    os.environ.pop(k, None)
K.trim_once(D, HI, TODAY)
os.environ.update(U2_TRIM_KEEP_DAYS='7', U2_SETTINGS_FILE=sf, U2_LIVE_CACHE=C, U2_LAB_DAYS_LIVE=S)
put(os.path.join(HI, '_old', 'day=20261119', 'coin', 'BTC.bin'), 100)
K.trim_once(D, HI, TODAY)
for k, v in saved.items():
    os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
log = open(os.path.join(D, 'hist_moves.log')).read().splitlines()
check('T11 the keeper: off without the setting, trims the live cache with it', len(log) == 3 and 'trim off: U2_TRIM_KEEP_DAYS not set' in log[0]
      and 'day=20261119 DELETED' in log[1] and 'trim cache keep 7 days' in log[2] and not os.path.exists(os.path.join(HI, '_old', 'day=20261119')), log)
shutil.rmtree(W, ignore_errors=True)
print('LIVE TRIM %s %d of %d' % ('PASS' if all(RES) else 'FAIL', sum(RES), len(RES)))
sys.exit(0 if all(RES) else 3)
