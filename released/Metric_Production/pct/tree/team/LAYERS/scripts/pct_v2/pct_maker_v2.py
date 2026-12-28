"""pct_maker_v2.py (LAYERS, 21 Oct 2026; LAB1 19:21:01Z (4b), EDGE2 asleep) = team/PCTMAKER/code/pct_maker.py b49acc2ef2e056e4 with ONE change,
THE SPLIT BASE DAY: a B group G's codes on day d are read from lab3.parts.part_of('G.x', d, root) (BASE, or BASE.<G> on a split day:
the one route, as addon_day_v2) in summary, pct24_rows and pct24_range, and that part is named as the input (d/BASE.<G>), never d/BASE.
pct_inputs is loaded from team/PCTMAKER/code (its home). A day with no split is read as before (the same part BASE). v1's header follows.
pct_maker.py (EDGE2, kanban 6.19, PLAN_6_19_V1 fe43bfc8): the PART PCT of day D made from lab_days. THE RULE IS IMPORTED, NEVER
RE-MADE: EDGE1's levels_bin_v2.summarize_fast (a producer-day's summary) and levels_x1_v1.rows_for_x1 (levels_bin_v4.rows_for: the
24-band cuts of every name, owner, window, side), the same calls levels_x1_v1's worker makes. New here, only this:
  - the rows come from lab_days (pct_inputs.rows_from_days; R1 closed: EDGE1 J26989, 0 late of 217,332,000 X1 rows);
  - the purpose is fixed in code: 'build' (ARCH 14.4; never an argument);
  - the table is written through lab3.tb (TABLE kind, part PCT, table 'PCTX'), inputs = every (day, part) read: D-W .. D-1 and D
    (D's part gives the keys only, as the worker's sD: which names and owners; its values never enter, test T4).
A day whose part X1.<G> is not built is absent from the sums: the rule then writes NOT_FILLED for the windows it reaches (T4b)."""
import datetime, importlib.util, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PCT_HOME = os.environ.get('PCT_HOME') or os.path.normpath(os.path.join(HERE, '..', '..', '..', 'PCTMAKER', 'code'))   # v2: pct_inputs' home
PURPOSE = 'build'
TABLE = 'PCTX'


def _load(path, name):
    if name in sys.modules:
        return sys.modules[name]
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp)
    sys.modules[name] = m; sp.loader.exec_module(m); return m


PIN = _load(os.path.join(PCT_HOME, 'pct_inputs.py'), 'pct_inputs')   # v2: from its home


_BP = {}


def bpart(rd, G, d):
    """v2: the part holding B group G's codes on day d (lab3.parts.part_of, the one route): BASE, or BASE.<G> on a split day"""
    k = (rd.root, G, int(d))
    if k not in _BP:
        from lab3 import parts as LP
        _BP[k] = LP.part_of('%s.x' % G, int(d), rd.root)
    return _BP[k]


def _lx():
    import levels_x1_v1 as LX
    return LX


def _shift(day, k):
    return int((datetime.datetime.strptime(str(day), '%Y%m%d') + datetime.timedelta(days=k)).strftime('%Y%m%d'))


