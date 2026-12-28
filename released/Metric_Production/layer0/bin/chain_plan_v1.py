#!/usr/bin/env python3
"""chain_plan_v1.py (Metric_Production / layer0 V1.0, LAYERS 30 Oct 2026): the nightly layer-0 job's chain plan (its inline CHAINPY, V18,
V21 news guard, V29 fire guard, V31B known news gaps), unchanged, as a file of this home with units. From the year's own record
(YEAR_DAYS.tsv: utc day tag verdict seal files bytes test job note): the day after the last PASS (A), the pass end (B, at most n days and
the cap) and the prepare-ahead end (P), shortened to the whole news days and the unbroken fire files. Prints one line:
  RUN A B P | DONE A | NEWS A <last whole or window_D> | FIRES A <last> | STOP A <job> | BAD <why>
  python3 -B chain_plan_v1.py <YEAR_DAYS.tsv> <cap> <n> <first job of this chain> [<news manifest> [<fire folder> [<known news gaps>]]]
  python3 -B chain_plan_v1.py --selftest"""
import sys


def plan(argv):
    import sys
    sys.argv = ['chain_plan'] + argv
    import sys, datetime as dt
    f, cap, n, fj = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    nm = sys.argv[5] if len(sys.argv) > 5 else ''
    rows = [l.rstrip('\n').split('\t') for l in open(f) if l[:1].isdigit()]
    p = [r[1] for r in rows if len(r) > 8 and r[3] == 'PASS']
    if not p:
        print('BAD no PASS row'); sys.exit(0)
    D = lambda s: dt.datetime.strptime(s, '%Y%m%d'); S = lambda x: x.strftime('%Y%m%d')
    A = S(D(max(p)) + dt.timedelta(1))
    if A > cap:
        print('DONE', A); sys.exit(0)
    fl = [r for r in rows if len(r) > 8 and r[1] == A and r[3] == 'FAIL' and r[8].isdigit() and int(r[8]) >= fj]
    if fl:
        print('STOP', A, fl[-1][8]); sys.exit(0)
    B = min(S(D(A) + dt.timedelta(n - 1)), cap); P = min(S(D(B) + dt.timedelta(3)), cap)
    if nm:                                                   # V21 THE NEWS GUARD
        import csv, collections
        st = collections.defaultdict(set)
        for r in csv.reader(open(nm)):
            if len(r) > 1 and r[0][:2] == '20' and r[1] == 'OK':
                st[r[0][:8]].add(r[0])
        kg = sys.argv[7] if len(sys.argv) > 7 else ''                                       # V31B: a ruled known gap counts as present
        if kg:
            for l in open(kg):
                c = l.rstrip('\n').split('\t')
                if c[0][:2] == '20' and len(c[0]) == 14:
                    st[c[0][:8]].add(c[0])
        whole = lambda x: len(st.get(S(x), ())) >= 96
        bad = [S(D(A) - dt.timedelta(k)) for k in range(7, 0, -1) if not whole(D(A) - dt.timedelta(k))]
        if bad:
            print('NEWS', A, 'window_' + bad[0]); sys.exit(0)
        d = D(A)
        while whole(d):
            d += dt.timedelta(1)
        NT = S(d - dt.timedelta(1))
        if NT < A:
            print('NEWS', A, NT); sys.exit(0)
        B = min(B, NT); P = min(P, NT)
    fd = sys.argv[6] if len(sys.argv) > 6 else ''
    if fd:                                                   # V29 THE FIRE GUARD (FAILURES_V7 165)
        import os
        hasf = lambda x: any(os.path.isfile(os.path.join(fd, 'layer2_fires_%s.jsonl%s' % (S(x), z))) for z in ('', '.gz'))
        if not hasf(D(A)):
            print('FIRES', A, 'none'); sys.exit(0)
        d = D(A)
        while hasf(d) and S(d) < P:
            d += dt.timedelta(1)
        FT = S(d) if hasf(d) else S(d - dt.timedelta(1))
        B = min(B, FT); P = min(P, FT)
    print('RUN', A, B, P)


def selftest():
    import io, os, tempfile, contextlib
    t = tempfile.mkdtemp(prefix='chainplan_'); res = []
    yd = os.path.join(t, 'YEAR_DAYS.tsv')
    open(yd, 'w').write('utc\tday\ttag\tverdict\tseal\tfiles\tbytes\ttest\tjob\tnote\n'
                        '2026-10-28T00:00Z\t20261027\tr1\tPASS\tx\t1\t1\t-\t100\t-\n'
                        '2026-10-29T00:00Z\t20261028\tr1\tPASS\tx\t1\t1\t-\t101\t-\n')
    def run(argv):
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            try:
                plan(argv)
            except SystemExit:
                pass
        return o.getvalue().strip()
    res.append(('P1 the day after the last PASS, n days, the cap', run([yd, '20261031', '2', '200']) == 'RUN 20261029 20261030 20261031'))
    res.append(('P2 past the cap: DONE', run([yd, '20261028', '2', '200']).startswith('DONE 20261029')))
    open(yd, 'a').write('2026-10-30T00:00Z\t20261029\tr1\tFAIL\tx\t1\t1\t-\t201\t-\n')
    res.append(('P3 a FAIL of this chain stops it', run([yd, '20261031', '2', '200']) == 'STOP 20261029 201'))
    res.append(('P4 a FAIL of an earlier chain does not', run([yd, '20261031', '2', '300']).startswith('RUN 20261029')))
    fd = os.path.join(t, 'fires'); os.makedirs(fd)
    nm = os.path.join(t, 'news.csv'); open(nm, 'w').write('')
    res.append(('P5 no whole news before the day: NEWS', run([yd, '20261031', '2', '300', nm, fd]).startswith('NEWS 20261029')))
    for n, k in res:
        print(('OK   ' if k else 'FAIL ') + n)
    bad = [n for n, k in res if not k]
    print('%d of %d OK' % (len(res) - len(bad), len(res)))
    return 0 if not bad else 1


if __name__ == '__main__':
    if sys.argv[1:2] == ['--selftest']:
        sys.exit(selftest())
    plan(sys.argv[1:])
