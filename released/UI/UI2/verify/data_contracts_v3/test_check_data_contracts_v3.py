#!/usr/bin/env python3
"""test_check_data_contracts_v3.py (UI2 V2.31, UI seat, 1 Nov 2026; v2's T1-T10 + T11 wait_for; v1, v2 in team/UI/proposals/data_contracts_v1): the contract checker on planted stores.
USE: python3 -B test_check_data_contracts_v3.py <tools/check_data_contracts_v3.py> <scratch folder>     exit 0 = every test PASS
T1 a good day store passes (days, files, receipt with its sha16, json equals and required paths through '*')
T2 each planted fault fails on its own line: a missing key in one coin, a receipt sha16 that is not the file's, a wrong version, a day
   too old, a missing day file; an expected key WARNs and does not fail
T3 a lab-format store: FORMAT.json, every part has its index, the parts the UI reads, index keys; a part without index fails
T4 a jsonl tail and a state file: required paths, age by its utc and by its mtime; a stale one fails
T5 files: count and age; a contract without owner is refused (exit 2); roots come from the settings file by the setting name
T6 freshness in hours: the day due at its end + due_hours; missing = late (FAIL, or WARN when the contract says); before it is due no word
T7 a gap: an older due day missing in the window FAILs even when the newest is there
T8 against the receipt: the coin count and the status; a marker file in a named root (missing = WARN)
T9 same files: equal bytes pass, a recorded pair passes, any other difference FAILs; a relative setting is read from UI2's home
T10 tsv: the exact header, whole rows, a unique column; an inactive store says so and checks nothing
T11 wait_for: a missing day whose upstream marker is missing is a WARN naming it; once the marker exists, a FAIL"""
import hashlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import contextlib

CHK, WORK = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location('chk', CHK)
assert spec is not None and spec.loader is not None
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
os.makedirs(WORK, exist_ok=True)
res = []
NOW = 1793491200.0          # 2026-11-01T00:00:00Z


