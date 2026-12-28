"""ll_l4_bandtable.py (Live/live_layer V1.4, LIVE4_LL 6 Nov 2026; ARCHITECTURE.md V1.4 3.1 V4-R6..R10, 6.4; layer L4): THE LIVE LAYER'S OWN
BAND TABLE. V1_3_6 banded every live value against the research build's PCT24 table (lab_days, built about 11:30Z the next day): OUTSIDE.
TABLE OF DAY T (the bands of day T+1, as the research table of day T): the PCT24 rows of the band codes (A1.S01, A1.S02, B1., B2., B3.)
made by THE RULE CODE, imported, never re-made (ll_l2_pins.load_pct_rule: EDGE1 levels_bin_v4.rows_for, levels_bin_v2.summarize_fast,
prod_FIFTHS_v11.Rules, PCTMAKER pct_inputs.rows_from_days_np, pct_maker.b_graded, lean, _table; band_maker.TableRows) from the live layer's
OWN sealed days T-1..T-30 (and T for the keys, as pct_maker.pct24_rows) in lab_days_live. The one new piece is the input: a code is read
from the own part that holds it (A1: part A1; B1-B3: part FLOW_LIVE) where pct_maker.summary reads part BASE (own_summary).
PER METRIC, OWN OR SEED: a metric's own rows are used when its 14-day window is filled from own days (every day T-1..T-14 holds it);
otherwise its rows are the SEED's (history/PCT24_SEED_<day>.arrow: the research PCT24 rows of the band codes, copied ONCE into the release,
sha16 in HISTORY_MANIFEST.tsv), and a band from them carries the seed's day as its table day (never a seed row passed off as today's).
THE CHILD (V1_3_6's prefetch pattern, livelayer_v1_band_v1.LiveBands.prefetch): OwnBands.prefetch(T) starts `python -B
ll_l4_bandtable.py build <own root> <T> <file> <codes> <seed>` under taskpolicy -b + nice 10 (posix spawn, never a fork of the live
process), never waited on; the child writes the TableRows pickled, whole (tmp + os.replace) with a sidecar <file>.json (own and seed
metrics, days, timings); a later minute's look takes it. A child that fails is started once more, then 'BANDS TABLE FAILED <T>' (events)
and the loaded table stays (V4-R8).
  OwnBands(root, cache, seed, codes)   LiveBands with: table_day(now_day) = the newest own day T < now_day with part A1 (else the seed's
                                       day); load(d) at a start = the newest whole own table file <= d, else the seed (key SEED_KEY, 0:
                                       loaded() 0 = the seed alone); prefetch(T) as above;
                                       band() names the seed's day for a seed metric; events (lines for the shadow's log); info (the table's)
  build(root, T, codes, seed, f)       the child's work; own_rows, merge, own_summary, seed_table, seed_day: its pieces
V1.4.1 (LIVE4_LL 6 Nov 2026; LIVE4 judge: the table rolls from the first night): SEED DAYS. The OWN store the settings name (seed_days;
LIVE4 judge 23:4xZ: never in the release, its manifest history/SEED_DAYS_MANIFEST.tsv is) holds the research built BASE.A1/B1/B2/B3 parts of the 30 days before the install, only the codes the live layer
bands, copied ONCE by bin/seed_days_v1.py (SEED_DAYS_MANIFEST.tsv). The child reads a code's day from the OWN store when an own part
holds rows of that code that day, else from the seed days (own_or_seed); never research at run time; the seed days are never written into
lab_days_live (LAB4's ties read only what live made). The table holds only the codes the live layer computes (live_codes: A1.S01, A1.S02
and the flow producers' own settings, the same SET tables the flow block iterates), so the STATUS seed list names only those.
V1.4.1 after REVIEW_V1_4_R1 (LIVE4_LL 6 Nov 2026): M1/A2 A HOLE NEVER FALLS BACK TO THE OLD SEED TABLE: a metric whose 14-day window is
not filled at T (an own day missing after the seed days, a failed seal) takes its rows from the NEWEST EARLIER TABLE of this cache that
holds it (each table's rows are kept beside it, <file>.arrow, with the data day of every metric in its metadata 'day_of'), carried with
that table's day for it; only a metric no earlier table holds takes the release seed's rows (the seed's day). M2 every table names the
data day of every metric (info 'day_of', 'carried'): oldest_day() / newest_day() over the banded metrics are what STATUS and the alarm
read; band() names the metric's own day. A10 the child is the live kit's SpawnTask (lk_l4_child, vendored, pinned; background, nice 10,
rc file, one retry, hung kill), never a second child pattern; it prints 'BUILT <key>' when its files are whole.
USE (the child): python3 -B ll_l4_bandtable.py build <own root> <T> <out file> <codes, comma> <seed file> [<seed days store>]"""
import datetime, hashlib, json, os, pickle, sys, time