def summary(rd, G, d, rules, base=False, names=None):
    """one producer-day's summary from lab_days, or None when its part is not built (the worker's 'no SEAL' / 'no MANIFEST').
    X1 (base False): G = the add-on group, part X1.<G>, the rule's table names. B (base True): G = the group (C13), part BASE, the
    codes G.<name> whose name the B rules grade (b_graded; a ROWS or ungraded code is never read), name = the code less 'G.'."""
    import pyarrow as pa
    from lab3 import days as DY
    LX = _lx(); P = G if base else LX.PREFIX + G; part = bpart(rd, G, d) if base else P   # v2: BASE.<G> on a split day
    if not DY.is_part(os.path.join(rd.root, 'day=%d' % int(d)), part):
        return None
    ix = rd.index(str(int(d)), part); coins = ix['coins']
    cols = {c: [] for c in LX.READ_COLS}                              # numpy pieces, no per-row Python (EDGE2 6.19 speed)
    if names is None:                                                 # names: a subset (pct_rows by name), else every name
        names = sorted(c[len(P) + 1:] for c in ix['readings'] if c.startswith(P + '.') and c[len(P) + 1:] in b_graded(rules, P)) \
            if base else rules.table_names(G)                         # B: only the names the B rules grade (LAB1 10:14:20Z (b))
    for name in names:
        code = '%s.%s' % (P, name)
        if code not in ix['readings']:
            continue
        r = PIN.rows_from_days_np(rd, code, d, coins)
        if base:
            r['name'] = np.full(len(r['coin']), name, object)            # the code less its group prefix (a name may hold a dot: X.S02)
        for c in cols:
            cols[c].append(r[c])
    if not (cols['name'] and sum(len(x) for x in cols['name'])):
        # no row of these names on d (by name: a MARKET-only name in coin parts): the summary of a name with no rows, as the whole-group
        # path gives it (no (name, owner) key); summarize_fast cannot type an empty frame (J20260594), so it is not called (test T3e)
        return dict(day=str(int(d)), producer=P, edition='l0bin' if base else 'x1', rows={})
    arr = {c: np.concatenate(cols[c]) for c in cols}; del cols
    t = pa.table({c: (pa.array(arr[c], pa.string()) if arr[c].dtype == object else pa.array(arr[c])) for c in LX.READ_COLS}); del arr
    return dict(day=str(int(d)), producer=P, edition='l0bin' if base else 'x1', rows=LX.V2B.summarize_fast(t, P, rules, str(int(d))))


def b_graded(rules, P):
    """the names of B group P the B rules grade: prod_FIFTHS_v11 Rules.lst (producer, name) rows with fifths YES (its prods rule)"""
    return {n for (p, n), r in rules.lst.items() if p == P and r.get('fifths') == 'YES'}


def window_of(G, rules):
    return max([max(rules.windows_of(_lx().PREFIX + G, n)) for n in rules.table_names(G)] or [0])


def pct_rows(rd, G, D, rules, used=None, by_name=True):
    """the rows levels_x1_v1's worker makes for (G, D), from lab_days; used: a list the (day, part) read are added to.
    by_name (EDGE2 6.19 memory): the window's summaries are held for ONE name at a time (levels_bin_v4.rows_for works per
    (name, owner) and asks only that name's presence a day), so the rows are the same (test T3, T3c) at a fraction of the memory"""
    LX = _lx(); P = LX.PREFIX + G
    if not DY_is_part(rd, D, P):
        return []
    back = [_shift(D, -j) for j in range(1, window_of(G, rules) + 1)]   # THE window (D-1 back to D-W): one list, read twice below
    if used is not None:
        used.append((int(D), P))
        used += [(d, P) for d in back if DY_is_part(rd, d, P)]
    groups = [[n] for n in rules.table_names(G)] if by_name else [None]
    rows = []
    for names in groups:
        sD = summary(rd, G, D, rules, names=names)
        sums = {}
        for d in back:
            s = summary(rd, G, d, rules, names=names)
            if s is not None:
                sums[str(d)] = s
        rows += LX.rows_for_x1(P, str(int(D)), sD, sums, rules)
        del sD, sums
    rows.sort(key=lambda r: (r['metric'], r['owner'], r['window'], LX.SIDE_ORDER[r['side']]))
    return rows


def DY_is_part(rd, d, part):
    from lab3 import days as DY
    return DY.is_part(os.path.join(rd.root, 'day=%d' % int(d)), part)


def pct24_rows(rd, P, D, rules, windows=(14, 30), used=None):
    """the rows levels_bin_v4's worker (v3's loop, v4's rows_for) makes for B group P on D, from part BASE"""
    import levels_bin_v4 as L4
    sD = summary(rd, P, D, rules, base=True)
    if sD is None:
        return []
    if used is not None:
        used.append((int(D), bpart(rd, P, D)))   # v2
    sums = {}
    for j in range(1, max(windows) + 1):
        d = _shift(D, -j); s = summary(rd, P, d, rules, base=True)
        if s is not None:
            sums[str(d)] = s
            if used is not None:
                used.append((d, bpart(rd, P, d)))   # v2
    return L4.rows_for(P, str(int(D)), sD, sums, rules, list(windows))


