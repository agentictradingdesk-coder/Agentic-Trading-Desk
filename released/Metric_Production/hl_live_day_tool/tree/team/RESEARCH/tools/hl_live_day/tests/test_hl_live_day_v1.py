#!/usr/bin/env python3
"""tests of hl_live_day_v1 (QUANT 2026-10-28), written before the first real run. Fakes stand in for the HL modules (no raw file is read);
the last group loads the REAL modules (needs the Mac) and checks the swap on them, then that the research gates are back.
Run: python3 -B tests/test_hl_live_day_v1.py   (exit 0 when every test passes)"""
import argparse, json, os, sys, tempfile, types
from pathlib import Path
HOME = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOME))
import hl_live_day_v1 as L
import numpy as np

RESULTS = []


def check(name, cond, info=''):
    RESULTS.append((name, bool(cond)))
    print('%s %s %s' % ('PASS' if cond else 'FAIL', name, info if not cond else ''))


def raises(fn, exc, text=None):
    try:
        fn()
    except exc as e:
        return text is None or text in str(e)
    except Exception as e:
        print('   (raised %s %s)' % (type(e).__name__, e)); return False
    return False


TMP = Path(tempfile.mkdtemp(prefix='hl_live_test_', dir=os.environ.get('TMPDIR')))


def settings(base):
    base = Path(base)
    for p in ('lab', 'live/days', 'live/cols', 'live/runs', 'test', 'raw', 'hlcols'):
        (base / p).mkdir(parents=True, exist_ok=True)
    (base / 'lab' / 'FORMAT.json').write_text('{"store": "lab_days"}')
    (base / 'GATE.txt').write_text('RUN\n')
    return dict(raw_root=str(base / 'raw'), cols_root=str(base / 'live/cols'), store_root=str(base / 'live/days'), runs_root=str(base / 'live/runs'),
                format_from=str(base / 'lab' / 'FORMAT.json'), test_roots=[str(base / 'test')],
                blocked_roots=[str(base / 'lab'), str(base / 'hlcols'), str(base / 'raw')],
                locked_ranges=[[20260301, 20260531, 'LOCKED']], gate_file=str(base / 'GATE.txt'), streams=['fills', 'positions'],
                producers=list(L.HL_FAMILIES), coins='ROSTER:AUTO', budget_s=60, validation='full', workers=1,
                coins_root=str(base / 'lab'), coins_part='PRICE')


S = settings(TMP / 's1')
B = Path(TMP / 's1')

# ---------- 1. days ----------
check('day ok blind month', L.check_live_day('20261025', S) == '20261025')
check('day ok last before lock', L.check_live_day('20260228', S) == '20260228')
check('day ok first after lock', L.check_live_day('20260601', S) == '20260601')
check('day int accepted', L.check_live_day(20261025, S) == '20261025')
check('day locked first', raises(lambda: L.check_live_day('20260301', S), L.Refused, 'LOCKED'))
check('day locked last', raises(lambda: L.check_live_day('20260531', S), L.Refused, 'LOCKED'))
check('day locked middle', raises(lambda: L.check_live_day('20260415', S), L.Refused, 'LOCKED'))
check('day short refused', raises(lambda: L.check_live_day('2026102', S), L.Refused, 'BAD_DAY'))
check('day not a date refused', raises(lambda: L.check_live_day('20260230', S), L.Refused, 'BAD_DAY'))
check('day letters refused', raises(lambda: L.check_live_day('2026O101', S), L.Refused, 'BAD_DAY'))
check('shift back over month', L.shift_day('20261101', -1) == '20261031')
check('shift forward over year', L.shift_day('20261231', 1) == '20270101')