import livelayer_v1_band_v1 as BD
from ll_l2_pins import load_kit, load_pct_rule

OWN_PART = 'A1'                     # a day is sealed for the table when its A1 part exists (written after FLOW_LIVE, BAND_LIVE: V4-R5)
WINDOWS = (14, 30)
FULL_WINDOW = 14                    # a metric is OWN when this window is filled from own days (the band's first window, lab3 p_window)
SEED_KEY = 0                        # the table key of the seed alone (no own table yet): never a day, so the own table of the seed's day is still made


def shift(day, k):
    return int((datetime.datetime.strptime(str(day), '%Y%m%d') + datetime.timedelta(days=k)).strftime('%Y%m%d'))


def seed_table(seed):
    """the seed's rows as a pyarrow table (the research PCT24 rows of the band codes, one day)"""
    import pyarrow as pa
    with pa.memory_map(seed) as src:
        return pa.ipc.open_file(src).read_all()


def seed_day(seed):
    t = seed_table(seed)
    return int((t.schema.metadata or {}).get(b'source_day', b'0'))


def wanted(code, codes):
    return any(code == c or (c.endswith('.') and code.startswith(c)) for c in codes)


A1_CODES = ('A1.S01', 'A1.S02')                                       # the engine bands these two A1 codes (engine_v16 advance)


def live_codes():
    """V1.4.1: the codes the live layer bands: A1.S01, A1.S02 and '<B1|B2|B3>.<setting>' of the flow producers' own SET tables (the
    settings the flow block computes: livelayer_v1_flow_v1.load_producers, pinned); coverage codes are never banded"""
    import livelayer_v1_flow_v1 as FL
    out = set(A1_CODES)
    for g, m in zip(('B1', 'B2', 'B3'), FL.load_producers()):
        out |= {'%s.%s' % (g, s['setting']) for s in m.SET}
    return frozenset(out)


def seed_days_root(seed_days):
    """V1.4.1 (LIVE4 judge 23:4xZ): the seed DAYS store (an OWN store named by the settings, never in the release; its manifest is the
    release's history/SEED_DAYS_MANIFEST.tsv, checked at the start by ll_l1_inputs), or None when none is given or it holds no FORMAT.json"""
    return seed_days if seed_days and os.path.isfile(os.path.join(seed_days, 'FORMAT.json')) else None


def own_or_seed(rd, sd, code, day):
    """V1.4.1: the reader of code's day: the own store when an own part holds rows of code that day, else the seed days when they hold it, else None"""
    if os.path.isdir(os.path.join(rd.root, 'day=%s' % day)) and code in rd.code_parts(day):
        r = rd.index(day, rd.part_of(code, day))['readings'][code]
        if r.get('coins_with_rows'):
            return rd
    if sd is not None and os.path.isdir(os.path.join(sd.root, 'day=%s' % day)) and code in sd.code_parts(day):
        return sd
    return None


def own_summary(R, rd, P, d, rules, name, sd=None, used=None):
    """pct_maker.summary(base=True) for ONE name of group P on day d, the code read from the own part that holds rows of it, else (V1.4.1)
    from the seed days; None: neither holds it. used: a list the (day, 'own' or 'seed') read is added to"""
    import numpy as np
    import pyarrow as pa
    day = str(int(d)); code = '%s.%s' % (P, name)
    src = own_or_seed(rd, sd, code, day)
    if src is None:
        return None
    if used is not None:
        used.append((int(d), 'own' if src is rd else 'seed'))
    rd = src
    pt = rd.part_of(code, day); coins = rd.index(day, pt)['coins']
    r = R.PIN.rows_from_days_np(rd, code, int(d), coins)
    r['name'] = np.full(len(r['coin']), name, object)
    if not len(r['coin']):
        return dict(day=day, producer=P, edition='l0bin', rows={})
    t = pa.table({c: (pa.array(r[c], pa.string()) if r[c].dtype == object else pa.array(r[c])) for c in R.LX.READ_COLS})
    return dict(day=day, producer=P, edition='l0bin', rows=R.LX.V2B.summarize_fast(t, P, rules, day))


