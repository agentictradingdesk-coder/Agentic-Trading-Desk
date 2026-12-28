#!/usr/bin/env python3
"""day_complete_v20.py (HCK2 for the JUDGE, 6 Oct 2026, board item h1; PAPER F258) = code/day_complete_v19.py (2120ff57a4989746),
imported whole and checked by its sha16 (another file stops the run): every check of v19 runs as v19 runs it, and three things are new.
 (a) FIFTHS, per day: the daily checks of registers/CARD_FIFTHS_V8.md rule 23 (the owner's 'All 6 as recommended', 6 Oct 2026 16:41Z;
     the card's draft1 1c62edbcd31b91d0), read from the day's FIFTHS part alone (<D>/FIFTHS.tsv.gz). The FIFTHS rule itself
     (code/fifths_rule_v1.py) is not imported: the check is written apart from the producer. A pair is (metric M, owner: a coin or
     MARKET); its rows are '<M>|<field>' (the 14-day window, the value) and, beside, '<M>|w<k>_off|<field>' and '<M>|min_count_off|<field>'
     (card part 2, rule 13). Each window or variant of a pair is a cut set.
     F0  the part is edition 8: every pair of the 14-day window holds the rows none, c1 to c4, n, n_none, n_empty, min_count and the type
         rows n_neg, n_same, distinct, top, g1 to g5, type, signed (rules 13, 19 to 21). A row q1, q2 or q3 (editions 6 and 7: the 3 cuts
         the owner ruled wrong, card part 0) or a pair without those rows is a FAULT, and C1 to C4 are NOT RUN on that day.
     C1  the cuts rise (rule 12b: a cut is one of the sizes; rule 9: the none value is never a size): in every cut set each cut that is a
         number is above the cut before it that is a number, at least 0, and not the pair's none value. A miss is a FAULT (tied cuts,
         falling cuts, a cut at the none value, a cut below 0).
     C2  the empty cuts (rules 11, 12, 12b, 20): an empty cut EMPTY_GRADE only where the type is FEW_DISTINCT (the card's words) and
         exactly where its grade holds no size (g<k> 0); a cut set without cuts has all four empty with one reason; when n and min_count
         are numbers, a set without cuts reads FEW_VALUES when n is under min_count and ONE_VALUE when not, and a set with cuts has n at
         least min_count; ONE_VALUE only on a NEVER_CHANGES pair, and a NEVER_CHANGES or NO_VALUES pair has no cuts; with grade counts,
         a FEW_DISTINCT pair has a grade of 0 and a CONTINUOUS or MOSTLY_ZERO pair none. A miss is a FAULT.
     C3  the grade shares (rules 12b, 19): on a CONTINUOUS or MOSTLY_ZERO pair with cuts, g1 to g5 are numbers and each is within n/5 plus
         or minus top (exact: |5 g - n| <= 5 top); g1 + ... + g5 = n on every pair with grade counts; no grade counts on a pair without
         cuts. A miss is a FAULT (the card: 'a miss is a fault of the code').
     C4  the type of each pair (its type row, or the row's empty reason: NOT_FILLED) equals the types register's (choice 5): a difference
         is an ALARM row TYPE_CHANGED with both types; the grades are not changed, an ALARM never blocks. A pair the register lacks: an
         ALARM (not in the register). The register: --fifths-types FILE[:COLUMN] (columns metric, owner and the type column, default
         'type'); without it C4 is NOT RUN (a NOTE).
     The verdict: FAIL with any FAULT of F0 to C3, else PASS; a day without a FIFTHS part: PASS with a NOTE (COVERAGE says whether the
     day should hold one; 6 to 19 Jul hold none, choice 4). FIFTHS blocks a seal at any FAULT, beside v19's six (open point O7, applied
     as recommended); its ALARM rows go to the review. Its rows are in the day's register as every check's: (FIFTHS, rule, FIFTHS, the
     pair's name, its owner, the words, the pair's rows, FAULT, NOTE or ALARM).
 (b) HEALTH, per day: each active metric of the list of record, registers/METRIC_REGISTRY_V<newest>.tsv (MRG; V1 844d38b42a32857a,
     1,119 metrics; or --registry FILE), checked by its definition, one row a metric: (HEALTH, H, producer, setting, '', the words, the
     definition, FAULT, ALARM or NOTE). The metric's names are its setting S and the variants that hang under it (S.<variant>; the
     longest setting of the register wins). Its parts: COVERAGE, STAMPS, STREAMS, LOOKAHEAD, IDENTITY and FIFTHS: the FAULT rows of
     those checks on its names (a row of the part with no name, STAMPS B1 to B5, COVERAGE and STREAMS E3, counts for every metric of
     the part; an IDENTITY row for every setting its check names; a FIFTHS row for the metric its pair names; the FIFTHS part not
     edition 8 for every fifths-YES metric); no row of S nor of a variant: a COVERAGE fault; EMPTY: every empty reason of its rows
     (the scan v17 cached: <cache>/<F>/<P>_<file sha16>_<v17 sha16>.pkl) named in its producer's newest card, else a FAULT; RANGE:
     every number finite, and its own values inside the bounds the unit word of the purpose register METRIC_CLOCK_FIFTHS_V2.tsv gives
     (RANGE_UNITS: a share 0 to 1, a signed share -1 to 1, a percentile 0 to 100, counts, minutes and levels at least 0, a price above
     0; any other word: finite only), unless its card says the bound does not hold (RANGE_CARD, quoted: C8 S02 and S05); measures:
     rows, coins, empty rows by reason, stale minute ends, min and max; the definition names the register's purpose card line. A
     metric whose producer has no part: a FAULT when COVERAGE A1 says the producer is absent, else a NOTE (not on the day). The
     verdict: FAIL with any metric FAULT; HEALTH blocks a seal (O8, applied as recommended); a metric with only C4 alarms is an ALARM.
 (c) the midnight cards: registers/DAY_COMPLETE_MIDNIGHT_CARDS_V4.tsv (ebc226c4f52c39c6, NAU 16:37:52Z: V3 and one row, NAUTILUS S09
     RESTART,JUMP, its card's daily restart, CARD_NAUTILUS_V2.md line 265, rule 7) is the newest, read as v17 reads it: S09's jump at
     midnight is a BY_CARD NOTE.
USE:
  python3 day_complete_v20.py <F> <F2> --history DIR[,DIR] [--workers N] [--board HB] [--fifths-types FILE[:COL]] [--registry FILE] ...
       (a pair: every check of v19, FIFTHS and HEALTH on each day; a runner job; --for the forensics root whose roster the days were built on)
  python3 day_complete_v20.py --fifths PATH --reg DIR [--fifths-types FILE[:COL]] [--label L]   (FIFTHS alone on one part: PATH a day
       folder or its FIFTHS.tsv.gz; writes DIR/FIFTHS_CHECK_<D>_V1.tsv; prints its verdict)
  python3 day_complete_v20.py --selftest   (FIFTHS on the card's cases E58 to E58p and a NOT_FILLED pair, each quiet, and one planted
       break per rule, each caught by its rule on its pair and nothing else; HEALTH on a synthetic day, quiet, and one plant per part)
  python3 day_complete_v20.py --fifths-proof PATH --work W [--fifths-types FILE[:COL]]   (FIFTHS on a real edition 8 part, on its byte
       copy (the same rows) and on a copy with PLANTS_F, one break per rule on real pairs (each caught by exactly its rows, nothing
       else new); W/PROOF_FIFTHS_<D>_V1.txt, its last line HCK2 FIFTHS PROOF <D> PASS or FAIL)
  python3 day_complete_v20.py --plant-health --work W <F1> <F2>   (v19's plant_main with PLANTS_H: W/root_c clean copies, W/root_b one
       planted break per new HEALTH part: RANGE, EMPTY, LOOKAHEAD, IDENTITY)
  python3 day_complete_v20.py --prove-health --work W [--real DIR]   (the HEALTH rows of W/clean and W/broken: each plant caught on its
       metric with its part; the other rows that differ named; the clean copy equal to the real run DIR; the HEALTH selftest)
  python3 day_complete_v20.py --prove --work W --v19reg DIR --v19full FILE   (v20 on a pair, W/real, against v19's registers of the same
       folders: every v19 row kept but the FIFTHS rows (new) and the MIDNIGHT rows the cards V4 judge; the table equal)
Every other line is v19's (its docstring follows v19's sha16 check: python3 -c "import day_complete_v19 as m; print(m.__doc__)").
"""
import sys, os, re, gzip, glob, hashlib, collections, time, datetime, importlib.util, copy
from decimal import Decimal, InvalidOperation

US = 10 ** 6


def _sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def _first(cands):
    for c in cands:
        if os.path.exists(c):
            return c
    return cands[0]