def pct24_range(rd, P, days, rules, windows=(14, 30)):
    """edition 4 (LAB1 11:00:49Z, the owner: no saved copy of values): {D: (rows, used)} for B group P on each day of days, the same rows
    as pct24_rows(D) (edition 2). ONE NAME at a time (rows_for is per (name, owner)); its days D0-W .. Dn read from lab_days ONCE, in date
    order, the window D-1 .. D-W slid over them: only the summaries still inside a coming window are held, only the rows (cuts) kept"""
    import levels_bin_v4 as L4
    W = max(windows); days = sorted({int(d) for d in days})
    span = [_shift(days[0], -k) for k in range(W, 0, -1)]
    d = days[0]
    while d <= days[-1]:
        span.append(d); d = _shift(d, 1)
    bp = {d: bpart(rd, P, d) for d in span}   # v2
    built = {d: DY_is_part(rd, d, bp[d]) for d in span}
    out = {}
    for D in days:
        back = [_shift(D, -j) for j in range(1, W + 1)]
        out[D] = ([], ([(D, bp[D])] + [(x, bp[x]) for x in back if built[x]]) if built[D] else [])   # v2
    for n in sorted(b_graded(rules, P)):
        win = {}
        for d in span:
            s = summary(rd, P, d, rules, base=True, names=[n]) if built[d] else None
            if d in out and s is not None and s['rows']:
                sums = {str(x): win[x] for x in (_shift(d, -j) for j in range(1, W + 1)) if x in win}
                out[d][0].extend(L4.rows_for(P, str(d), s, sums, rules, list(windows)))
            if s is not None:
                win[d] = s
            for x in [x for x in win if x <= _shift(d, -W)]:            # out of every coming window: dropped
                del win[x]
        del win
    return out


def lean(rows):
    """LAB1 LEAN TABLE SPEC (11:15:49Z, 11:17:18Z; the owner 13:14 Berlin): every row kept; only metric, owner, window, side, code, empty,
    n, c_* (what pct_read_v2 cuts_from_row, pct_read_v3 and lab3/bands.py read); an UNSIGNED side row keeps its cuts (option (a),
    EDGE2 11:39Z: every reader grades a signed value by its side row). Same function strips the 181 made days. (LAB3 draft, folded from proposals/p619/slim/pct_lean_v1.py 4aba8f7a)"""
    out = []
    for r in rows:
        o = {c: r[c] for c in ('metric', 'owner', 'window', 'side', 'code', 'empty', 'n') if c in r}
        for c in r:
            if c.startswith('c_'):
                o[c] = r[c]                                           # EDGE2 6.19 (J20260752..755): an UNSIGNED side row KEEPS its cuts
        out.append(o)                                                 # (pooled's copy): lab3/bands.py and pct_read_v2 grade v > 0 by plus,
    return out                                                        # v < 0 by minus, whatever the code; nulls made 7.2M BAND cells wrong


def _table(rows):
    import pyarrow as pa
    LX = _lx()
    rows = sorted(rows, key=lambda r: (r['metric'], r['owner'], r['window'], LX.SIDE_ORDER[r['side']]))
    cols = sorted({k for r in rows for k in r}) or ['metric']
    return pa.table({c: [r.get(c) for r in rows] for c in cols})


class StageMissing(LookupError):
    """a producer's staged PCT24 rows of D are not there: the day's PCT is not written (PARTIAL, named)"""


class StageStale(ValueError):
    """an input part of a staged producer-day changed after staging (LAB3 12:19:49Z): the stage is not used, named; restage it"""


def _shas(root, used):
    from lab3 import days as DY
    return {'%d/%s' % (int(d), p): DY.sha16_file(os.path.join(root, 'day=%d' % int(d), p, 'index.json')) for d, p in used}


