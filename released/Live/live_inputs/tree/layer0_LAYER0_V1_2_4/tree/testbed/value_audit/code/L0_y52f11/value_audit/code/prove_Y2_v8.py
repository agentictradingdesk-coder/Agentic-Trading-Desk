#!/usr/bin/env python3
"""prove_Y2_v8.py (HCK2 for the JUDGE, 6 Oct 2026; PAPER F258). EDITION 8, IMPORT ONLY (FOR HCK2 22:22:56Z) = prove_Y2_v7.py
(47201bb6c44d562f) line for line with these changes only: Y2 and Y1 are the editions in force, loaded through code/edition_loader_v1.py
(EL.load('Y2'), EL.load('Y1')), never by file name. digest() unchanged. Edition 7's docstring follows.

prove_Y2_v7.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 7 = prove_Y2_v6.py (af23654cb74427e1) with its two faults found by
runner jobs 6661 and 6662 fixed: raw_fids() read RF (prod_reader_fire_list_v1) that edition 6 never imported (NameError after T3 and T4: no
FID line, no T5), and its T3 line named oracle_Y2_v3 where it ran oracle_Y2_v4. Edition 6 follows.
prove_Y2_v6.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 6 = prove_Y2_v4.py for prod_Y2_v4 on prod_Y1_v4 (CARD_Y2_V7
rule 17, THE FIRE ID FORM): the plant item fadew:<id>:<COIN>:<t>:<w30|w40>[:values] (a fade of that window, keyed E:<COIN>_<t>_<window>);
THE FIRE ID CHECK on every case read through day() (every row of every setting keyed by the plant's fades of D, each with exactly one word
fid=<its key less E:>); two breaks more, FIDDROP and FIDEMPTY (rule 17); T3 on Y1 edition 4's rows and the FID line against the raw
engine file read apart from the reader. (Edition 5, prove_Y2_v5.py, had a docstring that did not parse: quarantined unrun.) Edition 4 follows.
prove_Y2_v4.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prove_Y2_v3.py (6458b9c96e64e8ed) for prod_Y2_v3 on prod_Y1_v3 and
oracle_Y2_v3 (CARD_Y2_V5, 15 settings): the planted Y1 rows carry S25 to S28; T3 counts 15 settings; four breaks more: LIST (rule 1: the
E rows of Y1 not read), BOOK (rule 13: the done-book line dropped), SUM0 (OPEN-5 A: an empty book sums to 0), NEG (rule 15: S14 not negated).
Edition 3's docstring follows.
prove_Y2_v3.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 3 = prove_Y2_v2.py (6e04a263d0dd49bd) with its lines naming
what runs: edition 2 printed prod_Y2_v1 in the T1 and BREAK lines and "replayed fires" in the day() line by mistake (it ran prod_Y2_v2
on prod_Y1_v2's engine CUSUM EXHAUSTION rows); edition 3 prints the producer module and its sha16 (prod_Y2_v2 938ccdd985ae62cc, or its
broken copy) in the T1, BREAK and T3 lines, and Y1's module and sha16 in the T3 lines. Nothing else changed. Edition 2 follows.
prove_Y2_v2.py (the JUDGE lane FL, 5 Oct 2026). EDITION 2 = prove_Y2_v1.py on the owner's fire-list ruling (5 Oct 2026, 04:40 UTC): the fires are the engine's CUSUM EXHAUSTION triggers, Y1 edition 3's E:<fid> rows (prod_Y1_v2); the replay is never read; Y1's positions beside ('<S>.positions_off') are never read by Y2: Y1 rows planted as E:<COIN>_<t>, prod_Y2_v2, oracle_Y2_v2, Y1 edition prod_Y1_v2 on the real day. Edition 1 follows.
prove_Y2_v1.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. STEP 3 (test) OF Y2 track_record; a copy of prove_Z1_v1.py with the input
changed: Y2 reads only Y1's rows, so a case is planted as Y1's day rows (this file's plant(), the grammar of oracle_Y2_v1.py: fade items, each
a replayed EXHAUSTION trigger with its Y1 S01, S04, S05 known at Y1's as_of, S15 at its t) handed in as inputs={'Y1': {day: rows}}.
T1 (--root, kept for the form: nothing is written there but the folder): every case of the newest registers/EDGES_Y2_V<n>.tsv through
prod_Y2_v1.py: day(D, inputs) and the row of the case's fire (the fade F), at(e, coin, inputs) for X:<COIN>; rows=<n> counts the rows of R:*.
BREAKS (--break NAME): KNOWN (rule 2: a value known 1 s after tf counted), EARLY (rule 2: a fade at tf counted), FIRST (rule 7: the 5
earliest, not the latest), TODAY (rule 3: today is every day handed in), DOWN (rule 8: the days rounded down).
T3, T4, T5 (--t3 D --packs P): Y1's rows of D-1 and D (prod_Y1_v1.day), every setting at every replayed fire of D, against the independent
reading (oracle_Y2_v1.from_y1() and value() on the same Y1 rows); then every row through stamp_rows() (T4) and day() twice, the same hash (T5).
  python3 prove_Y2_v1.py --root <folder> [--break KNOWN]
  python3 prove_Y2_v1.py --t3 20260917 --packs <folder>"""
