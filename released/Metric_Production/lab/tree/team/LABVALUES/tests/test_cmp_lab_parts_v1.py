"""test_cmp_lab_parts_v1.py (LAB3, 6.18; fixtures, seconds; scratch kept, never deleted). The proof's compare tool must say EQUAL on two
roots written from the same rows, and catch: one value's bits, one word's text, one reason's text; while a reason or word listed in
another ORDER (other ids, same text) stays equal.
    python3 -B tests/test_cmp_lab_parts_v1.py <lab3 code dir> <dir of cmp_lab_parts_v1.py> <scratch>"""
import os, sys, struct, tempfile, io, contextlib
L3, MOD, SCR = sys.argv[1:4]
sys.path[:0] = [L3, MOD]
from lab3 import write as W
import cmp_lab_parts_v1 as C

US = 1_000_000; D = 20251201
D0 = 1764547200 * US
CAT = {'LAB.x': {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'},
       'LAB.w': {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'}}
NAN = struct.unpack('<Q', struct.pack('<d', float('nan')))[0]
bits = lambda v: struct.unpack('<Q', struct.pack('<d', v))[0]

def cols(vals, why, word=False):
    c = {k: [] for k in ('day', 'as_of_us', 'known_at_us', 'value_kind', 'value_bits', 'value_txt', 'empty_reason', 'stale')}
    for m, (v, e) in enumerate(zip(vals, why)):
        t = D0 + m * 60 * US
        c['day'].append(D); c['as_of_us'].append(t); c['known_at_us'].append(t); c['stale'].append(0)
        if e:
            c['value_kind'].append(0); c['value_bits'].append(NAN); c['value_txt'].append(None); c['empty_reason'].append(e)
        elif word:
            c['value_kind'].append(3); c['value_bits'].append(NAN); c['value_txt'].append(v); c['empty_reason'].append('')
        else:
            c['value_kind'].append(1); c['value_bits'].append(bits(v)); c['value_txt'].append(None); c['empty_reason'].append('')
    return c

def root(name, x_aaa, why_aaa, w_bbb, why_order):
    r = os.path.join(tempfile.mkdtemp(prefix='cmp618_', dir=SCR), name)
    n = 1440
    ww = ['UP' if m % 2 else 'DOWN' for m in range(n)]
    per = {'BBB': cols([float(m) for m in range(n)], ['' if m % 7 else 'NO_ROW_KNOWN' for m in range(n)]), 'AAA': cols(x_aaa, why_aaa)}
    codes = {'LAB.x': {'step': 60, 'kind': 'NUMBER', 'rows': {c: per[c] for c in why_order}},       # the same rows, handed in another order
             'LAB.w': {'step': 60, 'kind': 'WORD', 'rows': {'AAA': cols(ww, [''] * n, True), 'BBB': cols(w_bbb, [''] * n, True)}}}
    W.write_part(r, D, 'LAB', codes, ['AAA', 'BBB'], catalog=CAT)
    return r

def run(a, b):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        rc = C.main([L3, a, b, str(D), 'LAB'])
    return rc, f.getvalue()

RES = []
def T(name, ok, info=''):
    RES.append(bool(ok)); print('%s %s %s' % ('PASS' if ok else 'FAIL', name, info.strip()[-300:]))

n = 1440
xa = [m * 0.5 for m in range(n)]; wa = ['' if m % 5 else 'WINDOW_NOT_WHOLE' for m in range(n)]; wb = ['UP'] * n
A = root('A', xa, wa, wb, ('BBB', 'AAA'))
B_same = root('B', xa, wa, wb, ('AAA', 'BBB'))         # the same rows, the coins handed in another order: reason ids may differ
rc, out = run(A, B_same); T('C1 same rows -> equal', rc == 0, out)
x2 = list(xa); x2[101] = 50.500000001                  # minute 101 holds a value (101 % 5 != 0)
rc, out = run(A, root('B', x2, wa, wb, ('BBB', 'AAA'))); T('C2 one value bit -> DIFF LAB.x v', rc == 1 and 'DIFF LAB.x' in out and "'v'" in out, out)
w2 = list(wa); w2[10] = 'STALE_INPUT'
rc, out = run(A, root('B', xa, w2, wb, ('BBB', 'AAA'))); T('C3 one reason text -> DIFF e', rc == 1 and "'e'" in out, out)
b2 = list(wb); b2[3] = 'DOWN'
rc, out = run(A, root('B', xa, wa, b2, ('BBB', 'AAA'))); T('C4 one word text -> DIFF LAB.w w', rc == 1 and 'DIFF LAB.w' in out and "'w'" in out, out)
print('RESULT %d of %d PASS' % (sum(RES), len(RES)))
sys.exit(0 if all(RES) else 1)