# ---------- 2. roots ----------
check('root live store', L.check_root(B / 'live/days', S, 'store') == (B / 'live/days').resolve())
check('root inside live runs', L.check_root(B / 'live/runs/run_x/day=1', S, 'runs') == (B / 'live/runs/run_x/day=1').resolve())
check('root inside test root', L.check_root(B / 'test/g1/days', S, 'store') == (B / 'test/g1/days').resolve())
check('root test root itself refused', raises(lambda: L.check_root(B / 'test', S, 'store'), L.Refused, 'NOT_LIVE_ROOT'))
check('root lab refused', raises(lambda: L.check_root(B / 'lab', S, 'store'), L.Refused, 'RESEARCH_STORE'))
check('root inside lab refused', raises(lambda: L.check_root(B / 'lab/day=20261025', S, 'store'), L.Refused, 'RESEARCH_STORE'))
check('root holding lab refused', raises(lambda: L.check_root(B, S, 'store'), L.Refused, 'RESEARCH_STORE'))
check('root research cols refused', raises(lambda: L.check_root(B / 'hlcols/x', S, 'cols'), L.Refused, 'RESEARCH_STORE'))
check('root raw refused as cols', raises(lambda: L.check_root(B / 'raw', S, 'cols'), L.Refused, 'RESEARCH_STORE'))
check('root wrong kind refused', raises(lambda: L.check_root(B / 'live/cols', S, 'store'), L.Refused, 'NOT_LIVE_ROOT'))
check('root sibling refused', raises(lambda: L.check_root(B / 'elsewhere', S, 'store'), L.Refused, 'NOT_LIVE_ROOT'))
os.symlink(B / 'lab', B / 'live/days/link_to_lab')
check('root link into lab refused', raises(lambda: L.check_root(B / 'live/days/link_to_lab', S, 'store'), L.Refused, 'RESEARCH_STORE'))

# ---------- 3. gate file ----------
L.gate_run(S); check('gate RUN passes', True)
(B / 'GATE.txt').write_text('PAUSE\n')
check('gate PAUSE stops', raises(lambda: L.gate_run(S), RuntimeError, 'NO_GATE'))
(B / 'GATE.txt').write_text('RUN\n')
S2 = dict(S, gate_file=str(B / 'nogate.txt'))
check('gate missing stops', raises(lambda: L.gate_run(S2), RuntimeError, 'NO_GATE'))


# ---------- 4. raw status ----------
def make_raw(raw, day, hours=range(24), next0=True):
    for fo in L.RAW_FOLDERS:
        for h in hours:
            p = Path(raw) / fo / day / ('%d.lz4' % h); p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b'x')
        if next0:
            p = Path(raw) / fo / L.shift_day(day, 1) / '0.lz4'; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b'x')


R1 = TMP / 'raw1'; make_raw(R1, '20261025')
check('raw complete', L.raw_status('20261025', R1) == ([], []))
(R1 / 'misc_events_by_block/20261025/5.lz4').unlink()
m, n = L.raw_status('20261025', R1)
check('raw hour missing named', m == ['misc_events_by_block/20261025/5.lz4'] and n == [], m)
(R1 / 'node_fills_by_block/20261026/0.lz4').unlink()
m, n = L.raw_status('20261025', R1)
check('raw next hour 0 missing named', n == ['node_fills_by_block/20261026/0.lz4'], n)


# ---------- 5. columns state ----------
def make_cols(root, day, code='C1', tail=True, streams=('fills', 'positions'), other=None):
    for s in streams:
        p = Path(root) / s / ('day=' + day); p.mkdir(parents=True, exist_ok=True)
        (p / 'manifest.json').write_text(json.dumps(dict(day=other or day, stream=s, code_sha16=code, tail_complete=tail, rows=1, part_sha16='p', hole_hours=[])))


C1 = TMP / 'cols1'
check('cols missing', L.cols_state('20261025', C1, 'C1', ['fills', 'positions']).startswith('MISSING'))
make_cols(C1, '20261025')
check('cols ok', L.cols_state('20261025', C1, 'C1', ['fills', 'positions']) == 'OK')
check('cols stale code', L.cols_state('20261025', C1, 'C2', ['fills', 'positions']).startswith('STALE_CODE'))
make_cols(C1, '20261024', tail=False)
check('cols open tail', L.cols_state('20261024', C1, 'C1', ['fills', 'positions']).startswith('OPEN_TAIL'))
make_cols(C1, '20261023', streams=('fills',))
check('cols one stream missing', L.cols_state('20261023', C1, 'C1', ['fills', 'positions']) == 'MISSING positions')
make_cols(C1, '20261022', other='20261021')
check('cols other day', L.cols_state('20261022', C1, 'C1', ['fills', 'positions']).startswith('OTHER_DAY'))

# ---------- 6. array comparison ----------
check('diff equal with NaN', L.diff_arrays(np.array([[1.0, np.nan]]), np.array([[1.0, np.nan]]))[0])
ok, nbad, mx = L.diff_arrays(np.array([[1.0, 2.0, np.nan]]), np.array([[1.0, 2.5, 3.0]]))
check('diff counts cells and max', (not ok) and nbad == 2 and mx == 0.5, (ok, nbad, mx))
check('diff NaN vs value differs', not L.diff_arrays(np.array([np.nan]), np.array([0.0]))[0])
check('diff ints', L.diff_arrays(np.array([1, 2]), np.array([1, 2]))[0] and not L.diff_arrays(np.array([1, 2]), np.array([1, 3]))[0])
check('diff shape', L.diff_arrays(np.zeros((2, 3)), np.zeros((3, 2))) == (False, -1, None))


