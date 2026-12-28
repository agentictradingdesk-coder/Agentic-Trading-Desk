#!/usr/bin/env python3
"""year_order_v1.py (ARCH, 16 Oct 2026, PAPER F258; WP-Y2 of team/ARCH/notes/year_speed/YEAR_SPEED_WP_V1.md; the owner 07:19 Berlin
'everything should be built into the one command', 07:20 'the command itself is standard and manages it in its own', 07:56 'start
working on Y2'). READ ONLY on the runs. THE ORDER OF A LAYER 0 POOL, MADE BY THE COMMAND ITSELF AT EACH PASS START from the year's own
recent pools: the N latest built days before the pass's first day, each day's NEWEST pool log (the highest job y_<J>; a split day's
<D>_early pool log of that job too), given to LAYERS' mem_order_v2.py (pinned by its sha16 below; its make(): the median wall of each
member's rc 0 runs, the longest chain of needs first). Writes the order file (and, if asked, the memory and cores table) and nothing else.
Fewer than --min days found: writes nothing, rc 3 (the command then keeps the pool's own chain order, never the July file).

  python3 year_order_v1.py --runs <folder of the y_<J> passes> --before YYYYMMDD --view <editions view tsv> --order <out txt>
          [--mem <out tsv>] [--days 14] [--min 3]
  python3 year_order_v1.py --selftest
"""
import hashlib, importlib.util, os, re, sys, tempfile