import argparse, calendar, datetime, glob, hashlib, os, re, sys, time, types
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import edition_loader_v1 as EL
Y = EL.load('Y2')                                                                     # the in-force edition of Y2
import prod_reader_fire_list_v1 as RF
REG = os.path.join(HERE, '..', 'registers')
US = 10 ** 6; D0 = '20260821'
BREAKS = {'KNOWN': [("f[y1] is not None and f['asof'][y1] <= tf]", "f[y1] is not None and f['asof'][y1] <= tf + US]")],
          'EARLY': [("early = [f for f in H if f['t'] < tf]", "early = [f for f in H if f['t'] <= tf]")],
          'FIRST': [("fs = sorted(fs, key=lambda f: f['t'])[-n:]", "fs = sorted(fs, key=lambda f: f['t'])[:n]")],
          'TODAY': [("pop = [f for f in early if f['t'] // DAYUS == tf // DAYUS]", "pop = [f for f in early]")],
          'DOWN': [("return q(tf - t, DAYUS), t, None", "return Decimal((tf - t) * 10 ** 4 // DAYUS).scaleb(-4), t, None")],
          'LIST': [("if not r[0].startswith('E:'):", "if r[0].startswith('E:'):")],
          'BOOK': [("        fs = [f for f in fs if f['S05'] is not None and f['asof']['S05'] <= tf]", "        fs = fs")],
          'SUM0': [("            return None, tf, 'NO_HISTORY'                                                      # M:r15_open5_a_an_empty_book_is_no_sum", "            return (0 if g == 'sum' else None), tf, (None if g == 'sum' else 'NO_HISTORY')")],
          'NEG': [("q(-tot, len(fs) * 10 ** 4)", "q(tot, len(fs) * 10 ** 4)")],
          'FIDDROP': [("fl = sorted(set([x for x in (r[6] or '').split(',') if x] + [w]))", "fl = sorted(set([x for x in (r[6] or '').split(',') if x]))")],
          'FIDEMPTY': [("fl = sorted(set([x for x in (r[6] or '').split(',') if x] + [w]))", "fl = sorted(set([x for x in (r[6] or '').split(',') if x] + ([] if r[2] is None else [w])))")]}


def broken(name):
    src = open(Y.__file__).read()
    for old, new in BREAKS[name]:
        if src.count(old) < 1:
            raise SystemExit('BREAK %s: the line %r is not in the producer' % (name, old))
        src = src.replace(old, new)
    mod = types.ModuleType('prod_Y2_broken_' + name); mod.__file__ = Y.__file__
    exec(compile(src, Y.__file__, 'exec'), mod.__dict__)
    return mod


