#!/usr/bin/env python3
"""bench_daytab_v1.py (UI, 21 Oct 2026; kanban 6.2 step 4): THE TWO DAY PAGES ON THE SAME DAY AND COIN, in one fresh process (so the
first answer of each is truly cold), and do they say the same?
  OLD   u2_read.l0b_day_page (the text layer 0B on WDBLACK; the landed UI2 tree)
  NEW   u2_lab3day.day_page (lab_days through lab3.days; the staged module)
For each page: the build seconds (cold, then warm x2), the JSON seconds and bytes, the series count. Then, for every picked id both pages
answer: rows, and how many rows differ in as_of_us, v (as numbers when both are numbers, else as text), empty_reason, stale. A difference is
printed with its first 3 cases (rule 18: compare a rebuild with the old output before calling it done). Nothing is written but --out.
USE: python3 -B bench_daytab_v1.py --ui2-code <ui2_20260817/code> --staged <dir holding u2_lab3day.py> --day D --coin C --m ids --out DIR"""
import argparse, json, math, os, sys, time


def num(x):
    try:
        f = float(x)
        return f if math.isfinite(f) else None
    except (TypeError, ValueError):
        return None


def same(a, b):
    fa, fb = num(a), num(b)
    if fa is not None and fb is not None:
        return fa == fb or abs(fa - fb) <= 1e-12 * max(1.0, abs(fa), abs(fb))
    return str(a) == str(b)


def timed(fn, params, n):
    out = []
    for i in range(n):
        t0 = time.perf_counter(); pay = fn(dict(params)); t1 = time.perf_counter()
        body = json.dumps(pay).encode(); t2 = time.perf_counter()
        out.append({'try': i + 1, 'build_s': round(t1 - t0, 3), 'json_s': round(t2 - t1, 3), 'bytes': len(body),
                    'series': len(pay.get('series') or []), 'names': len(pay.get('names') or []), 'card': (pay.get('card') or {}).get('word', '')})
    return pay, out


def compare(old, new):
    o = {s['id']: s for s in old.get('series') or []}; n = {s['id']: s for s in new.get('series') or []}
    rows = []
    for sid in sorted(set(o) | set(n)):
        a, b = o.get(sid), n.get(sid)
        if a is None or b is None:
            rows.append({'id': sid, 'only': 'old' if b is None else 'new'}); continue
        if b.get('card') or a.get('card'):
            rows.append({'id': sid, 'old_card': (a.get('card') or {}).get('word'), 'new_card': (b.get('card') or {}).get('word')}); continue
        ia = {x: i for i, x in enumerate(a['as_of_us'])}; ib = {x: i for i, x in enumerate(b['as_of_us'])}
        both = [x for x in a['as_of_us'] if x in ib]
        d = {'id': sid, 'old_rows': len(a['v']), 'new_rows': len(b['v']), 'as_of_only_old': len(set(ia) - set(ib)),
             'as_of_only_new': len(set(ib) - set(ia)), 'v_differ': 0, 'reason_differ': 0, 'stale_differ': 0, 'cases': []}
        for x in both:
            i, j = ia[x], ib[x]
            if not same(a['v'][i], b['v'][j]):
                d['v_differ'] += 1
                if len(d['cases']) < 3:
                    d['cases'].append(['v', x, a['v'][i], b['v'][j]])
            if (a['empty_reason'][i] or '') != (b['empty_reason'][j] or ''):
                d['reason_differ'] += 1
                if len(d['cases']) < 3:
                    d['cases'].append(['reason', x, a['empty_reason'][i], b['empty_reason'][j]])
            if str(a['stale'][i]) != str(b['stale'][j]):
                d['stale_differ'] += 1
        for side, ix, other in (('old', ia, ib), ('new', ib, ia)):
            miss = [x for x in ix if x not in other][:2]
            for x in miss:
                if len(d['cases']) < 5:
                    d['cases'].append(['only_' + side, x])
        rows.append(d)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ui2-code', required=True)
    ap.add_argument('--staged', required=True)
    ap.add_argument('--day', required=True)
    ap.add_argument('--coin', required=True)
    ap.add_argument('--m', default=None)
    ap.add_argument('--times', type=int, default=3)
    ap.add_argument('--out', required=True)
    ap.add_argument('--profile', action='store_true', help='cProfile the NEW cold answer: the 25 slowest by cumulative time')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    os.chdir(a.ui2_code)
    sys.path.insert(0, a.staged); sys.path.insert(1, a.ui2_code)
    params = {'day': a.day, 'coin': a.coin}
    if a.m is not None:
        params['m'] = a.m
    t0 = time.perf_counter(); import u2_lab3day as L3; t_imp_new = time.perf_counter() - t0
    t0 = time.perf_counter(); import u2_read as R; t_imp_old = time.perf_counter() - t0
    print('IMPORT u2_lab3day %.3f s (%s), u2_read %.3f s' % (t_imp_new, L3.__file__, t_imp_old), flush=True)
    if a.profile:
        import cProfile, pstats, io
        pr = cProfile.Profile(); pr.enable(); L3.day_page(dict(params)); pr.disable()
        buf = io.StringIO(); pstats.Stats(pr, stream=buf).sort_stats('cumulative').print_stats(25)
        print('PROFILE NEW cold:\n' + '\n'.join(l[:200] for l in buf.getvalue().splitlines()[:60]), flush=True)
    new, tn = timed(L3.day_page, params, a.times)
    for r in tn:
        print('NEW try %(try)d: build %(build_s).3f s, json %(json_s).3f s, %(bytes)d bytes, series %(series)d, names %(names)d, card %(card)s' % r, flush=True)
    old, to = timed(R.l0b_day_page, params, a.times)
    for r in to:
        print('OLD try %(try)d: build %(build_s).3f s, json %(json_s).3f s, %(bytes)d bytes, series %(series)d, names %(names)d, card %(card)s' % r, flush=True)
    cmp_rows = compare(old, new)
    for r in cmp_rows:
        print('SAME? %s' % json.dumps(r), flush=True)
    tag = '%s_%s_%s' % (a.day, a.coin, 'picks' if a.m else 'open')
    with open(os.path.join(a.out, 'BENCH_%s.json' % tag), 'w') as f:
        json.dump({'params': params, 'new': tn, 'old': to, 'compare': cmp_rows, 'new_defaults': new.get('defaults'),
                   'old_defaults': old.get('defaults'), 'new_memory': new.get('memory')}, f, indent=1)
    with open(os.path.join(a.out, 'NEW_%s.json' % tag), 'w') as f:
        json.dump(new, f)
    print('BENCH %s written: %s' % (tag, a.out), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
