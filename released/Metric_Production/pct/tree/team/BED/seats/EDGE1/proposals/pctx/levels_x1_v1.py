"""OWNER: EDGE1. levels_x1_v1.py: THE PERCENT TABLES OF THE ADD-ON VALUES (PCTX), card LAB3-4.13, plan PLAN_PCTX_V1.md (8bcfa6d2).
ONE RULE, NOT A COPY: the year's builder is used as it is (pct24_y52v3, PCT24 VERIFIED): levels_bin_v2.summarize_fast (the summary
of one producer-day), levels_bin_v4.rows_for (the 24-band cuts of every (name, owner, window, side), record24, pct_rule_v2 4991e0b5,
fifths_rule_v2 1057542b). New here, and only this:
  - RulesX: the rule of a name from the OFFICIAL add-on rule files (team/LAB/code/lab/OFFICIAL_RULES_V1.tsv rows PCT_ADDON_RULES_*,
    each file checked against its sha16 there): class (F04 no table; F01 none 0; F03 the row's none value; F06 no none value),
    clock (STEP_5S, STEP_30S, STEP_60S; 'as S05' takes S05's), windows (14, 30 or both), min_count (the row's, coin or MARKET);
  - the X1 reader: a group-day is built when its SEAL_X1_<D>_<G>.tsv and <G>.parquet are there; only the names with a table read;
  - the windows of each name (a 30-only name gets no 14 rows): levels_bin_v4.rows_for called once per set of windows;
  - ONE file a day: <out>/day=<D>/X1.parquet, metric = the METRICS code 'X1.<G>.<Sxx>' (so lab3/bands.py PctTable finds the group
    'X1' = metric.split('.')[0]); the columns and writer of levels_bin_v3 (sorted columns, zstd); one worker per group writes
    <out>/_parts/day=<D>/<G>.parquet (kept), then the merge writes the day's X1.parquet by rename.
USE  python3 -B levels_x1_v1.py <x1 root> <out root> <lab code dir> <first day> <last day> [groups BOOKX,COST,...] [workers 6]
     (PYTHONPATH: the lab code dir (pct_rule_v2, fifths_rule_v2) and the folder of levels_bin_v1..v4)"""
import hashlib
import os
import re
import sys
import time
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
PCT = os.path.normpath(os.path.join(HERE, '..', 'pct'))                    # levels_bin_v1..v4 (EDGE1's year builder)
for _p in (HERE, PCT):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import levels_bin_v1 as V1  # noqa: E402
import levels_bin_v2 as V2B  # noqa: E402
import levels_bin_v3 as L3  # noqa: E402
import levels_bin_v4 as L4  # noqa: E402

US = V1.US
PREFIX = 'X1.'                                                                  # the METRICS codes of the add-ons: 'X1.<G>.<Sxx>'
BACK_EXTRA = 0                                                                  # a mutant hook only (mutate_levels_x1_v1.py): days kept beyond the longest window
GROUPS = ('BOOKX', 'COST', 'POSX', 'VOLX', 'LIQX', 'RETX')
STEPS = {'STEP_5S': 5, 'STEP_30S': 30, 'STEP_60S': 60}
TABLE = ('F01', 'F03', 'F06')
SIDE_ORDER = {'pooled': 0, 'minus': 1, 'plus': 2}
READ_COLS = ['name', 'coin', 'as_of_us', 'value_kind', 'value_f64', 'known_at_us']


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def _tsv(path):
    with open(path, encoding='utf-8') as f:
        t = [l.rstrip('\n').split('\t') for l in f if not l.startswith('#')]
    head = [c.split(' ')[0] for c in t[0]]
    return head, [dict(zip(head, r)) for r in t[1:] if any(x.strip() for x in r)]


def _lead_int(s):
    m = re.match(r'\s*([\d,]+)', s or '')
    return int(m.group(1).replace(',', '')) if m else None


def _lead_num(s):
    m = re.match(r'\s*([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)', s or '')
    return Decimal(m.group(1)) if m else None


def _windows(s):
    return tuple(int(x) for x in re.findall(r'\b(14|30)\b', (s or '').split('(')[0]))


