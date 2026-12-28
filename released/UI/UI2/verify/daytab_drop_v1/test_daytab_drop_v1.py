#!/usr/bin/env python3
"""test_daytab_drop_v1.py (UI, 31 Oct 2026; DROP V1; LAYERS 03:19:13Z FOR UI: "from the day 20261031 the nightly makes no BASE.Y3,
TAIL.Y3, BAND.BASE.Y3 and no engine fires (131 parts, not 134) ... show the Y3 parts as absent from 31 Oct, not as a failed build").
Planted lab_days only (test_u2_lab3day_v2.plant, lab3's own writers); a planted DROPPED table per test.

USE: python3 -B test_daytab_drop_v1.py <dir with the NEW u2_lab3day.py> <dir holding lab3/> <scratch> <dir with test_u2_lab3day_v2.py>
     <the OLD u2_lab3day.py>          exit 0 = every test PASS
  X1 a table not in force yet: the payload equals the old module's, key for key, but for dropped (an empty list) and dropped_ids ([])
  X2 in force on a day WITH fires: an asked Y3 id is in dropped_ids, not unknown; another unknown id stays unknown; the fires stay
  X3 in force on a day with NO fire: FIRES is the word DROPPED (from <day>, not a failed build); nothing else changes
  X4 the series part: dropped_ids there too
  X5 no table: dropped is the card ABSENT, Y3 stays unknown, the fires as before: the page as the old one but for the key dropped
  X6 a table that cannot be read: the card REFUSED, the page renders, nothing said DROPPED
  X7 dropped_id: Y3 and TAIL.Y3 ids yes, Y30, X1 and a non-id no
  X8 the real table beside the module: Y3 (BASE.Y3, TAIL.Y3, BAND.BASE.Y3, fires) from 20261031; 30 Oct none, 31 Oct and 1 Nov Y3"""
import sys, os, json, importlib.util, traceback

UI_DIR, LAB_CODE, SCRATCH, V2_DIR, OLD = sys.argv[1:6]
sys.argv = [sys.argv[0], UI_DIR, LAB_CODE, SCRATCH]
sys.path.insert(0, V2_DIR)
import test_u2_lab3day_v2 as T2                                      # noqa: E402  (sets U2_LAB3_CODE, sys.path)

D, DP = T2.D, T2.D_PRICE
HEAD = 'producer\tparts\tfires\tfrom_day\truling\tsource\n'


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


