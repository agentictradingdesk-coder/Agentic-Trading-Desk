"""addon_days_v1.py (EDGE1, 20 Oct 2026, r6; kanban 6.9 X1 lane step a1; ARCH 14.7: the producers' B reads and X1 history move to
lab3.days, test 'a producer day on lab3.days inputs = today's X1, bit for bit'). THE ONE ADAPTER between lab_days and the producers'
input grids: days_grid and days_hist return EXACTLY the dicts addon_inputs_v1's year_grid / x1_grid and year_hist / x1_hist return
(value, empty, reasons, stale, known_at, has, rows, tie, value_txt; history adds days, day_ok), read only through lab3.days.Days
(purpose 'build', fixed by the caller). Tests first: test_addon_days_v1.py D1 to D11 (planted: the same rows through the Parquet path
and through lab3.write).
THE MAP (from lab3.write and lab3.asof's own rules, never re-made):
  code     B: '<group>.<name>' (METRICS: C13.S01); X1 history: 'X1.<group>.<name>' (kind='X1')
  has      a point exactly at the grid time: the grid time t is a whole step of the code's clock and o == 0 at that column
           (lab3.days.has); the file's rule is 'only rows ON the asked grid', the same points
  value    v (NUMBER) where has, NaN elsewhere; a WORD code: NaN and the word (words(code, D)[w]) in value_txt, '' elsewhere
  empty    e's reason text (lab3.asof.reason_text: empty_reason, with ';STALE' or 'STALE' alone when stale) less its STALE mark,
           coded 1.. into the sorted reasons seen at the points it has (the file's own coding), 0 = none
  stale    1 where e's text carries STALE (at the points it has)
  known_at k for an exact_k code (METRICS exact_k: the codes whose known_at a producer reads); else the point time; -1 where no point
  rows     the roster asked, then MARKET when the code has MARKET rows that day (coins_with_rows)
  tie      all False: lab3 keeps one row a point by lab3.asof's key (the file's IN1 kept the last in file order)
NAMED LIMIT (measured, never hidden): a lab3 cell at t shows only rows KNOWN by t (lab3.write test L1), so a row known after its own
  time is not at its time here (the file had it): late_rows() counts such rows in a file's columns; a day with any of them in a code a
  producer reads must be named before its proof (6.9 a4).
NAMED LIMIT 2 (r5, TREE 10:19:05Z item): on a FIRST_DAYS part (the code's reading 'no_prev': the source holds no D-1; 0910 every
  group, 0911 COIN_C2, 0924 NAUTILUS) lab3.write blanks 00:00 to 00:59 (NO_PREV_DAY: C1 there needs D-1), so the first hour has
  no point here where the file had one: no_prev_codes() names such codes; a producer day on such a day differs from today's X1 in
  that hour by lab3's rule, so the proof days stay off FIRST_DAYS. Test D15.
GAPS (r6, EDGE1 FINDING J27551/J27553: real lab_days holds BASE and X1 parts only on runs of days, 0910..1006, 1011..1103, ...; a
  history day it never built was read as a MISSING day, so RETX on 1012 lost 3 of its 4 history days, silently): days_hist(...,
  built_from=D0) refuses by name a day on or after D0 that no part holds (a gap: build it first); only a day before D0 (before
  the source's first day) is a missing day. built_from None keeps r5 (every unbuilt day missing). Test D16.
REFUSALS: NotBuilt, Duplicate, StaleInput, BlockChanged, WrongKind, Refused become addon_inputs_v1.InputRefused naming the code and day;
  in history a day with no part (NotBuilt) is a missing day (day_ok False), as a missing file was.
EMPTY (r2, EDGE2 09:47:22Z item): the code's own part (lab3.parts.part_of, the one definition) is built on D but holds no row of the
  code: the file path's empty grid (a file with no row of the name: has False, no MARKET, no reasons), and a present day in history;
  only a day whose part is not built is refused (missing in history). Test D12.
  r3 (LAB4 09:55:23Z item): a part may hold SOME groups only (yrows --groups): the empty grid needs the code's GROUP in the part: some
  reading '<group>.' in BASE for B, some reading 'X1.<G>.' in the X1.<G> part for X1 (an X1.<G> part with no reading at all stays
  refused, EDGE2 10:10:36Z note 1), as the file path needed the group's file; a group the part does not hold stays refused (missing in
  history). Test D13.
  r4 (EDGE2 10:10:36Z note 2): value_txt only when the WORD code has a word at some point it holds on the asked grid, as the file adds
  it only when a word row is ON the grid (a WORD code whose points that day are all empty: no value_txt key). Test D14."""