def own_rows(root, T, codes, windows=WINDOWS, seed_days=None, used=None):
    """(rows, own metrics) of table day T from the own days (V1.4.1: and the seed days for a day with no own rows of the code): every graded
    name of each band group whose code is wanted and computed live (live_codes)"""
    DY = BD._imports()[0]; R = load_pct_rule()                   # lab3 and LAB3's lab first (pct_rule_v2, fifths_rule_v2 by name)
    rd = DY.Days(root, BD.PURPOSE); rules = R.PF.Rules(); live = live_codes()
    sd = DY.Days(seed_days, BD.PURPOSE) if seed_days else None
    used = [] if used is None else used
    W = max(windows); back = [shift(T, -j) for j in range(1, W + 1)]
    rows, own = [], set()
    for P in sorted({c.split('.')[0] for c in codes}):
        for n in sorted(R.PM.b_graded(rules, P)):
            code = '%s.%s' % (P, n)
            if not wanted(code, codes) or code not in live:
                continue
            sD = own_summary(R, rd, P, T, rules, n, sd, used)
            if sD is None or not sD['rows']:
                continue
            sums = {}
            for d in back:
                s = own_summary(R, rd, P, d, rules, n, sd, used)
                if s is not None:
                    sums[str(d)] = s
            if all(str(d) in sums and any(nm == n for (nm, w) in sums[str(d)]['rows']) for d in back[:FULL_WINDOW]):
                rows += R.L4.rows_for(P, str(int(T)), sD, sums, rules, list(windows)); own.add(code)
    return rows, own


def prev_tables(f, T):
    """V1.4.1 (R1 M1, A2): [(day, rows file)] of the earlier tables of this cache with the same key as f, newest first"""
    d, n = os.path.split(os.path.abspath(f)); pre = n[:-len('%d.pkl' % int(T))]; out = []
    if os.path.isdir(d):
        for x in os.listdir(d):
            if x.startswith(pre) and x.endswith('.pkl.arrow') and x[len(pre):-len('.pkl.arrow')].isdigit():
                k = int(x[len(pre):-len('.pkl.arrow')])
                if k < int(T):
                    out.append((k, os.path.join(d, x)))
    return sorted(out, reverse=True)


def day_of_table(t):
    """{metric: data day} a rows file names in its metadata"""
    return {k: int(v) for k, v in json.loads((t.schema.metadata or {}).get(b'day_of', b'{}')).items()}


def merge(R, rows, own, seed, T=0, prev=()):
    """the table: the own rows (lean) of the own metrics (day T) + (V1.4.1) the rows of the newest earlier table holding each other metric
    (carried, with that table's day for it) + the seed's rows of the rest (the seed's day) -> (TableRows, seed metrics, carried {metric:
    day}, day_of {metric: day}, the merged table)"""
    live = live_codes(); sd = seed_day(seed)
    day_of = {m: int(T) for m in own}; carried = {}; extra = []
    for d, pf in prev:                                                     # newest first: each metric from the newest table holding it
        t = seed_table(pf); dd = day_of_table(t)
        take = {m for m in dd if m in live and m not in day_of}
        if take:
            extra += [r for r in t.to_pylist() if r['metric'] in take]
            for m in take:
                day_of[m] = carried[m] = dd[m]
    keep = [r for r in seed_table(seed).to_pylist() if r['metric'] not in day_of and r['metric'] in live]   # V1.4.1: only live codes
    for r in keep:
        day_of[r['metric']] = sd
    t = R.PM._table(R.PM.lean(rows) + extra + keep)
    return R.BM.TableRows(t), sorted({r['metric'] for r in keep}), carried, day_of, t