# ---------- 7. the swap on fake modules ----------
def fakes(record):
    def orig_read(day, stream, columns=None, coins=None, purpose='research', root='/OUT', from_us=None, to_us=None):
        record.append(('read', day, purpose, root)); return 'TABLE'
    HN = types.SimpleNamespace(RAW_DIR={'fills': 'a', 'positions': 'b', 'ledger': 'b'}, LZ4=sys.executable, read=orig_read,
                               preflight=lambda *a, **k: (_ for _ in ()).throw(ValueError('STORE_REFUSED research preflight')),
                               __file__=__file__)

    def research(*a, **k):
        raise ValueError('STORE_REFUSED research')
    IP = types.SimpleNamespace(check_day=research, check_output=research)
    SP = types.SimpleNamespace(preflight=research)
    D = types.SimpleNamespace(check_day=research, check_output=research, check_release=lambda: dict(status='IDENTITY_CHECKED_NOT_APPROVED'))
    P = types.SimpleNamespace(check=lambda: dict(status='IDENTITY_CHECKED_NOT_APPROVED'))
    return dict(HN=HN, IP=IP, SP=SP, D=D, P=P)


rec = []
M = fakes(rec)
orig = {(k, n): getattr(M[k], n) for k, n in [('HN', 'preflight'), ('HN', 'read'), ('IP', 'check_day'), ('IP', 'check_output'),
                                                 ('D', 'check_day'), ('D', 'check_output'), ('SP', 'preflight'), ('P', 'check'), ('D', 'check_release')]}
with L.live_policy(S, M):
    M['IP'].check_day('20261025'); check('swap IP day blind ok', True)
    M['D'].check_day('20261025'); check('swap D day blind ok', True)
    check('swap IP day locked refused', raises(lambda: M['IP'].check_day('20260401'), L.Refused, 'LOCKED'))
    check('swap D day locked refused', raises(lambda: M['D'].check_day('20260401'), L.Refused, 'LOCKED'))
    t = M['HN'].read('20261025', 'fills', ['px'], ['BTC'], root='/C')
    check('swap read forces purpose live', t == 'TABLE' and rec[-1] == ('read', '20261025', 'live', '/C'), rec[-1:])
    M['HN'].read('20261025', 'fills', purpose='research', root='/C')
    check('swap read live even when research asked', rec[-1][2] == 'live')
    M['HN'].read('20261025', 'fills')
    check('swap read default root = live cols', rec[-1][3] == S['cols_root'])
    check('swap read locked refused', raises(lambda: M['HN'].read('20260401', 'fills', root='/C'), L.Refused, 'LOCKED'))
    check('swap preflight live cols ok', M['HN'].preflight('20261025', 'fills', S['raw_root'], S['cols_root']) is True)
    check('swap preflight research cols refused', raises(lambda: M['HN'].preflight('20261025', 'fills', S['raw_root'], str(B / 'hlcols')), L.Refused, 'RESEARCH_STORE'))
    check('swap preflight bad stream', raises(lambda: M['HN'].preflight('20261025', 'trades', S['raw_root'], S['cols_root']), ValueError, 'BAD_STREAM'))
    check('swap preflight no raw', raises(lambda: M['HN'].preflight('20261025', 'fills', str(B / 'none'), S['cols_root']), L.Refused, 'NO_RAW'))
    (B / 'GATE.txt').write_text('PAUSE\n')
    check('swap preflight gate paused', raises(lambda: M['HN'].preflight('20261025', 'fills', S['raw_root'], S['cols_root']), RuntimeError, 'NO_GATE'))
    (B / 'GATE.txt').write_text('RUN\n')
    M['HN'].LZ4 = '/no/such/lz4'
    check('swap preflight no decoder', raises(lambda: M['HN'].preflight('20261025', 'fills', S['raw_root'], S['cols_root']), ValueError, 'NO_DECODER'))
    M['HN'].LZ4 = sys.executable
    M['IP'].check_output(B / 'live/runs/run1/day=20261025', B / 'live/cols'); check('swap out live runs ok', True)
    check('swap out lab refused', raises(lambda: M['IP'].check_output(B / 'lab/x', None), L.Refused, 'RESEARCH_STORE'))
    check('swap out in cols refused', raises(lambda: M['D'].check_output(B / 'test/c/run', B / 'test/c'), ValueError, 'OUT_IS_STORE'))
    (B / 'live/runs/exists').mkdir()
    check('swap out existing refused', raises(lambda: M['D'].check_output(B / 'live/runs/exists', None), FileExistsError))
    store = B / 'live/days'
    check('swap store no FORMAT refused', raises(lambda: M['SP'].preflight(store, '20261025', {'HLPX': None}), ValueError, 'FORMAT'))
    (store / 'FORMAT.json').write_text('{}')
    check('swap store live ok', M['SP'].preflight(store, '20261025', {'HLPX': None}) == store)
    check('swap store lab refused', raises(lambda: M['SP'].preflight(B / 'lab', '20261025', {'HLPX': None}), L.Refused, 'RESEARCH_STORE'))
    check('swap store not HL refused', raises(lambda: M['SP'].preflight(store, '20261025', {'PRICE': None}), ValueError, 'not an HL'))
    (store / 'day=20261025' / 'X1.HLPX').mkdir(parents=True)
    check('swap store existing part refused', raises(lambda: M['SP'].preflight(store, '20261025', {'HLPX': None}), FileExistsError))
    (store / 'day=20261025' / 'X1.HLPX').rmdir()
    r_ok = M['P'].check()
    check('swap release ok recorded', r_ok.get('status') == 'IDENTITY_CHECKED_NOT_APPROVED' and r_ok.get('live_edition') == 'RELEASE_IDENTITY_OK', r_ok)