class RulesX:
    """the add-on rule files of OFFICIAL_RULES_V1 as the interface levels_bin_v2/v4 read (classify_for, step, fires)"""

    def __init__(self, lab, official='OFFICIAL_RULES_V1.tsv', files=None):
        self.files = []
        if files is None:
            _, off = _tsv(os.path.join(lab, official))
            for r in off:
                if r['file'].startswith('PCT_ADDON_RULES_') and r['status'] == 'OFFICIAL':
                    p = os.path.join(lab, r['file'])
                    got = sha16(p)
                    if got != r['sha16']:
                        raise ValueError('%s: sha16 %s, OFFICIAL_RULES says %s' % (r['file'], got, r['sha16']))
                    self.files.append((r['file'], got))
        else:
            self.files = [(os.path.basename(p), sha16(p)) for p in files]
        self.rows, self.odd = {}, []
        for fn, _ in self.files:
            head, body = _tsv(os.path.join(lab, fn) if files is None else [p for p in files if os.path.basename(p) == fn][0])
            gk = 'group' if 'group' in head else 'producer'
            for d in body:
                k = (d[gk], d['name'])
                if k in self.rows:
                    raise ValueError('%s %s: two rules (%s)' % (k[0], k[1], fn))
                self.rows[k] = dict(d, _file=fn)
        self.rule = {}
        for (G, name), d in self.rows.items():
            c = d['class']
            if c == 'F04':
                self.rule[(G, name)] = dict(cls=c)
                continue
            if c not in TABLE:
                raise ValueError('%s %s: class %r' % (G, name, c))
            ck = d['clock'].strip()
            ref = re.match(r'as (S\d\d)\b', ck)
            if ref:
                ck = self.rows[(G, ref.group(1))]['clock'].strip()
                self.odd.append('%s %s: clock %r read as %s\'s' % (G, name, d['clock'][:20], ref.group(1)))
            step = STEPS.get(ck.split(' ')[0])
            if step is None:
                raise ValueError('%s %s: clock %r' % (G, name, d['clock']))
            win = _windows(d['windows'])
            mc = _lead_int(d['min_count'])
            if not win or mc is None:
                raise ValueError('%s %s: windows %r, min_count %r' % (G, name, d['windows'], d['min_count']))
            if c == 'F06':
                none = None
            else:
                none = _lead_num(d['none_value'])
                if none is None and c == 'F01':
                    none = Decimal('0')
                if none is None:
                    raise ValueError('%s %s: class %s with none value %r' % (G, name, c, d['none_value']))
            if d['none_value'].strip() not in ('', '0') and not re.fullmatch(r'\s*[-+.\deE]+\s*', d['none_value']):
                self.odd.append('%s %s: none value %r read as %s' % (G, name, d['none_value'][:30], none))
            self.rule[(G, name)] = dict(cls=c, step=step * US, windows=win, min_count=mc, none=none,
                                        scope=d.get('scope', ''), signed=d.get('signed', ''))
        self.step = {(PREFIX + G, n): r['step'] for (G, n), r in self.rule.items() if 'step' in r}
        self.fires = set()
        self.prods = [PREFIX + G for G in sorted({G for (G, n), r in self.rule.items() if r['cls'] in TABLE})]

    @staticmethod
    def group(P):
        return P[len(PREFIX):] if PREFIX and P.startswith(PREFIX) else P

    def table_names(self, G):
        return sorted(n for (g, n), r in self.rule.items() if g == G and r['cls'] in TABLE)

    def windows_of(self, P, name):
        r = self.rule.get((self.group(P), name))
        return r['windows'] if r and r['cls'] in TABLE else ()

    def classify_for(self, P, name, who):
        r = self.rule.get((self.group(P), name))
        if r is None:
            return 'F05', dict(written='yes', fifth='no'), None                 # a name the rule files do not hold: NOT_LISTED
        if r['cls'] == 'F04':
            return 'F04', dict(written='no', fifth='no'), None
        mc = str(r['min_count'])
        return r['cls'], dict(written='yes', fifth='yes', min_count=mc, min_count_market=mc, min_count_fires=mc), r['none']

    def by_owner(self, P, name):
        return False


def x1_paths(x1, G, d):
    day = os.path.join(x1, 'day=%s' % d)
    return os.path.join(day, G + '.parquet'), os.path.join(day, 'SEAL_X1_%s_%s.tsv' % (d, G))


def read_day(x1, G, d, names):
    """one sealed group-day of X1, the names with a table only (None: not built)"""
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    p, seal = x1_paths(x1, G, d)
    if not (os.path.exists(p) and os.path.exists(seal)):
        return None
    t = pq.read_table(p, columns=READ_COLS)
    keep = pc.is_in(pc.cast(t.column('name'), pa.string()), value_set=pa.array(sorted(names), pa.string()))
    return t.filter(keep)


def summary(x1, G, d, rules):
    t = read_day(x1, G, d, rules.table_names(G))
    if t is None:
        return None
    return dict(day=d, producer=PREFIX + G, edition='x1', rows=V2B.summarize_fast(t, PREFIX + G, rules, d))


def rows_for_x1(P, D, sD, sums, rules):
    """levels_bin_v4.rows_for, once per set of windows (a name gets rows for its own windows only); sorted rows"""
    by = {}
    for (name, who) in sD['rows']:
        w = rules.windows_of(P, name)
        if w:
            by.setdefault(w, set()).add(name)
    rows = []
    for w in sorted(by):
        sub = dict(sD, rows={k: v for k, v in sD['rows'].items() if k[0] in by[w]})
        rows += L4.rows_for(P, D, sub, sums, rules, list(w))
    rows.sort(key=lambda r: (r['metric'], r['owner'], r['window'], SIDE_ORDER[r['side']]))
    return rows


def write_rows(rows, path):
    """levels_bin_v3's writer: sorted columns, pyarrow types from the values, zstd; by rename"""
    import pyarrow as pa
    import pyarrow.parquet as pq
    cols = sorted({k for r in rows for k in r}) or ['metric']
    tab = pa.table({c: [r.get(c) for r in rows] for c in cols})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.part%d' % os.getpid()
    pq.write_table(tab, tmp, compression='zstd')
    os.replace(tmp, path)