import numpy as np

import addon_contract_v1 as C
import addon_inputs_v1 as I

US = 1_000_000


def _DY():
    from lab3 import days as DY
    return DY


def code_of(group, name, kind='B'):
    return '%s.%s' % (group, name) if kind == 'B' else 'X1.%s.%s' % (group, name)


def split_reason(t):
    """lab3.asof.reason_text's inverse: (empty_reason, stale)"""
    t = t or ''
    if t == 'STALE':
        return '', 1
    if t.endswith(';STALE'):
        return t[:-6], 1
    return t, 0


def _refusals():
    DY = _DY()
    return tuple(getattr(DY, n) for n in ('NotBuilt', 'Duplicate', 'StaleInput', 'BlockChanged', 'WrongKind', 'Refused') if hasattr(DY, n))


def _empty(coins, grid):
    """the file path's grid of a name with no row in a built day (_grid_from_file on an empty slice)"""
    R, P = len(coins), C.POINTS[grid]
    return dict(value=np.full((R, P), np.nan), empty=np.zeros((R, P), np.int8), reasons=[], stale=np.zeros((R, P), np.int8),
                known_at=np.full((R, P), -1, np.int64), has=np.zeros((R, P), bool), rows=list(coins), tie=np.zeros((R, P), bool))


def _group_in_part(rd, D, part, prefix):
    """the part holds at least one code of the group (prefix 'C13' or 'X1.COST')"""
    return any(k.startswith(prefix + '.') for k in rd.index(str(D), part)['readings'])