check('swap restored after', all(getattr(M[k], n) is f for (k, n), f in orig.items()))
check('research gate back after', raises(lambda: M['IP'].check_day('20261025'), ValueError, 'STORE_REFUSED'))
def drift():
    raise RuntimeError('release None refused (2): lab3/days.py sha16 x, release pins y')
M['P'].check = drift; M['D'].check_release = drift
with L.live_policy(S, M):
    r_p = M['P'].check(); r_d = M['D'].check_release()
check('swap release drift recorded, not a stop (period)', r_p.get('status') == 'LIVE_EDITION_RELEASE_DRIFT' and 'lab3/days.py' in r_p.get('drift', ''), r_p)
check('swap release drift recorded, not a stop (day)', r_d.get('status') == 'LIVE_EDITION_RELEASE_DRIFT', r_d)
check('release gate back after', raises(lambda: M['P'].check(), RuntimeError, 'refused') and raises(lambda: M['D'].check_release(), RuntimeError, 'refused'))
M['P'].check = orig[('P', 'check')]; M['D'].check_release = orig[('D', 'check_release')]
try:
    with L.live_policy(S, M):
        raise KeyError('boom')
except KeyError:
    pass
check('swap restored after an error', all(getattr(M[k], n) is f for (k, n), f in orig.items()))


# ---------- 8. run_day with fake modules ----------
class FakeP:
    def __init__(self, M, store_ok=True):
        self.M = M; self.calls = []; self.store_ok = store_ok

    def check(self):
        raise RuntimeError('release refused: drift')

    def execute(self, o):
        # inside the swap: the live day rule must be in force, and the store preflight too
        self.M['IP'].check_day(o.first); self.M['D'].check_day(o.first)
        self.M['SP'].preflight(o.store_root, o.first, {f: None for f in o.producers})
        self.M['D'].check_output(o.out / ('day=' + o.first), o.cols_root)
        self.calls.append(o)
        rel = self.check()
        o.out.mkdir(parents=True)
        for f in o.producers if self.store_ok else o.producers[:2]:
            p = Path(o.store_root) / ('day=' + o.first) / ('X1.' + f); p.mkdir(parents=True); (p / 'index.json').write_text('{"part": "%s"}' % f)
        return dict(status='COMPLETE_OWNER_BUILD_REVIEW_PENDING', release=rel)


def fake_run_mods(base):
    rec = []
    M = fakes(rec)
    M['HN'].__file__ = str(base / 'hl_node_read.py'); Path(M['HN'].__file__).write_text('# fake reader\n')
    conv = []

    def convert_many(day, streams, raw_root, out_root):
        assert M['IP'].check_day is not None
        M['HN'].preflight(day, streams[0], raw_root, out_root)
        conv.append(day)
        code = L.sha16_file(M['HN'].__file__)
        make_cols(out_root, day, code=code)
        return {s: dict(rows=1, part_sha16='p', hole_hours=[], tail_complete=True, code_sha16=code) for s in streams}
    M['HN'].convert_many = convert_many
    P = FakeP(M); M['P'] = P
    for name in ('IP', 'SP', 'D', 'P'):
        f = base / ('%s.py' % name); f.write_text('# %s\n' % name)
        setattr(M[name], '__file__', str(f)) if name != 'P' else setattr(P, '__file__', str(f))
    return M, conv, P