def build(root, T, codes, seed, f, seed_days=None):
    """the child's work: table day T, pickled whole into f (tmp + os.replace), its sidecar f.json first; seed_days: the seed DAYS store"""
    t0 = time.time()
    used = []
    rows, own = own_rows(root, int(T), codes, seed_days=seed_days_root(seed_days), used=used); R = load_pct_rule()
    tr, seeded, carried, day_of, t = merge(R, rows, own, seed, int(T), prev_tables(f, int(T)))
    import pyarrow as pa
    t = t.replace_schema_metadata(dict(t.schema.metadata or {}, day_of=json.dumps(day_of, sort_keys=True)))
    with pa.OSFile(f + '.arrow.tmp', 'wb') as sink, pa.ipc.new_file(sink, t.schema) as w:     # V1.4.1: the rows a later table may carry
        w.write_table(t)
    os.replace(f + '.arrow.tmp', f + '.arrow')
    info = dict(table_day=int(T), own=sorted(own), seed=seeded, carried=carried, day_of=day_of, seed_day=seed_day(seed), own_rows=len(rows),
                seconds=round(time.time() - t0, 1),
                days_own=sorted({d for d, k in used if k == 'own'}), days_seed=sorted({d for d, k in used if k == 'seed'}),
                built_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(time.time())), pins=R.pins, root=root, codes=list(codes))
    with open(f + '.json.tmp', 'w') as fh:
        json.dump(info, fh, sort_keys=True)
    os.replace(f + '.json.tmp', f + '.json')
    with open(f + '.tmp', 'wb') as fh:
        pickle.dump(tr, fh, protocol=4); fh.flush(); os.fsync(fh.fileno())
    os.replace(f + '.tmp', f)
    return info