HERE = os.path.dirname(os.path.abspath(__file__))
CODE = HERE if os.path.isfile(os.path.join(HERE, 'day_complete_v19.py')) else _first(
    ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code',
     os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')))
V19_FILE, V19_SHA16 = os.path.join(CODE, 'day_complete_v19.py'), '452283c63013a414'


def _load(name, path, want):
    """a module from its file, after its sha16 (another file stops the run)"""
    s = _sha16(path)
    if s != want:
        raise SystemExit('STOP %s: sha16 %s, %s expected' % (path, s, want))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m


V19 = _load('day_complete_v19', V19_FILE, V19_SHA16)          # v19 loads v17, lah_lookahead_v2 and d2d_rows_v1, each by its sha16
V17 = V19.V17
CARD_FIFTHS = 'CARD_FIFTHS_V8.md'                                 # rule 23; the owner's 'All 6 as recommended' (16:41Z)
CHECKS_DAY = V19.CHECKS_DAY + ('FIFTHS', 'HEALTH')
SEAL_CHECKS = V19.SEAL_CHECKS + ('FIFTHS', 'HEALTH')             # O7 A: FIFTHS and HEALTH block a seal at any FAULT
FCUT = ('c1', 'c2', 'c3', 'c4')
FG = ('g1', 'g2', 'g3', 'g4', 'g5')
FTYPE = ('n_neg', 'n_same', 'distinct', 'top') + FG + ('type', 'signed')
F14 = ('none',) + FCUT + ('n', 'n_none', 'n_empty', 'min_count') + FTYPE       # rule 13 and rules 19 to 21: every pair's rows
FQ = ('q1', 'q2', 'q3')                                            # editions 6 and 7 (retired, card part 2)
KEEP_V = set(('none', 'n', 'min_count') + FCUT + FQ)              # the rows of a variant the checks read
TYPES = ('NO_VALUES', 'NEVER_CHANGES', 'FEW_DISTINCT', 'MOSTLY_ZERO', 'CONTINUOUS')
EG = 'EMPTY_GRADE'
OPTS = V19.OPTS + ('--fifths', '--fifths-types', '--v19reg', '--v19full', '--fifths-proof', '--registry', '--real')


def opt(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


# ---------------------------------------------------------------- (a) FIFTHS: the daily checks of CARD_FIFTHS_V8 rule 23
def _d(t):
    """a value's text as an exact number, or None (empty, or not a number)"""
    if t is None or t == '':
        return None
    try:
        x = Decimal(t)
    except (InvalidOperation, ValueError):
        return None
    return x if x.is_finite() else None


def _w(x):
    """an exact number in words: 1,234 or 0.0001"""
    if x == x.to_integral_value():
        return '{:,}'.format(int(x))
    return format(x.normalize(), 'f')


def fifths_read(path):
    """a FIFTHS part: (its '#' lines, {(M, window): {owner: {field: (value text, reason)}}}, counts); window '' is the 14 days, else
    'w<k>_off' or 'min_count_off'; a row without '|' (a grade of D, day(classes=True)) is counted, not read"""
    with gzip.open(path, 'rt', encoding='utf-8', newline='') as fh:
        return fifths_parse(fh)


def fifths_parse(lines):
    """fifths_read's work on the lines of a part (the selftest gives it its own lines)"""
    head = []; pairs = collections.defaultdict(dict); cnt = collections.Counter()
    if True:
        for line in lines:
            if line.startswith('#'):
                head.append(line.rstrip('\n')); continue
            f = line.rstrip('\n').split('\t')
            if f[0] == 'name':
                continue
            cnt['rows'] += 1; p = f[0].split('|')
            if len(f) < 8 or len(p) > 3:
                cnt['rows not read (form)'] += 1; continue
            if len(p) == 1:
                cnt['grade rows of D'] += 1; continue
            M, fld = p[0], p[-1]; win = p[1] if len(p) == 3 else ''
            if fld in FQ:
                cnt['q rows'] += 1
            if win == '' or fld in KEEP_V:
                pairs[(M, win)].setdefault(f[1], {})[fld] = (f[3], f[6])
    return head, pairs, cnt


def read_types(spec):
    """the types register: {(metric, owner): type}, its path, sha16 and column; spec FILE[:COLUMN]"""
    if not spec:
        return None, '', '', ''
    path, col = (spec.rsplit(':', 1) if ':' in os.path.basename(spec) else (spec, 'type'))
    out = {}; hdr = None
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            if line.startswith('#') or not line.strip():
                continue
            f = line.rstrip('\n').split('\t')
            if hdr is None:
                hdr = f
                if 'metric' not in hdr or 'owner' not in hdr or col not in hdr:
                    raise SystemExit('STOP the types register %s has no columns metric, owner and %s' % (path, col))
                im, io, it = hdr.index('metric'), hdr.index('owner'), hdr.index(col); continue
            out[(f[im], f[io])] = f[it]
    return out, path, _sha16(path), col


def _t(fs, k):
    """a row in words: its value, or EMPTY:<reason>, or '-' when the pair has no such row"""
    if k not in fs:
        return '-'
    v, r = fs[k]
    return v if v != '' else 'EMPTY:' + (r or '')


def c1_set(fs):
    """C1 on one cut set: the words of each miss"""
    out = []; prev = None; none = fs.get('none', ('', ''))[0]; nv = _d(none)
    for k in FCUT:
        v = fs.get(k, ('', ''))[0]; x = _d(v)
        if x is None:
            continue
        if x < 0:
            out.append('%s %s below 0 (a cut is a size)' % (k, v))
        if nv is not None and x == nv:
            out.append('%s %s is the none value %s (rule 9: never a size)' % (k, v, none))
        if prev is not None and x <= prev[1]:
            out.append('%s %s %s %s %s' % (k, v, 'equals' if x == prev[1] else 'is below', prev[0], prev[2]))
        prev = (k, x, v)
    return out


def c2_set(fs, n_t, mc_t):
    """C2 on one cut set: (the words of each miss, has cuts, the EMPTY_GRADE cuts, the one reason of a set without cuts)"""
    out = []; num = []; eg = []; oth = []
    for k in FCUT:
        v, r = fs.get(k, ('', ''))
        if _d(v) is not None:
            num.append(k)
        elif r == EG:
            eg.append(k)
        else:
            oth.append((k, r or '(no reason)'))
    has = bool(num or eg); why = ''
    if oth:
        rs = sorted(set(r for k, r in oth))
        if has or len(rs) > 1:
            out.append('cuts mixed: ' + ', '.join('%s %s' % (k, _t(fs, k)) for k in FCUT))
        else:
            why = rs[0]
    n, mc = _d(n_t), _d(mc_t)
    if n is not None and mc is not None:
        if has and n < mc:
            out.append('cuts from n %s sizes, under min_count %s (rule 11: FEW_VALUES)' % (_w(n), _w(mc)))
        if not has and why == 'FEW_VALUES' and n >= mc:
            out.append('no cuts, FEW_VALUES, though n %s is at or above min_count %s (rule 11: FEW_VALUES only under it)' % (_w(n), _w(mc)))
        elif not has and why == 'ONE_VALUE' and n < mc:
            out.append('no cuts, ONE_VALUE, though n %s is under min_count %s (rule 11 comes first: FEW_VALUES)' % (_w(n), _w(mc)))
        elif not has and why and why not in ('FEW_VALUES', 'ONE_VALUE'):
            out.append('no cuts, reason %s, though n %s and min_count %s are numbers (rules 11, 12: FEW_VALUES or ONE_VALUE)' % (why, _w(n), _w(mc)))
    return out, has, eg, why


def c2_pair(fs, has, eg, why):
    """C2 on the 14-day window of a pair, where its type and grade counts are"""
    out = []; typ = fs['type'][0] or fs['type'][1]
    if eg and typ != 'FEW_DISTINCT':
        out.append('EMPTY_GRADE on %s where the type is %s (rule 23 C2: only FEW_DISTINCT)' % (' '.join(eg), typ))
    if why == 'ONE_VALUE' and typ != 'NEVER_CHANGES':
        out.append('ONE_VALUE where the type is %s (rules 12, 20b: NEVER_CHANGES)' % typ)
    if has and typ in ('NEVER_CHANGES', 'NO_VALUES'):
        out.append('cuts on a %s pair (rules 11, 12, 20a, 20b: no cuts)' % typ)
    gs = [_d(fs[g][0]) for g in FG]
    if has and all(g is not None for g in gs):
        for i, k in enumerate(FCUT):
            if (k in eg) != (gs[i] == 0):
                out.append('%s %s but g%d %s (rule 12b: a grade with no size has no cut)' % (k, 'empty EMPTY_GRADE' if k in eg else _t(fs, k), i + 1, _w(gs[i])))
        if typ == 'FEW_DISTINCT' and 0 not in gs:
            out.append('FEW_DISTINCT with no grade of 0 (rule 20c)')
        if typ in ('CONTINUOUS', 'MOSTLY_ZERO') and 0 in gs:
            out.append('%s with a grade of 0 (rule 20c: that is FEW_DISTINCT)' % typ)
    return out


def c3_pair(fs, has):
    """C3 on the 14-day window of a pair: (the words of each miss, the largest |g - n/5| over top, or None)"""
    out = []; typ = fs['type'][0] or fs['type'][1]; gs = [_d(fs[g][0]) for g in FG]; n = _d(fs['n'][0]); top = _d(fs['top'][0]); dev = None
    if has and typ in ('CONTINUOUS', 'MOSTLY_ZERO'):
        miss = [g for g, x in zip(FG, gs) if x is None]
        if miss:
            out.append('%s empty (%s) while the cuts are numbers (rule 19)' % (' '.join(miss), fs[miss[0]][1] or 'no value'))
        elif n is None or top is None or top <= 0:
            out.append('n %s, top %s: the shares cannot be judged while the cuts are numbers' % (_t(fs, 'n'), _t(fs, 'top')))
        else:
            dev = max(abs(5 * x - n) / (5 * top) for x in gs)
            for i, x in enumerate(gs):
                if abs(5 * x - n) > 5 * top:
                    out.append('g%d %s is off n/5 = %s by more than top %s (rule 23 C3)' % (i + 1, _w(x), _w(n / 5), _w(top)))
    if all(x is not None for x in gs):
        if not has:
            out.append('grade counts without cuts (rule 19: empty with the cuts\' reason)')
        if n is not None and sum(gs) != n:
            out.append('g1 to g5 sum %s, n %s (rule 19: the base\'s sizes in each grade)' % (_w(sum(gs)), _w(n)))
    return out, dev


def detail(fs, full):
    """a pair's rows in words, for its register row"""
    d = 'none %s; c %s; n %s; min_count %s' % (_t(fs, 'none'), ' '.join(_t(fs, k) for k in FCUT), _t(fs, 'n'), _t(fs, 'min_count'))
    if full:
        d += '; n_none %s; top %s; distinct %s; g %s; type %s; signed %s' % (_t(fs, 'n_none'), _t(fs, 'top'), _t(fs, 'distinct'),
                                                                             ' '.join(_t(fs, g) for g in FG), _t(fs, 'type'), _t(fs, 'signed'))
    return d


def fifths_check(head, pairs, cnt, types, tinfo, where):
    """FIFTHS on one day's part: (its rows, (verdict, FAULT rows, ALARM rows, words))"""
    find = []; F = 'FIFTHS'
    note = lambda r, w, d='': find.append((F, r, F, '*', '*', w, d, 'NOTE'))
    prod = next((h for h in head if 'producer FIFTHS' in h), head[0] if head else '-')
    p14 = dict((M, o) for (M, w), o in pairs.items() if w == '')
    npairs = sum(len(o) for o in p14.values()); nsets = sum(len(o) for o in pairs.values())
    hw = 'part %s (%s): %d rows; %d pairs of %d metrics on the 14 days, %d cut sets with the variants; %s' % (
        where, prod[:160], cnt['rows'], npairs, len(p14), nsets, ', '.join('%s %d' % kv for kv in sorted(cnt.items()) if kv[0] != 'rows') or '-')
    if cnt['q rows'] or not npairs:
        w = ('%d rows q1 to q3 (editions 6 and 7: the 3 cuts the owner ruled wrong, %s part 0)' % (cnt['q rows'], CARD_FIFTHS)) if cnt['q rows'] else 'no pair of the 14-day window'
        find.append((F, 'F0', F, '', '', 'NOT EDITION 8: ' + w + '; C1 to C4 NOT RUN', hw, 'FAULT'))
        return find, ('FAIL', 1, 0, 'F0 not edition 8')
    lack = 0
    for M, o in sorted(p14.items()):
        for ow, fs in sorted(o.items()):
            miss = [f for f in F14 if f not in fs]
            if miss:
                lack += 1
                find.append((F, 'F0', F, M, ow, 'the pair lacks rows of edition 8 (%s rules 13, 19 to 21): %s' % (CARD_FIFTHS, ' '.join(miss)), detail(fs, False), 'FAULT'))
    note('F0', 'edition 8 rows on %d of %d pairs; %s' % (npairs - lack, npairs, hw))
    S = collections.Counter(); typ = collections.Counter(); top_dev = (None, '', ''); eqn = 0; diff = 0; noreg = 0
    for (M, win), owners in sorted(pairs.items()):
        for ow, fs in sorted(owners.items()):
            if win == '' and any(f not in fs for f in F14):
                continue
            if not any(k in fs for k in FCUT):
                S['sets without cut rows'] += 1; continue
            base = p14.get(M, {}).get(ow, {}); name = M if win == '' else M + '|' + win; S['sets'] += 1
            n_t = fs['n'][0] if 'n' in fs else base.get('n', ('', ''))[0]
            f1 = c1_set(fs); f2, has, eg, why = c2_set(fs, n_t, fs.get('min_count', ('', ''))[0]); f3 = []
            if win == '':
                S['pairs'] += 1; t = fs['type'][0] or fs['type'][1]; typ[t] += 1
                f2 += c2_pair(fs, has, eg, why); f3, dev = c3_pair(fs, has)
                if eg:
                    S['pairs with EMPTY_GRADE'] += 1
                if dev is not None:
                    S['C3 pairs'] += 1
                    if top_dev[0] is None or dev > top_dev[0]:
                        top_dev = (dev, M, ow)
                if types is not None:
                    reg = types.get((M, ow))
                    if reg == t:
                        eqn += 1
                    else:
                        diff += 1; noreg += reg is None
                        find.append((F, 'C4', F, M, ow, 'TYPE_CHANGED: register %s, the day %s (choice 5: an alarm, the grades are not changed)' % (
                                     reg if reg is not None else '(not in the register)', t), detail(fs, True), 'ALARM'))
            for r, ws in (('C1', f1), ('C2', f2), ('C3', f3)):
                if ws:
                    S[r] += 1
                    find.append((F, r, F, name, ow, '; '.join(ws), detail(fs, win == ''), 'FAULT'))
    note('C1', 'the cuts rise: %d cut sets checked (%d pairs, 14 days, and their variants), %d FAULT' % (S['sets'], S['pairs'], S['C1']) + (
         '; %d sets without cut rows' % S['sets without cut rows'] if S['sets without cut rows'] else ''))
    note('C2', 'the empty cuts: %d cut sets checked, %d FAULT; EMPTY_GRADE on %d pairs' % (S['sets'], S['C2'], S['pairs with EMPTY_GRADE']))
    note('C3', 'the grade shares: %d CONTINUOUS and MOSTLY_ZERO pairs with cuts checked, %d FAULT (the sums on every pair with grade counts)%s' % (
         S['C3 pairs'], S['C3'], '; the largest |g - n/5| is %s of top, on %s %s' % (_w(top_dev[0].quantize(Decimal('0.0001'))), top_dev[1], top_dev[2]) if top_dev[0] is not None else ''))
    note('TYPES', 'the types of the day (14-day pairs): ' + ', '.join('%s %d' % (t, typ[t]) for t in TYPES + tuple(sorted(set(typ) - set(TYPES))) if typ.get(t)))
    if types is None:
        note('C4', 'NOT RUN: no types register (--fifths-types)')
    else:
        absent = sum(1 for k in types if k[0] not in p14 or k[1] not in p14[k[0]])
        note('C4', 'register %s %s column %s: %d pairs equal, %d TYPE_CHANGED (ALARM; %d of them not in the register); %d register pairs not in the part' % (
             tinfo[0], tinfo[1], tinfo[2], eqn, diff, noreg, absent))
    nf = sum(1 for x in find if x[7] == 'FAULT'); na = sum(1 for x in find if x[7] == 'ALARM')
    return find, ('FAIL' if nf else 'PASS', nf, na, 'F0 %d, C1 %d, C2 %d, C3 %d FAULT; C4 %s' % (
        lack, S['C1'], S['C2'], S['C3'], ('%d ALARM' % na) if types is not None else 'NOT RUN'))


def fifths_task(job):
    """one day: (its folder or part, the types register spec, the day) -> its FIFTHS rows and verdict"""
    path, tspec, D = job; t0 = time.time()
    part = os.path.join(path, 'FIFTHS.tsv.gz') if os.path.isdir(path) else path
    try:
        if not os.path.isfile(part):
            return {'kind': 'F', 'D': D, 'err': '', 'find': [('FIFTHS', 'F0', 'FIFTHS', '*', '*', 'no FIFTHS part in %s: nothing to check (COVERAGE says whether the day should hold one)' % path, '', 'NOTE')],
                    'v': ('PASS', 0, 0, 'no FIFTHS part'), 'seconds': round(time.time() - t0, 1), 'part': part, 'sha16': '-'}
        types, tp, ts, tc = read_types(tspec)
        head, pairs, cnt = fifths_read(part)
        find, v = fifths_check(head, pairs, cnt, types, (tp, ts, tc), part)
        return {'kind': 'F', 'D': D, 'err': '', 'find': find, 'v': v, 'seconds': round(time.time() - t0, 1), 'part': part, 'sha16': _sha16(part)}
    except Exception as z:
        return {'kind': 'F', 'D': D, 'err': repr(z)[:300], 'find': [('FIFTHS', 'F0', 'FIFTHS', '*', '*', 'ERROR: %s' % repr(z)[:300], part, 'FAULT')],
                'v': ('FAIL', 1, 0, 'ERROR'), 'seconds': round(time.time() - t0, 1), 'part': part, 'sha16': '-'}


def _pool(fn, jobs, workers):
    if workers > 1 and len(jobs) > 1:
        import multiprocessing as mp
        with mp.get_context('spawn').Pool(min(workers, len(jobs))) as pool:
            return list(pool.imap_unordered(fn, jobs))
    return [fn(j) for j in jobs]


def fifths_days(root, days, workers, tspec):
    """(a) on each day of days [(F, ctx, sh, res, find, v)]: its rows appended to find, its verdict into v['FIFTHS']; the words"""
    t0 = time.time(); out = _pool(fifths_task, [(os.path.join(root, d[0]), tspec, d[0][:8]) for d in days], workers); info = []
    for F, ctx, sh, res, find, v in days:
        r = [x for x in out if x['D'] == F[:8]][0]
        find += r['find']; v['FIFTHS'] = (r['v'][0], r['v'][1]); info.append('%s %s (%s; %s %s, %.1f s)' % (F, r['v'][0], r['v'][3], r['part'], r['sha16'], r['seconds']))
        print('DAY %s: FIFTHS %s (%d FAULT, %d ALARM: %s) in %.1f s' % (F, r['v'][0], r['v'][1], r['v'][2], r['v'][3], r['seconds'])); sys.stdout.flush()
    print('FIFTHS: %d days in %.1f s' % (len(out), time.time() - t0)); sys.stdout.flush()
    return 'FIFTHS (%s rule 23): ' % CARD_FIFTHS + '; '.join(info)


def run(F1, F2, root, fr, cache, reg, mdd, full, workers, catp, label, only, code_dir, named, hdirs, tspec):
    """v19's run, with (a) on each day"""
    t0 = time.time()
    if V17.MIDNIGHT_RULES is None:
        V17.MIDNIGHT_RULES = V17.newest('DAY_COMPLETE_MIDNIGHT_CARDS_V*.tsv')
    if V17.REASONS is None:
        V17.REASONS = V17.newest('DAY_COMPLETE_REASONS_V*.tsv')
    if named is None:
        named = [e for F in [F1] + ([F2] if F2 else []) for e in V17.named_holes(F[:8])]
    if V17.BASES is None:
        V17.BASES = V17.newest('DAY_COMPLETE_BASES_V*.tsv')
    cat = V17.read_catalogue(catp); csha = V17.sha16(catp); me = V17.sha16(os.path.abspath(__file__))
    if F2 and V17.next_day(F1[:8]) != F2[:8]:
        raise SystemExit('the second folder %s is not the day after %s' % (F2, F1))
    days = []
    for F in [F1] + ([F2] if F2 else []):
        ctx, sh, res = V17.run_day(F, root, cache, workers, code_dir, fr, cat, named) if not only else V17.run_day_only(F, root, cache, workers, code_dir, fr, cat, only, named)
        find, v = V17.day_verdicts(ctx, sh, res, cat, only)
        days.append((F, ctx, sh, res, find, v))
        print('DAY %s: parts %d, rows %d, scanned %d, cached %d; COVERAGE %s (%d) STAMPS %s (%d) STREAMS %s (%d)' % (
            F, len(res), sum(r['rows'] for r in res.values()), sum(r['scan'] == 'scanned' for r in res.values()),
            sum(r['scan'] == 'cache' for r in res.values()), v['COVERAGE'][0], v['COVERAGE'][1], v['STAMPS'][0], v['STAMPS'][1], v['STREAMS'][0], v['STREAMS'][1]))
        sys.stdout.flush()
    V19.new_checks(root, days, workers)
    finfo = fifths_days(root, days, workers, tspec)
    finfo += '; (b) ' + health_days(days, workers, cache, opt('--registry'))
    pv = {}; pfind = []; table = []; hinfo = ''
    if F2:
        (Fa, ca, sa, ra, fa, va), (Fb, cb, sb, rb, fb, vb) = days
        cards = dict(ca['cards']); cards.update(cb['cards'])
        mf, mcls = V17.midnight(ra, rb, cards, V17.read_rules(V17.MIDNIGHT_RULES))
        df, table = V17.daytoday(ra, rb, cat, cards, Fa[:8], Fb[:8], V17.read_rules(V17.REASONS), (V17.read_ext(Fa[:8]), V17.read_ext(Fb[:8])), V17.read_rules(V17.BASES))
        df, hinfo = V19.rejudge(df, V17.series(ra), V17.series(rb), ra, rb, cards, Fa[:8], Fb[:8], hdirs, V17.REG, root, Fa, Fb, workers)
        pfind = mf + df
        for c in ('MIDNIGHT', 'DAY_TO_DAY'):
            nf = sum(1 for x in pfind if x[0] == c and x[7] == 'FAULT'); pv[c] = ('PASS' if not nf else 'FAIL', nf)
        for P in sorted(set(ra) & set(rb)):
            ea, eb = ra[P].get('edition', ('', '')), rb[P].get('edition', ('', ''))
            if ea != eb:
                pfind.append(('MIDNIGHT', 'M0', P, '', '', 'the editions differ between the days: %s %s on %s, %s %s on %s' % (ea[0], ea[1], Fa, eb[0], eb[1], Fb), '', 'NOTE'))
        print('PAIR %s %s: MIDNIGHT %s (%d FAULT; classes %s) DAY TO DAY %s (%d FAULT; %d series)' % (Fa, Fb, pv['MIDNIGHT'][0], pv['MIDNIGHT'][1], dict(mcls), pv['DAY_TO_DAY'][0], pv['DAY_TO_DAY'][1], len(table)))
        print('PAIR (h): ' + hinfo); sys.stdout.flush()
    return write_all(F1, F2, root, reg, mdd, full, label, only, days, pv, pfind, table, hinfo, catp, csha, me, t0, finfo, tspec)


def fwhy(find):
    """the FIFTHS faults by rule, and the alarms"""
    c = collections.Counter(x[1] for x in find if x[0] == 'FIFTHS' and x[7] == 'FAULT'); a = sum(1 for x in find if x[0] == 'FIFTHS' and x[7] == 'ALARM')
    return (', '.join('%s %d' % kv for kv in sorted(c.items())) or '-') + ('; TYPE_CHANGED %d ALARM' % a if a else '')


def write_all(F1, F2, root, reg, mdd, full, label, only, days, pv, pfind, table, hinfo, catp, csha, me, t0, finfo, tspec):
    """v19's registers, table, report and board lines, with (a) FIFTHS beside (a blocking check, O7 A) and its alarms"""
    S16 = V17.sha16; MR, RS, FP = V17.MIDNIGHT_RULES, V17.REASONS, V17.fill_path()
    utc = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'); written = []; tool = os.path.basename(os.path.abspath(__file__))
    extra = 'v19: (f) %s %s, (g) %s %s, (h) %s; v20: (a) %s; types register %s; (c) midnight cards %s %s' % (
        os.path.basename(V19.LAH_FILE), V19.LAH_SHA16, os.path.basename(V19.D2D_FILE), V19.D2D_SHA16, hinfo or 'a pair only', finfo, tspec or 'none (C4 NOT RUN)',
        os.path.basename(MR) if MR else '-', S16(MR) if MR and os.path.isfile(MR) else '-')
    for F, ctx, sh, res, find, v in days:
        head = ['DAY_COMPLETE_%s_V1 (HCK2 for the JUDGE, PAPER F258) written %s by %s %s; day folder %s/%s%s' % (F[:8], utc, tool, me, root, F, ' PARTS ONLY ' + ','.join(only) if only else ''),
                'catalogue %s %s; roster %s %s (%d coins); fires %d engine CUSUM EXHAUSTION, %d positions (%s)' % (catp, csha, ctx['roster_file'][0], ctx['roster_file'][1], len(ctx['roster']), len(ctx['fires']), len(ctx['positions']), ctx['fires_info']),
                'verdicts: ' + ' '.join('%s %s (%d FAULT)' % (c, v[c][0], v[c][1]) for c in v) + ('; pair with %s: ' % (F2 if F == F1 else F1) + ' '.join('%s %s (%d FAULT)' % (c, pv[c][0], pv[c][1]) for c in pv) if pv else ''),
                'label: %s; midnight card rules %s %s; reasons %s %s; trades fill %s %s' % (label, MR, S16(MR) if MR and os.path.isfile(MR) else '-', RS, S16(RS) if RS and os.path.isfile(RS) else '-', FP, S16(FP) if os.path.isfile(FP) else '-'),
                extra]
        rows = [('SUMMARY', c, '-', '', '', v[c][0], '%d FAULT' % v[c][1], v[c][0]) for c in v]
        for P, r in sorted(res.items()):
            rows.append(('PART', '-', P, '', '', 'edition %s %s; rows %d; names %d; forms %s' % (r.get('edition', ('', ''))[0], r.get('edition', ('', ''))[1], r['rows'], len(r['names']), dict(r['forms'])),
                         'gaps %d; stamp faults %d; fire rows %d with the fire id %d; %s in %.1f s' % (r['gaps'], r['stamp_faults'], r['event_rows'], r['fid_rows'], r['scan'], r['seconds']), 'PART'))
        rows += find
        written.append(V17.write_tsv(os.path.join(reg, 'DAY_COMPLETE_%s_V1.tsv' % F[:8]), head, rows))
    if F2:
        D1, D2 = F1[:8], F2[:8]
        written.append(V17.write_tsv(os.path.join(reg, 'DAY_COMPLETE_%s_%s_V1.tsv' % (D1, D2)),
                                     ['DAY_COMPLETE_%s_%s_V1 (HCK2 for the JUDGE, PAPER F258) written %s by %s %s; folders %s %s; MIDNIGHT and DAY TO DAY' % (D1, D2, utc, tool, me, F1, F2), extra],
                                     [('SUMMARY', c, '-', '', '', pv[c][0], '%d FAULT' % pv[c][1], pv[c][0]) for c in pv] + pfind))
        written.append(V17.write_table(os.path.join(full, 'DAY_TO_DAY_%s_%s_V1.tsv.gz' % (D1, D2)), D1, D2, table))
        (Fa, ca, sa, ra, fa, va), (Fb, cb, sb, rb, fb, vb) = days
        L = ['# Are %s and %s complete? (day_complete_v20, HCK2 for the JUDGE, PAPER F258; board item h1)' % (D1, D2), '',
             'Written %s by code/%s %s on %s/%s and %s/%s%s. %s' % (utc, tool, me, root, F1, root, F2, ' PARTS ONLY' if only else '', label), '', extra, '',
             '## Verdict', '', '| Check | %s | %s | Faults by producer (FIFTHS: by rule) |' % (D1, D2), '|---|---|---|---|']
        for c in CHECKS_DAY:
            wa, wb = (fwhy(fa), fwhy(fb)) if c == 'FIFTHS' else (V17.why_of(fa, c, 8 if c == 'HEALTH' else 4), V17.why_of(fb, c, 8 if c == 'HEALTH' else 4))
            L.append('| %s | %s %d | %s %d | %s / %s |' % (c, va[c][0], va[c][1], vb[c][0], vb[c][1], wa, wb))
        for c in ('MIDNIGHT', 'DAY_TO_DAY'):
            L.append('| %s (the pair) | %s %d | | %s |' % (c.replace('_', ' '), pv[c][0], pv[c][1], V17.why_of(pfind, c)))
        L += ['', 'Parts: %s %d (rows %d), %s %d (rows %d). A NOTE is listed, never a fault; a FAULT is a row of the registers below; an ALARM (FIFTHS C4) goes to the review.' % (
            Fa, len(ra), sum(r['rows'] for r in ra.values()), Fb, len(rb), sum(r['rows'] for r in rb.values())), '', '## Every check, every fault (grouped; every row in the registers)']
        for F, ctx, sh, res, find, v in days:
            for c in CHECKS_DAY:
                L += V17.md_lines('%s %s' % (F, c), [x for x in find if x[0] == c and x[7] != 'ALARM'])
            al = [x for x in find if x[0] == 'FIFTHS' and x[7] == 'ALARM']
            L.append('- **%s FIFTHS ALARM** (C4 TYPE_CHANGED, to the review, never blocks): %d%s' % (F, len(al), ''.join('\n  - %s %s: %s' % (x[3], x[4], x[5][:160]) for x in al[:30])))
        for c in ('MIDNIGHT', 'DAY_TO_DAY'):
            L += V17.md_lines('the pair %s' % c, [x for x in pfind if x[0] == c])
        L += ['', '## Files'] + ['- %s %s' % (p, S16(p)) for p in written]
        p, fh = V17.xopen(os.path.join(mdd, 'DAY_COMPLETE_%s_%s_V1.md' % (D1, D2)))
        with fh:
            fh.write('\n'.join(L) + '\n')
        written.append(p)
    for p in written:
        print('WROTE %s %s' % (p, S16(p)))
    board(F2, only, days, pv, pfind, written)
    print('DONE in %.1f s' % (time.time() - t0))
    return days, pfind, pv, written


def board(F2, only, days, pv, pfind, written):
    """v19's board lines with FIFTHS beside and in the seal (O7 A): printed always, appended with --board"""
    hb = opt('--board')
    if not F2 or only:
        return
    (Fa, ca, sa, ra, fa, va), (Fb, cb, sb, rb, fb, vb) = days
    lines = []; absent = {F: sorted(x[2] for x in fx if x[0] == 'COVERAGE' and x[1] == 'A1' and x[7] == 'FAULT') for F, fx in ((Fa, fa), (Fb, fb))}
    wait = '; '.join('%s lacks %d producers (%s)' % (F, len(v), ' '.join(v[:12])) for F, v in absent.items() if v); seal = []
    now = lambda: datetime.datetime.utcnow().strftime('%a %b %d %H:%M:%S UTC %Y')
    for c, name in (('COVERAGE', 'COVERAGE'), ('STAMPS', 'STAMPS'), ('MIDNIGHT', 'MIDNIGHT'), ('DAY_TO_DAY', 'DAY TO DAY'), ('STREAMS', 'STREAMS'),
                    ('LOOKAHEAD', 'LOOKAHEAD'), ('IDENTITY', 'IDENTITY'), ('FIFTHS', 'FIFTHS'), ('HEALTH', 'HEALTH')):
        wt = ''
        if c in pv:
            ok, why = pv[c][0] == 'PASS', '%d FAULT on the pair (%s)' % (pv[c][1], V17.why_of(pfind, c)); st = [pv[c][0]]
        else:
            ok = va[c][0] == 'PASS' and vb[c][0] == 'PASS'; st = [va[c][0], vb[c][0]]
            wy = fwhy if c == 'FIFTHS' else (lambda f: V17.why_of(f, c))
            if c == 'HEALTH':
                wy = lambda f: '%d metrics; by producer %s' % (sum(1 for x in f if x[0] == 'HEALTH' and x[7] == 'FAULT'), V17.why_of(f, 'HEALTH', 8))
            why = '%s %d FAULT (%s), %s %d FAULT (%s)' % (Fa, va[c][1], wy(fa), Fb, vb[c][1], wy(fb))
            if not ok and 'FAIL' not in (va[c][0], vb[c][0]):
                wt = 'WAIT: %s %s, %s %s (not run in full: the NOT RUN rows of the registers)' % (Fa, va[c][0], Fb, vb[c][0])
        if c in SEAL_CHECKS:
            seal.append((name, 'FAIL' if 'FAIL' in st else ('PASS' if all(s == 'PASS' for s in st) else 'WAIT')))
        bw = ('REVIEW: ' + why + ' (to the review, never blocks a seal: O2 A)') if c == 'DAY_TO_DAY' else ('FAIL: ' + why)
        word = ('WAIT: ' + wait) if wait else (wt or ('PASS' if ok else bw + '; rows in ' + ', '.join(os.path.basename(p) for p in written[:3])))
        if c == 'FIFTHS':
            al = [sum(1 for x in f if x[0] == 'FIFTHS' and x[7] == 'ALARM') for f in (fa, fb)]
            word += '; TYPE_CHANGED %d and %d ALARM (C4, to the review, never blocks)' % tuple(al)
        lines.append('%s XDAY FINAL %s %s' % (now(), name, word))
    sf = [n for n, s in seal if s == 'FAIL']; sw = [n for n, s in seal if s == 'WAIT']
    sword = ('WAIT: ' + wait) if wait else (('FAIL: ' + ' '.join(sf)) if sf else (('WAIT: ' + ' '.join(sw)) if sw else 'PASS'))
    lines.append('%s XDAY FINAL SEAL %s (the %d blocking checks on %s and %s: %s; DAY TO DAY %d FAULT to the review, never blocking: O2 A)' % (
        now(), sword, len(seal), Fa, Fb, ', '.join('%s %s' % ns for ns in seal), pv.get('DAY_TO_DAY', ('', 0))[1]))
    for l in lines:
        print(l)
    if hb:
        with open(hb, 'a') as fh:
            fh.write(''.join(l + '\n' for l in lines))
        print('BOARD %d lines appended to %s' % (len(lines), hb))


def fifths_main():
    """--fifths PATH: FIFTHS alone on one part; DIR/FIFTHS_CHECK_<D>_V1.tsv"""
    path = opt('--fifths'); regd = opt('--reg'); t0 = time.time()
    D = (re.search(r'(\d{8})', os.path.basename(os.path.normpath(path if os.path.isdir(path) else os.path.dirname(path)))) or re.search(r'(\d{8})', path)).group(1)
    r = fifths_task((path, opt('--fifths-types'), D))
    utc = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'); me = _sha16(os.path.abspath(__file__))
    head = ['FIFTHS_CHECK_%s_V1 (HCK2 for the JUDGE, PAPER F258) written %s by %s %s: %s rule 23 on %s %s' % (D, utc, os.path.basename(os.path.abspath(__file__)), me, CARD_FIFTHS, r['part'], r['sha16']),
            'label: %s; types register %s; verdict FIFTHS %s (%d FAULT, %d ALARM: %s)' % (opt('--label', ''), opt('--fifths-types') or 'none (C4 NOT RUN)', r['v'][0], r['v'][1], r['v'][2], r['v'][3])]
    rows = [('SUMMARY', 'FIFTHS', '-', '', '', r['v'][0], '%d FAULT' % r['v'][1], r['v'][0])] + r['find']
    p = V17.write_tsv(os.path.join(regd, 'FIFTHS_CHECK_%s_V1.tsv' % D), head, rows)
    for x in r['find']:
        if x[7] == 'NOTE':
            print('NOTE %s: %s' % (x[1], x[5][:400]))
    c = collections.Counter((x[1], x[7]) for x in r['find'] if x[7] != 'NOTE')
    print('FIFTHS %s %s: %d FAULT, %d ALARM (%s) in %.1f s; by rule %s' % (D, r['v'][0], r['v'][1], r['v'][2], r['v'][3], time.time() - t0, dict(c)))
    print('WROTE %s %s' % (p, _sha16(p)))
    return r


# ---------------------------------------------------------------- the selftest: the card's cases quiet, one planted break per rule caught
def _p(c, g, n='100', top='1', distinct='100', typ='CONTINUOUS', none='0', n_none='0', n_empty='0', mc='100', n_neg='0', n_same='0', signed='no'):
    """a 14-day pair's rows as text ('R:<reason>' an empty row with that reason)"""
    return dict(zip(F14, (none,) + tuple(c) + (n, n_none, n_empty, mc, n_neg, n_same, distinct, top) + tuple(g) + (typ, signed)))


def _r(r, k):
    return ('R:' + r,) * k


_E = ('20', '40', '60', '80'); _G = ('20',) * 5; _EG = 'R:' + EG
CASES = {   # registers/CARD_FIFTHS_V8.md part 4, E58 to E58p: the card's exact answers (the rows it does not give, from its plant)
    ('T.E58', '', 'BTC'): _p(_E, _G),
    ('T.E58.x_off', '', 'BTC'): _p(_E, _G),
    ('T.E58a', '', 'BTC'): _p(_E, _G, n_none='50'),
    ('T.E58b', '', 'BTC'): _p(_E, _G, n_none='100', typ='MOSTLY_ZERO'),
    ('T.E58c', '', 'BTC'): _p(_E, _G, n_none='99'),
    ('T.E58d', '', 'BTC'): _p(('20', '40', '61', '81'), ('20', '20', '21', '20', '20'), n='101', distinct='101'),
    ('T.E58e', '', 'BTC'): _p(('0.5', _EG, '1', _EG), ('40', '0', '40', '0', '40'), n='120', top='40', distinct='3', typ='FEW_DISTINCT'),
    ('T.E58f', '', 'MARKET'): _p((_EG, '0', _EG, '0.0001'), ('0', '1260', '0', '420', '420'), n='2100', top='1260', distinct='3', typ='FEW_DISTINCT', none='0.0000125', mc='2016'),
    ('T.E58g', '', 'BTC'): _p(_r('ONE_VALUE', 4), _r('ONE_VALUE', 5), top='100', distinct='1', typ='NEVER_CHANGES'),
    ('T.E58h', '', 'BTC'): _p((_EG, _EG, '7', _EG), ('0', '0', '100', '0', '0'), n_none='1', top='100', distinct='1', typ='FEW_DISTINCT'),
    ('T.E58i', '', 'BTC'): _p((_EG, _EG, '7', _EG), ('0', '0', '100', '0', '0'), n_neg='50', top='100', distinct='1', typ='FEW_DISTINCT', signed='yes'),
    ('T.E58j', '', 'BTC'): _p(_r('FEW_VALUES', 4), _r('FEW_VALUES', 5), n='0', n_none='20160', top='0', distinct='0', typ='NEVER_CHANGES'),
    ('T.E58k', '', 'BTC'): _p(_r('FEW_VALUES', 4), _r('FEW_VALUES', 5), n='0', n_empty='20160', top='0', distinct='0', typ='NO_VALUES'),
    ('T.E58l', '', 'BTC'): _p(_r('FEW_VALUES', 4), _r('FEW_VALUES', 5), n='99', distinct='99'),
    ('T.E58n', '', 'BTC'): _p(_E, _G, n_neg='50', signed='yes'),
    ('T.E58o', '', 'BTC'): _p(('17', '38', '58', '79'), ('21', '21', '20', '21', '21'), n='104', n_same='2', top='5'),
    ('T.E58p', '', 'BTC'): _p(_r('FEW_VALUES', 4), _r('FEW_VALUES', 5), n='99', n_none='10000', distinct='99', typ='MOSTLY_ZERO'),
    ('T.NF', '', 'AERO'): dict([(k, 'R:NOT_FILLED') for k in F14] + [('none', '0'), ('min_count', '100')]),
    ('T.E58', 'w7_off', 'BTC'): dict(zip(('none',) + FCUT + ('n', 'min_count'), ('0',) + _E + ('100', '100'))),
    ('T.E58', 'w200_off', 'BTC'): dict(zip(('none',) + FCUT + ('n', 'min_count'), ('0',) + _r('NOT_FILLED', 5) + ('100',))),
    ('T.E58', 'min_count_off', 'BTC'): dict(zip(FCUT + ('min_count',), _r('FEW_VALUES', 4) + ('2016',))),
}
REG_T = dict(((M, ow), (fs['type'] if fs['type'] != 'R:NOT_FILLED' else 'NOT_FILLED')) for (M, w, ow), fs in CASES.items() if w == '')
PLANTS_T = [   # (plant, rows changed (pair, window, owner, row, new text; None: the row taken out), register changes, the rows that must catch it)
    ('C1_TIE', [('T.E58', '', 'BTC', 'c2', '20')], [], {('C1', 'T.E58', 'BTC', 'FAULT')}),
    ('C1_FALL', [('T.E58', '', 'BTC', 'c3', '30')], [], {('C1', 'T.E58', 'BTC', 'FAULT')}),
    ('C1_NONE', [('T.E58a', '', 'BTC', 'c1', '0')], [], {('C1', 'T.E58a', 'BTC', 'FAULT')}),
    ('C1_NEG', [('T.E58', '', 'BTC', 'c1', '-1')], [], {('C1', 'T.E58', 'BTC', 'FAULT')}),
    ('C1_VAR', [('T.E58', 'w7_off', 'BTC', 'c3', '40')], [], {('C1', 'T.E58|w7_off', 'BTC', 'FAULT')}),
    ('C1_MKT', [('T.E58f', '', 'MARKET', 'c4', '0')], [], {('C1', 'T.E58f', 'MARKET', 'FAULT')}),
    ('C2_HOLE', [('T.E58', '', 'BTC', 'c2', _EG)], [], {('C2', 'T.E58', 'BTC', 'FAULT')}),
    ('C2_MIX', [('T.E58', '', 'BTC', 'c1', 'R:FEW_VALUES')], [], {('C2', 'T.E58', 'BTC', 'FAULT')}),
    ('C2_FEW', [('T.E58', '', 'BTC', k, 'R:FEW_VALUES') for k in FCUT + FG], [], {('C2', 'T.E58', 'BTC', 'FAULT')}),
    ('C2_UNDER', [('T.E58l', '', 'BTC', k, v) for k, v in zip(FCUT + FG, _E + ('20', '20', '20', '20', '19'))], [], {('C2', 'T.E58l', 'BTC', 'FAULT')}),
    ('C2_ONE', [('T.E58g', '', 'BTC', 'type', 'CONTINUOUS')], [], {('C2', 'T.E58g', 'BTC', 'FAULT'), ('C4', 'T.E58g', 'BTC', 'ALARM')}),
    ('C2_CUTNC', [('T.E58j', '', 'BTC', k, v) for k, v in zip(FCUT, ('1', '2', '3', '4'))], [], {('C2', 'T.E58j', 'BTC', 'FAULT')}),
    ('C2_FDNO', [('T.E58', '', 'BTC', 'type', 'FEW_DISTINCT')], [], {('C2', 'T.E58', 'BTC', 'FAULT'), ('C4', 'T.E58', 'BTC', 'ALARM')}),
    ('C2_CONT0', [('T.E58e', '', 'BTC', 'type', 'CONTINUOUS')], [], {('C2', 'T.E58e', 'BTC', 'FAULT'), ('C4', 'T.E58e', 'BTC', 'ALARM')}),
    ('C2_GZERO', [('T.E58h', '', 'BTC', 'g3', '0'), ('T.E58h', '', 'BTC', 'g2', '100')], [], {('C2', 'T.E58h', 'BTC', 'FAULT')}),
    ('C2_VARFEW', [('T.E58', 'w7_off', 'BTC', k, 'R:FEW_VALUES') for k in FCUT], [], {('C2', 'T.E58|w7_off', 'BTC', 'FAULT')}),
    ('C3_SHARE', [('T.E58', '', 'BTC', 'g1', '22'), ('T.E58', '', 'BTC', 'g2', '18')], [], {('C3', 'T.E58', 'BTC', 'FAULT')}),
    ('C3_SUM', [('T.E58', '', 'BTC', 'g5', '21')], [], {('C3', 'T.E58', 'BTC', 'FAULT')}),
    ('C3_MISS', [('T.E58', '', 'BTC', 'g3', 'R:FEW_VALUES')], [], {('C3', 'T.E58', 'BTC', 'FAULT')}),
    ('C3_NOCUT', [('T.E58l', '', 'BTC', k, v) for k, v in zip(FG, ('20', '20', '20', '20', '19'))], [], {('C3', 'T.E58l', 'BTC', 'FAULT')}),
    ('C3_MZ', [('T.E58b', '', 'BTC', 'g1', '26'), ('T.E58b', '', 'BTC', 'g5', '14')], [], {('C3', 'T.E58b', 'BTC', 'FAULT')}),
    ('C4_TYPE', [], [(('T.E58', 'BTC'), 'MOSTLY_ZERO')], {('C4', 'T.E58', 'BTC', 'ALARM')}),
    ('C4_NEW', [], [(('T.E58d', 'BTC'), None)], {('C4', 'T.E58d', 'BTC', 'ALARM')}),
    ('C4_NF', [], [(('T.NF', 'AERO'), 'CONTINUOUS')], {('C4', 'T.NF', 'AERO', 'ALARM')}),
    ('F0_Q', [('T.E58', '', 'BTC', 'q1', '5')], [], {('F0', '', '', 'FAULT')}),
    ('F0_LACK', [('T.E58', '', 'BTC', 'type', None)], [], {('F0', 'T.E58', 'BTC', 'FAULT')}),
]


def _lines(cases):
    """a part's lines as the producer writes them (name coin as_of_us value known_at_us stale empty_reason flags)"""
    L = ['# era TEST; l0b builder -; producer FIFTHS day_complete_v20 selftest; day 20260101', 'name\tcoin\tas_of_us\tvalue\tknown_at_us\tstale\tempty_reason\tflags']
    for (M, win, ow), fs in sorted(cases.items()):
        for k, v in sorted(fs.items()):
            val, rs = ('', v[2:]) if v.startswith('R:') else (v, '')
            L.append('\t'.join((M + ('|' + win if win else '') + '|' + k, ow, '0', val, '0', '0', rs, '')))
    L.append('\t'.join(('T.E58', 'BTC', '0', '3', '0', '0', '', '')))          # a grade row of D (day(classes=True)): counted, not read
    return [l + '\n' for l in L]


def _st_run(cases, reg):
    head, pairs, cnt = fifths_parse(_lines(cases))
    find, v = fifths_check(head, pairs, cnt, reg, ('selftest', '-', 'type'), 'selftest')
    return find, v, cnt


def selftest():
    """the card's cases quiet (with and without a register); each plant caught by exactly its rows; the verdict FAIL at a FAULT only"""
    ok = True; L = []
    for reg, nm in ((REG_T, 'with the register'), (None, 'without a register')):
        find, v, cnt = _st_run(CASES, reg)
        bad = [x for x in find if x[7] != 'NOTE']
        good = not bad and v[0] == 'PASS' and cnt['grade rows of D'] == 1 and (reg is not None or any(x[1] == 'C4' and 'NOT RUN' in x[5] for x in find))
        ok = ok and good
        L.append('SELFTEST CLEAN %s: %d pairs, verdict %s, %d rows not NOTE: %s' % (nm, len([k for k in CASES if k[1] == '']), v, len(bad), 'QUIET' if good else 'NOT QUIET'))
        L += ['  ' + ' | '.join(str(y) for y in x[:7])[:300] for x in bad[:6]]
    for pid, edits, redits, want in PLANTS_T:
        cs = copy.deepcopy(CASES); reg = dict(REG_T)
        for M, w, ow, k, val in edits:
            if val is None:
                cs[(M, w, ow)].pop(k)
            else:
                cs[(M, w, ow)][k] = val
        for key, t in redits:
            if t is None:
                reg.pop(key)
            else:
                reg[key] = t
        find, v, cnt = _st_run(cs, reg)
        got = set((x[1], x[3], x[4], x[7]) for x in find if x[7] != 'NOTE'); hit = [x for x in find if x[7] != 'NOTE']
        good = got == want and v[0] == ('FAIL' if any(w[3] == 'FAULT' for w in want) else 'PASS'); ok = ok and good
        L.append('SELFTEST PLANT %s: %s; want %s; got %s; verdict %s%s' % (pid, 'CAUGHT' if good else 'NOT AS WANTED', sorted(want), sorted(got), v[0],
                 ''.join(' || %s %s' % (x[1], x[5][:180]) for x in hit[:2])))
    L.append('SELFTEST %s: %d plants, each caught by exactly its rows; the clean cases quiet twice' % ('PASS' if ok else 'FAIL', len(PLANTS_T)))
    print('\n'.join(L))
    return ok


# ---------------------------------------------------------------- the FIFTHS proof on a real edition 8 part: a clean copy and a planted copy
PLANTS_F = [   # (plant, (window, owner kind, the 14-day type, condition), change, the rules that must catch it, with their verdict)
    ('F_C1_TIE', ('', 'coin', 'CONTINUOUS', 'cuts4'), 'tie12', (('C1', 'FAULT'),)),
    ('F_C1_NONE', ('', 'coin', 'CONTINUOUS', 'cuts4'), 'none1', (('C1', 'FAULT'),)),
    ('F_C1_VAR', ('w7_off', 'coin', None, 'cuts4'), 'tie23', (('C1', 'FAULT'),)),
    ('F_C1_MKT', ('', 'MARKET', 'CONTINUOUS', 'cuts4'), 'tie34', (('C1', 'FAULT'),)),
    ('F_C2_HOLE', ('', 'coin', 'CONTINUOUS', 'cuts4'), 'hole2', (('C2', 'FAULT'),)),
    ('F_C2_FEW', ('', 'coin', 'CONTINUOUS', 'cuts4'), 'few', (('C2', 'FAULT'),)),
    ('F_C2_FD', ('', 'coin', 'FEW_DISTINCT', 'eg'), 'typeC', (('C2', 'FAULT'), ('C4', 'ALARM'))),
    ('F_C3_SHARE', ('', 'coin', 'CONTINUOUS', 'share'), 'share', (('C3', 'FAULT'),)),
    ('F_C3_SUM', ('', 'coin', 'MOSTLY_ZERO', 'cuts4'), 'sum', (('C3', 'FAULT'),)),
    ('F_C4', ('', 'coin', 'CONTINUOUS', 'cuts4'), 'typeM', (('C4', 'ALARM'),)),
]


def _cond(fs, base, c):
    cs = [_d(fs.get(k, ('', ''))[0]) for k in FCUT]
    if c == 'cuts4':
        return all(x is not None for x in cs)
    if c == 'eg':
        return any(fs.get(k, ('', ''))[1] == EG for k in FCUT)
    if c == 'share':
        g2, top = _d(fs.get('g2', ('', ''))[0]), _d(fs.get('top', ('', ''))[0])
        return all(x is not None for x in cs) and g2 is not None and top is not None and g2 > 2 * top + 1
    return False


def _change(op, fs):
    """{row: (new value text, new reason)} of a change on a pair's rows"""
    v = lambda k: fs[k][0]
    if op in ('tie12', 'tie23', 'tie34'):
        a, b = {'tie12': ('c1', 'c2'), 'tie23': ('c2', 'c3'), 'tie34': ('c3', 'c4')}[op]
        return {b: (v(a), '')}
    if op == 'none1':
        return {'c1': (v('none'), '')}
    if op == 'hole2':
        return {'c2': ('', EG)}
    if op == 'few':
        return dict((k, ('', 'FEW_VALUES')) for k in FCUT + FG)
    if op == 'typeC':
        return {'type': ('CONTINUOUS', '')}
    if op == 'typeM':
        return {'type': ('MOSTLY_ZERO', '')}
    if op == 'share':
        s = 2 * int(_d(v('top'))) + 1
        return {'g1': (str(int(_d(v('g1'))) + s), ''), 'g2': (str(int(_d(v('g2'))) - s), '')}
    if op == 'sum':
        return {'g5': (str(int(_d(v('g5'))) + 1), '')}
    raise ValueError(op)


def plant_fifths(src, W, D, avoid=()):
    """W/root_c/<D>/FIFTHS.tsv.gz (the part byte for byte) and W/root_b/<D>/FIFTHS.tsv.gz (the plants); the plan [(plant, name, owner, change, want)];
    avoid: the pairs (metric, owner) the real part already holds a row not NOTE on (a plant there could not be told from it)"""
    head, pairs, cnt = fifths_read(src); used = set(avoid); plan = []; chg = {}
    p14 = dict((M, o) for (M, w), o in pairs.items() if w == '')
    for pid, (win, kind, typ, cond), op, want in PLANTS_F:
        hit = None
        for (M, w), owners in sorted(pairs.items()):
            if w != win:
                continue
            for ow, fs in sorted(owners.items()):
                base = p14.get(M, {}).get(ow, {})
                if (M, ow) in used or (kind == 'MARKET') != (ow == 'MARKET') or (typ and base.get('type', ('', ''))[0] != typ) or not _cond(fs, base, cond):
                    continue
                hit = (M, w, ow, fs); break
            if hit:
                break
        if not hit:
            plan.append((pid, '-', '-', 'NO PAIR FOUND', want)); continue
        M, w, ow, fs = hit; used.add((M, ow)); c = _change(op, fs)
        for k, nv in c.items():
            chg[(M + ('|' + w if w else '') + '|' + k, ow)] = nv
        plan.append((pid, M + ('|' + w if w else ''), ow, '; '.join('%s %s -> %s' % (k, _t(fs, k), nv[0] or 'EMPTY:' + nv[1]) for k, nv in sorted(c.items())), want))
    for sub in ('root_c', 'root_b'):
        os.makedirs(os.path.join(W, sub, D))
    with open(src, 'rb') as fi, open(os.path.join(W, 'root_c', D, 'FIFTHS.tsv.gz'), 'xb') as fo:
        fo.write(fi.read())
    n = 0
    with gzip.open(src, 'rt', encoding='utf-8', newline='') as fi, open(os.path.join(W, 'root_b', D, 'FIFTHS.tsv.gz'), 'xb') as fo:
        with gzip.GzipFile(filename='', mode='wb', fileobj=fo, mtime=0) as go:
            for line in fi:
                if not line.startswith('#') and not line.startswith('name\t'):
                    f = line.rstrip('\n').split('\t')
                    nv = chg.get((f[0], f[1]))
                    if nv is not None:
                        f[3], f[6] = nv; line = '\t'.join(f) + '\n'; n += 1
                go.write(line.encode('utf-8'))
    return plan, n, len(chg)


def _write_check(regd, D, r, label):
    os.makedirs(regd, exist_ok=True); utc = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
    head = ['FIFTHS_CHECK_%s_V1 (HCK2 for the JUDGE, PAPER F258) written %s by %s %s: %s rule 23 on %s %s' % (D, utc, os.path.basename(os.path.abspath(__file__)), _sha16(os.path.abspath(__file__)), CARD_FIFTHS, r['part'], r['sha16']),
            'label: %s; types register %s; verdict FIFTHS %s (%d FAULT, %d ALARM: %s)' % (label, opt('--fifths-types') or 'none (C4 NOT RUN)', r['v'][0], r['v'][1], r['v'][2], r['v'][3])]
    return V17.write_tsv(os.path.join(regd, 'FIFTHS_CHECK_%s_V1.tsv' % D), head, [('SUMMARY', 'FIFTHS', '-', '', '', r['v'][0], '%d FAULT' % r['v'][1], r['v'][0])] + r['find'])


def fifths_proof_main():
    """--fifths-proof SRC --work W: FIFTHS on the real part SRC, on its clean copy (equal rows) and on its planted copy (each plant caught by
    exactly its rows, nothing else new); the registers into W/real, W/clean, W/broken; the result W/PROOF_FIFTHS_<D>_V1.txt"""
    src = opt('--fifths-proof'); W = opt('--work'); tspec = opt('--fifths-types'); t0 = time.time(); L = []; ok = True
    part = os.path.join(src, 'FIFTHS.tsv.gz') if os.path.isdir(src) else src
    D = re.search(r'(\d{8})', os.path.dirname(os.path.abspath(part))).group(1)
    os.makedirs(W)
    real = fifths_task((part, tspec, D)); print('REAL %s %s in %.1f s' % (real['v'], real['part'], real['seconds'])); sys.stdout.flush()
    plan, nrow, nchg = plant_fifths(part, W, D, set((x[3].split('|')[0], x[4]) for x in real['find'] if x[7] != 'NOTE')); print('PLANTED %d rows (%d changes) in %.1f s' % (nrow, nchg, time.time() - t0)); sys.stdout.flush()
    clean = fifths_task((os.path.join(W, 'root_c', D), tspec, D)); broken = fifths_task((os.path.join(W, 'root_b', D), tspec, D))
    files = [_write_check(os.path.join(W, k), D, r, 'HCK2 the FIFTHS proof: %s' % k) for k, r in (('real', real), ('clean', clean), ('broken', broken))]
    norm = lambda r: collections.Counter(tuple(y.replace(r['part'], '<part>') for y in x) for x in r['find'])
    a, b = norm(real), norm(clean); d = (a - b) + (b - a); ok = ok and not d and real['v'] == clean['v']
    L.append('FIFTHS PROOF of %s %s on %s %s (%s): types register %s' % (os.path.basename(os.path.abspath(__file__)), _sha16(os.path.abspath(__file__)), part, real['sha16'], D, tspec or 'none'))
    L.append('REAL: FIFTHS %s, %d FAULT, %d ALARM (%s) in %.1f s' % (real['v'][0], real['v'][1], real['v'][2], real['v'][3], real['seconds']))
    L += ['  NOTE %s: %s' % (x[1], x[5][:500]) for x in real['find'] if x[7] == 'NOTE']
    L += ['  %s %s %s %s: %s | %s' % (x[7], x[1], x[3], x[4], x[5][:200], x[6][:200]) for x in real['find'] if x[7] != 'NOTE'][:40]
    L.append('CLEAN: the byte copy root_c gives %d rows, the real part %d: %d differ; verdicts %s and %s' % (sum(b.values()), sum(a.values()), sum(d.values()), clean['v'][0], real['v'][0]))
    rk = set((x[1], x[3], x[4], x[7]) for x in real['find'] if x[7] != 'NOTE')
    bk = collections.Counter((x[1], x[3], x[4], x[7]) for x in broken['find'] if x[7] != 'NOTE'); allw = set()
    for pid, name, ow, words, want in plan:
        w = set((r, name, ow, v) for r, v in want); allw |= w
        hit = [x for x in broken['find'] if (x[1], x[3], x[4], x[7]) in w]; c = name != '-' and w <= set(bk) and not (w & rk); ok = ok and c
        L.append('PLANT %s on %s %s (%s): want %s: %s%s' % (pid, name, ow, words, ' '.join('%s %s' % rv for rv in want), 'CAUGHT' if c else 'NOT CAUGHT',
                 ''.join(' || %s %s' % (x[1], x[5][:200]) for x in hit[:2])))
    new = [k for k in bk if k not in rk and k not in allw]; ok = ok and not new
    L.append('BROKEN: %d rows not NOTE (real %d); rows new but no plant\'s: %d%s' % (sum(bk.values()), len(rk), len(new), ''.join('\n  ' + ' '.join(k) for k in new[:10])))
    L += ['FILES: ' + ', '.join('%s %s' % (p, _sha16(p)) for p in files), 'HCK2 FIFTHS PROOF %s %s in %.1f s' % (D, 'PASS' if ok else 'FAIL', time.time() - t0)]
    with open(os.path.join(W, 'PROOF_FIFTHS_%s_V1.txt' % D), 'x') as fh:
        fh.write('\n'.join(L) + '\n')
    print('\n'.join(L))
    return ok


# ---------------------------------------------------------------- (b) HEALTH: each active metric of the register, every day, by its definition
RANGE_UNITS = {   # the unit word of METRIC_CLOCK_FIFTHS_V2.tsv (the purpose register) and the bounds the word itself gives: (low, high, low open)
    'share': (0, 1, False), 'share of coins': (0, 1, False), 'efficiency ratio 0 to 1': (0, 1, False), 'place in the 6 h range 0 to 1': (0, 1, False),
    '0 or 1': (0, 1, False), 'latch 0 or 1': (0, 1, False),
    'signed share': (-1, 1, False), 'signed share (imbalance)': (-1, 1, False), 'signed efficiency ratio': (-1, 1, False),
    'direction (+1 up leg, -1 down leg)': (-1, 1, False), 'structure (+1, -1, 0)': (-1, 1, False), 'side (+1, -1, 0)': (-1, 1, False),
    'percent of the base below the value': (0, 100, False), 'percentile': (0, 100, False),
    'count of base points': (0, None, False), 'coins': (0, None, False), 'trades': (0, None, False), 'rows': (0, None, False), 'prints': (0, None, False),
    'touches': (0, None, False), 'swings': (0, None, False), 'legs': (0, None, False), 'events': (0, None, False), 'whole number (wave minutes)': (0, None, False),
    'minutes': (0, None, False), 'minutes the band has held': (0, None, False), 'hours': (0, None, False), 'ticks per second': (0, None, False),
    'gross order flow': (0, None, False), 'squared z': (0, None, False), 'open interest level': (0, None, False), 'price': (0, None, True),
}
RANGE_CARD = {   # a card that says the unit word's bound does not hold wins (its line quoted word for word): no bound but finite
    ('C8', 'S02'): 'CARD_C8_V2.md 49c353e88382177f line 16: "It can be above 1 or below -1: the previous close can lie outside this minute\'s range (a gap)."',
    ('C8', 'S05'): 'CARD_C8_V2.md 49c353e88382177f line 51: "the median of S02 over the roster coins with a value", and line 16 (S02 can be above 1 or below -1)',
}
HCHK = ('COVERAGE', 'STAMPS', 'STREAMS', 'LOOKAHEAD', 'IDENTITY', 'FIFTHS')


def _owner_of(names_of_P, metrics_of_P):
    """{day name: its metric's setting}: the longest setting S of the register with the name S or S.<variant>; a name of none: absent"""
    out = {}; ms = sorted(metrics_of_P, key=len, reverse=True)
    for n in names_of_P:
        for S in ms:
            if n == S or n.startswith(S + '.'):
                out[n] = S; break
    return out


def health_task(job):
    """one part of one day: per name, from the scan v17 cached (<cache>/<F>/<P>_<file sha16>_<v17 sha16>.pkl): rows, empty rows by reason
    (every reason), stale minute ends, numbers not finite, numbers, min and max, coins"""
    import pickle
    F, P, cdir, fs = job; t0 = time.time()
    cands = sorted(glob.glob(os.path.join(cdir, F, '%s_%s_*.pkl' % (P, fs))))
    if not cands:
        return {'kind': 'HP', 'F': F, 'P': P, 'err': 'no cached scan %s_%s_*.pkl in %s' % (P, fs, os.path.join(cdir, F)), 'names': {}, 'seconds': 0}
    with open(cands[0], 'rb') as fh:
        S = pickle.load(fh)
    out = {}
    for (nm, coin), g in S['groups'].items():
        for gg in ([g] + ([g['fire']] if g.get('fire') else [])):
            a = out.setdefault(nm.decode('utf-8', 'replace'), {'n': 0, 'reasons': collections.Counter(), 'stale': 0, 'nonfinite': 0, 'nnum': 0, 'lo': None, 'hi': None, 'coins': set()})
            a['n'] += gg['n']; a['stale'] += sum(bin(b).count('1') for b in gg['s']) if gg['s'] else 0; a['nonfinite'] += gg['nonfinite']; a['nnum'] += gg['nnum']
            a['coins'].add(coin.decode('utf-8', 'replace'))
            for r, c in gg['reasons'].items():
                a['reasons'][r.decode('utf-8', 'replace') if isinstance(r, bytes) else r] += c
            if gg['min'] is not None:
                a['lo'] = gg['min'] if a['lo'] is None else min(a['lo'], gg['min']); a['hi'] = gg['max'] if a['hi'] is None else max(a['hi'], gg['max'])
    for a in out.values():
        a['coins'] = len(a['coins']); a['reasons'] = dict(a['reasons'])
    return {'kind': 'HP', 'F': F, 'P': P, 'err': '', 'names': out, 'pkl': os.path.basename(cands[0]), 'seconds': round(time.time() - t0, 1)}


def read_registry(spec):
    """the list of record: [(producer, setting, row)], the path and sha16; spec a file, else the newest registers/METRIC_REGISTRY_V<n>.tsv"""
    import csv
    p = spec or V17.newest('METRIC_REGISTRY_V*.tsv')
    rows = [r for r in csv.DictReader((l for l in open(p, encoding='utf-8') if not l.startswith('#')), delimiter='\t') if r.get('name')]
    return [(r['producer'], r['name'][len(r['producer']) + 1:], r) for r in rows], p, _sha16(p)


def read_units():
    """{(producer, name): (unit, fifths, line)} of the purpose register METRIC_CLOCK_FIFTHS_V2.tsv (v19 checks its sha16)"""
    p = os.path.join(V17.REG, V19.PURPOSE); out = {}; hdr = None
    for i, line in enumerate(open(p, encoding='utf-8'), 1):
        if line.startswith('#'):
            continue
        f = line.rstrip('\n').split('\t')
        if hdr is None:
            hdr = f; continue
        d = dict(zip(hdr, f)); out[(d.get('producer'), d.get('name'))] = (d.get('unit', ''), d.get('fifths', ''), i)
    return out, p, _sha16(p)


def _fl(x):
    return 'None' if x is None else ('%.6g' % x)


def health_days(days, workers, cache, regspec):
    """(b) on each day of days [(F, ctx, sh, res, find, v)]: one HEALTH row per metric of the register into find, the verdict into v['HEALTH']"""
    t0 = time.time(); reg, rp, rs = read_registry(regspec); units, up, us = read_units(); info = []
    Ps = sorted(set(P for P, S, r in reg))
    jobs = [(d[0], P, cache, d[3][P]['meta']['file_sha16']) for d in days for P in Ps if P in d[3] and d[3][P].get('meta')]
    out = _pool(health_task, jobs, workers); texts = {}
    for F, ctx, sh, res, find, v in days:
        for P in Ps:
            if P not in texts:
                c = (ctx.get('cards') or {}).get(P, {}).get('path') or V17.newest('CARD_%s_V*.md' % P)
                texts[P] = (open(c, encoding='utf-8', errors='replace').read() if c and os.path.isfile(c) else '', os.path.basename(c or '-'))
        parts = dict((r['P'], r['names']) for r in out if r['F'] == F and not r['err']); errs = [r['err'] for r in out if r['F'] == F and r['err']]
        rows, cnt = health_rows(set(res), find, parts, reg, units, texts, (rp, rs, up, us), errs)
        find += rows; nf = sum(1 for x in rows if x[7] == 'FAULT'); v['HEALTH'] = ('FAIL' if nf else 'PASS', nf)
        info.append('%s HEALTH %s (%d FAULT of %d metrics, %d ALARM)' % (F, v['HEALTH'][0], nf, len(reg), cnt['ALARM']))
        print('DAY %s: HEALTH %s (%d FAULT, %d ALARM, %d OK, %d not on the day)' % (F, v['HEALTH'][0], nf, cnt['ALARM'], cnt['NOTE'], cnt['not on the day'])); sys.stdout.flush()
    print('HEALTH: %d scans in %.1f s' % (len(jobs), time.time() - t0)); sys.stdout.flush()
    return 'HEALTH (the register %s %s; units %s %s): %s' % (os.path.basename(rp), rs, os.path.basename(up), us, '; '.join(info))


def health_rows(built, find, parts, reg, units, texts, srcs, errs):
    """the HEALTH rows of one day: built, the producers with a part; find, the day's rows; parts {P: {name: the scan's figures}};
    reg [(P, S, register row)]; units {(P, name): (unit, fifths, line)}; texts {P: (its card's text, file)}; srcs (register, sha16,
    units file, sha16); errs, the scans not read. Returns (rows, counts)"""
    byP = collections.defaultdict(list)
    for P, S, r in reg:
        byP[P].append((S, r))
    if True:
        absent = set(x[2] for x in find if x[0] == 'COVERAGE' and x[1] == 'A1' and x[7] == 'FAULT'); rows = []; byPr = collections.defaultdict(list)
        f0 = any(x[0] == 'FIFTHS' and x[1] == 'F0' and x[3] in ('', '*') and x[7] == 'FAULT' for x in find)
        for x in find:
            if x[0] == 'FIFTHS' and x[3] not in ('', '*'):
                q = x[3].split('|')[0]; P_ = q.split('.')[0]; byPr[P_].append((q[len(P_) + 1:], x))
            elif x[0] in HCHK and x[0] != 'FIFTHS':
                byPr[x[2]].append((x[3], x))
        cnt = collections.Counter()
        for P in sorted(byP):
            hp = parts.get(P); names = sorted(hp or {}); own = _owner_of(names, [S for S, r in byP[P]])
            for S, r in sorted(byP[P]):
                mine = [n for n in names if own.get(n) == S]; u = units.get((P, S), ('', '', 0)); fy = u[1] == 'YES'
                if P not in built:
                    w = 'producer absent (COVERAGE A1 FAULT)' if P in absent else 'not on the day (no part, none expected)'
                    rows.append(('HEALTH', 'H', P, S, '', w, 'purpose: ' + r.get('card_line', '-'), 'FAULT' if P in absent else 'NOTE')); cnt['FAULT' if P in absent else 'not on the day'] += 1
                    continue
                k = collections.Counter(); al = 0; why = []
                for nm, x in byPr.get(P, ()):
                    if x[0] == 'FIFTHS':
                        hit = own.get(nm.split('|')[0]) == S or nm.split('|')[0] == S
                    elif x[0] == 'IDENTITY':
                        hit = re.search(r'(?<![A-Za-z0-9])%s(?![0-9])' % re.escape(S), nm or '') is not None
                    else:
                        hit = nm in mine or nm == S or (nm in ('', '*') and x[0] in ('COVERAGE', 'STAMPS', 'STREAMS'))
                    if hit and x[7] == 'FAULT':
                        k[x[0]] += 1
                    elif hit and x[7] == 'ALARM':
                        al += 1
                if f0 and fy:
                    k['FIFTHS'] += 1; why.append('the FIFTHS part is not edition 8 (F0)')
                if not mine:
                    k['COVERAGE'] += 1; why.append('no row of %s or a variant of it in the part' % S)
                agg = [hp[n] for n in mine] if hp else []; rs_ = collections.Counter()
                for a in agg:
                    rs_.update(a['reasons'])
                txt = texts[P][0]; unk = sorted(x for x in rs_ if not re.search(r'(?<![A-Z0-9_])%s(?![A-Z0-9_])' % re.escape(x), txt))
                if unk:
                    k['EMPTY'] += 1; why.append('empty reasons its card %s does not name: %s' % (texts[P][1], ', '.join('%s %d' % (x, rs_[x]) for x in unk)))
                nf = sum(a['nonfinite'] for a in agg); own_s = hp.get(S) if hp else None; b = None if (P, S) in RANGE_CARD else RANGE_UNITS.get(u[0])
                if nf:
                    k['RANGE'] += 1; why.append('%d numbers not finite' % nf)
                if b and own_s and own_s['lo'] is not None:
                    lo, hi = own_s['lo'], own_s['hi']
                    if lo < b[0] or (b[2] and lo <= b[0]) or (b[1] is not None and hi > b[1]):
                        k['RANGE'] += 1; why.append('values %s to %s outside its unit %r: %s%s to %s' % (_fl(lo), _fl(hi), u[0], '>' if b[2] else '', b[0], b[1] if b[1] is not None else 'any'))
                n = sum(a['n'] for a in agg); ne = sum(rs_.values()); st = sum(a['stale'] for a in agg)
                verdict = 'FAULT' if k else ('ALARM' if al else 'NOTE'); cnt[verdict] += 1
                words = '%s: %s%s; rows %d on %d coins, empty %d (%s), stale %d, min %s, max %s' % (
                    {'FAULT': 'FAULT', 'ALARM': 'OK, TYPE_CHANGED %d (alarm)' % al, 'NOTE': 'OK'}[verdict], ', '.join('%s %d' % kv for kv in sorted(k.items())) or 'no fault',
                    ('; ' + '; '.join(why)) if why else '', n, max([a['coins'] for a in agg] or [0]), ne, ', '.join('%s %d' % kv for kv in rs_.most_common(4)) or '-', st,
                    _fl(own_s['lo']) if own_s else '-', _fl(own_s['hi']) if own_s else '-')
                det = 'names: %s%s; unit %r (%s line %s) %s; fifths %s; purpose: %s' % (S if S in mine else '(no %s)' % S, ' and %d variants' % (len(mine) - (S in mine)) if len(mine) > (S in mine) else '',
                      u[0], V19.PURPOSE, u[2], ('bounds %s%s to %s' % ('>' if b[2] else '', b[0], b[1] if b[1] is not None else 'any')) if b else ('bounds: none, its card says so: ' + RANGE_CARD[(P, S)] if (P, S) in RANGE_CARD else 'bounds: none the unit word gives (finite only)'), u[1] or '-', r.get('card_line', '-'))
                rows.append(('HEALTH', 'H', P, S, '', words, det, verdict))
        stray = sum(1 for P in byP for nm in (parts.get(P) or {}) if nm not in _owner_of([nm], [S for S, r in byP[P]]))
        rows.append(('HEALTH', 'H0', '*', '*', '', 'the register %s %s: %d metrics; OK %d, FAULT %d, ALARM %d, not on the day %d; names of their producers under no metric of the register %d; scans not read %d%s' % (
            srcs[0], srcs[1], len(reg), cnt['NOTE'], cnt['FAULT'], cnt['ALARM'], cnt['not on the day'], stray, len(errs), (' (' + '; '.join(e[:120] for e in errs[:3]) + ')') if errs else ''),
            'units: %s %s; RANGE_UNITS %d words' % (srcs[2], srcs[3], len(RANGE_UNITS)), 'FAULT' if errs else 'NOTE'))
    return rows, cnt


# ---------------------------------------------------------------- the HEALTH selftest: a clean day quiet, one planted break per part caught
def _ag(lo=0.0, hi=1.0, reasons=None, n=1440, nonfinite=0):
    return {'n': n, 'reasons': dict(reasons or {}), 'stale': 0, 'nonfinite': nonfinite, 'nnum': n - sum((reasons or {}).values()), 'lo': lo, 'hi': hi, 'coins': 2}


H_REG = [('X1', 'S01', {'card_line': 'CARD_X1_V1.md line 9 (purpose)'}), ('X1', 'S02', {}), ('X1', 'S03', {}), ('X1', 'S04', {}), ('X1', 'A1.S01.S01', {}),
         ('X2', 'S01', {}), ('X3', 'S01', {}), ('X4', 'S01', {})]
H_UNITS = {('X1', 'S01'): ('share', 'NO', 1), ('X1', 'S02'): ('dollars', 'NO', 2), ('X1', 'S03'): ('price', 'NO', 3), ('X1', 'S04'): ('signed share', 'NO', 4),
           ('X1', 'A1.S01.S01'): ('z of the input against its base', 'NO', 5), ('X2', 'S01'): ('dollars', 'YES', 6)}
H_TEXTS = {'X1': ('Empty reasons: NO_TRADES, THIN_FEED', 'CARD_X1_V1.md'), 'X2': ('Empty reasons: NO_LIQ', 'CARD_X2_V1.md'), 'X3': ('', '-'), 'X4': ('', '-')}


def _h_parts():
    return {'X1': {'S01': _ag(0.0, 1.0), 'S01.var_off': _ag(0.0, 1.0), 'S02': _ag(-5.0, 5.0, {'NO_TRADES': 3}), 'S03': _ag(10.0, 20.0), 'S04': _ag(-1.0, 1.0),
                   'A1.S01.S01': _ag(-3.0, 3.0), 'A1.S01.S01.with_newest_off': _ag(-3.0, 3.0)},
            'X2': {'S01': _ag(0.0, 9.0, {'NO_LIQ': 10})}}


def _f(check, rule, P, name, verdict='FAULT'):
    return (check, rule, P, name, 'BTC', 'planted', '', verdict)


H_PLANTS = [   # (plant, rows added to the day's rows, a change of the scans' figures (P, name, field, value; None: the name taken out), the producers built, the rows not NOTE wanted (P, S, verdict))
    ('HP_COV', [_f('COVERAGE', 'A3', 'X1', 'S01.var_off')], [], None, {('X1', 'S01', 'FAULT')}),
    ('HP_STAMPS_PART', [_f('STAMPS', 'B1', 'X1', '')], [], None, {('X1', s, 'FAULT') for s in ('S01', 'S02', 'S03', 'S04', 'A1.S01.S01')}),
    ('HP_STAMPS_B6', [_f('STAMPS', 'B6', 'X1', 'S02')], [], None, {('X1', 'S02', 'FAULT')}),
    ('HP_STREAMS', [_f('STREAMS', 'E2', 'X1', 'S03')], [], None, {('X1', 'S03', 'FAULT')}),
    ('HP_LOOK', [_f('LOOKAHEAD', 'L1', 'X1', 'A1.S01.S01.with_newest_off')], [], None, {('X1', 'A1.S01.S01', 'FAULT')}),
    ('HP_ID', [_f('IDENTITY', 'I1', 'X1', 'X1_S02_EQ_S04')], [], None, {('X1', 'S02', 'FAULT'), ('X1', 'S04', 'FAULT')}),
    ('HP_FIF', [_f('FIFTHS', 'C1', 'FIFTHS', 'X2.S01|w7_off')], [], None, {('X2', 'S01', 'FAULT')}),
    ('HP_FIFAL', [_f('FIFTHS', 'C4', 'FIFTHS', 'X2.S01', 'ALARM')], [], None, {('X2', 'S01', 'ALARM')}),
    ('HP_F0', [('FIFTHS', 'F0', 'FIFTHS', '', '', 'NOT EDITION 8', '', 'FAULT')], [], None, {('X2', 'S01', 'FAULT')}),
    ('HP_EMPTY', [], [('X1', 'S02', 'reasons', {'PLANTED_EMPTY': 3})], None, {('X1', 'S02', 'FAULT')}),
    ('HP_EMPTY_VAR', [], [('X1', 'S01.var_off', 'reasons', {'NO_TRADE': 2})], None, {('X1', 'S01', 'FAULT')}),
    ('HP_RANGE_HI', [], [('X1', 'S01', 'hi', 1.5)], None, {('X1', 'S01', 'FAULT')}),
    ('HP_RANGE_LO', [], [('X1', 'S04', 'lo', -1.2)], None, {('X1', 'S04', 'FAULT')}),
    ('HP_RANGE_OPEN', [], [('X1', 'S03', 'lo', 0.0)], None, {('X1', 'S03', 'FAULT')}),
    ('HP_NONFINITE', [], [('X1', 'S02', 'nonfinite', 1)], None, {('X1', 'S02', 'FAULT')}),
    ('HP_NOROWS', [], [('X1', 'S03', None, None)], None, {('X1', 'S03', 'FAULT')}),
    ('HP_ABSENT', [_f('COVERAGE', 'A1', 'X3', '')], [], None, {('X3', 'S01', 'FAULT')}),
    ('HP_OTHERP', [_f('COVERAGE', 'A3', 'X9', 'S01'), _f('LOOKAHEAD', 'L1', 'X2', 'S02')], [], None, set()),
    ('HP_RANGE_CARD', [], [('X1', 'S04', 'lo', -4.0)], 'C8', set()),
]


def health_selftest():
    """HEALTH on a synthetic day: clean, every metric OK (X4 not on the day); each plant caught on exactly its metrics"""
    ok = True; L = []; srcs = ('selftest', '-', 'selftest', '-')
    rows, cnt = health_rows({'X1', 'X2'}, [], _h_parts(), H_REG, H_UNITS, H_TEXTS, srcs, [])
    bad = [x for x in rows if x[7] != 'NOTE']; good = not bad and cnt['NOTE'] == 6 and cnt['not on the day'] == 2; ok = ok and good
    L.append('HEALTH SELFTEST CLEAN: %d metrics, OK %d, not on the day %d, rows not NOTE %d: %s' % (len(H_REG), cnt['NOTE'], cnt['not on the day'], len(bad), 'QUIET' if good else 'NOT QUIET'))
    L += ['  ' + ' | '.join(x[:6])[:300] for x in bad[:5]]
    for pid, add, chg, built, want in H_PLANTS:
        parts = _h_parts()
        for P, nm, k, val in chg:
            if k is None:
                parts[P].pop(nm)
            elif nm in parts[P]:
                parts[P][nm][k] = val
            else:
                parts[P][nm] = _ag(); parts[P][nm][k] = val
        reg_, units_, texts_ = H_REG, H_UNITS, H_TEXTS
        if built == 'C8':      # the card's exception: X1 S04 read as C8 S02 (RANGE_CARD), the same values, no fault wanted
            reg_ = [(('C8', 'S02', r) if (P, S) == ('X1', 'S04') else (P, S, r)) for P, S, r in H_REG]; units_ = dict(H_UNITS); units_[('C8', 'S02')] = units_[('X1', 'S04')]
            texts_ = dict(H_TEXTS); texts_['C8'] = ('', 'CARD_C8_V2.md'); parts['C8'] = {'S02': parts['X1'].pop('S04')}; built = {'X1', 'X2', 'C8'}
        rows, cnt = health_rows(built or {'X1', 'X2'}, list(add), parts, reg_, units_, texts_, srcs, [])
        got = set((x[2], x[3], x[7]) for x in rows if x[7] != 'NOTE' and x[1] == 'H'); good = got == want; ok = ok and good
        hit = [x for x in rows if x[7] != 'NOTE' and x[1] == 'H']
        L.append('HEALTH SELFTEST PLANT %s: %s; want %s; got %s%s' % (pid, 'CAUGHT' if good else 'NOT AS WANTED', sorted(want), sorted(got), ''.join(' || %s %s %s' % (x[2], x[3], x[5][:150]) for x in hit[:1])))
    L.append('HEALTH SELFTEST %s: %d plants' % ('PASS' if ok else 'FAIL', len(H_PLANTS)))
    print('\n'.join(L))
    return ok


# ---------------------------------------------------------------- the HEALTH proof on real days: v19's plant grammar, one break per new part
PLANTS_H = [   # (plant, day, part, names, coin, rows, change, argument, the HEALTH rows that must catch it: (producer, setting, the part))
    ('HR1', 0, 'C8', ('S01',), 'BTC', 'all', 'mul', 10, [('C8', 'S01', 'RANGE')]),
    ('HE1', 0, 'A1', ('S09',), 'SOL', 'all', 'empty', 'PLANTED_EMPTY', [('A1', 'S09', 'EMPTY')]),
    ('HL1', 0, 'Z1', ('S01',), 'MARKET', 'k600', 'kadd', 60 * US, [('Z1', 'S01', 'LOOKAHEAD')]),
    ('HI1', 0, 'A1', ('S05',), 'BTC', 'k600', 'add', 1, [('A1', 'S05', 'IDENTITY')]),
]


def plant_health_main():
    """--plant-health --work W <F1> <F2>: v19's plant_main with PLANTS_H (W/root_c the clean copies, W/root_b the planted ones)"""
    V19.PLANTS = [pl[:8] + ([],) for pl in PLANTS_H]
    return V19.plant_main()


def _hrows(p):
    return dict(((x[2], x[3]), x) for x in V19._rows(p, False) if x[0] == 'HEALTH' and x[1] == 'H')


def prove_health_main():
    """--prove-health --work W [--real DIR]: the HEALTH rows of W/clean and W/broken (and of a real run DIR): each plant caught, its metric
    FAULT on broken with its part, not on clean; the clean copy's HEALTH rows equal the real run's; W/PROOF_HEALTH_V1.txt"""
    W = opt('--work'); realr = opt('--real'); L = []; ok = True
    ds = sorted(m.group(1) for m in (re.match(r'DAY_COMPLETE_(\d{8})_V1\.tsv$', os.path.basename(p)) for p in glob.glob(os.path.join(W, 'clean', 'reg', '*.tsv'))) if m)
    L.append('HEALTH PROOF of %s %s on %s: W %s; real %s' % (os.path.basename(os.path.abspath(__file__)), _sha16(os.path.abspath(__file__)), ' '.join(ds), W, realr or '-'))
    for i, D in enumerate(ds):
        c = _hrows(os.path.join(W, 'clean', 'reg', 'DAY_COMPLETE_%s_V1.tsv' % D)); b = _hrows(os.path.join(W, 'broken', 'reg', 'DAY_COMPLETE_%s_V1.tsv' % D))
        if realr:
            r = _hrows(os.path.join(realr, 'DAY_COMPLETE_%s_V1.tsv' % D)); d = [k for k in set(r) | set(c) if r.get(k) != c.get(k)]; ok = ok and not d
            L.append('CLEAN %s: %d HEALTH rows of the clean copy, %d of the real run, %d differ%s' % (D, len(c), len(r), len(d), ''.join('\n  differs: %s %s' % k for k in d[:5])))
        want = set()
        for pl in PLANTS_H:
            if pl[1] != i:
                continue
            for P, S, part in pl[8]:
                want.add((P, S)); x, y = b.get((P, S)), c.get((P, S))
                hit = bool(x) and x[7] == 'FAULT' and re.search(r'\b%s \d+' % part, x[5]) is not None and not (y and y[7] == 'FAULT' and re.search(r'\b%s \d+' % part, y[5]))
                ok = ok and hit
                L.append('PLANT %s (%s %s %s %s %s): %s %s %s: %s%s' % (pl[0], pl[2], ' '.join(pl[3]), pl[4], pl[6], pl[7], P, S, part, 'CAUGHT' if hit else 'NOT CAUGHT', (': ' + x[5][:260]) if x else ''))
        eff = [k for k in sorted(set(b) | set(c)) if b.get(k) != c.get(k) and k not in want]
        L.append('EFFECTS %s: %d other HEALTH rows differ between broken and clean (the plants\' own effects, each named):' % (D, len(eff)))
        L += ['  %s %s: clean %s | broken %s' % (k[0], k[1], (c.get(k) or ('',) * 8)[5][:120], (b.get(k) or ('',) * 8)[5][:160]) for k in eff[:40]]
    st = health_selftest(); ok = ok and st
    L.append('HEALTH SELFTEST: %s' % ('PASS' if st else 'FAIL'))
    L.append('HCK2 HEALTH PROOF %s' % ('PASS' if ok else 'FAIL'))
    with open(os.path.join(W, 'PROOF_HEALTH_V1.txt'), 'x') as fh:
        fh.write('\n'.join(L) + '\n')
    print('\n'.join(L))
    return ok


CARD_LN = re.compile(r'\b(CARD_[A-Z0-9_]+_V\*\.md) line \d+')     # v20: with V19._rows's card edition as V*, the line number as * too


def _rows20(p):
    """V19._rows (a card's edition read as V*), and a card's line number read as *: a lane that installs a card edition moves its lines
    (v17 names the newest card of a producer and the line of the quote it finds there)"""
    return [tuple(CARD_LN.sub(r'\1 line *', y) for y in x) for x in V19._rows(p)]


def _card_moved(x, y):
    """x (v19's row) and y (v20's) are one row whose card quote moved to another line or text of the producer's newer card (a card
    edition installed between the runs): the same check, rule, producer, name, coin, words and verdict, the same examples after ' || ',
    both quotes from the producer's card"""
    if x[:6] != y[:6] or x[7] != y[7] or ' || ' not in x[6] or ' || ' not in y[6]:
        return False
    cx, ex = x[6].split(' || ', 1); cy, ey = y[6].split(' || ', 1); pre = 'CARD_%s_V*.md' % x[2]
    return ex == ey and cx.startswith(pre) and cy.startswith(pre)


def _pair_off(miss, extra, ok_extra):
    """miss (v19 rows not in v20) and extra (v20 rows not in v19) less the rows whose card quote moved: (quoted, miss left, extra left);
    ok_extra: a v20 row that is new by design"""
    ix = collections.defaultdict(list); quoted = 0; left = []
    for y in extra:
        if not ok_extra(y):
            ix[y[:6]].append(y)
    for x in miss:
        c = [y for y in ix.get(x[:6], []) if _card_moved(x, y)]
        if c:
            quoted += 1; ix[x[:6]].remove(c[0])
        else:
            left.append(x)
    return quoted, left, [y for v in ix.values() for y in v]


def prove_main():
    """v20 on a pair (W/real) against v19's registers of the same folders (--v19reg) and its table (--v19full): per day every v19 row kept,
    the FIFTHS and HEALTH rows new; the pair every v19 row kept but the MIDNIGHT rows of a setting the cards V4 add (V4 less V3), which turn BY_CARD
    NOTE, and the MIDNIGHT SUMMARY; the table equal; the selftest PASS. The result into W/PROOF_V20.txt, its last line HCK2 V20 PROOF PASS
    or FAIL"""
    W = opt('--work'); v19r = opt('--v19reg'); v19t = opt('--v19full'); L = []; ok = True
    ds = sorted(m.group(1) for m in (re.match(r'DAY_COMPLETE_(\d{8})_V1\.tsv$', os.path.basename(p)) for p in glob.glob(os.path.join(W, 'real', 'reg', '*.tsv'))) if m)
    nm = {'D1': 'DAY_COMPLETE_%s_V1.tsv' % ds[0], 'D2': 'DAY_COMPLETE_%s_V1.tsv' % ds[1], 'PAIR': 'DAY_COMPLETE_%s_%s_V1.tsv' % (ds[0], ds[1])}
    v3, v4 = (os.path.join(V17.REG, 'DAY_COMPLETE_MIDNIGHT_CARDS_V%d.tsv' % k) for k in (3, 4))
    old = set(tuple(sorted(r.items())) for r in V17.read_rules(v3)); new = [r for r in V17.read_rules(v4) if tuple(sorted(r.items())) not in old]
    L.append('PROOF of %s %s (%s): W/real under %s against v19 %s, %s; the cards V4 add %s' % (os.path.basename(os.path.abspath(__file__)), _sha16(os.path.abspath(__file__)),
             ' '.join(ds), W, v19r, v19t, '; '.join('%s %s %s' % (r['producer'], r['settings'], r['classes']) for r in new) or 'nothing'))
    for k in nm:
        a0 = collections.Counter(V19._rows(os.path.join(v19r, nm[k]))); b0 = collections.Counter(V19._rows(os.path.join(W, 'real', 'reg', nm[k]))); d0 = sum((a0 - b0).values())
        del a0, b0
        a = collections.Counter(_rows20(os.path.join(v19r, nm[k]))); b = collections.Counter(_rows20(os.path.join(W, 'real', 'reg', nm[k]))); miss, extra = a - b, b - a
        L.append('LINES %s: %d v19 rows equal v20 rows but for a card line number (a card edition installed between the runs)' % (k, d0 - sum(miss.values())))
        if k != 'PAIR':
            isf = lambda x: x[0] in ('FIFTHS', 'HEALTH') or (x[0] == 'SUMMARY' and x[1] in ('FIFTHS', 'HEALTH'))
            fx = [x for x in extra.elements() if isf(x)]; qd, ml, el = _pair_off(list(miss.elements()), list(extra.elements()), isf)
            other = ml + el; good = not other; ok = ok and good
            L.append('QUOTES %s: %d v19 rows equal v20 rows but for the quote of a newer card edition (same verdict and examples)' % (k, qd))
            L.append('V19 %s: v19 %d rows, %d of them in v20 as written; FIFTHS and HEALTH rows new %d (%s); other differences %d: %s' % (
                k, sum(a.values()), sum(a.values()) - sum(miss.values()), len(fx), ', '.join('%s %s %s %d' % (k3 + (c,)) for k3, c in sorted(collections.Counter((x[0] + ' ' + x[1], x[7], x[5][:60] if x[1] in ('F0', 'TYPES', 'H0') else '') for x in fx).items()))[:900],
                len(other), 'OK' if good else 'NOT AS v19'))
            L += ['  not as v19: ' + '\t'.join(x)[:300] for x in other[:8]]
            continue
        moved = []; bad = []; ix = collections.defaultdict(list)
        for y in extra.elements():
            ix[y[:5]].append(y)
        for x in miss.elements():
            if x[0] == 'SUMMARY' and x[1] == 'MIDNIGHT':
                continue
            cand = [y for y in ix.get(x[:5], []) if x[0] == 'MIDNIGHT' and 'BY_CARD' in y[5] and y[7] == 'NOTE' and V17.rule_for(new, x[2], x[3], 'JUMP' if x[1] == 'M4' else 'RESTART')]
            if cand:
                moved.append((x, cand[0])); ix[x[:5]].remove(cand[0])
            else:
                bad.append(x)
        left = [y for v in ix.values() for y in v if not (y[0] == 'SUMMARY' and y[1] == 'MIDNIGHT')]
        qd, bad, left = _pair_off(bad, left, lambda y: False); good = not bad and not left; ok = ok and good
        L.append('QUOTES PAIR: %d v19 rows equal v20 rows but for the quote of a newer card edition (same verdict and examples)' % qd)
        sa = [x for x in a if x[0] == 'SUMMARY']; sb = [x for x in b if x[0] == 'SUMMARY']
        L.append('V19 PAIR: v19 %d rows, %d in v20 as written; judged by the cards V4: %d (%s); v19 rows not found %d; v20 rows not matched %d: %s' % (
            sum(a.values()), sum(a.values()) - sum(miss.values()), len(moved), '; '.join('%s %s %s %s to %s' % (x[1], x[2], x[3], x[7], y[7]) for x, y in moved), len(bad), len(left), 'OK' if good else 'NOT AS v19'))
        L += ['  not found: ' + '\t'.join(x)[:300] for x in bad[:5]] + ['  not matched: ' + '\t'.join(x)[:300] for x in left[:5]]
        L.append('  SUMMARY v19: %s; v20: %s' % (' '.join('%s %s %s' % (x[1], x[5], x[6]) for x in sa), ' '.join('%s %s %s' % (x[1], x[5], x[6]) for x in sb)))
    if v19t:
        tb = os.path.join(W, 'real', 'full', 'DAY_TO_DAY_%s_%s_V1.tsv.gz' % (ds[0], ds[1])); s1, s2 = _sha16(v19t), _sha16(tb); ok = ok and s1 == s2
        L.append('TABLE: v19 %s %s, v20 %s %s: %s' % (v19t, s1, tb, s2, 'EQUAL' if s1 == s2 else 'DIFFERENT'))
    st = selftest() and health_selftest(); ok = ok and st
    L.append('SELFTEST: %s' % ('PASS' if st else 'FAIL'))
    for k in nm:
        L.append('REAL %s: %s' % (k, ' '.join('%s %s (%s)' % (x[1], x[5], x[6]) for x in V19._rows(os.path.join(W, 'real', 'reg', nm[k])) if x[0] == 'SUMMARY')))
    L.append('HCK2 V20 PROOF PASS' if ok else 'HCK2 V20 PROOF FAIL')
    with open(os.path.join(W, 'PROOF_V20.txt'), 'x') as fh:
        fh.write('\n'.join(L) + '\n')
    print('\n'.join(L))


def main():
    if '--selftest' in sys.argv:
        a = selftest(); b = health_selftest(); return 0 if a and b else 1
    if '--fifths' in sys.argv:
        r = fifths_main(); return 0 if r['v'][0] == 'PASS' else 3
    if '--prove' in sys.argv:
        return prove_main()
    if '--fifths-proof' in sys.argv:
        return 0 if fifths_proof_main() else 1
    if '--plant-health' in sys.argv:
        return plant_health_main()
    if '--prove-health' in sys.argv:
        return 0 if prove_health_main() else 1
    args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and sys.argv[i - 1] not in OPTS]
    F1 = args[0]; F2 = args[1] if len(args) > 1 else None
    root = opt('--root') or V17.first_dir(V17.ROOTS); fr = opt('--for') or V17.first_dir(V17.FORS); ssd = os.path.dirname(root)
    code_dir = os.path.abspath(opt('--code') or CODE)
    if opt('--code'):
        V17.REG = os.path.abspath(os.path.join(code_dir, '..', 'registers')); V17.CATALOGUE = os.path.join(V17.REG, 'L0B_METRIC_CATALOGUE_V2.tsv')
        V17.MIDNIGHT_RULES = None; V17.REASONS = None
    V17.MIDNIGHT_RULES = opt('--midnight-cards') or V17.MIDNIGHT_RULES; V17.REASONS = opt('--reasons') or V17.REASONS
    run(F1, F2, root, fr, opt('--cache') or os.path.join(ssd, 'judge_scratch', 'work_XDAY', 'cache'), opt('--reg') or V17.REG,
        opt('--md') or os.path.join(fr, 'judge1_20260906', 'work', '_judge_scratch'), opt('--full') or os.path.join(ssd, 'judge_scratch', 'work_XDAY'),
        int(opt('--workers', '8')), opt('--cat') or V17.CATALOGUE, opt('--label', ''), [p for p in (opt('--parts') or '').split(',') if p], code_dir, None,
        [d for d in (opt('--history') or '').split(',') if d], opt('--fifths-types'))


if __name__ == '__main__':
    sys.exit(main())