S3 = settings(TMP / 's3'); B3 = TMP / 's3'
(B3 / 'live/days/FORMAT.json').write_text('{}')
make_raw(S3['raw_root'], '20261025'); make_raw(S3['raw_root'], '20261024')
M3, conv, P3 = fake_run_mods(B3)
r = L.run_day('20261025', S3, mods=M3)
check('run BUILT', r['status'] == 'BUILT' and all(r['parts'].values()), r.get('status'))
check('run converted D-1 and D', conv == ['20261024', '20261025'], conv)
check('run receipt records the release drift', (r.get('release') or {}).get('status') == 'LIVE_EDITION_RELEASE_DRIFT', r.get('release'))
check('release gate back after a run', raises(lambda: P3.check(), RuntimeError, 'refused'))
check('run receipt in store', (B3 / 'live/days/receipts/RECEIPT_HL_LIVE_20261025.json').is_file())
check('run receipt in run folder', (Path(r['run_dir']) / 'LIVE_RECEIPT.json').is_file())
check('run options', P3.calls[0].producers == list(L.HL_FAMILIES) and P3.calls[0].workers == 1 and P3.calls[0].validation == 'full'
      and P3.calls[0].first == P3.calls[0].last == '20261025' and Path(P3.calls[0].store_root) == B3 / 'live/days')
check('run gates back after', raises(lambda: M3['IP'].check_day('20261025'), ValueError, 'STORE_REFUSED'))
r2 = L.run_day('20261025', S3, mods=M3)
check('run again = EXISTS, no build', r2['status'] == 'EXISTS' and len(P3.calls) == 1)
# next day: D-1 columns exist and are current -> only D converted
make_raw(S3['raw_root'], '20261026')
conv.clear(); r3 = L.run_day('20261026', S3, mods=M3)
check('run reuses current D-1 columns', conv == ['20261026'] and r3['converted']['20261025']['was'] == 'OK', conv)
# stale converter code on D-1 -> reconverted
make_cols(S3['cols_root'], '20261026', code='OLD')
make_raw(S3['raw_root'], '20261027')
conv.clear(); L.run_day('20261027', S3, mods=M3)
check('run reconverts stale D-1', conv == ['20261026', '20261027'], conv)
# raw missing -> WAIT, nothing built
(Path(S3['raw_root']) / 'node_fills_by_block/20261028/0.lz4').unlink()
n0 = len(P3.calls)
check('run WAIT on missing next hour 0', raises(lambda: L.run_day('20261027', S3, mods=M3, rebuild=True), L.Wait, 'WAIT'))
check('run WAIT builds nothing', len(P3.calls) == n0)
make_raw(S3['raw_root'], '20261029', hours=range(3), next0=False)
check('run WAIT on missing hours', raises(lambda: L.run_day('20261029', S3, mods=M3), L.Wait, 'hour files missing'))
# locked day
check('run locked refused', raises(lambda: L.run_day('20260401', S3, mods=M3), L.Refused, 'LOCKED'))
# partial store day
dd = B3 / 'live/days/day=20261030'; (dd / 'X1.HLPX').mkdir(parents=True); (dd / 'X1.HLPX/index.json').write_text('{}')
(dd / '.lock_X1.HLPX').write_text('')
make_raw(S3['raw_root'], '20261030')
check('run PARTIAL refused', raises(lambda: L.run_day('20261030', S3, mods=M3), L.Partial, 'PARTIAL'))
r4 = L.run_day('20261030', S3, mods=M3, rebuild=True)
aside = list((B3 / 'live/days_aside').glob('day=20261030_*'))
check('rebuild moves aside, never deletes', r4['status'] == 'BUILT' and len(aside) == 1 and (aside[0] / 'X1.HLPX/index.json').is_file()
      and (aside[0] / '.lock_X1.HLPX').exists() and len(r4['moved_aside']) == 2, r4.get('moved_aside'))