def part_path(out, D, G):
    return os.path.join(out, '_parts', 'day=%s' % D, G + '.parquet')


def worker(args):
    """one group over every day, in order, its window of summaries in memory (levels_bin_v3.worker's way, X1 days)"""
    G, days, x1, out, lab, paths = args
    for p in paths:
        if p not in sys.path:
            sys.path.insert(0, p)
    rules = RulesX(lab)
    P = PREFIX + G
    W = max([max(rules.windows_of(P, n)) for n in rules.table_names(G)] or [0]) + BACK_EXTRA
    mem = {}
    t_s = t_c = 0.0
    done = rows_n = 0
    import resource

    def summ(d):
        if d not in mem:
            mem[d] = summary(x1, G, d, rules)
        return mem[d]
    for D in days:
        fin = part_path(out, D, G)
        if os.path.exists(fin):
            continue
        t0 = time.perf_counter()
        sD = summ(D)
        sums = {}
        for j in range(1, W + 1):
            d = V1.shift(D, -j)
            s = summ(d)
            if s is not None:
                sums[d] = s
        for d in [d for d in mem if d < V1.shift(D, -W)]:
            del mem[d]
        t1 = time.perf_counter()
        rows = rows_for_x1(P, D, sD, sums, rules) if sD is not None else []
        t2 = time.perf_counter()
        t_s += t1 - t0
        t_c += t2 - t1
        write_rows(rows, fin)
        done += 1
        rows_n += len(rows)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    peak_mb = peak / (1 << 20) if sys.platform == 'darwin' else peak / 1024
    return G, done, rows_n, round(t_s, 1), round(t_c, 1), round(peak_mb)


def merge_day(out, D, groups):
    """the day's X1.parquet from the groups' parts (every part there, else not written); rows sorted"""
    import pyarrow.parquet as pq
    fin = os.path.join(out, 'day=%s' % D, 'X1.parquet')
    if os.path.exists(fin):
        return 'ALREADY'
    parts = [part_path(out, D, G) for G in groups]
    if not all(os.path.exists(p) for p in parts):
        return 'PARTS MISSING %s' % ','.join(G for G, p in zip(groups, parts) if not os.path.exists(p))
    rows = []
    for p in parts:
        rows += [r for r in pq.read_table(p).to_pylist() if r.get('metric') is not None]
    if not rows:
        return 'NO ROWS'
    rows.sort(key=lambda r: (r['metric'], r['owner'], r['window'], SIDE_ORDER[r['side']]))
    write_rows(rows, fin)
    return '%d rows' % len(rows)


def main(a):
    import concurrent.futures as CF
    x1, out, lab, first, last = a[:5]
    groups = a[5].split(',') if len(a) > 5 and a[5] else list(GROUPS)
    workers = int(a[6]) if len(a) > 6 else len(groups)
    days = L3.days_between(first, last)
    rules = RulesX(lab)
    me = [os.path.abspath(__file__)] + [m.__file__ for m in (V1, V2B, L3, L4)]
    import fifths_rule_v2
    import pct_rule_v2
    for p in me + [pct_rule_v2.__file__, fifths_rule_v2.__file__]:
        print('CODE %s %s' % (sha16(p), p), flush=True)
    for fn, s in rules.files:
        print('RULES %s %s' % (s, fn), flush=True)
    for o in rules.odd:
        print('READ AS %s' % o, flush=True)
    for G in groups:
        print('TABLE %s: %s' % (G, ', '.join('%s %s %s w%s mc%d %ss' % (n, rules.rule[(G, n)]['cls'], rules.rule[(G, n)]['none'],
              '+'.join(map(str, rules.rule[(G, n)]['windows'])), rules.rule[(G, n)]['min_count'], rules.rule[(G, n)]['step'] // US)
              for n in rules.table_names(G))), flush=True)
    print('PCTX v1: %d days %s to %s, groups %s, %d workers' % (len(days), first, last, ','.join(groups), workers), flush=True)
    t0 = time.perf_counter()
    paths = [p for p in sys.path if p]
    jobs = [(G, days, x1, out, lab, paths) for G in groups]
    ex = CF.ProcessPoolExecutor(workers) if workers > 0 else None                # workers 0: in this process (the tests)
    try:
        for G, done, n, ts, tc, pk in (ex.map(worker, jobs) if ex else map(worker, jobs)):
            print('  %-6s %3d days, %d rows; summaries %7.1f s, cuts %7.1f s; peak %d MB; %.0f s since start' % (
                G, done, n, ts, tc, pk, time.perf_counter() - t0), flush=True)
    finally:
        if ex:
            ex.shutdown()
    t1 = time.perf_counter()
    for D in days:
        print('MERGE %s %s' % (D, merge_day(out, D, groups)), flush=True)
    print('PCTX v1 DONE %.0f s (merge %.1f s)' % (time.perf_counter() - t0, time.perf_counter() - t1), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