def run(args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = C.main(args)
    return rc, out.getvalue()


def t(name, cond, why=''):
    res.append(('PASS' if cond else 'FAIL', name, why))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def day_store(root, days, coins=('BTC', 'ETH'), drop=None, bad_sha=False, version='v3'):
    for d in days:
        f = os.path.join(root, 'day=%s' % d); os.makedirs(f, exist_ok=True)
        data = {'day': d, 'version': version, 'market': {'RET': {'value': 0.1}}, 'coins': {c: {'RET': None, 'derived': {'PATH': [1]}} for c in coins}}
        if drop:
            del data['coins'][drop]['derived']['PATH']
        p = os.path.join(f, 'X_%s.json' % d); json.dump(data, open(p, 'w'))
        json.dump({'status': 'COMPLETE', 'version': version, 'day': d, 'sha': '0' * 16 if bad_sha else sha(p)}, open(os.path.join(f, 'R_%s.json' % d), 'w'))


CON = {'store': 's', 'owner': 'O', 'setting': 'U2_S', 'days': {'pattern': 'day=<D>', 'ignore': ['.aside_'], 'due_hours': 3, 'no_gaps_days': 1, 'check_last': 2},
       'day_files': ['X_<D>.json', 'R_<D>.json'],
       'receipt': {'file': 'R_<D>.json', 'status_in': ['COMPLETE'], 'equals': {'version': 'v3', 'day': '<D>'}, 'sha16_key': 'sha', 'sha16_of': 'X_<D>.json'},
       'json': [{'file': 'X_<D>.json', 'equals': {'day': '<D>'}, 'require': ['market.RET', 'coins.*.RET', 'coins.*.derived.PATH'], 'expect': ['coins.*.derived.LADDER']}]}


def contract(dirname, c):
    p = os.path.join(dirname, 'c.json'); json.dump(c, open(p, 'w')); return p


base = tempfile.mkdtemp(prefix='t_dc_', dir=WORK)
good = os.path.join(base, 'good'); day_store(good, ['20261030', '20261031'])
rc, out = run([contract(base, CON), '--root', 's=' + good, '--now', str(NOW)])
t('T1 a good store passes (an expected key only WARNs)', rc == 0 and not any(l.startswith('FAIL') for l in out.splitlines()) and 'WARN' in out and 'CONTRACTS OK' in out, out[-400:])

cases = {'one coin lacks a key': dict(drop='ETH'), 'receipt sha16 is not the file': dict(bad_sha=True), 'wrong version': dict(version='v2')}
for name, kw in cases.items():
    r = os.path.join(base, name.replace(' ', '_')); day_store(r, ['20261030', '20261031'], **kw)
    rc, out = run([contract(base, CON), '--root', 's=' + r, '--now', str(NOW)])
    t('T2 %s fails' % name, rc == 1 and 'CONTRACTS FAIL' in out, out[-300:])
rc, out = run([contract(base, CON), '--root', 's=' + good, '--now', str(NOW + 5 * 86400)])
t('T2 a newest day too old fails', rc == 1 and 'missing: due at' in out, out[-200:])
os.rename(os.path.join(good, 'day=20261031', 'X_20261031.json'), os.path.join(good, 'day=20261031', 'X_20261031.json.moved'))
rc, out = run([contract(base, CON), '--root', 's=' + good, '--now', str(NOW)])
t('T2 a missing day file fails', rc == 1 and 'missing' in out, out[-200:])

lab = os.path.join(base, 'lab'); os.makedirs(os.path.join(lab, 'day=20261031', 'PRICE')); os.makedirs(os.path.join(lab, 'day=20261031', 'A1'))
json.dump({'edition': 3, 'store': 'lab_days'}, open(os.path.join(lab, 'FORMAT.json'), 'w'))
for p in ('PRICE', 'A1'):
    json.dump({'coins': ['BTC'], 'part': p}, open(os.path.join(lab, 'day=20261031', p, 'index.json'), 'w'))
LC = {'store': 'lab', 'owner': 'L', 'days': {'pattern': 'day=<D>', 'check_last': 1, 'due_hours': 3},
      'parts': {'format_file': 'FORMAT.json', 'format_equals': {'edition': 3}, 'index': 'index.json', 'index_require': ['coins', 'part'], 'must_have': ['PRICE']}}
os.makedirs(os.path.join(lab, 'day=20261031', 'A1.aside_redo_r2'))
LC['parts']['ignore'] = ['.aside']
rc, out = run([contract(base, LC), '--root', 'lab=' + lab, '--now', str(NOW + 86400)])
t('T3 a good lab-format store passes (a part set aside is not a part)', rc == 0, out[-300:])
os.makedirs(os.path.join(lab, 'day=20261031', 'B2'))
rc, out = run([contract(base, LC), '--root', 'lab=' + lab, '--now', str(NOW + 86400)])
t('T3 a part without its index fails', rc == 1 and any(l.startswith('FAIL') and "without it: ['B2']" in l for l in out.splitlines()), out[-300:])
LC2 = dict(LC, parts=dict(LC['parts'], must_have=['PRICE', 'METRICS'], format_equals={'edition': 4}))
rc, out = run([contract(base, LC2), '--root', 'lab=' + lab, '--now', str(NOW + 86400)])
t('T3 a missing part and a wrong format fail', rc == 1 and "missing ['METRICS']" in out and 'edition = 3, not 4' in out, out[-400:])

st = os.path.join(base, 'state'); os.makedirs(os.path.join(st, 'health'))
with open(os.path.join(st, 'health', 'health_2026-10-31.jsonl'), 'w') as f:
    f.write(json.dumps({'utc': '2026-10-31T23:59:00Z', 'streams': {'a': {'lag_ms': 1}}}) + '\n')
json.dump({'live': [], 'more': []}, open(os.path.join(st, 'now.json'), 'w')); os.utime(os.path.join(st, 'now.json'), (NOW - 10, NOW - 10))
SC = {'store': 'st', 'owner': 'L', 'jsonl_tail': [{'glob': 'health/health_*.jsonl', 'utc_key': 'utc', 'max_age_s': 300, 'require': ['utc', 'streams.*.lag_ms']}],
      'json_now': [{'file': 'now.json', 'max_age_s': 180, 'require': ['live', 'more']}]}
rc, out = run([contract(base, SC), '--root', 'st=' + st, '--now', str(NOW)])
t('T4 a fresh jsonl tail and state file pass', rc == 0, out[-300:])
rc, out = run([contract(base, SC), '--root', 'st=' + st, '--now', str(NOW + 600)])
t('T4 stale ones fail (by utc and by mtime)', rc == 1 and sum(1 for l in out.splitlines() if l.startswith('FAIL') and 'older than' in l) == 2, out[-300:])
SC2 = dict(SC, jsonl_tail=[dict(SC['jsonl_tail'][0], require=['utc', 'streams.*.shed'])])
rc, out = run([contract(base, SC2), '--root', 'st=' + st, '--now', str(NOW)])
t('T4 a key missing inside every stream fails', rc == 1 and 'streams.*.shed missing' in out, out[-300:])

fl = os.path.join(base, 'files'); os.makedirs(fl); open(os.path.join(fl, 'ck_A.pkl'), 'w').write('x'); os.utime(os.path.join(fl, 'ck_A.pkl'), (NOW - 30, NOW - 30))
FC = {'store': 'f', 'owner': 'L', 'setting': 'U2_F', 'files': [{'glob': 'ck_*.pkl', 'min_count': 1, 'max_age_s': 180}, {'glob': 'tx_*.bin', 'min_count': 1}]}
settings = os.path.join(base, 'settings.json'); json.dump({'paths': {'U2_F': fl}}, open(settings, 'w'))
rc, out = run([contract(base, FC), '--settings', settings, '--now', str(NOW)])
t('T5 files by count and age; the root from the settings by its setting', rc == 1 and 'tx_*.bin: 0 files' in out and any(l.startswith('PASS') and 'ck_*.pkl' in l for l in out.splitlines()), out[-300:])
rc, out = run([contract(base, {'store': 'x'}), '--now', str(NOW)])
t('T5 a contract without an owner is refused', rc == 2 and 'REFUSED' in out, out)


# T6/T7: NOW = 1 Nov 00:00Z; with due_hours 3 the newest due day is 30 Oct until 1 Nov 03:00Z, then 31 Oct
fr = os.path.join(base, 'fresh'); day_store(fr, ['20261029', '20261030'])
FC6 = dict(CON, days=dict(CON['days'], no_gaps_days=2))
rc, out = run([contract(base, FC6), '--root', 's=' + fr, '--now', str(NOW + 2 * 3600)])
t('T6 31 Oct not yet due at 02:00Z: no word', rc == 0 and 'newest due day 20261030 present' in out, out[-300:])
rc, out = run([contract(base, FC6), '--root', 's=' + fr, '--now', str(NOW + 4 * 3600)])
t('T6 31 Oct missing at 04:00Z: late FAIL', rc == 1 and any(l.startswith('FAIL') and 'day 20261031' in l for l in out.splitlines()), out[-300:])
rc, out = run([contract(base, dict(FC6, days=dict(FC6['days'], late='WARN'))), '--root', 's=' + fr, '--now', str(NOW + 4 * 3600)])
t('T6 late as WARN when the contract says', rc == 0 and any(l.startswith('WARN') and 'day 20261031' in l for l in out.splitlines()), out[-300:])
gp = os.path.join(base, 'gap'); day_store(gp, ['20261028', '20261030'])
rc, out = run([contract(base, FC6), '--root', 's=' + gp, '--now', str(NOW + 2 * 3600)])
t('T7 a missing older day is a gap: FAIL', rc == 1 and "missing ['20261029']" in out, out[-300:])
# T8
rp = os.path.join(base, 'rcpt'); day_store(rp, ['20261030'])
rf = os.path.join(rp, 'day=20261030', 'R_20261030.json'); r = json.load(open(rf)); r['coins'] = 2; json.dump(r, open(rf, 'w'))
mkd = os.path.join(base, 'built'); os.makedirs(mkd); open(os.path.join(mkd, 'BUILT_20261030.ok'), 'w').write('ok')
C8 = dict(CON, days=dict(CON['days'], no_gaps_days=1, check_last=1), roots={'built': {}}, marker={'root': 'built', 'file': 'BUILT_<D>.ok'},
          json=[dict(CON['json'][0], count_receipt=[['coins', 'coins']], equals_receipt=[['version', 'version']])])
rc, out = run([contract(base, C8), '--root', 's=' + rp, '--root', 's.built=' + mkd, '--now', str(NOW)])
t('T8 count and field against the receipt, marker present: pass', rc == 0 and 'against its receipt' in out and 'marker BUILT_20261030.ok' in out, out[-400:])
r['coins'] = 3; json.dump(r, open(rf, 'w'))
rc, out = run([contract(base, C8), '--root', 's=' + rp, '--root', 's.built=' + mkd, '--now', str(NOW)])
t('T8 a coin count unlike the receipt FAILs', rc == 1 and 'the receipt says coins 3' in out, out[-300:])
r['coins'] = 2; json.dump(r, open(rf, 'w')); os.rename(os.path.join(mkd, 'BUILT_20261030.ok'), os.path.join(mkd, 'x.moved'))
rc, out = run([contract(base, C8), '--root', 's=' + rp, '--root', 's.built=' + mkd, '--now', str(NOW)])
t('T8 a missing marker WARNs', rc == 0 and any(l.startswith('WARN') and 'marker' in l for l in out.splitlines()), out[-300:])
# T9
ha = os.path.join(base, 'home', 'tree', 'code'); hb = os.path.join(base, 'live', 'code'); os.makedirs(ha); os.makedirs(hb)
for d0 in (ha, hb):
    open(os.path.join(d0, 'k.py'), 'w').write('class K: pass\n')
open(os.path.join(ha, 'p.py'), 'w').write('A = 1\n'); open(os.path.join(hb, 'p.py'), 'w').write('A = 2\n')
pa = hashlib.sha256(b'A = 1\n').hexdigest()[:16]; pb = hashlib.sha256(b'A = 2\n').hexdigest()[:16]
os.makedirs(os.path.join(base, 'home', 'settings'))
st9 = os.path.join(base, 'home', 'settings', 'ui2_settings.json'); json.dump({'paths': {'U2_LIVE_CODE': 'tree/code'}}, open(st9, 'w'))
C9 = {'store': 'll', 'owner': 'L', 'roots': {'ui': {'setting': 'U2_LIVE_CODE'}, 'live': {'default': hb}},
      'same_files': [{'a': 'ui', 'b': 'live', 'files': ['k.py', 'p.py'], 'known_pairs': {'p.py': [pa, pb]}}]}
os.makedirs(os.path.join(base, 'llroot'))
rc, out = run([contract(base, C9), '--settings', st9, '--root', 'll=' + os.path.join(base, 'llroot'), '--now', str(NOW)])
t('T9 equal bytes and a recorded pair pass; the relative setting read from the home', rc == 0 and out.count('same file') == 2, out[-300:])
open(os.path.join(hb, 'k.py'), 'w').write('class K:\n    x = 1\n')
rc, out = run([contract(base, C9), '--settings', st9, '--root', 'll=' + os.path.join(base, 'llroot'), '--now', str(NOW)])
t('T9 a changed class file FAILs', rc == 1 and any(l.startswith('FAIL') and 'k.py' in l for l in out.splitlines()), out[-300:])

# T10
tv = os.path.join(base, 'tsv'); os.makedirs(tv)
open(os.path.join(tv, 'c.tsv'), 'w').write('id\tnet\na\t1\nb\t2\n')
C10 = {'store': 'tv', 'owner': 'L', 'tsv': [{'file': 'c.tsv', 'header': ['id', 'net'], 'unique': 'id'}]}
rc, out = run([contract(base, C10), '--root', 'tv=' + tv, '--now', str(NOW)])
t('T10 a good tsv passes', rc == 0 and 'c.tsv (2 rows)' in out, out[-300:])
open(os.path.join(tv, 'c.tsv'), 'w').write('id\tnet\na\t1\na\t2\nb\n')
rc, out = run([contract(base, C10), '--root', 'tv=' + tv, '--now', str(NOW)])
t('T10 a repeated id and a torn row FAIL', rc == 1 and '1 repeated id' in out and 'another number of cells' in out, out[-300:])
rc, out = run([contract(base, dict(C10, tsv=[{'file': 'c.tsv', 'header': ['id', 'net_usd']}])), '--root', 'tv=' + tv, '--now', str(NOW)])
t('T10 another header FAILs', rc == 1 and 'first difference at 1' in out, out[-300:])
rc, out = run([contract(base, dict(C10, active=False, active_note='ships later')), '--now', str(NOW)])
t('T10 an inactive store says so and passes', rc == 0 and 'not active yet: ships later' in out, out[-300:])

# T11
up = os.path.join(base, 'up'); os.makedirs(up)
W11 = dict(CON, roots={'built': {}}, days=dict(CON['days'], no_gaps_days=2, wait_for={'root': 'built', 'file': 'BUILT_<D>.ok'}))
rc, out = run([contract(base, W11), '--root', 's=' + fr, '--root', 's.built=' + up, '--now', str(NOW + 4 * 3600)])
t('T11 the upstream marker missing: a WARN that names it', rc == 0 and any(l.startswith('WARN') and 'held upstream: BUILT_20261031.ok' in l for l in out.splitlines()), out[-300:])
open(os.path.join(up, 'BUILT_20261031.ok'), 'w').write('ok')
rc, out = run([contract(base, W11), '--root', 's=' + fr, '--root', 's.built=' + up, '--now', str(NOW + 4 * 3600)])
t('T11 the upstream marker there: the missing day FAILs', rc == 1 and any(l.startswith('FAIL') and 'day 20261031' in l for l in out.splitlines()), out[-300:])
rc, out = run([contract(base, dict(W11, days=dict(W11['days'], no_gaps_days=3))), '--root', 's=' + gp, '--root', 's.built=' + up, '--now', str(NOW + 2 * 3600)])
t('T11 an older gap held upstream WARNs', rc == 0 and any(l.startswith('WARN') and 'older days held upstream' in l for l in out.splitlines()), out[-300:])

for w, n, why in res:
    print('%s %s%s' % (w, n, '' if w == 'PASS' else ' | ' + why.replace('\n', ' / ')))
ok = all(w == 'PASS' for w, _, _ in res)
print('TESTS %d of %d PASS' % (sum(1 for w, _, _ in res if w == 'PASS'), len(res)))
sys.exit(0 if ok else 1)