# allow holes: builds with raw missing and says so
make_raw(S3['raw_root'], '20261101', hours=range(20))
r5 = L.run_day('20261101', S3, mods=M3, allow_holes=True)
check('allow holes builds and names them', r5['status'] == 'BUILT' and len(r5['raw_missing']) == 8 and r5['allow_holes'] is True)
# no convert (gate on read-only columns): no conversion, no raw check
conv.clear(); S3b = dict(S3)
r6 = L.run_day('20260210', S3b, mods=M3, cols_root=B3 / 'hlcols', convert=False)
check('no-convert reads given columns, converts nothing', conv == [] and r6['status'] == 'BUILT' and Path(P3.calls[-1].cols_root) == B3 / 'hlcols')
# research store as output refused
conv.clear(); n0 = len(P3.calls)
check('run into lab refused', raises(lambda: L.run_day('20261025', S3, mods=M3, store_root=B3 / 'lab'), L.Refused, 'RESEARCH_STORE'))
check('run into lab converts and builds nothing', conv == [] and len(P3.calls) == n0, conv)
check('run refuses a research store before waiting on raw', raises(lambda: L.run_day('20261120', S3, mods=M3, store_root=B3 / 'lab'), L.Refused, 'RESEARCH_STORE'))
check('run refuses research cols before waiting on raw', raises(lambda: L.run_day('20261120', S3, mods=M3, cols_root=B3 / 'hlcols'), L.Refused, 'RESEARCH_STORE'))
check('run cols into research cols refused', raises(lambda: L.run_day('20261025', S3, mods=M3, cols_root=B3 / 'hlcols', rebuild=True), L.Refused, 'RESEARCH_STORE'))
# incomplete build reported
P3.store_ok = False; make_raw(S3['raw_root'], '20261102')
r7 = L.run_day('20261102', S3, mods=M3)
check('missing parts = INCOMPLETE', r7['status'] == 'INCOMPLETE')
P3.store_ok = True

# ---------- 8b. coins: the dashboard's list from lab_days PRICE, as a roster file ----------
def lab_price(base, day, coins):
    p = Path(base) / 'lab' / ('day=' + day) / 'PRICE'; p.mkdir(parents=True, exist_ok=True); (p / 'index.json').write_text(json.dumps(dict(coins=coins)))


lab_price(B3, '20261025', ['BTC', 'ETH', 'BONK'])
check('lab coins of the day', L.lab_coins('20261025', S3) == (['BTC', 'ETH', 'BONK'], '20261025'))
check('lab coins from the nearest earlier day', L.lab_coins('20261027', S3) == (['BTC', 'ETH', 'BONK'], '20261025'))
check('lab coins none within the window = WAIT', raises(lambda: L.lab_coins('20261105', S3), L.Wait, 'no PRICE coin list'))
sel, rdir = L.write_roster(TMP / 'rost', '20261025', ['BTC', 'ETH', 'BONK'])
import csv as _csv
rows = [r['coin'] for r in _csv.DictReader(l for l in open(rdir / 'ROSTER_20261025.csv') if not l.startswith('#'))]
check('roster file read the producers way', sel == 'ROSTER:20261025' and rows == ['BTC', 'ETH', 'BONK'], rows)
check('roster refuses duplicates', raises(lambda: L.write_roster(TMP / 'rost', '20261026', ['BTC', 'BTC']), L.Refused, 'BAD_COINS'))
check('roster refuses empty', raises(lambda: L.write_roster(TMP / 'rost', '20261026', []), L.Refused, 'BAD_COINS'))
S3c = dict(S3, coins='LAB_PART'); make_raw(S3['raw_root'], '20261103'); n0 = len(P3.calls); lab_price(B3, '20261101', ['BTC', 'ETH', 'BONK'])
r8 = L.run_day('20261103', S3c, mods=M3)
o8 = P3.calls[-1]
rf = [r['coin'] for r in _csv.DictReader(l for l in open(Path(o8.rosters) / 'ROSTER_20261103.csv') if not l.startswith('#'))]
check('run LAB_PART passes ROSTER:<D> + its folder', o8.coins == 'ROSTER:20261103' and rf == ['BTC', 'ETH', 'BONK'] and r8['coins_from_day'] == '20261101'
      and r8['n_coins'] == 3, (o8.coins, rf, r8.get('coins_from_day')))
check('run ROSTER:AUTO passes through', L.run_day('20261103', dict(S3, coins='ROSTER:AUTO'), mods=M3, rebuild=True) and P3.calls[-1].coins == 'ROSTER:AUTO' and P3.calls[-1].rosters is None)
r9 = L.run_day('20261103', S3c, mods=M3, rebuild=True, coins=['ETH', 'SOL'])
check('run explicit coins win', P3.calls[-1].coins == 'ROSTER:20261103' and r9['n_coins'] == 2)
make_raw(S3['raw_root'], '20261120')
check('run LAB_PART without a lab list = WAIT, nothing built', raises(lambda: L.run_day('20261120', S3c, mods=M3), L.Wait, 'coin list') and len(P3.calls) == n0 + 3)