class OwnBands(BD.LiveBands):
    """the live bands on the live layer's own table (V1.4); LiveBands' lookup (p_window, FastBands) unchanged"""

    def __init__(self, root, cache, seed, table='PCT24', codes=None, seed_days=None):
        if not root or not os.path.isdir(root):
            raise FileNotFoundError('own day store %r: no band table without it' % (root,))
        if not seed or not os.path.isfile(seed):
            raise FileNotFoundError('band seed %r: the release history/ seed is required' % (seed,))
        BD.LiveBands.__init__(self, root, table, codes)
        self.cache, self.seed = cache, seed
        self.seed_days = seed_days_root(seed_days)                    # V1.4.1: the OWN store of the seed DAYS (None: the table seed only)
        self.seed_day = seed_day(seed)
        self.tries, self.failed, self.events, self.info = {}, {}, [], {}
        self._own = {}

    def table_day(self, now_day):
        """the newest own day T < now_day whose part A1 is sealed (one listdir of the own store); none in the newest 5: the seed's day"""
        days = sorted(int(n[4:]) for n in os.listdir(self.root) if n.startswith('day=') and n[4:].isdigit() and int(n[4:]) < int(now_day))
        for d in reversed(days[-5:]):
            if self.DY.is_part(os.path.join(self.root, 'day=%d' % d), OWN_PART):
                return d
        return self.seed_day

    def _seed_only(self, d):
        return d == self.seed_day and not self.DY.is_part(os.path.join(self.root, 'day=%d' % d), OWN_PART)

    def _file(self, cache, d):
        k = hashlib.sha256(("%s|%s|%s|%s|v141" % (os.path.abspath(self.root), self.codes, os.path.basename(self.seed), bool(self.seed_days))).encode()).hexdigest()[:8]
        return os.path.join(cache, 'PCT_OWN_%s_%s_%d.pkl' % (k, self.table, d))

    def _take(self, rows, d, info):
        self._b = {d: BD._make_fast(self.LB)(table=rows, none_values=self.none, reason_grades=self.rg)}
        self.info = info; self._own = {d: set(info.get('own') or ())}
        do = info.get('day_of')
        if do is None:                                                    # a table written before V1.4.1: own = its day, the rest the seed's
            do = dict({m: self.seed_day for m in info.get('seed') or ()}, **{m: int(d or self.seed_day) for m in info.get('own') or ()})
        self.day_of = {m: int(x) for m, x in do.items()}
        self.events.append('BANDS TABLE %s in use: own %s; seed %s (seed day %d); carried %s; days oldest %d newest %d' % (
            d or 'seed', ','.join(info.get('own') or ()) or '-', ','.join(sorted({m.split('.')[0] for m in info.get('seed') or ()})) or '-', self.seed_day,
            ','.join('%s@%s' % kv for kv in sorted((info.get('carried') or {}).items())) or '-', self.oldest_day(), self.newest_day()))

    def oldest_day(self):
        """V1.4.1 (R1 M2): the oldest data day any banded metric of the table in use has (0: no table)"""
        return min(getattr(self, 'day_of', {}).values() or [0])

    def newest_day(self):
        return max(getattr(self, 'day_of', {}).values() or [0])

    def metrics_of_day(self, d):
        return sorted(m for m, x in getattr(self, 'day_of', {}).items() if x == int(d))

    def _seed_rows(self):
        import pyarrow as pa
        t = seed_table(self.seed); live = live_codes()                # band_maker.TableRows from LiveBands' own import: the live process never loads the rule chain
        t = t.filter(pa.array([m in live for m in t['metric'].to_pylist()]))   # V1.4.1: only the codes the live layer bands
        ms = sorted(set(t['metric'].to_pylist()))
        return self.BM.TableRows(t), dict(table_day=self.seed_day, own=[], seed=ms, seed_day=self.seed_day, carried={}, day_of={m: self.seed_day for m in ms})

    def load(self, d):
        """a start (before any step): the newest whole own table file <= d, else the seed (never a research table)"""
        best = None
        if self.cache and os.path.isdir(self.cache):
            pre = os.path.basename(self._file(self.cache, 0))[:-len('0.pkl')]
            for n in os.listdir(self.cache):
                if n.startswith(pre) and n.endswith('.pkl') and n[len(pre):-4].isdigit() and int(n[len(pre):-4]) <= int(d):
                    best = max(best or 0, int(n[len(pre):-4]))
        if best is not None:
            f = self._file(self.cache, best)
            try:
                rows = pickle.load(open(f, 'rb')); info = json.load(open(f + '.json'))
                self._take(rows, best, info); return
            except Exception as x:
                self.events.append('BANDS TABLE %d unreadable at the start (%s): the seed' % (best, type(x).__name__))
        rows, info = self._seed_rows()
        self._take(rows, SEED_KEY, info)

    def prefetch(self, d, cache):
        """table day d: taken when its file is whole (True); else its child started once (and once more after a failure), never waited on"""
        if self._seed_only(d):                                        # no own day at all: the seed alone (taken once)
            if self.loaded() != SEED_KEY:
                rows, info = self._seed_rows(); self._take(rows, SEED_KEY, info)
            return True
        f = self._file(cache, d)
        if os.path.exists(f) and os.path.exists(f + '.json'):
            try:
                rows = pickle.load(open(f, 'rb')); info = json.load(open(f + '.json'))
            except Exception:
                return False                                          # not whole yet
            self._take(rows, d, info); return True
        if d in self.failed:
            return False
        key = os.path.basename(f)[:-len('.pkl')]
        t = getattr(self, '_task', None)
        if t is None or t.key != key:                                     # V1.4.1 (R1 A10): the live kit's child, never waited on
            CH = load_kit('lk_l4_child')
            os.makedirs(cache, exist_ok=True)
            cmd = [sys.executable, '-B', os.path.abspath(__file__), 'build', self.root, str(d), f, ','.join(self.codes or ()), self.seed] + ([self.seed_days] if self.seed_days else [])
            t = self._task = CH.SpawnTask(key, cmd, cache, word='BANDS', ok_text='BUILT', tries_max=2, nice=10, background=True,
                                          cwd=os.path.dirname(os.path.abspath(__file__)), log=self.events.append, max_s=1800)
            t.start(); self.tries[d] = t.tries
            self.events.append('BANDS TABLE %d child started: try %d (table %s in use until it is whole)' % (d, t.tries, self.loaded()))
            return False
        st = t.check(); self.tries[d] = t.tries
        if st == 'FAILED' or (st == 'OK' and not (os.path.exists(f) and os.path.exists(f + '.json'))):
            self.failed[d] = st; self._task = None
            self.events.append('BANDS TABLE FAILED %d after %d tries (log %s): table %s stays' % (d, t.tries, t.log, self.loaded()))
        return False

    def band(self, code, coin, value, reason, now_day, table_day=None):   # pyright: ignore[reportIncompatibleMethodOverride] (the same tuple; the day may be the seed's)
        p, d, why = BD.LiveBands.band(self, code, coin, value, reason, now_day, table_day)
        if d is not None:
            d = getattr(self, 'day_of', {}).get(code, self.seed_day)  # V1.4.1 (R1 M2): the metric's own, carried or seed day (V4-R7)
        return p, d, why


if __name__ == '__main__' and len(sys.argv) in (7, 8) and sys.argv[1] == 'build':    # the table child (its folder, code/, is sys.path[0])
    print(json.dumps(build(sys.argv[2], int(sys.argv[3]), [c for c in sys.argv[5].split(',') if c], sys.argv[6], sys.argv[4],
                           sys.argv[7] if len(sys.argv) == 8 else None), sort_keys=True), flush=True)
    print('BUILT %s' % os.path.basename(sys.argv[4])[:-len('.pkl')], flush=True)          # V1.4.1: the kit's ok text (SpawnTask ok_text)