MEM_ORDER = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'LAYERS', 'scripts', 'onecmd_v1', 'mem_order_v2.py')
MEM_ORDER_SHA16 = '2d4e7144c5343e7b'


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def load_mo(path=None, want=MEM_ORDER_SHA16):
    p = path or MEM_ORDER
    if want and sha16(p) != want:
        raise SystemExit('STOP: %s is not mem_order_v2 %s' % (p, want))
    spec = importlib.util.spec_from_file_location('mem_order_v2_for_year_order', p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def pick(runs, before, days):
    """[(day, [pool logs])]: for each day before `before` (YYYYMMDD) with a pool log, the highest job's log (and its <D>_early log);
    the `days` latest such days, oldest first"""
    best = {}
    for y in os.listdir(runs):
        m = re.match(r'^y_(\d+)$', y)
        rd = os.path.join(runs, y, 'run')
        if not m or not os.path.isdir(rd):
            continue
        J = int(m.group(1))
        for d in os.listdir(rd):
            if not re.match(r'^\d{8}$', d) or d >= before:
                continue
            p = os.path.join(rd, d, 'L0_POOL.log')
            if os.path.isfile(p) and (d not in best or J > best[d][0]):
                e = os.path.join(rd, d + '_early', 'L0_POOL.log')
                best[d] = (J, [p] + ([e] if os.path.isfile(e) else []))
    keep = sorted(best)[-days:] if days > 0 else []
    return [(d, best[d][1]) for d in keep]


def main(a, mo_path=None, mo_sha=MEM_ORDER_SHA16):
    if a[:1] == ['--selftest']:
        return selftest()
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    runs, before, view, oo, mo = opt('--runs'), opt('--before'), opt('--view'), opt('--order'), opt('--mem')
    days, least = int(opt('--days', '14')), int(opt('--min', '3'))
    if not (runs and before and view and oo) or not re.match(r'^\d{8}$', before):
        print(__doc__); return 2
    got = pick(runs, before, days)
    if len(got) < least:
        print('YEAR ORDER: %d days found before %s (at least %d): nothing written' % (len(got), before, least)); return 3
    for f in [oo] + ([mo] if mo else []):
        if os.path.exists(f):
            print('YEAR ORDER: %s exists: nothing written' % f); return 4
    M = load_mo(mo_path, mo_sha)
    pools = [p for _, ps in got for p in ps]
    rows, order, ch = M.make(pools, view)
    head = '# year_order_v1.py: %d days %s to %s (%d pool logs) before %s; mem_order_v2 %s make(): median walls, the longest chain first\n' % (
        len(got), got[0][0], got[-1][0], len(pools), before, sha16(mo_path or MEM_ORDER))
    with open(oo, 'x') as f:
        f.write(head + ''.join('%s\n' % P for P in order))
    if mo:
        with open(mo, 'x') as f:
            f.write(head + 'member\tmb\tpeak_max_mb\twall_med_s\tcpu_med_s\tdays\tcores\n')
            for r in rows:
                f.write('%s\t%d\t%d\t%.1f\t%.1f\t%d\t%.1f\n' % (r['member'], r['mb'], r['peak_max_mb'], r['wall_med_s'], r['cpu_med_s'], r['days'], r['cores']))
    print('YEAR ORDER %s (%s): %d days %s to %s, %d members; first: %s' % (oo, sha16(oo), len(got), got[0][0], got[-1][0], len(order),
          ', '.join('%s %.0f' % (P, ch[P]) for P in order[:6])))
    return 0


FAKE_MO = r'''
import re, statistics
END = re.compile(r'^MEMBER (\S+) (\d{8}) END \S+ rc 0 in ([0-9.]+) s')
def make(pools, view):
    w = {}
    for p in pools:
        for l in open(p):
            m = END.match(l)
            if m and m.group(1) != 'CLOSE':
                w.setdefault(m.group(1), []).append(float(m.group(3)))
    needs = {}
    for l in open(view):
        if l.startswith('#') or l.startswith('producer'):
            continue
        P, n = l.rstrip('\n').split('\t'); needs[P] = [x for x in n.split(',') if x and x != '-']
    med = dict((P, statistics.median(v)) for P, v in w.items())
    kids = dict((P, [Q for Q in med if P in needs.get(Q, [])]) for P in med); memo = {}
    def ch(P):
        if P not in memo:
            memo[P] = med[P] + max([ch(Q) for Q in kids[P]] + [0.0])
        return memo[P]
    order = sorted(med, key=lambda P: (-ch(P), P))
    rows = [dict(member=P, mb=600, peak_max_mb=1, wall_med_s=med[P], cpu_med_s=med[P], days=len(w[P]), cores=1.0) for P in sorted(med)]
    return rows, order, memo
'''


def selftest():
    import contextlib, io
    ok = []
    with tempfile.TemporaryDirectory() as t:
        runs = os.path.join(t, 'year_v1'); mo = os.path.join(t, 'mo.py'); open(mo, 'w').write(FAKE_MO)
        view = os.path.join(t, 'view.tsv'); open(view, 'w').write('producer\tneeds\nA\t-\nB\tA\nF\tB\nP\t-\n')
        def pool(J, d, walls, early=None):
            dd = os.path.join(runs, 'y_%d' % J, 'run', d); os.makedirs(dd, exist_ok=True)
            open(os.path.join(dd, 'L0_POOL.log'), 'w').write(''.join('MEMBER %s %s END 01:00:00 rc 0 in %.1f s, cpu 1.0 s, 0 running, peak 1 MB\n' % (P, d, s) for P, s in walls))
            if early:
                de = dd + '_early'; os.makedirs(de, exist_ok=True)
                open(os.path.join(de, 'L0_POOL.log'), 'w').write(''.join('MEMBER %s %s END 01:00:00 rc 0 in %.1f s, cpu 1.0 s, 0 running, peak 1 MB\n' % (P, d, s) for P, s in early))
        pool(10, '20251201', [('A', 100), ('B', 10), ('F', 10), ('P', 500)])
        pool(11, '20251201', [('A', 1), ('B', 1), ('F', 1), ('P', 1)])               # the newer job of the same day: it counts, not job 10
        pool(11, '20251202', [('B', 10), ('F', 10), ('P', 1)], early=[('A', 1)])      # a split day: A in its early pool
        pool(11, '20251203', [('A', 1), ('B', 1), ('F', 1), ('P', 1)])
        pool(12, '20251204', [('A', 900), ('B', 900), ('F', 900), ('P', 900)])        # the pass's own first day: never read (--before)
        os.makedirs(os.path.join(runs, 'y_11', 'run', '20251203_ahead'))
        got = pick(runs, '20251204', 14)
        ok.append(('pick: the days before --before only, oldest first', [d for d, _ in got] == ['20251201', '20251202', '20251203']))
        ok.append(('pick: the newest job of a day', '/y_11/' in got[0][1][0]))
        ok.append(('pick: a split day gives its early pool too', len(got[1][1]) == 2 and got[1][1][1].endswith('20251202_early/L0_POOL.log')))
        ok.append(('pick: --days keeps the latest', [d for d, _ in pick(runs, '20251204', 2)] == ['20251202', '20251203']))
        def run(args):
            b = io.StringIO()
            with contextlib.redirect_stdout(b):
                rc = main(args, mo_path=mo, mo_sha=None)
            return rc, b.getvalue()
        oo = os.path.join(t, 'ORDER.txt'); mm = os.path.join(t, 'MEM.tsv')
        rc, o = run(['--runs', runs, '--before', '20251204', '--view', view, '--order', oo, '--mem', mm])
        order = [l.strip() for l in open(oo) if l.strip() and not l.startswith('#')] if rc == 0 else []
        ok.append(('rc 0 and the chain order A, B, F before P (P alone, the shorter chain)', rc == 0 and order == ['A', 'B', 'F', 'P']))
        ok.append(('the memory table written when asked', os.path.isfile(mm) and 'member\tmb' in open(mm).read()))
        rc2, _ = run(['--runs', runs, '--before', '20251204', '--view', view, '--order', oo])
        ok.append(('an existing output: rc 4, nothing written', rc2 == 4))
        rc3, _ = run(['--runs', runs, '--before', '20251202', '--view', view, '--order', os.path.join(t, 'O2.txt')])
        ok.append(('fewer than 3 days: rc 3, nothing written', rc3 == 3 and not os.path.exists(os.path.join(t, 'O2.txt'))))
        try:
            load_mo(mo, 'ffffffffffffffff'); pin = False
        except SystemExit:
            pin = True
        ok.append(('a mem_order file not of the pinned sha16: STOP', pin))
        # PLANT: the OLDEST job of a day picked
        src = open(os.path.abspath(__file__)).read()
        bad = src.replace("(d not in best or J > best[d][0])", "(d not in best or J < best[d][0])", 1)
        ns = {'__file__': os.path.abspath(__file__), '__name__': 'plant'}; exec(compile(bad, 'plant', 'exec'), ns)
        caught = '/y_10/' in ns['pick'](runs, '20251204', 14)[0][1][0]
    for n, v in ok:
        print('%s %s' % ('PASS' if v else 'FAIL', n))
    print('%s PLANT (the oldest job picked) caught' % ('PASS' if caught else 'FAIL'))
    n_ok = sum(1 for _, v in ok if v) + caught
    print('UNITS year_order_v1: %d PASS / %d FAIL' % (n_ok, len(ok) + 1 - n_ok))
    return 0 if n_ok == len(ok) + 1 else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