# ---------- 9. init ----------
S9 = settings(TMP / 's9'); i = L.init_roots(S9)
check('init copies FORMAT', (Path(S9['store_root']) / 'FORMAT.json').read_bytes() == Path(S9['format_from']).read_bytes() and i['format_sha16'])
(Path(S9['store_root']) / 'FORMAT.json').write_text('{"other": 1}')
check('init refuses a different FORMAT', raises(lambda: L.init_roots(S9), L.Refused, 'FORMAT_DIFFERS'))


# ---------- 10. compare_day with a fake Days ----------
class FakeDays:
    store = {}

    def __init__(self, root, purpose):
        assert purpose == 'check'; self.root = str(root)

    def read(self, code, field, days, coins):
        return [self.store[(self.root, code, field)][:len(coins)]]


def fake_part(root, day, fam, codes, coins):
    p = Path(root) / ('day=' + day) / ('X1.' + fam); p.mkdir(parents=True, exist_ok=True)
    (p / 'index.json').write_text(json.dumps(dict(readings={c: {} for c in codes}, coins=coins)))


TA, TB = TMP / 'cmpA', TMP / 'cmpB'
for root in (TA, TB):
    fake_part(root, '20261022', 'HLPX', ['X1.HLPX.Q01', 'X1.HLPX.S01'], ['BTC', 'ETH'])
    for code in ('X1.HLPX.Q01', 'X1.HLPX.S01'):
        for field in ('k', 'o', 'v', 'w'):
            FakeDays.store[(str(root), code, field)] = np.array([[1.0, np.nan], [2.0, 3.0]])
        FakeDays.store[(str(root), code, 'e')] = np.array([[0, 1], [0, 0]])
c = L.compare_day('20261022', TA, TB, families=('HLPX',), Days=FakeDays)
check('compare equal', c['equal'] and c['families']['X1.HLPX']['equal_codes'] == 2, c)
FakeDays.store[(str(TB), 'X1.HLPX.S01', 'v')] = np.array([[1.0, np.nan], [2.0, 3.5]])
c = L.compare_day('20261022', TA, TB, families=('HLPX',), Days=FakeDays)
d = c['families']['X1.HLPX']['differ']
check('compare finds the one cell', (not c['equal']) and d == [dict(code='X1.HLPX.S01', field='v', cells=1, max_abs=0.5)], d)
FakeDays.store[(str(TB), 'X1.HLPX.S01', 'v')] = np.array([[1.0, np.nan], [2.0, 3.0]])
FakeDays.store[(str(TB), 'X1.HLPX.Q01', 'w')] = np.array([[1.0, 1.0], [2.0, 3.0]])
c = L.compare_day('20261022', TA, TB, families=('HLPX',), Days=FakeDays)
check('compare reads the word field of Q01', not c['equal'] and c['families']['X1.HLPX']['differ'][0]['field'] == 'w')
FakeDays.store[(str(TB), 'X1.HLPX.Q01', 'w')] = np.array([[1.0, np.nan], [2.0, 3.0]])
fake_part(TB, '20261022', 'HLPX', ['X1.HLPX.Q01', 'X1.HLPX.S01', 'X1.HLPX.S02'], ['BTC', 'ETH'])
c = L.compare_day('20261022', TA, TB, families=('HLPX',), Days=FakeDays)
check('compare a code only in ref = not equal', not c['equal'] and c['families']['X1.HLPX']['only_ref'] == ['X1.HLPX.S02'])
fake_part(TB, '20261022', 'HLPX', ['X1.HLPX.Q01', 'X1.HLPX.S01'], ['BTC', 'ETH', 'SOL'])
c = L.compare_day('20261022', TA, TB, families=('HLPX',), Days=FakeDays)
check('compare a coin only in ref = not equal', not c['equal'] and c['families']['X1.HLPX']['coins_only_ref'] == ['SOL'])
check('compare a coin only in ref keeps values_equal', c['values_equal'] and c['families']['X1.HLPX']['values_equal'])
# reason relabel: e differs between two EMPTY reasons -> values_equal, not equal; one side a value -> differs
fake_part(TB, '20261022', 'HLPX', ['X1.HLPX.Q01', 'X1.HLPX.S01'], ['BTC', 'ETH'])
for root, words in ((TA, ['', 'NO_ROW_KNOWN', 'NOT_LISTED']), (TB, ['', 'NO_ROW_KNOWN'])):
    (Path(root) / 'day=20261022' / 'X1.HLPX' / 'REASONS.txt').write_text('\n'.join(json.dumps(w) for w in words) + '\n')