def main():
    import tempfile
    from lab3 import catalog as C
    os.makedirs(SCRATCH, exist_ok=True)
    work = tempfile.mkdtemp(prefix='t_daydrop_', dir=SCRATCH)
    root = os.path.join(work, 'lab_days'); metrics = os.path.join(work, 'METRICS_PLANT.tsv'); old = os.path.join(work, 'OLD_PLANT.tsv')
    os.environ['LAB3_METRICS'] = metrics; os.environ['LAB3_OLD_TO_NEW'] = old
    picks = os.path.join(work, 'PICKS_PLANT.tsv')
    with open(picks, 'w') as f:
        f.write('# planted opening picks\nkind\tgroup\trank\told_id\tcode\tunit\tshort\nPICK\tLIQ_USD\t1\tA1:S01\tA1.S01\tusd\tef_liq_long_5s\n'
                'FALLBACK\tLIQ_USD\t-\t-\t-\tusd\t-\nN\t-\t-\t-\t-\t-\t1\n')
    os.environ['U2_DAYTAB_PICKS'] = picks
    T2.plant(root, metrics, old)
    cat = C.Catalog(metrics, old)
    import u2_lab3day as L
    spec = importlib.util.spec_from_file_location('u2_lab3day_old', OLD)
    O = importlib.util.module_from_spec(spec); spec.loader.exec_module(O)
    real_table = os.path.join(UI_DIR, 'DAYTAB_DROPPED_V1.tsv')

    def table(name, rows):
        p = os.path.join(work, name)
        with open(p, 'w') as f:
            f.write('# planted\n' + HEAD + ''.join('\t'.join(r) + '\n' for r in rows))
        return p
    NOT_YET = table('DROP_LATER.tsv', [('Y3', 'BASE.Y3,TAIL.Y3,BAND.BASE.Y3', 'yes', '20991231', 'r', 's')])
    ON_D = table('DROP_ON_D.tsv', [('Y3', 'BASE.Y3,TAIL.Y3,BAND.BASE.Y3', 'yes', str(D), 'the owner said so', 'hb line')])
    BAD = table('DROP_BAD.tsv', [('Y3', 'BASE.Y3', 'yes', 'x', 'r', 's')])

    def ask(M, path, **kw):
        M.forget()
        if M is L:
            L.DROPPED = path
        return clean(M.day_page(dict((k, str(v)) for k, v in kw.items()), root=root, catalog=cat))

    def homes(a):
        return json.loads(json.dumps(a).replace(os.path.dirname(os.path.abspath(OLD)), os.path.abspath(UI_DIR)))
    ASKS = [dict(day=D, coin='BTC', m='A1:S01,C13:S01,Y3:S01'), dict(day=D, coin='ETH'), dict(day=D, coin='MARKET'),
            dict(day=D, coin='BTC', m='A1:S01,Y3:S01', part='series'), dict(day=D, coin='BTC', part='parts'), dict(day=DP, coin='BTC'),
            dict(day=D, coin='BTC', part='fire', fid='x')]
    T = []

    def x1():
        for a in ASKS:
            d = diff(homes(ask(O, None, **a)), ask(L, NOT_YET, **a))
            extra = [x for x in d if not (x.startswith('/dropped added') or x.startswith('/dropped_ids added'))]
            assert not extra, '%s: %s' % (a, extra[:5])
            if a.get('part') not in ('parts', 'fire'):
                assert '/dropped added' in d, (a, d)
        p = ask(L, NOT_YET, **ASKS[0])
        assert p['dropped']['v'] == [] and p['dropped_ids'] == [] and p['unknown'] == ['Y3:S01'], (p['dropped'], p['unknown'])
    T.append(('X1 a table not in force yet: the old payload, but for dropped [] and dropped_ids []', x1))

    def x2():
        p = ask(L, ON_D, day=D, coin='BTC', m='A1:S01,Y3:S01,Q9:S01')
        assert 'card' not in p, p.get('card')
        assert p['dropped_ids'] == ['Y3:S01'] and p['unknown'] == ['Q9:S01'], (p['dropped_ids'], p['unknown'])
        r = p['dropped']['v']
        assert [x['producer'] for x in r] == ['Y3'] and r[0]['parts'] == ['BASE.Y3', 'TAIL.Y3', 'BAND.BASE.Y3'] and r[0]['fires'] is True, r
        assert r[0]['from_text'] == '25 Sep 2025' and p['dropped']['read_from'].startswith(ON_D + '@'), (r[0], p['dropped']['read_from'])
        assert isinstance(p['fires'].get('v'), list) and len(p['fires']['v']) == 1, p['fires']         # the data wins: a fire stays a fire
        o = homes(ask(O, None, day=D, coin='BTC', m='A1:S01,Y3:S01,Q9:S01'))
        d = [x for x in diff(o, p) if not x.startswith(('/dropped added', '/dropped_ids added', '/unknown'))]
        assert not d, d[:5]
    T.append(('X2 in force on a day WITH fires: Y3 in dropped_ids, Q9 stays unknown, the fires stay', x2))

    def x3():
        p = ask(L, ON_D, day=DP, coin='BTC')
        o = homes(ask(O, None, day=DP, coin='BTC'))
        assert o['fires']['v'] == [], o['fires']
        f = p['fires']
        assert f.get('word') == 'DROPPED' and 'not a failed build' in f['show'] and 'from 25 Sep 2025' in f['show'], f
        assert 'the owner said so' in f['why'] and 'hb line' in f['why'] and f['read_from'].startswith(ON_D + '@'), f
        d = [x for x in diff(o, p) if not x.startswith(('/dropped added', '/dropped_ids added', '/fires/'))]
        assert not d, d[:5]
    T.append(('X3 in force on a day with NO fire: FIRES says DROPPED (from the day, not a failed build); nothing else changes', x3))

    def x4():
        p = ask(L, ON_D, day=D, coin='BTC', m='A1:S01,Y3:S01', part='series')
        assert p['dropped_ids'] == ['Y3:S01'] and p['unknown'] == [] and p['dropped']['v'][0]['producer'] == 'Y3', p
        assert [s['id'] for s in p['series']] == ['A1:S01'], [s['id'] for s in p['series']]
    T.append(('X4 the series part: dropped_ids there too', x4))

    def x5():
        p = ask(L, os.path.join(work, 'NO_SUCH.tsv'), **ASKS[0])
        assert p['dropped'].get('word') == 'ABSENT' and p['dropped_ids'] == [] and p['unknown'] == ['Y3:S01'], p['dropped']
        q = ask(L, os.path.join(work, 'NO_SUCH.tsv'), day=DP, coin='BTC')
        assert q['fires']['v'] == [], q['fires']
    T.append(('X5 no table: dropped is ABSENT, Y3 stays unknown, the fires as before', x5))

    def x6():
        p = ask(L, BAD, day=DP, coin='BTC', m='A1:S01,Y3:S01')
        assert 'card' not in p and p['dropped'].get('word') == 'REFUSED' and 'from_day' in p['dropped']['why'], p.get('dropped')
        assert p['dropped_ids'] == [] and p['fires']['v'] == [], (p['dropped_ids'], p['fires'])
    T.append(('X6 a table that cannot be read: REFUSED, the page renders, nothing said DROPPED', x6))

    def x7():
        f = L.dropped_id
        assert f('Y3:S01', ['Y3']) and f('Y3:S01@MARKET', ['Y3']) and f('TAIL:Y3.S01', ['Y3'])
        assert not f('Y30:S01', ['Y3']) and not f('X1.RETX:S01', ['Y3']) and not f('Y3', ['Y3']) and not f('Y3:S01', [])
    T.append(('X7 dropped_id: Y3 and TAIL.Y3 ids yes; Y30, X1, a non-id, no producers: no', x7))

    def x8():
        assert os.path.isfile(real_table), real_table
        assert L.dropped_of('20261030', real_table)['v'] == []
        for d in ('20261031', '20261101'):
            r = L.dropped_of(d, real_table)['v']
            assert [(x['producer'], x['parts'], x['fires'], x['from_day']) for x in r] == \
                [('Y3', ['BASE.Y3', 'TAIL.Y3', 'BAND.BASE.Y3'], True, '20261031')], r
            assert r[0]['from_text'] == '31 Oct 2026' and '21:16 Berlin' in r[0]['ruling'] and '03:19:13Z' in r[0]['source'], r[0]
    T.append(('X8 the real table: Y3 (3 parts and the fires) from 20261031; 30 Oct none', x8))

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