def plant(case):
    """the case's Y1 rows of D-1 and D: {day: {name: [row]}} for S01, S04, S05, S15; the fire's tf and coin; m"""
    items = [x.strip() for x in case['plant'].split(';') if x.strip()]; m = '12:00'; fades = []; noin = set()
    for it in items:
        f = it.split(':')
        if f[0] == 'm':
            m = f[1] + ':' + f[2]
        elif f[0] == 'noinput':
            noin.add(f[1])
        elif f[0] == 'fade':
            v = f[4:11] + ['1', '1', '0.5000', '0.5000', '0', '0.0000', '0'][len(f) - 4:]; fades.append((f[1], f[2], Decimal(f[3]), v, None))
        elif f[0] == 'fadew':
            v = f[5:12] + ['1', '1', '0.5000', '0.5000', '0', '0.0000', '0'][len(f) - 5:]; fades.append((f[1], f[2], Decimal(f[3]), v, f[4]))
    d0 = calendar.timegm(datetime.date(2026, 8, 21).timetuple()) * US; mu = d0 + (int(m[:2]) * 3600 + int(m[3:]) * 60) * US
    days = {'D-1': '20260820', 'D': D0}; Yr = {d: {k: [] for k in ('S01', 'S04', 'S05', 'S25', 'S26', 'S27', 'S28', 'S15')} for rel, d in days.items() if rel not in noin}
    tf = coin = None
    for fid, c, t, v, w in fades:
        t0 = mu + int(t * US); day = datetime.datetime.fromtimestamp(t0 // US, datetime.timezone.utc).strftime('%Y%m%d'); who = 'E:%s_%d' % (c, t0 // US) + ('_' + w if w else '')
        if fid == 'F':
            tf, coin = t0, c
        if day not in Yr:
            continue
        R = Yr[day]; R['S15'].append((who, t0, (t0 % (86400 * US)) // (60 * US), t0, False, None, ''))
        for k, x, h in (('S01', v[0], 1800), ('S04', v[1], 14400), ('S05', v[2], 14400), ('S25', v[3], 14400), ('S26', v[4], 14400), ('S27', v[5], 14400), ('S28', v[6], 14400)):
            a = t0 + h * US; val = None if x == 'E' else (Decimal(x).quantize(Decimal('0.0001')) if k in ('S05', 'S25', 'S27') else int(x))
            R[k].append((who, a, val, a, val is None, 'NO_TOP' if val is None else None, ''))
    return Yr, tf, coin, mu


def shown(row):
    return 'EMPTY:%s' % row[5] if row[2] is None else str(row[2])


def pairs(cell):
    out = {}
    for x in [y.strip() for y in (cell or '').split(';') if y.strip()]:
        k, _, v = x.partition('='); out[k.strip()] = v.strip()
    return out


def sub(cell):
    out = {}
    for x in [y.strip() for y in (cell or '').split(';') if y.strip()]:
        sid, _, rest = x.partition(':')
        for kv in rest.split(','):
            k, _, v = kv.partition('='); out[(sid.strip(), k.strip())] = v.strip()
    return out


def one(case, P=None):
    P = P or Y; cid = case['case']; F = []
    S = [s['setting'] for s in P.SET]
    tg = S if case['targets'].strip() == 'ALL' else [t.strip() for t in case['targets'].split(';') if t.strip()]
    ans, st = pairs(case['answers']), sub(case['stamps'])
    Yr, tf, coin, mu = plant(case); c = case['coin'].strip().split(':')
    try:
        if c[0] == 'X':
            e = mu + int(Decimal(case['at'].split('+')[1]) * US) if case['at'].strip() != 'm' else mu
            got, man = P.at(e, c[1], inputs={'Y1': Yr}); pick = lambda n: got.get(n); count = lambda n: 1
        else:
            out, man = P.day(D0, inputs={'Y1': Yr}); who = 'E:%s_%d' % (coin, tf // US) if coin else None
            want = sorted(r[0] for r in Yr.get(D0, {}).get('S15', []) if r[0].startswith('E:'))
            for s in P.SET:                                                            # rule 17 on every case read through day()
                rows = out.get(s['setting'], [])
                if sorted(r[0] for r in rows) != want:
                    F.append('%s FID %s: the rows are keyed %s, the plant has the fades %s' % (cid, s['setting'], sorted(r[0] for r in rows), want))
                F += ['%s FID %s: the row of %s carries %s' % (cid, s['setting'], r[0], [x for x in (r[6] or '').split(',') if x.startswith('fid=')] or 'no fid')
                      for r in rows if [x for x in (r[6] or '').split(',') if x.startswith('fid=')] != ['fid=' + r[0][2:]]]
            pick = lambda n: next((r for r in out.get(n, []) if r[0] == who), None)
            count = lambda n: len(out.get(n, []))
    except Exception as x:
        return cid, ['%s: the producer crashed: %s: %s' % (cid, type(x).__name__, x)]
    for t in tg:
        a = ans.get(t, '')
        if a.startswith('rows='):
            if str(count(t)) != a[5:]:
                F.append('%s %s: %s, the producer wrote %d rows' % (cid, t, a, count(t)))
            continue
        row = pick(t); g = shown(row) if row else 'NO ROW'
        if g != a:
            F.append('%s %s: the answer is %s, the producer gives %s' % (cid, t, a, g))
        for (sid, k), v in st.items():
            if row and sid == t:
                h = ('%g' % ((row[3] - mu) / 1e6)) if k == 'known_at' else str(bool(row[4])).lower()
                if h != v.lower() and not (k == 'known_at' and float(h) == float(v)):
                    F.append('%s %s: %s is %s, the producer gives %s' % (cid, t, k, v, h))
    return cid, F


def t1(a):
    t0 = time.time()
    f = max(glob.glob(os.path.join(REG, 'EDGES_Y2_V*.tsv')), key=lambda p: int(re.search(r'_V(\d+)\.tsv$', p).group(1)))
    import csv, io
    cases = [r for r in csv.DictReader(io.StringIO(''.join(l for l in open(f) if not l.startswith('#'))), delimiter='\t') if not a.case or r['case'] in a.case.split(',')]
    os.makedirs(a.root, exist_ok=False)
    mod = broken(a.brk) if a.brk else Y
    res = [one(c, mod) for c in cases]
    bad = [x for cid, F in res for x in F]
    for x in bad:
        print(x)
    tag = 'BREAK %s' % a.brk if a.brk else 'T1 Y2'
    print('%s: %d cases planted as Y1 rows and run through %s%s from %s: %s (%.1f s)' % (tag, len(cases), who(Y), ' (broken: %s)' % a.brk if a.brk else '',
          os.path.basename(f), 'PASS' if not bad else 'FAIL (%d)' % len(bad), time.time() - t0))
    return bad


def who(M):
    """a module that runs and its sha16"""
    return '%s (%s)' % (M.__name__, hashlib.sha256(open(M.__file__, 'rb').read()).hexdigest()[:16])


def digest(out, man):
    h = hashlib.sha256(man.encode())
    for name in sorted(out):
        h.update(repr((name, out[name])).encode())
    return h.hexdigest()[:16]


def t3(a):
    import oracle_Y2_v4 as O
    Y1 = EL.load('Y1')                                                                 # the in-force edition of Y1
    import paths_v1 as PT
    import prod_stamper_v2 as ST
    D = a.t3; Dp = Y.shift(D, -1); d0 = calendar.timegm(datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])).timetuple()) * US
    t0 = time.time(); Yr = {d: Y1.day(d, packs=a.packs)[0] for d in (Dp, D)}; ty = time.time() - t0
    print('Y1 %s day(%s) and day(%s): %d and %d engine CUSUM EXHAUSTION fires, %.1f s' % (who(Y1), Dp, D, len(Yr[Dp]['S01']), len(Yr[D]['S01']), ty))
    t0 = time.time(); out, man = Y.day(D, inputs={'Y1': Yr}); td1 = time.time() - t0
    nf = len(out['S01']); print('%s day(%s): %d names, %d rows, %d engine CUSUM EXHAUSTION fires, %.2f s' % (who(Y), D, len(out), sum(len(v) for v in out.values()), nf, td1))
    H = O.from_y1(Yr, D); S = {s['setting']: s for s in Y.SET}; per, diff, n = {}, [], 0
    tfs = {f['who']: f for f in H}
    for s in Y.SET:
        for r in out[s['setting']]:
            f = tfs[r[0]]; o = O.value(H, s, f['t'], f['coin'], False); n += 1
            mine = (shown(r), Decimal(r[3] - d0) / US, bool(r[4]))
            if mine != (o['value'], o['known_at'], bool(o['stale'])):
                per[s['setting']] = per.get(s['setting'], 0) + 1
                if per[s['setting']] <= 3:
                    diff.append('%s %s: producer %s, reading %s' % (s['setting'], r[0], mine, o))
    for x in diff:
        print(x)
    ne = {}
    for name, rs in out.items():
        for r in rs:
            if r[2] is None:
                ne[r[5]] = ne.get(r[5], 0) + 1
    print('T3 Y2 %s: producer %s on Y1 %s: %d values (15 settings at %d fires) against oracle_Y2_v4 on the same Y1 rows: %s; empty by reason %s' % (D, who(Y), who(Y1), n, nf, 'ALL EQUAL' if not per else 'DIFFER %s' % per, ne))
    ns, bad = 0, 0
    for name, rs in out.items():
        for x in Y.stamp_rows(name, rs, man, D):
            ns += 1; bad += not (x['producer'] and x['source'] and x['as_of'] and x['known_at'] <= x['as_of'] and not x['stale'] and (x['value'] is None) == (x['empty_reason'] is not None))
    ref = 0
    for b in (dict(value=1, empty_reason='NO_INPUT', known=0), dict(value=1, empty_reason=None, known=2)):
        try:
            ST.stamp('x', b['value'], Y.PRODUCER, [], 1, b['known'], None, None, False, b['empty_reason'])
        except ValueError:
            ref += 1
    print('T4 Y2 %s: %d values stamped, %d stamps wrong; the stamper refused %d of 2 planted faults: %s' % (D, ns, bad, ref, 'PASS' if bad == 0 and ref == 2 else 'FAIL'))
    rawf = raw_fids(D, PT.FOR); fbad = []
    for s in Y.SET:
        if sorted(str(r[0])[2:] for r in out[s['setting']]) != rawf:
            fbad.append('%s: the keys are not the raw file\'s fids' % s['setting'])
        fbad += ['%s %s: %r' % (s['setting'], r[0], r[6]) for r in out[s['setting']] if [x for x in r[6].split(',') if x.startswith('fid=')] != ['fid=' + r[0][2:]]]
    for x in fbad[:10]:
        print(x)
    print('FID Y2 %s: %d engine fires in the raw file of D; every row of the 15 settings keyed by them with one fid=: %s' % (D, len(rawf), 'PASS' if not fbad else 'FAIL (%d)' % len(fbad)))
    h1 = digest(out, man); t0 = time.time(); out2, man2 = Y.day(D, inputs={'Y1': Yr}); td2 = time.time() - t0; h2 = digest(out2, man2)
    print('T5 Y2 %s: day() twice: %s and %s (%.2f s and %.2f s): %s' % (D, h1, h2, td1, td2, 'SAME' if h1 == h2 else 'DIFFERENT'))
    return bool(per) or h1 != h2 or bad or ref != 2 or bool(fbad)


def raw_fids(D, for_root):
    """the fids of the engine's CUSUM EXHAUSTION rows of D with a valid t of D, coin, dir, mode and fid, each once, read apart from the reader"""
    import gzip, json
    ds = os.path.join(os.path.dirname(os.path.abspath(for_root)), 'db', 'data_storage'); p = None
    for nme in ('layer2_fires_%s.jsonl' % D, 'layer2_fires_%s.jsonl.gz' % D):
        q = os.path.join(ds, nme)
        for _ in range(8):
            if not os.path.islink(q):
                break
            t = os.readlink(q); q = t if os.path.isabs(t) else os.path.normpath(os.path.join(os.path.dirname(q), t))
            if q.startswith('/Volumes/Expansion') and not os.path.isdir('/Volumes/Expansion'):
                q = os.path.expanduser('~/mnt/Expansion') + q[len('/Volumes/Expansion'):]
        if os.path.isfile(q):
            p = q; break
    out, seen = [], set(); d0 = RF.d0_us(D)
    for line in ((gzip.open(p, 'rt') if p.endswith('.gz') else open(p)) if p else []):
        try:
            r = json.loads(line, parse_float=Decimal)
            t = int(Decimal(str(r['t'])) * 1000000)
        except Exception:
            continue
        f = r.get('fid')
        if not (r.get('coin') and f and r.get('dir') in ('LONG', 'SHORT') and r.get('mode') and r.get('trigger_type')) or f in seen:
            seen.add(f); continue
        seen.add(f)
        if r['mode'] == 'EXHAUSTION' and r['trigger_type'] in ('CUSUM', 'CUSUM_W30', 'CUSUM_W40') and d0 <= t < d0 + 86400 * 1000000:
            out.append(str(f))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root'); ap.add_argument('--case'); ap.add_argument('--break', dest='brk', choices=sorted(BREAKS))
    ap.add_argument('--t3'); ap.add_argument('--packs')
    a = ap.parse_args()
    if a.t3:
        sys.exit(1 if t3(a) else 0)
    if not a.root:
        ap.error('--root or --t3')
    bad = t1(a)
    if a.brk:
        print('BREAK %s: %s' % (a.brk, 'CAUGHT (%d failures)' % len(bad) if bad else 'NOT CAUGHT'))
    sys.exit(1 if bool(bad) != bool(a.brk) else 0)


if __name__ == '__main__':
    main()
