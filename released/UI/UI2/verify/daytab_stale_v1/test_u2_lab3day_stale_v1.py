#!/usr/bin/env python3
"""test_u2_lab3day_stale_v1.py (UI, 30 Oct 2026; DAYSTALE V1).
The Day tab died whole (BREAK<FACE-THREW: StaleInput>) because pct_row read lab3.tb.read_table with no try: 29 Oct's PCT was made from
28 Oct BASE.A1 67113428670db2bd, LAYERS remade it (d7b61aedf85fd240), lab3 refused, the page fell. RULE: one stale or missing table
greys its own cells with the reason; it never takes down the page.

Planted lab_days only (test_u2_lab3day_v2.plant, lab3's own writers), with ONE change: the PCT of D is made from ANOTHER day's BASE
(D_BAD), as the real PCT is made from earlier days; so remaking that input makes the PCT stale while the day's value and BAND parts stay
fresh: the real case.

USE: python3 -B test_u2_lab3day_stale_v1.py <dir with the NEW u2_lab3day.py> <dir holding lab3/> <scratch> <dir with test_u2_lab3day_v2.py>
     [<the OLD u2_lab3day.py>]          exit 0 = every test PASS. With the old file given, S9 checks old == new where nothing is refused.
  S1 planted StaleInput from read_table: page renders, the PCT cells say STALE_INPUT, everything else equal to the page before
  S2 the input part remade AFTER the table was kept (no forget): lab3's own check refuses it; the cells say STALE_INPUT, the rest equal
  S3 the input put back: the page equals the page before (the data fixes itself)
  S4 NotBuilt from read_table: its own word in the cells, the rest equal
  S5 any other error from read_table is raised (a defect is never dressed as a word)
  S6 a part whose index lab3 refuses (Refused on LAB): the page renders; LAB's names gone; ledger.refused_parts says it; each series
     says REFUSED in its own card (lab3's part_of indexes every part of the day: lab3's rule, not changed here)
  S7 the series part (part=series) answers with the stale PCT
  S8 a refusal is never kept: the next answer reads the table again
  S9 (old file given) nothing refused: the new payload equals the old one, key for key (memory.ms aside)"""
import sys, os, json, copy, importlib.util, traceback

UI_DIR, LAB_CODE, SCRATCH, V2_DIR = sys.argv[1:5]
OLD = sys.argv[5] if len(sys.argv) > 5 else None
sys.argv = [sys.argv[0], UI_DIR, LAB_CODE, SCRATCH]
sys.path.insert(0, V2_DIR)
import test_u2_lab3day_v2 as T2                                      # noqa: E402  (sets U2_LAB3_CODE, sys.path)

D, D_IN = T2.D, T2.D_BAD
ASK = dict(day=D, coin='BTC', m='A1:S01,C1:S01,C13:S01,E1:S02,LAB:CHOP_LONG')
A1 = 'A1:S01'


def diff(a, b, path=''):
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append('%s/%s %s' % (path, k, 'added' if k not in a else 'removed'))
            else:
                out += diff(a[k], b[k], '%s/%s' % (path, k))
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return ['%s len %d -> %d' % (path, len(a), len(b))]
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += diff(x, y, '%s[%s]' % (path, x.get('id', i) if isinstance(x, dict) and 'id' in x else i))
        return out
    return [] if a == b else ['%s %r -> %r' % (path, str(a)[:60], str(b)[:60])]


def clean(p):
    p = json.loads(json.dumps(p, default=str))
    (p.get('memory') or {}).pop('v', None)
    return p


def only(d, allowed):
    bad = [x for x in d if not any(x.startswith(a) for a in allowed)]
    assert not bad, 'changed beyond the PCT cells: %s' % bad[:8]


