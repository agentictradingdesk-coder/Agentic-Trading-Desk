"""ll_l4_export.py (Live/live_layer V1.3, LIVE4 V72 1 Nov 2026; why: team/RESEARCH/plans/PLAN_LIVE_TRADING_LAYER_20261101.md; layer L4): THE LIVE EXPORT,
an append-only plain file of every reading with as_of and known_at, readable without this tool's classes.
  Exporter(export_dir)      one writer; never waits for a reader; a failed write is counted, the step goes on
  .mark(engine)             every row the engine holds now counts as written (the start; a WARM start recomputes what came later)
  .sink(fires, metrics)     the rows of Engine._drain (a closed hour is spilled in that same advance, so a cursor would miss them)
  .step(engine, now_us)     new rows of the engine's stores, then one append
  read_rows(path)           the reader's rule: whole lines only, first of each key wins
KEY of a reading: (code, coin, as_of_us, side, setting): A01 and A02 give one row per side and per setting at one moment.
FILES: <export_dir>/day=<D>/export_<HH>.tsv by write time, header line then CONTRACT line once; columns COLS. NaN is written NaN."""
import ll_l4_store_v2 as ST                                         # V1.6: the typed binary of the export
import math, os, time

from ll_l0_base import BIN_US

CONTRACT_VERSION = 1
COLS = ('code', 'coin', 'as_of_us', 'known_at_us', 'value', 'stale', 'side', 'setting')
A1_STEP_US = 5_000_000
IND_STEP_US = 60_000_000
IND_EXPORT = (('NAUTILUS.S01', 0), ('NAUTILUS.S02', 1), ('NAUTILUS.S09', 2))
ROW_KEYS = ('code', 'coin', 'k', 'side', 'v', 'as_of_us', 'known_at_us', 'stale')   # MetricStore's STD: any other number of a row is exported as code.<key>
FIRE_NUMBERS = ('S', 'bar_or_kP', 'forced', 'warm_up', 'episode_id', 'onset_k')


def _txt(v):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return 'NaN'
    return repr(float(v))


def line(code, coin, as_of, known, value, stale, side=0, setting=''):
    return '%s\t%s\t%d\t%d\t%s\t%d\t%d\t%s\n' % (code, coin, as_of, known, _txt(value), 1 if stale else 0, side or 0, setting or '')