def stage_path(stage, D, P):
    return os.path.join(stage, str(int(D)), 'PCT24.%s.arrow' % P)


def stage_group(rd, stage, P, days, rules, windows=(14, 30)):
    """edition 5 (LAB3 12:13:29Z: every producer in one process passed 3800 MB): B group P's PCT24 rows of every day of days (pct24_range,
    each name-day read once), each day's rows (the cuts, no value) and its inputs written to stage_path (Arrow IPC, tmp then os.replace),
    for make_pct_day(b_pre=stage_read(...)) to write PCT of D whole. -> {D: rows written}"""
    import json, pyarrow as pa
    out = {}
    for D, (rows, used) in pct24_range(rd, P, days, rules, windows).items():
        t = pa.Table.from_pylist(rows) if rows else pa.table({})
        t = t.replace_schema_metadata({'used': json.dumps(sorted([int(d), p] for d, p in used)),
                                       'used_sha': json.dumps(_shas(rd.root, used), sort_keys=True)})   # each input's index sha16 now
        f = stage_path(stage, D, P); os.makedirs(os.path.dirname(f), exist_ok=True); tmp = '%s.tmp_%d' % (f, os.getpid())
        with pa.OSFile(tmp, 'wb') as sink, pa.ipc.new_file(sink, t.schema) as w:
            w.write_table(t)
        os.replace(tmp, f); out[D] = len(rows)
    return out


def stage_read(stage, D, prods, root=None):
    """{P: (rows, used)} of D from the stage, as pct24_range gives them; a producer with no file: StageMissing, named; with root (the
    lab_days the PCT is written to; the command always gives it): any input whose index sha16 differs from the one staged: StageStale, named"""
    import json, pyarrow as pa
    out = {}
    for P in sorted(prods):
        f = stage_path(stage, D, P)
        if not os.path.exists(f):
            raise StageMissing('PCT24 rows of %s on %s are not staged (%s): PCT of %s not written' % (P, D, f, D))
        with pa.memory_map(f) as src:
            t = pa.ipc.open_file(src).read_all()
        used = [(int(d), p) for d, p in json.loads(t.schema.metadata[b'used'])]
        if root is not None:
            then = json.loads(t.schema.metadata.get(b'used_sha', b'null'))
            if then is None:
                raise StageStale('%s: staged without its inputs sha16: restage %s on %s' % (f, P, D))
            now = _shas(root, used)
            bad = sorted(k for k in then if then[k] != now.get(k))
            if bad or set(then) != set(now):
                raise StageStale('%s on %s: input changed since staging: %s (was %s, now %s): restage %s' % (P, D, bad[:3], [then[k] for k in bad[:3]], [now.get(k) for k in bad[:3]], P))
        out[P] = (t.to_pylist(), used)
    return out


def make_pct_day(root, D, rules_by_group, b_rules=None, b_prods=(), b_pre=None):
    """PART PCT of D: table PCTX = the add-on rows of every group (as levels_x1_v1.merge_day), table PCT24 = the B groups' rows
    (b_rules: prod_FIFTHS_v11's rules, b_prods: its producers); sorted (metric, owner, window, side); written through lab3.tb"""
    import pyarrow as pa
    from lab3 import days as DY
    from lab3 import tb as TB                                   # its home (6.12c LANDED 08:28:16Z), never the proposal
    rd = DY.Days(root, PURPOSE); used = []; rows = []; brows = []
    for G in sorted(rules_by_group):
        rows += pct_rows(rd, G, D, rules_by_group[G], used)
    for P in sorted(b_prods):
        if b_pre is not None:                                         # edition 4: rows and inputs made for a range (pct24_range)
            r, u = b_pre[P]; brows += r; used += u
        else:
            brows += pct24_rows(rd, P, D, b_rules, used=used)
    tables = {TABLE: _table(lean(rows))}
    if b_prods:
        tables['PCT24'] = _table(lean(brows))
    return TB.write_table_part(root, D, tables, used)