def _one(rd, D, code, coins, grid, prefix=None):
    """the grid dict of one code on day D (the file's _grid_from_file shape); lab3's refusals raise as they are, except a built part
    with no row of the code (r2): the empty grid"""
    D = str(D)
    DY = _DY()
    try:
        pt = rd.part_of(code, D)
    except DY.NotBuilt:
        from lab3 import parts as LP
        pt0 = LP.part_of(code)
        if pt0 in rd.parts(D) and _group_in_part(rd, D, pt0, prefix or code.rsplit('.', 1)[0]):
            return _empty(coins, grid)
        raise
    r = rd.index(D, pt)['readings'][code]
    cs = int(r['step']) * US
    word = 'w' in r['files']                                                 # lab3.write FIELDS: WORD codes hold w, NUMBER codes v
    rows = list(coins) + (['MARKET'] if 'MARKET' in r.get('coins_with_rows', []) and 'MARKET' not in coins else [])
    u = C.grid(D, grid) - C.day0_us(D)                                       # the grid times inside the day, us
    exact = (u % cs) == 0
    col = np.where(exact, u // cs, 0)
    R, P = len(rows), len(u)
    o = rd.read(code, 'o', [D], rows)[0][:, col]
    has = (o == 0) & exact[None, :]
    e = rd.read(code, 'e', [D], rows)[0][:, col]
    texts = rd.reasons(code, D)
    split = [split_reason(t) for t in texts] + [('', 0)] * (256 - len(texts))   # 255 (ABSENT) never at a point it has
    er = np.array([s[0] for s in split], dtype=object); sb = np.array([s[1] for s in split], np.int8)
    ept = er[e]; stale = np.where(has, sb[e], 0).astype(np.int8)
    reasons = sorted(set(x for x in ept[has].tolist() if x))
    lut = {w: i + 1 for i, w in enumerate(reasons)}
    emp = np.zeros((R, P), np.int8)
    if reasons:
        hi = np.nonzero(has)
        emp[hi] = np.array([lut.get(x, 0) for x in ept[hi].tolist()], np.int8)
    val = np.full((R, P), np.nan)
    out = dict(empty=emp, reasons=reasons, stale=stale, has=has, rows=rows, tie=np.zeros((R, P), bool))
    if word:
        w = rd.read(code, 'w', [D], rows)[0][:, col]
        wl = np.array(list(rd.words(code, D)) + [''], dtype=object)
        held = has & (w >= 0)
        if held.any():                                                       # r4: as the file, only with a word on the grid
            out['value_txt'] = np.where(held, wl[np.where(w >= 0, w, len(wl) - 1)], '').astype(object)
    else:
        v = rd.read(code, 'v', [D], rows)[0][:, col]
        val[has] = v[has]
    out['value'] = val
    ka = np.full((R, P), -1, np.int64)
    if 'k' in r['files']:
        k = rd.read(code, 'k', [D], rows)[0][:, col]
        ka[has] = k[has]
    else:
        t = np.broadcast_to(C.grid(D, grid), (R, P))
        ka[has] = t[has]
    out['known_at'] = ka
    return out


def days_grid(rd, D, group, names, coins, grid='minute', kind='B'):
    """{name: grid dict} as addon_inputs_v1.year_grid (kind 'B') or x1_grid (kind 'X1'), read through lab3.days"""
    out = {}
    for s in names:
        code = code_of(group, s, kind)
        try:
            out[s] = _one(rd, D, code, coins, grid, prefix=code[:-(len(s) + 1)])
        except _refusals() as e:
            raise I.InputRefused('%s %s: %s: %s (lab_days %s)' % (D, code, type(e).__name__, e, rd.root)) from e
    return out


def days_hist(rd, D, group, names, coins, ndays=1, grid='minute', kind='B', built_from=None):
    """as addon_inputs_v1._hist: days D-ndays .. D-1; a day with no part holding the code is a missing day (day_ok False) when it is
    before built_from (or built_from is None), else refused by name as a gap (r6); any other refusal is refused by name"""
    DY = _DY()
    days = [I.day_shift(D, -k) for k in range(ndays, 0, -1)]
    per, ok = [], []
    for d in days:
        try:
            per.append(days_grid(rd, d, group, names, coins, grid, kind)); ok.append(True)
        except I.InputRefused as e:
            if isinstance(e.__cause__, DY.NotBuilt) and (built_from is None or d < str(built_from)):
                per.append(None); ok.append(False)
            elif isinstance(e.__cause__, DY.NotBuilt):
                raise I.InputRefused('%s %s history of %s: day %s is on or after %s and lab_days %s holds no part of it: a gap, refused '
                                     '(build it first), never a missing day' % (D, group, kind, d, built_from, rd.root)) from e
            else:
                raise
    out = {}
    for s in names:
        rows = list(coins)
        for g in per:
            if g is not None and 'MARKET' in g[s]['rows'] and 'MARKET' not in rows:
                rows.append('MARKET')
        R, P = len(rows), C.POINTS[grid]
        o = dict(value=np.full((ndays, R, P), np.nan), empty=np.zeros((ndays, R, P), np.int8), stale=np.zeros((ndays, R, P), np.int8),
                 known_at=np.full((ndays, R, P), -1, np.int64), has=np.zeros((ndays, R, P), bool), rows=rows, days=days, day_ok=np.array(ok))
        reasons = sorted(set(w for g in per if g is not None for w in g[s]['reasons']))
        o['reasons'] = reasons
        for k, g in enumerate(per):
            if g is None:
                continue
            gs = g[s]
            idx = [rows.index(r) for r in gs['rows']]
            o['value'][k, idx] = gs['value']; o['stale'][k, idx] = gs['stale']; o['known_at'][k, idx] = gs['known_at']
            o['has'][k, idx] = gs['has']
            remap = np.array([0] + [reasons.index(w) + 1 for w in gs['reasons']], np.int8)
            o['empty'][k, idx] = remap[gs['empty']]
        out[s] = o
    return out


def no_prev_codes(rd, D, codes):
    """the codes among codes whose reading on D is no_prev (lab3 FIRST_DAYS: 00:00 to 00:59 blank, the named limit 2); a code no part
    holds that day is left out (days_grid refuses or empties it as above)"""
    D = str(D); out = []
    for pt in rd.parts(D):
        r = rd.index(D, pt)['readings']
        out += [c for c in codes if c in r and r[c].get('no_prev')]
    return sorted(set(out))


def late_rows(cols):
    """{name: rows whose known_at_us > as_of_us} of a file's columns (a dict of lists or arrays: name, as_of_us, known_at_us): the rows a
    lab3 cell cannot show at their own time (the named limit)"""
    a = np.asarray(cols['as_of_us'], np.int64); k = np.asarray(cols['known_at_us'], np.int64)
    nm = np.asarray(cols['name'], dtype=object)
    late = k > a
    out = {}
    for n in nm[late].tolist():
        out[n] = out.get(n, 0) + 1
    return out