def path_of(export_dir, now_us):
    g = time.gmtime(now_us // 1_000_000)
    return os.path.join(export_dir, 'day=%s' % time.strftime('%Y%m%d', g), 'export_%s.tsv' % time.strftime('%H', g))


class Exporter:
    def __init__(self, export_dir):
        self.dir = export_dir; self.lens = {}; self.buf = []; self.clocks = None
        self.n_rows = 0; self.n_failed = 0; self.last_error = None

    # ------------------------------------------------------------------ the cursors
    def _new(self, key, n):
        n0 = self.lens.get(key, 0); self.lens[key] = n
        return range(n0, n)

    def _walk(self, e, emit):
        for d, seg in e.out.px.items():
            for c, x in seg.items():
                for i in self._new(('px', d, c), len(x['j'])):
                    if emit:
                        te = x['j'][i] * BIN_US; kn = x['kn'][i]; st = x['st'][i]
                        self.buf.extend((line('PRICE.px', c, te, kn, x['px'][i], st), line('PRICE.hi', c, te, kn, x['hi'][i], st),
                                         line('PRICE.lo', c, te, kn, x['lo'][i], st), line('PRICE.n', c, te, kn, x['n'][i], st)))
                        if 'tl' in x and x['n'][i] > 0:              # V1.5.1: the bin's last trade time (us), as the sealed PRICE tl
                            self.buf.append(line('PRICE.tl', c, te, kn, x['tl'][i] * 1000, st))
        for d, seg in e.out.a1.items():
            for c, x in seg.items():
                for i in self._new(('a1', d, c), len(x['k'])):
                    if emit:
                        tk = x['k'][i] * A1_STEP_US; kn = x['kn'][i]; st = x['st'][i]
                        self.buf.extend((line('A1.S01', c, tk, kn, x['s01'][i], st), line('A1.S02', c, tk, kn, x['s02'][i], st)))
        for d, seg in e.ind_store.items():
            for c, x in seg.items():
                for i in self._new(('ind', d, c), len(x['P'])):
                    if emit:
                        P = x['P'][i] * IND_STEP_US; kn = x['kn'][i]
                        self.buf.extend(line(code, c, P, kn, x['v%d' % n][i], x['st%d' % n][i]) for code, n in IND_EXPORT)
        for d, names in e.flow_store.items():
            for name, seg in names.items():
                for c, x in seg.items():
                    for i in self._new(('flow', d, name, c), len(x['t'])):
                        if emit:
                            self.buf.append(line(name, c, x['t'][i], x['kn'][i], x['v'][i], x['st'][i]))

    def _prune(self, e):
        """a released day's cursors go with it (the stores free whole days)"""
        days = set(e.out.px) | set(e.out.a1) | set(e.ind_store) | set(e.flow_store)
        for k in [k for k in self.lens if k[1] not in days]:
            del self.lens[k]

    def mark(self, e):
        self._walk(e, False); self.clocks = (e.next_j, e.next_k, e.next_m, e.next_f)

    def sink(self, fires, metrics):
        for r in metrics:
            code, coin, as_of, known, st, side, tag = r.get('code'), r.get('coin'), int(r.get('as_of_us') or 0), int(r.get('known_at_us') or 0), r.get('stale'), r.get('side'), r.get('setting')
            self.buf.append(line(code, coin, as_of, known, r.get('v'), st, side, tag))
            for key, val in r.items():
                if key not in ROW_KEYS and isinstance(val, (int, float)):
                    self.buf.append(line('%s.%s' % (code, key), coin, as_of, known, val, st, side, tag))
        for f in fires:
            code, coin, as_of, known = 'FIRE.%s' % f.get('alarm'), f.get('coin'), int(f['as_of_us']), int(f.get('compute_us') or f['as_of_us'])
            st, side, tag = f.get('stale'), f.get('side'), f.get('setting')
            self.buf.append(line(code, coin, as_of, known, side, st, side, tag))
            for key in FIRE_NUMBERS:
                if f.get(key) is not None:
                    self.buf.append(line('%s.%s' % (code, key), coin, as_of, known, f[key], st, side, tag))

    def step(self, e, now_us):
        clocks = (e.next_j, e.next_k, e.next_m, e.next_f)
        if clocks != self.clocks:                      # no store moved, nothing to look at: most steps of the 250 ms loop
            self.clocks = clocks
            self._walk(e, True); self._prune(e)
        if self.buf:
            self._write(now_us)

    def _write(self, now_us):
        p = path_of(self.dir, now_us)
        try:
            new = not os.path.exists(p)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            if ST.TEXT:                                    # V1.6: the text file while LL_TEXT is not 0 (the dual-write proof), then binary only
                with open(p, 'a', encoding='ascii') as f:
                    if new:
                        f.write('\t'.join(COLS) + '\n' + '#contract_version\t%d\n' % CONTRACT_VERSION)
                    f.write(''.join(self.buf))
            ST.append(p, [ln.rstrip('\n') for ln in self.buf])   # V1.6: the typed binary (ll_l4_store_v2: Arrow hour part, sealed parquet, sidecar)
            self.n_rows += len(self.buf); self.buf = []
        except (OSError, ValueError) as x:             # the step never stops for the export; the rows stay for the next try
            self.n_failed += 1; self.last_error = repr(x)


def read_rows(path, seen=None):
    """the reader's rule: whole lines only, skip the header and contract lines, first of each key wins"""
    seen = set() if seen is None else seen; out = []
    with open(path, encoding='ascii') as f:
        text = f.read()
    for ln in text[:text.rfind('\n') + 1].splitlines():
        if ln.startswith(('code\t', '#')):
            continue
        c = ln.split('\t'); k = (c[0], c[1], int(c[2]), int(c[6]), c[7])
        if k in seen:
            continue
        seen.add(k)
        out.append(dict(code=c[0], coin=c[1], as_of_us=int(c[2]), known_at_us=int(c[3]), value=float(c[4]), stale=c[5] == '1', side=int(c[6]), setting=c[7]))
    return out