FakeDays.store[(str(TA), 'X1.HLPX.S01', 'e')] = np.array([[0, 2], [0, 0]]); FakeDays.store[(str(TB), 'X1.HLPX.S01', 'e')] = np.array([[0, 1], [0, 0]])
c = L.compare_day('20261022', TA, TB, families=('HLPX',), Days=FakeDays); fh = c['families']['X1.HLPX']
check('relabel between empty reasons = values_equal, not equal', (not c['equal']) and c['values_equal'] and not fh['differ']
      and fh['relabel'][0]['pairs'] == {'NOT_LISTED -> NO_ROW_KNOWN': 1} and fh['relabel'][0]['coins'] == ['BTC'], fh)
FakeDays.store[(str(TA), 'X1.HLPX.S01', 'e')] = np.array([[0, 1], [1, 0]])
c = L.compare_day('20261022', TA, TB, families=('HLPX',), Days=FakeDays); fh = c['families']['X1.HLPX']
check('reason vs a value = differs', (not c['values_equal']) and fh['differ'][0]['pairs'] == {'NO_ROW_KNOWN -> ': 1} and fh['differ'][0]['coins'] == ['ETH'], fh)
FakeDays.store[(str(TA), 'X1.HLPX.S01', 'e')] = np.array([[0, 1], [0, 0]])
c = L.compare_day('20261022', TA, TB, families=('HLPX',), Days=FakeDays)
check('compare equal again', c['equal'] and c['values_equal'])

# ---------- 11. main exit codes ----------
SP_ = TMP / 'main_settings.json'; S11 = settings(TMP / 's11'); SP_.write_text(json.dumps(S11))
check('main locked = 3', L.main(['run', '--day', '20260401', '--settings', str(SP_)]) == 3)
check('main wait = 4', L.main(['run', '--day', '20261025', '--settings', str(SP_)]) == 4)
check('main bad day = 3', L.main(['run', '--day', '2026', '--settings', str(SP_)]) == 3)

# ---------- 12. the REAL modules (Mac only): the swap on them, then the research gates back ----------
if os.environ.get('HL_LIVE_SKIP_REAL') == '1':
    print('SKIP real modules (HL_LIVE_SKIP_REAL=1)')
else:
    RS = L.load_settings()
    mods = L.load_modules()
    check('real modules one copy', mods['D'].R.HN is mods['HN'] and mods['P'].D is mods['D'])
    o_ip, o_d, o_rd = mods['IP'].check_day, mods['D'].check_day, mods['HN'].read
    check('real research refuses blind day', raises(lambda: mods['IP'].check_day('20261025'), ValueError, 'STORE_REFUSED'))
    with L.live_policy(RS, mods):
        mods['IP'].check_day('20261025'); mods['D'].check_day('20261025')
        check('real live passes blind day', True)
        check('real live refuses locked', raises(lambda: mods['D'].check_day('20260415'), L.Refused, 'LOCKED'))
        check('real live store refuses lab_days', raises(lambda: mods['SP'].preflight(Path(RS['coins_root']), '20261025', {'HLPX': None}), L.Refused, 'RESEARCH_STORE'))
        check('real live preflight refuses research cols', raises(lambda: mods['HN'].preflight('20261025', 'fills', RS['raw_root'], mods['HN'].OUT_ROOT), L.Refused, 'RESEARCH_STORE'))
        check('real period sees the live day rule', mods['P'].days('20261025', '20261025') == ['20261025'])
        rr = mods['P'].check()
        check('real release identity recorded (ok or drift), never a stop', rr.get('live_edition') in ('RELEASE_IDENTITY_OK', 'RELEASE_DRIFT_RECORDED'), rr)
        print('   real release:', rr.get('live_edition'), (rr.get('drift') or '')[:300])
    check('real research back after', mods['IP'].check_day is o_ip and mods['D'].check_day is o_d and mods['HN'].read is o_rd
          and raises(lambda: mods['P'].days('20261025', '20261025'), ValueError, 'STORE_REFUSED'))

bad = [n for n, ok in RESULTS if not ok]
print('%d/%d tests pass' % (len(RESULTS) - len(bad), len(RESULTS)))
sys.exit(0 if not bad else 1)
