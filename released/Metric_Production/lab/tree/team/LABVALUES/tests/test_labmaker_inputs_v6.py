"""test_labmaker_inputs_v6.py (LAB3, TREE 17:22:21Z item: the behaviour, tested). Fixtures written by lab3.write and lab3.tb (seconds).
I1 lab_inputs: same root + --pct part -> base parts + PCT; --pct <folder> -> base parts only; not same root -> None
I2 a LAB written with those inputs reads fine; then PCT of D is rewritten -> reading LAB is refused StaleInput, named (PCT)
I3 the same LAB written with v5's inputs (BASE only) is NOT refused after the PCT rewrite (why v6 is needed): v5 red
Run: python3 -B tests/test_labmaker_inputs_v6.py code <team/LAB3/code> <scratch>"""
import os, struct, sys, tempfile
sys.path.insert(0, sys.argv[2]); sys.path.insert(0, sys.argv[1])
import pyarrow as pa
from lab3 import write as W, days as DY, tb as TB, asof as A
import labmaker_day_v6 as L
RES = []
def T(n, ok, info=''):
    RES.append(bool(ok)); print('PASS' if ok else 'FAIL', n, '' if ok else info)
D = 20260310
def rows(day, x):
    b = struct.unpack('<Q', struct.pack('<d', x))[0]; t = A.day_start_us(day) + 30 * 1_000_000
    return {'day': [day], 'as_of_us': [t], 'known_at_us': [t], 'value_kind': [1], 'value_bits': [b], 'value_txt': [None], 'empty_reason': [''], 'stale': [0]}
def part(root, p, code, x, inputs=None):
    cat = {code: {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'}}
    W.write_part(root, D, p, {code: {'step': 60, 'kind': 'NUMBER', 'rows': {'AAA': rows(D, x)}, 'no_prev': True}}, ['AAA'], inputs=inputs, catalog=cat)
def pct(root, x):
    TB.write_table_part(root, D, {'PCT24': pa.table({'metric': ['C1.S01'], 'c_50': [x]})}, [])
def world(inputs_rule):
    root = tempfile.mkdtemp(prefix='li_', dir=sys.argv[3])
    part(root, 'BASE', 'C1.S01', 1.5); pct(root, 0.5)
    dy = DY.Days(root, 'build')
    part(root, 'LAB', 'LAB.T1', 2.5, inputs=inputs_rule(dy))
    return root
dy0 = DY.Days(world(lambda dy: ['BASE']), 'build')
T('I1 lab_inputs: part -> BASE + PCT; folder -> BASE; not same root -> None',
  L.lab_inputs(dy0, D, True, 'part') == ['BASE', 'PCT'] and L.lab_inputs(dy0, D, True, '/x/pct24') == ['BASE'] and L.lab_inputs(dy0, D, False, 'part') is None)
r6 = world(lambda dy: L.lab_inputs(dy, D, True, 'part'))
ok1 = DY.Days(r6, 'check').part_of('LAB.T1', D) == 'LAB'
pct(r6, 0.7)                                                           # PCT of D rewritten (the old one moved aside)
try:
    DY.Days(r6, 'check').part_of('LAB.T1', D); ok2 = False; why = 'not refused'
except DY.StaleInput as e:
    ok2 = 'PCT' in str(e); why = str(e)
T('I2 v6 inputs: LAB reads, then a rewritten PCT -> StaleInput naming PCT', ok1 and ok2, why)
r5 = world(lambda dy: ['BASE'])
pct(r5, 0.7)
try:
    DY.Days(r5, 'check').part_of('LAB.T1', D); stale5 = False
except DY.StaleInput:
    stale5 = True
T('I3 v5 inputs (BASE only): the rewrite goes unnoticed (the gap v6 closes)', not stale5)
print('RESULT %d of %d PASS' % (sum(RES), len(RES))); sys.exit(0 if all(RES) else 1)
