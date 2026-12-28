#!/usr/bin/env python3
"""mem_order_v2.py (LAYERS, 11 Oct 2026, PAPER F258) = mem_order_v1.py (bf7f0ceac3fabaab) with ONE addition (ARCH 09:18:25Z F6: the cores
fixed too): the table's column cores = the MEDIAN of cpu over wall of the member's runs of 10 s or more in the given pools (no such run: the
largest cpu over wall, at least 1.0), rounded to 0.1, at least 1.0; the test home's register carries it (day_build_v58 takes cores only from
the row and the pools since DB2_PEAKS_SINCE). EDITION 1's TEXT: the memory table and the order file of a layer 0 pool, from the pools of the SAME
coin count (the one command's --mem-table and --order-file, edition 3). Read only: it reads pool logs and an editions view, writes 2 files.

  python3 mem_order_v2.py --view <editions view tsv> --mem <out tsv> --order <out txt> <pool log> [<pool log> ...]
          [--margin 1.10] [--plus 300] [--floor 600]
  python3 mem_order_v2.py --selftest

MEM (member, mb, peak_max_mb, wall_med_s, cpu_med_s, days, cores): each member counted at its HIGHEST peak in the given pools (the END lines
rc 0) times the margin plus a fixed amount, rounded up to 100 MB, at least the floor; never the highest of any coin count (the day build's
count since DB2_PEAKS_SINCE mixes them: 8 Oct counted D5 at 29,200 MB for a 225 MB day). A member in no given pool is not in the table
(the one command then keeps the plan's MB and says so).
ORDER (one member a line): the longest chain first: a member's median wall plus the longest chain of the members that need it (the view's
needs column, same-day needs only), ties by name; every member of the table, so the pool's July file is not used."""
import math, re, statistics, sys

END = re.compile(r'^MEMBER (\S+) (\d{8}) END \S+ rc 0 in ([0-9.]+) s, cpu ([0-9.]+) s, \d+ running, peak (\d+) MB')


def read_pools(paths):
    """{member: [(day, wall, cpu, peak)]} from the END lines rc 0 (the close left out)"""
    out = {}
    for p in paths:
        for l in open(p, errors='replace'):
            m = END.match(l)
            if m and m.group(1) != 'CLOSE':
                out.setdefault(m.group(1), []).append((m.group(2), float(m.group(3)), float(m.group(4)), int(m.group(5))))
    return out


def read_needs(view):
    rows = [l.rstrip('\n').split('\t') for l in open(view) if l.strip() and not l.startswith('#')]
    h = rows[0]; out = {}
    for r in rows[1:]:
        d = dict(zip(h, r))
        out[d['producer']] = [x for x in (d.get('needs') or '-').split(',') if x and x != '-' and '@' not in x]
    return out


def mem_mb(peak, margin, plus, floor):
    return max(floor, int(math.ceil((peak * margin + plus) / 100.0)) * 100)


def cores_of(r):
    """edition 2: the median cpu over wall of the runs of 10 s or more; none: the largest cpu over wall; rounded to 0.1, at least 1.0"""
    long_ = [x[2] / x[1] for x in r if x[1] >= 10]
    c = statistics.median(long_) if long_ else max([x[2] / x[1] for x in r if x[1] > 0] + [1.0])
    return max(1.0, round(c, 1))


def chain_order(walls, needs):
    """the longest chain first: wall(P) + the longest chain of the members that need P"""
    kids = dict((P, [Q for Q in walls if P in needs.get(Q, [])]) for P in walls)
    memo = {}

    def ch(P, seen=()):
        if P in seen:
            raise SystemExit('STOP: a cycle in the needs at %s' % P)
        if P not in memo:
            memo[P] = walls[P] + max([ch(Q, seen + (P,)) for Q in kids[P]] + [0.0])
        return memo[P]
    return sorted(walls, key=lambda P: (-ch(P), P)), memo


def make(pools, view, margin=1.10, plus=300, floor=600):
    runs = read_pools(pools); needs = read_needs(view)
    rows = []
    for P in sorted(runs):
        r = runs[P]
        rows.append(dict(member=P, mb=mem_mb(max(x[3] for x in r), margin, plus, floor), peak_max_mb=max(x[3] for x in r),
                         wall_med_s=statistics.median(x[1] for x in r), cpu_med_s=statistics.median(x[2] for x in r), days=len(r), cores=cores_of(r)))
    order, ch = chain_order(dict((x['member'], x['wall_med_s']) for x in rows), needs)
    return rows, order, ch


