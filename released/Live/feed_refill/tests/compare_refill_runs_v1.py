#!/usr/bin/env python3
"""compare_refill_runs_v1.py (Live/feed_refill V1.2, LIVE4 31 Oct 2026): the real-data change gate. Two refills of the SAME day (the old
edition's and this home's, into two REFILL_OUT folders) must hold the same parts with the same rows, column by column, and reports equal
in every field but the ones that name a run: feed_known_ns (the second each daily file was checked), started_ns, ended_ns, each part's
sha16 (it covers feed_known_ns) and code (the code that ran).
USE: python3 -B compare_refill_runs_v1.py OUT_OLD OUT_NEW YYYYMMDD   (exit 0 = EQUAL)"""
import json, os, sys


def parts(root, D):
    out = {}
    for stream in ('trade', 'aggTrade'):
        d = os.path.join(root, 'day=%s' % D, stream)
        if os.path.isdir(d):
            out.update({'%s/%s' % (stream, n): os.path.join(d, n) for n in sorted(os.listdir(d)) if n.endswith('.refill.parquet')})
    return out


def table(p):
    import pyarrow.parquet as pq
    t = pq.read_table(p)
    return t.schema.names, t.drop_columns(['feed_known_ns']).to_pylist()


def report(root, name):
    p = os.path.join(root, name)
    if not os.path.exists(p):
        return None
    r = json.load(open(p))
    for k in ('code', 'started_ns', 'ended_ns'):
        r.pop(k, None)
    r['parts'] = [[x[0], x[2]] for x in r.get('parts', [])]          # path and rows; the sha16 covers feed_known_ns
    r.pop('marks', None)                                              # the marks path as given (the same file: marks_sha16 stays)
    return r


def main(a, b, D):
    pa, pb = parts(a, D), parts(b, D); bad = []; rows = 0
    if sorted(pa) != sorted(pb):
        bad.append('parts differ: only old %s, only new %s' % (sorted(set(pa) - set(pb))[:5], sorted(set(pb) - set(pa))[:5]))
    for k in sorted(set(pa) & set(pb)):
        (sa, ra), (sb, rb) = table(pa[k]), table(pb[k])
        if sa != sb or ra != rb:
            bad.append('DIFFERENT %s (schema %s, rows %d vs %d)' % (k, sa == sb, len(ra), len(rb)))
        rows += len(ra)
    for n in ('REFILL_REPORT_%s.json' % D, 'REFILL_REPORT_AGG_%s.json' % D):
        if report(a, n) != report(b, n):
            bad.append('DIFFERENT %s' % n)
    for x in bad:
        print(x)
    print('%s: %d parts, %d rows equal column by column (feed_known_ns aside), reports equal but the run fields; %d differences' % (
        'EQUAL' if not bad else 'NOT EQUAL', len(pa), rows, len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:4]))