def main():
    import tempfile
    from lab3 import tb as TB, days as DY, catalog as C
    os.makedirs(SCRATCH, exist_ok=True)
    work = tempfile.mkdtemp(prefix='t_daystale_', dir=SCRATCH)
    root = os.path.join(work, 'lab_days'); metrics = os.path.join(work, 'METRICS_PLANT.tsv'); old = os.path.join(work, 'OLD_PLANT.tsv')
    os.environ['LAB3_METRICS'] = metrics; os.environ['LAB3_OLD_TO_NEW'] = old
    picks = os.path.join(work, 'PICKS_PLANT.tsv')
    with open(picks, 'w') as f:
        f.write('# planted opening picks\nkind\tgroup\trank\told_id\tcode\tunit\tshort\nPICK\tLIQ_USD\t1\tA1:S01\tA1.S01\tusd\tef_liq_long_5s\n'
                'FALLBACK\tLIQ_USD\t-\t-\t-\tusd\t-\nN\t-\t-\t-\t-\t-\t1\n')
    os.environ['U2_DAYTAB_PICKS'] = picks
    real_wtp = TB.write_table_part
    order = []                                                         # the PCT needs its input built first: plant D_BAD BASE before
    def wtp(r, day, tables, inputs):
        order.append(inputs)
        return real_wtp(r, day, tables, [(D_IN, 'BASE')])
    TB.write_table_part = wtp
    W_mod = __import__('lab3.write', fromlist=['write_part'])
    real_wp = W_mod.write_part
    def wp(r, day, part, *a, **k):                                     # D_BAD's BASE is planted later by T2.plant: write it first here
        if day == D and part == 'BASE' and not os.path.isdir(os.path.join(r, 'day=%d' % D_IN, 'BASE')):
            real_wp(r, D_IN, 'BASE', {'C13.S01': {'step': 60, 'kind': 'NUMBER', 'rows': {'BTC': T2.rows_of(D_IN, T2.grid(D_IN, 60, T2.C13_BTC))}}},
                    T2.COINS, catalog=k.get('catalog'))
        if day == D_IN and part == 'BASE' and os.path.isdir(os.path.join(r, 'day=%d' % D_IN, 'BASE')):
            return None                                                # already written above (T2 corrupts a block of it after: kept)
        return real_wp(r, day, part, *a, **k)
    W_mod.write_part = wp
    try:
        T2.plant(root, metrics, old)
    finally:
        TB.write_table_part = real_wtp; W_mod.write_part = real_wp
    pix = json.load(open(os.path.join(root, 'day=%d' % D, 'PCT', 'index.json')))
    assert list(pix['inputs']) == ['%d/BASE' % D_IN], pix['inputs']
    cat = C.Catalog(metrics, old)
    import u2_lab3day as L
    dp = lambda **kw: L.day_page(dict((k, str(v)) for k, v in kw.items()), root=root, catalog=cat)
    in_ix = os.path.join(root, 'day=%d' % D_IN, 'BASE', 'index.json')
    in_raw = open(in_ix, 'rb').read()

    L.forget()
    base = clean(dp(**ASK))
    assert 'card' not in base, base.get('card')
    bf = T2.ser(base, A1)['fifths']
    assert bf.get('band') and bf['pct'] and '1 rows matched' in bf['pct_from'], bf
    CELLS = ['/series[%s]/fifths/pct' % A1]                           # the A1 band's PCT cut row and where it was read: its own cells

    def stale_ok(p, word, extra=()):
        assert 'card' not in p, 'the page fell: %s' % p.get('card')
        f = T2.ser(p, A1)['fifths']
        assert f.get('band') and f['grades'] == bf['grades'], 'the band itself must stay'
        assert f['pct'] is None and word in f['pct_from'], f['pct_from']
        only(diff(base, p), CELLS + list(extra))

    T = []

    def s1():
        real = TB.read_table
        def boom(rd, name, day):
            raise DY.StaleInput('PCT %s was made from %d/BASE.A1 67113428670db2bd, now d7b61aedf85fd240: STALE_INPUT, refused' % (day, D_IN))
        L.forget(); TB.read_table = boom
        try:
            p = clean(dp(**ASK))
        finally:
            TB.read_table = real
        stale_ok(p, 'STALE_INPUT')
        f = T2.ser(p, A1)['fifths']
        assert f['pct_from'].startswith('PCT24: STALE_INPUT, being rebuilt: PCT'), f['pct_from']
    T.append(('S1 planted StaleInput from read_table: the page renders, the PCT cells say STALE_INPUT, the rest equal', s1))

    def s2():
        L.forget(); dp(**ASK)                                          # warm: the table and its rows kept
        os.chmod(in_ix, 0o644)
        with open(in_ix, 'ab') as g:
            g.write(b' ')                                              # the input part remade: its index sha16 changes
        p = clean(dp(**ASK))
        stale_ok(p, 'STALE_INPUT')
        assert 'being rebuilt' in T2.ser(p, A1)['fifths']['pct_from']
    T.append(('S2 input remade after the table was kept: lab3 refuses it, cells STALE_INPUT, the rest equal', s2))

    def s3():
        with open(in_ix, 'wb') as g:
            g.write(in_raw)
        p = clean(dp(**ASK))
        assert not diff(base, p), diff(base, p)[:5]
    T.append(('S3 the input put back: the page equals the page before', s3))

    def s4():
        real = TB.read_table
        def nb(rd, name, day):
            raise DY.NotBuilt('%s %s: the PCT part holds [], not this table' % (name, day))
        L.forget(); TB.read_table = nb
        try:
            p = clean(dp(**ASK))
        finally:
            TB.read_table = real
        stale_ok(p, 'NOT_BUILT')
        assert 'being rebuilt' not in T2.ser(p, A1)['fifths']['pct_from']
    T.append(('S4 NotBuilt from read_table: its own word in the cells, the rest equal', s4))

    def s5():
        real = TB.read_table
        def bug(rd, name, day):
            raise RuntimeError('a defect')
        L.forget(); TB.read_table = bug
        try:
            try:
                dp(**ASK)
            except RuntimeError:
                return
            raise AssertionError('a RuntimeError was swallowed')
        finally:
            TB.read_table = real
    T.append(('S5 any other error from read_table is raised', s5))

    def s6():
        real = DY.Days.index
        def idx(self, day, part):
            if part == 'LAB':
                raise DY.Refused('LAB %s: refused for check: planted (the seal at the index)' % day)
            return real(self, day, part)
        L.forget(); DY.Days.index = idx
        try:
            p = clean(dp(**ASK))
        finally:
            DY.Days.index = real
        assert 'card' not in p, p.get('card')
        rp = p['ledger']['refused_parts']['v']
        assert list(rp) == ['LAB'] and rp['LAB']['word'] == 'REFUSED', rp
        assert 'LAB:CHOP_LONG' not in {x['id'] for x in p['names']}
        for sid in (A1, 'C1:S01', 'C13:S01', 'E1:S02'):              # lab3's reader indexes every part of the day for any code (part_of):
            c = T2.ser(p, sid).get('card') or {}                       # each series says REFUSED in its own card; the page stays up
            assert c.get('word') == 'REFUSED' and 'LAB' in c.get('why', ''), (sid, c)
    T.append(('S6 a refused part index (LAB): the page renders, LAB in ledger.refused_parts, each series its own REFUSED card', s6))

    def s7():
        real = TB.read_table
        def boom(rd, name, day):
            raise DY.StaleInput('PCT %s: planted: STALE_INPUT, refused' % day)
        L.forget(); TB.read_table = boom
        try:
            p = clean(dp(day=D, coin='BTC', m=A1, part='series'))
        finally:
            TB.read_table = real
        assert p['mode'] == 'L0B_SERIES' and len(p['series']) == 1, p.get('mode')
        f = p['series'][0]['fifths']
        assert f['pct'] is None and 'STALE_INPUT' in f['pct_from'] and f['grades'] == bf['grades'], f['pct_from']
    T.append(('S7 part=series answers with the stale PCT', s7))

    def s8():
        real = TB.read_table; n = {'k': 0}
        def boom(rd, name, day):
            n['k'] += 1
            raise DY.StaleInput('PCT %s: planted: STALE_INPUT, refused' % day)
        L.forget(); TB.read_table = boom
        try:
            dp(**ASK)
        finally:
            TB.read_table = real
        assert n['k'] >= 1
        p = clean(dp(**ASK))                                           # no forget: the refusal must not be served again
        assert not diff(base, p), diff(base, p)[:5]
    T.append(('S8 a refusal is never kept: the next answer reads the table again', s8))

    if OLD:
        def s9():
            spec = importlib.util.spec_from_file_location('u2_lab3day_old', OLD)
            O = importlib.util.module_from_spec(spec); spec.loader.exec_module(O)
            for ask in (ASK, dict(day=D, coin='ETH'), dict(day=D, coin='MARKET'), dict(day=D, coin='BTC', m=A1, part='series'),
                        dict(day=D, coin='BTC', part='parts')):
                L.forget(); O.forget()
                a = clean(O.day_page(dict((k, str(v)) for k, v in ask.items()), root=root, catalog=cat))
                b = clean(L.day_page(dict((k, str(v)) for k, v in ask.items()), root=root, catalog=cat))
                a = json.loads(json.dumps(a).replace(os.path.dirname(os.path.abspath(OLD)), os.path.abspath(UI_DIR)))   # the two homes
                d = diff(a, b)
                assert not d, '%s: %s' % (ask, d[:5])
        T.append(('S9 nothing refused: the new payload equals the old one (5 asks)', s9))

    res = []
    for name, fn in T:
        try:
            fn(); res.append((name, 'PASS', ''))
        except Exception as ex:
            res.append((name, 'FAIL', '%s: %s' % (type(ex).__name__, str(ex)[:400])))
        print('%s %s %s' % (res[-1][1], name, res[-1][2]), flush=True)
    n = sum(1 for r in res if r[1] == 'PASS')
    print('TESTS %d of %d PASS (module %s; planted root %s)' % (n, len(res), os.path.join(UI_DIR, 'u2_lab3day.py'), root), flush=True)
    return 0 if n == len(res) else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception:
        traceback.print_exc(); sys.exit(2)