def main(a):
    if a[:1] == ['--selftest']:
        return selftest()
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    view, mo, oo = opt('--view'), opt('--mem'), opt('--order')
    margin, plus, floor = float(opt('--margin', '1.10')), int(opt('--plus', '300')), int(opt('--floor', '600'))
    skip = {'--view', '--mem', '--order', '--margin', '--plus', '--floor'}
    pools = [x for i, x in enumerate(a) if x not in skip and (i == 0 or a[i - 1] not in skip)]
    if not (view and mo and oo and pools):
        print(__doc__); return 2
    rows, order, ch = make(pools, view, margin, plus, floor)
    head = '# mem_order_v2.py: %d pools (%s); margin %.2f, plus %d MB, floor %d MB\n' % (len(pools), ' '.join(pools), margin, plus, floor)
    with open(mo, 'x') as f:
        f.write(head + 'member\tmb\tpeak_max_mb\twall_med_s\tcpu_med_s\tdays\tcores\n')
        for r in rows:
            f.write('%s\t%d\t%d\t%.1f\t%.1f\t%d\t%.1f\n' % (r['member'], r['mb'], r['peak_max_mb'], r['wall_med_s'], r['cpu_med_s'], r['days'], r['cores']))
    with open(oo, 'x') as f:
        f.write(head.replace('\n', '; the longest chain first (median wall + the chain of the members that need it)\n'))
        f.write(''.join('%s\n' % P for P in order))
    print('MEM %s: %d members, counted %d MB in all (the peaks %d MB); ORDER %s: %s' % (mo, len(rows), sum(r['mb'] for r in rows),
          sum(r['peak_max_mb'] for r in rows), oo, ', '.join('%s %.0f' % (P, ch[P]) for P in order[:8])))
    return 0


def selftest():
    import os, tempfile
    t = tempfile.mkdtemp(prefix='mem_order_'); ok = []
    lg = lambda d, rows: ''.join('MEMBER %s %s END 01:00:00 rc %d in %.1f s, cpu %.1f s, 1 running, peak %d MB\n' % (P, d, rc, w, c, pk) for P, rc, w, c, pk in rows)
    open(t + '/a.log', 'w').write(lg('20260914', [('A1', 0, 30, 60, 1000), ('A2', 0, 50, 50, 2000), ('C1', 0, 100, 120, 4000), ('C2', 0, 50, 40, 500)])
                                  + 'MEMBER CLOSE 20260914 END 01:00:00 rc 6 in 60.0 s, cpu 300.0 s, 0 running, peak 9000 MB\n')
    open(t + '/b.log', 'w').write(lg('20260916', [('A1', 0, 40, 70, 1500), ('A2', 0, 70, 60, 1800), ('C1', 1, 999, 999, 99999), ('C2', 0, 60, 50, 520)]))
    open(t + '/v.tsv', 'w').write('# view\nproducer\tneeds\tkind\nA1\t-\tb\nA2\tA1\tb\nC1\t-\tb\nC2\tC1,A2@-1\tb\n')
    rows, order, ch = make([t + '/a.log', t + '/b.log'], t + '/v.tsv')
    R = dict((r['member'], r) for r in rows)
    ok.append(('the highest peak of the given pools, times 1.10 plus 300, up to 100 MB, at least 600; rc 0 only; the close left out',
               R['A1']['mb'] == 2000 and R['A2']['mb'] == 2500 and R['C1']['mb'] == 4700 and R['C1']['days'] == 1 and R['C2']['mb'] == 900 and 'CLOSE' not in R))
    ok.append(('the median wall and cpu', R['A1']['wall_med_s'] == 35 and R['A2']['cpu_med_s'] == 55))
    ok.append(('edition 2: cores = the median cpu over wall of the runs of 10 s or more (A1: 60/30, 70/40 -> 1.9), at least 1.0 (C2: 0.8, 0.8 -> 1.0)',
               R['A1']['cores'] == 1.9 and R['C2']['cores'] == 1.0 and R['C1']['cores'] == 1.2))
    ok.append(('the longest chain first: C1 (100 + C2 55) before A1 (35 + A2 60), same-day needs only (A2@-1 is no edge)',
               order == ['C1', 'A1', 'A2', 'C2'] and ch['C1'] == 155 and ch['A1'] == 95))
    rc = main(['--view', t + '/v.tsv', '--mem', t + '/M.tsv', '--order', t + '/O.txt', t + '/a.log', t + '/b.log'])
    ok.append(('the files: the table with its columns, the order one name a line', rc == 0 and open(t + '/M.tsv').read().split('\n')[1].split('\t') == ['member', 'mb', 'peak_max_mb', 'wall_med_s', 'cpu_med_s', 'days', 'cores']
               and [l for l in open(t + '/O.txt').read().split('\n') if l and not l.startswith('#')] == ['C1', 'A1', 'A2', 'C2']))
    try:
        main(['--view', t + '/v.tsv', '--mem', t + '/M.tsv', '--order', t + '/O2.txt', t + '/a.log']); ok.append(('an existing output is never written over', False))
    except FileExistsError:
        ok.append(('an existing output is never written over', True))
    open(t + '/v2.tsv', 'w').write('producer\tneeds\nA1\tA2\nA2\tA1\nC1\t-\nC2\t-\n')
    try:
        make([t + '/a.log'], t + '/v2.tsv'); ok.append(('a cycle in the needs stops (planted)', False))
    except SystemExit:
        ok.append(('a cycle in the needs stops (planted)', True))
    for n, v in ok:
        print('%s %s' % ('PASS' if v else 'FAIL', n))
    print('UNITS mem_order_v2: %d PASS / %d FAIL' % (sum(1 for _, v in ok if v), sum(1 for _, v in ok if not v)))
    return 0 if all(v for _, v in ok) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
