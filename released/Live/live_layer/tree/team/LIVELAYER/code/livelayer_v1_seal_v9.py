"""livelayer_v1_seal_v9.py (BUILD1, 23 Oct 2026) = livelayer_v1_seal_v8.py 50af7546 with ONE addition, for engine v14's indicators block:
  IND_LIVE     CLOCK  lab3.write.write_part, codes NAUTILUS.S01, S02, S09 at 60 s: one row per coin and minute end of day D (00:00 to
                      23:59, the producer's day_of), as used (value, the producer's empty reason, its stale; known_at = the compute time)
written only when the engine holds indicator rows of D (engine.ind_store); its seal text then names the block (ind rule, producer sha16),
so an engine without the block seals every part exactly as seal v8 (the seal text unchanged). v8 text follows.
livelayer_v1_seal_v8.py (BUILD1, 22 Oct 2026) = livelayer_v1_seal_v7.py 7fe391b3 with ONE change, MEMORY of METRICS_LIVE (daycross v5: the shadow's
seal child peaked at 1,737 MB footprint, LAB1 ceiling 1,500; a day holds about 6.75 M alarm metric rows, v7 kept each as 8 Python list
items per code): the module's metric rows are read once (the store's generator, hour by hour) into TYPED arrays per (code, coin): as_of,
known_at (int64), value bits (uint64), value kind and stale (int8); lab3.write gets them through LazyRows, one coin's row lists made when it
asks. Rows, order and values are v7's: E23 every part's sha16 equal to seal v7 (and v6) on an engine with alarms_v4's metrics. v7 text follows.
livelayer_v1_seal_v7.py (BUILD1, 22 Oct 2026) = livelayer_v1_seal_v6.py 43003cdd with ONE change, MEMORY (LAB1 16:57:11Z (b): the seal child under
1.5 GB; J477009's two-day seal peaked 3,898 MB building every coin's rows as Python lists at once): PRICE is built coin by coin straight into
numpy arrays from the output store's own columns; A1's rows are handed to lab3.write as a mapping that builds ONE coin's row lists when
write_part asks for that coin (code_arrays reads coin after coin) and drops them after. The rows, their order and every value are v6's:
E21 proves every part's sha16 equal to seal v6 on the same engine. v6 text follows.
livelayer_v1_seal_v6.py (BUILD1, 22 Oct 2026) = livelayer_v1_seal_v5.py e58f4af5 with ONE change (engine v8): when the engine's cfg names
replay_end_us (a replay that stops early, e.g. replay_day v5 at D+1 00:00:06 for D+1's first cells, LAB1 15:30:27Z (a)), the seal carries
it as end_us, so a part of a day sealed before its end says where it stops; absent otherwise (the seal text is v5's). v5 text follows.
livelayer_v1_seal_v5.py (BUILD1, 22 Oct 2026) = livelayer_v1_seal_v4.py 77a9a594 with TWO changes (LAB1 ruling 14:25:07Z, engine v7): a raw-trade
hole found after its PRICE bin was used enters LATE as LATE.PRICE.* rows with no value and reason FEED_HOLE (the bin as used never
changes); METRICS_LIVE carries LIVE.C0_FIRE_INPUT_HOLED per coin (engine.fires_holed). Catalog v3. v4 text follows.
livelayer_v1_seal_v4.py (BUILD1, 22 Oct 2026) = livelayer_v1_seal_v3.py d76e57d9 with ONE change: the A1 roster file(s) read (name and
sha16) go into the sources, and the roster mode into the seal (LAB1 13:46:26Z); a1_v3. v3 text follows.
livelayer_v1_seal_v3.py (BUILD1, 22 Oct 2026) = livelayer_v1_seal_v2.py 0ece3d88 with ONE change: the code files named in the sources
are the engine's own (engine module CODE_FILES), so engine v3 + alarms_v2 are pinned, never v2's list. v2 text follows.
livelayer_v1_seal_v2.py (BUILD1, 22 Oct 2026) = livelayer_v1_seal.py 731ac64c with ONE change, for engine v2: an A1 row carries the
producer's empty_reason (None value) and the CARD's stale (rule 16, reasons TRADES_HOLE/THIN_FEED) in the lab3 stale bit, as lab_days
holds them; the feed's STALE stays in METRICS_LIVE (LIVE.STEP.A1). v1's text follows.
livelayer_v1_seal.py (BUILD1, 22 Oct 2026; ARCH_LIVE_LAYER_V3 716edd7f s3.8 DAY END, s1 'sealed values ... by lab3.write').
Seals one day of a live engine into a lab3 root (the real one: ${HOME_DIR}/volat_store/lab_days_live), ONLY through the lab's writers:
  PRICE        BIN    lab3.bins.write_bins: the AS USED bins with te in (D 00:00, D+1 00:00] (as make_price_past_v1's day D)
  A1           CLOCK  lab3.write.write_part, codes A1.S01/A1.S02 at 5 s: one row per step as used (as_of t_k, known_at = the compute time,
                      LAB1 ruling Q2 12:25:02Z), D's rows plus D-1's last hour (C1 reads it for 00:00 to 00:59)
  LATE         ROWS   write_part: every correction after use (LATE.*), a dropped one as an empty row 'BEYOND_KEEP'
  METRICS_LIVE ROWS   write_part: per step and stream (scope market): known_at minus close (LIVE.STEP.*), rows in it (LIVE.NROWS.*)
  ALARM_LIVE   ROWS   write_part: the module's fires (HOOKS_V1 s4): FIRE.<alarm>.<setting>.<field>, as_of = the fire, known_at = write_us
sources = {file: sha16} (the rule and engine files, plus the adapter's input files); seal = the settings as one canonical JSON text.
GENERATED ONCE: a part whose index already holds the same seal and sources is skipped ('UP TO DATE'), never rewritten.
Returns {part: sha16 of its value files} (every file but index.json, which carries built_utc): two equal replays give equal sha16s.
REFUSED: the built store (a root named lab_days); the real root while A1's rule is PROVISIONAL (livelayer_v1_a1.PRODUCER_SHA16 None)."""
import datetime, hashlib, json, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import livelayer_v1_price as PRC       # noqa: E402
import livelayer_v1_a1_v3 as A1B       # noqa: E402
import livelayer_v1_catalog_v3 as CAT  # noqa: E402
from livelayer_v1_out_v2 import REASONS as OUT_REASONS   # noqa: E402

US = 1_000_000
DAY_US = 86_400 * US
HOUR_US = 3600 * US
IND_CODES = ('NAUTILUS.S01', 'NAUTILUS.S02', 'NAUTILUS.S09')
LAB3_DEFAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'LAB3', 'code')
REAL_ROOT = '${HOME_DIR}/volat_store/lab_days_live'
CODE_FILES = ('livelayer_v1_engine_v2.py', 'livelayer_v1_price.py', 'livelayer_v1_a1_v2.py', 'livelayer_v1_seal_v2.py', 'livelayer_v1_catalog_v2.py',
              'livelayer_v1_out.py', 'livelayer_v1_alarms_v1.py')


def lab3(cfg):
    d = cfg.get('lab3') or os.environ.get('LIVELAYER_LAB3') or LAB3_DEFAULT
    if d not in sys.path:
        sys.path.insert(0, d)
    from lab3 import write as W, bins as BN, days as DY
    return W, BN, DY


def day_start_us(day):
    return int(datetime.datetime.strptime(str(day), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US


def day_of(t_us):
    return int(datetime.datetime.fromtimestamp(t_us // US, datetime.timezone.utc).strftime('%Y%m%d'))


def bits(x):
    return struct.unpack('<Q', struct.pack('<d', float(x)))[0]


def part_sha16(dirpath):
    """sha16 over the part's value files (relative path + content sha256), index.json left out (it carries built_utc)"""
    h = hashlib.sha256()
    for dp, dn, fs in sorted(os.walk(dirpath)):
        dn.sort()
        for f in sorted(fs):
            if f == 'index.json':
                continue
            p = os.path.join(dp, f)
            h.update(os.path.relpath(p, dirpath).encode() + b'\0')
            h.update(hashlib.sha256(open(p, 'rb').read()).digest())
    return h.hexdigest()[:16]


def _rows():
    return {k: [] for k in ('day', 'as_of_us', 'known_at_us', 'value_kind', 'value_bits', 'value_txt', 'empty_reason', 'stale')}


def _add(R, day, as_of, known, v, stale=False, reason='', kind=1):
    R['day'].append(day); R['as_of_us'].append(int(as_of)); R['known_at_us'].append(int(known))
    if v is None:
        R['value_kind'].append(0); R['value_bits'].append(None); R['empty_reason'].append(reason or 'EMPTY')
    else:
        R['value_kind'].append(kind); R['value_bits'].append(bits(v)); R['empty_reason'].append(reason or '')
    R['value_txt'].append(None); R['stale'].append(1 if stale else 0)


def settings(engine):
    c = engine.cfg
    s = dict(version='livelayer_v1', coins=list(engine.coins), w_us=dict(sorted(engine.w.items())), start_us=int(c['start_us']),
             clock=engine.clock, keep_bins=engine.keep, a1_rule=A1B.RULE, a1_producer_sha16=A1B.PRODUCER_SHA16,
             price_rule='px3s_v2.bins_3s_v2 %s' % PRC.PX3S_V2_SHA16,
             a1_roster='coins' if engine.a1.roster.coins_ref is not None else engine.a1.roster.folder)
    if c.get('replay_end_us') is not None:
        s['end_us'] = int(c['replay_end_us'])
    ind = getattr(engine, 'ind', None)
    if ind is not None:                                                    # v9: named only when the block runs (else v8's text)
        s['ind_rule'] = 'livelayer_v1_ind_v2 (prod_NAUTILUS_v4 S01 S02 S09, lean chains)'; s['ind_producer_sha16'] = sys.modules['livelayer_v1_ind_v2'].PRODUCER_SHA16                               # v6: the replay's end, a part of the day's first cells only
    return json.dumps(s, sort_keys=True, separators=(',', ':'))


def sources(engine):
    out = {}
    for f in getattr(engine, 'code_files', CODE_FILES):
        p = os.path.join(HERE, f)
        if os.path.isfile(p):
            out[f] = PRC.sha16_file(p)
    out.update(PRC.pins())
    out.update(engine.cfg.get('sources') or {})
    out.update(engine.a1.roster.seen)
    return dict(sorted(out.items()))


def _up_to_date(dd, part, seal, src):
    p = os.path.join(dd, part, 'index.json')
    if not os.path.isfile(p):
        return False
    ix = json.load(open(p))
    return ix.get('seal') == seal and ix.get('sources') == src


class LazyRows(dict):
    """{coin: rows} for lab3.write: the keys are the coins; a coin's row lists are made by make(coin) when asked (get / []), never held"""

    def __init__(self, coins, make):
        dict.__init__(self, ((c, None) for c in coins)); self.make = make

    def get(self, c, default=None):
        return self.make(c) if dict.__contains__(self, c) else default

    def __getitem__(self, c):
        if not dict.__contains__(self, c):
            raise KeyError(c)
        return self.make(c)

    def values(self):
        return (self.make(c) for c in self)

    def items(self):
        return ((c, self.make(c)) for c in self)


def _px_coin(x, d0, d1):
    """one coin's sealed PRICE bins (te in (d0, d1], as used, kept trades only) as numpy arrays, from its columns x of day D's segment"""
    cols = {f: [] for f in ('te', 'tl', 'px', 'hi', 'lo', 'n', 'buy', 'sell')}
    for i in range(len(x['j'])):
        n = x['n'][i]; te = x['j'][i] * PRC.BIN_US
        if not n or not (d0 < te <= d1):
            continue
        cols['te'].append(x['j'][i] * 3 * US); cols['tl'].append(x['tl'][i] * 1000); cols['px'].append(x['px'][i])
        cols['hi'].append(x['hi'][i]); cols['lo'].append(x['lo'][i]); cols['n'].append(n)
        cols['buy'].append(x['buy'][i]); cols['sell'].append(x['sell'][i])
    if not cols['te']:
        return None
    return {f: _np(f, v) for f, v in cols.items()}


def seal_day(engine, day, root):
    W, BN, DY = lab3(engine.cfg)
    rp = os.path.realpath(root)
    if os.path.basename(rp.rstrip('/')) == 'lab_days':
        raise PermissionError('%s is the BUILT store: the live layer never writes there (V3 L4: lab_days_live)' % root)
    real = os.path.realpath(os.environ.get('LIVELAYER_REAL_ROOT', REAL_ROOT))
    if rp == real and A1B.PRODUCER_SHA16 is None:
        raise PermissionError('A1 rule %s: the real root is refused until LAYERS names the A1 producer (plan Q3)' % A1B.RULE)
    D = int(day); d0 = day_start_us(D); d1 = d0 + DAY_US; P = day_of(d0 - US)
    seal = settings(engine); src = sources(engine)
    dd = os.path.join(root, 'day=%d' % D)
    coins = list(engine.coins)
    cat = catalog(engine)
    out = {}

    def done(part):
        out[part] = part_sha16(os.path.join(dd, part))

    # PRICE (BIN): the bins as used, day D's own (te in (d0, d1])
    pix = os.path.join(dd, 'PRICE', 'index.json')
    if not (_up_to_date(dd, 'A1', seal, src) and os.path.isfile(pix) and json.load(open(pix)).get('sources') == src):
        bins = {}
        o = engine.out
        if d0 in o.px:                                                     # v7: coin by coin, straight to arrays (v6 read iter_px([d0]))
            for c, x in o.px[d0].items():
                a = _px_coin(x, d0, d1)
                if a is not None:
                    bins[c] = a
        BN.write_bins(root, D, coins, bins, sources=src)
    done('PRICE')

    # A1 (CLOCK 5 s): rows as used, D's and D-1's last hour
    if not _up_to_date(dd, 'A1', seal, src):
        o = engine.out

        def a1_rows(code):
            def make(c):                                                   # v7: one coin's rows, made when lab3.write asks for it
                r = _rows(); f = 's01' if code == 'A1.S01' else 's02'
                for dseg in (d0 - DAY_US, d0):                             # v6's order: D-1's segment, then D's (iter_a1 day order)
                    x = o.a1.get(dseg, {}).get(c)
                    if x is None:
                        continue
                    for i in range(len(x['k'])):
                        tk = x['k'][i] * 5 * US
                        if not (d0 - HOUR_US <= tk < d1):
                            continue
                        v = x[f][i]; v = None if v != v else v; why = OUT_REASONS[x['why'][i]]
                        _add(r, D if tk >= d0 else P, tk, x['kn'][i], v, bool(x['cst'][i]), why or '')
                return r
            return LazyRows(coins, make)
        codes = {code: {'step': 5, 'kind': 'NUMBER', 'rows': a1_rows(code)} for code in ('A1.S01', 'A1.S02')}
        W.write_part(root, D, 'A1', codes, coins, catalog=cat, sources=src, seal=seal)
    done('A1')

    # LATE (ROWS)
    if not _up_to_date(dd, 'LATE', seal, src):
        L = {code: {c: _rows() for c in coins} for code in ('LATE.PRICE.PX', 'LATE.PRICE.TL', 'LATE.PRICE.N', 'LATE.A1.S01', 'LATE.A1.S02')}
        for r in engine._late:
            step = PRC.BIN_US if r['code'] == 'PRICE' else 5 * US
            a = r['k'] * step
            if not (d0 <= a < d1) or r['coin'] not in coins:
                continue
            if r['code'] == 'PRICE':
                tl, px, n = r['v'] if r.get('v') is not None else (None, None, None)
                for code, x, kind in (('LATE.PRICE.PX', px, 1), ('LATE.PRICE.TL', tl, 2), ('LATE.PRICE.N', n, 2)):
                    _add(L[code][r['coin']], D, a, r['known_at_us'], x, reason='FEED_HOLE' if r.get('hole') else ('BEYOND_KEEP' if r.get('dropped') else ('EMPTY_BIN' if x is None else '')), kind=kind)
            elif r['code'] == 'A1':                                            # dropped beyond the keep: both codes named
                for code in ('LATE.A1.S01', 'LATE.A1.S02'):
                    _add(L[code][r['coin']], D, a, r['known_at_us'], None, reason='BEYOND_KEEP')
            else:
                _add(L['LATE.' + r['code']][r['coin']], D, a, r['known_at_us'], r['v'], reason=r.get('reason') or '')
        codes = {code: {'step': 'event', 'kind': 'NUMBER', 'rows': L[code]} for code in L}
        W.write_part(root, D, 'LATE', codes, coins, catalog=cat, sources=src, seal=seal)
    done('LATE')

    # METRICS_LIVE (ROWS, scope market)
    if not _up_to_date(dd, 'METRICS_LIVE', seal, src):
        M = {code: {'MARKET': _rows()} for code in ('LIVE.STEP.PRICE', 'LIVE.STEP.A1', 'LIVE.NROWS.PRICE', 'LIVE.NROWS.A1')}
        for s, k, a, cl, kn, st, n in engine.out.iter_ml([d0]):
            if not (d0 <= a < d1):
                continue
            nm = 'PRICE' if s == 'trade' else 'A1'
            _add(M['LIVE.STEP.' + nm]['MARKET'], D, a, kn, kn - cl, st)
            _add(M['LIVE.NROWS.' + nm]['MARKET'], D, a, kn, n, st, kind=2)
        M['LIVE.C0_FIRE_INPUT_HOLED'] = {c: _rows() for c in coins}
        for c, f_as_of, te, kn in getattr(engine, 'fires_holed', []):
            if d0 <= f_as_of < d1 and c in coins:
                _add(M['LIVE.C0_FIRE_INPUT_HOLED'][c], D, f_as_of, kn, te, kind=2)
        mc = {code: scope for code, scope, unit, meaning in metric_rows(engine)}
        from array import array
        T = {}                                                              # v8: (code, who) -> typed columns, never Python row lists
        src_rows = engine.mstore.rows(set(range(d0 // 3_600_000_000, d1 // 3_600_000_000))) if getattr(engine.alarms, 'drain', None) \
            else engine.alarms.metrics()
        for r in src_rows:
            if 'as_of_us' not in r or not (d0 <= r['as_of_us'] < d1):
                continue
            for code, v in metric_values(r):
                if code in mc and (r['coin'] in coins or mc[code] == 'market'):
                    who = 'MARKET' if mc[code] == 'market' else r['coin']
                    t = T.get((code, who))
                    if t is None:
                        t = T[(code, who)] = (array('q'), array('q'), array('Q'), array('b'), array('b'))
                    t[0].append(int(r['as_of_us'])); t[1].append(int(r.get('known_at_us', r['as_of_us'])))
                    t[2].append(0 if v is None else bits(v)); t[3].append(0 if v is None else 1); t[4].append(1 if r.get('stale') else 0)
        del src_rows

        def metric_lazy(code, whos):
            def make(who):                                                 # one coin's rows of one code, as v7's _add made them
                r = _rows(); t = T.get((code, who))
                if t is None:
                    return r
                n = len(t[0])
                r['day'] = [D] * n; r['as_of_us'] = list(t[0]); r['known_at_us'] = list(t[1]); r['value_txt'] = [None] * n
                r['value_kind'] = list(t[3]); r['value_bits'] = [b if k else None for b, k in zip(t[2], t[3])]
                r['empty_reason'] = ['' if k else 'EMPTY' for k in t[3]]; r['stale'] = list(t[4])
                return r
            return LazyRows(whos, make)
        for code, scope in mc.items():
            M[code] = metric_lazy(code, ['MARKET'] if scope == 'market' else coins)
        codes = {code: {'step': 'event', 'kind': 'NUMBER', 'rows': M[code]} for code in M}
        W.write_part(root, D, 'METRICS_LIVE', codes, coins + ['MARKET'], catalog=cat, sources=src, seal=seal)
    done('METRICS_LIVE')

    # ALARM_LIVE (ROWS): the module's fires, one code per alarm, setting and numeric field (HOOKS_V1 s4)
    al = engine.alarms
    if al.settings() and not _up_to_date(dd, 'ALARM_LIVE', seal, src):
        F = {fire_code(a, s, f): {c: _rows() for c in coins} for a, ss in sorted(al.settings().items()) for s in ss for f, u in al.fire_fields()}
        for fr in engine.fires():
            if not (d0 <= fr['as_of_us'] < d1) or fr['coin'] not in coins:
                continue
            for f, u in al.fire_fields():
                x = fr.get(f)
                _add(F[fire_code(fr['alarm'], fr['setting'], f)][fr['coin']], D, fr['as_of_us'], fr.get('write_us', fr['as_of_us']),
                     None if x is None else float(x), reason='' if x is not None else 'NONE')
        codes = {code: {'step': 'event', 'kind': 'NUMBER', 'rows': F[code]} for code in F}
        W.write_part(root, D, 'ALARM_LIVE', codes, coins, catalog=cat, sources=src, seal=seal)
    if al.settings():
        done('ALARM_LIVE')

    # IND_LIVE (CLOCK 60 s): the indicators as used, day D's minute ends (v9)
    seg = (getattr(engine, 'ind_store', None) or {}).get(d0)
    if seg and not _up_to_date(dd, 'IND_LIVE', seal, src):
        reasons = sys.modules[type(engine).__module__].IND_REASONS

        def ind_rows(j):
            def make(c):
                r = _rows(); x = seg.get(c)
                if x is None:
                    return r
                for i in range(len(x['P'])):
                    P = x['P'][i] * 60 * US
                    if not (d0 <= P < d1):
                        continue
                    v = x['v%d' % j][i]
                    _add(r, D, P, x['kn'][i], None if v != v else v, bool(x['st%d' % j][i]), reasons[x['why%d' % j][i]])
                return r
            return LazyRows(coins, make)
        codes = {code: {'step': 60, 'kind': 'NUMBER', 'rows': ind_rows(j)} for j, code in enumerate(IND_CODES)}
        W.write_part(root, D, 'IND_LIVE', codes, coins, catalog=cat, sources=src, seal=seal)
    if seg:
        done('IND_LIVE')
    return out


C0_EXTRAS = ('sigma', 'S_dn', 'R_up', 'R_dn', 'feeds', 'warm')       # V3 s2 METRICS: C0 sigma, S_up (the row's v), S_dn, R_up, R_dn, warm-up


def metric_rows(engine):
    """(code, scope, unit, meaning) of every sealed module metric, generated from the module's metric_codes(): a code whose scope names a
    side is sealed per side (<code>.side+1 / <code>.side-1, the push side as the module writes it); C0's extra fields are codes C0.<field>"""
    out = []
    for code, scope, unit, meaning in engine.alarms.metric_codes():
        if 'side' in scope:
            out += [(code + '.side+1', 'coin', unit, meaning + ' (side +1)'), (code + '.side-1', 'coin', unit, meaning + ' (side -1)')]
        else:
            out.append((code, 'market' if scope == 'market' else 'coin', unit, meaning))
        if code == 'C0':
            out += [('C0.' + x, 'coin', '', 'C0 %s at the feed (V3 s2 METRICS)' % x) for x in C0_EXTRAS]
    return out


def metric_values(r):
    """[(sealed code, value)] of one module metric row"""
    code = r.get('code'); s = r.get('side') or 0
    out = [('%s.side%+d' % (code, s) if s else code, r.get('v'))]
    if code == 'C0':
        out += [('C0.' + x, r.get(x)) for x in C0_EXTRAS if x in r]
    return out


def fire_code(alarm, setting, field):
    return 'FIRE.%s.%s.%s' % (alarm, setting, field)


def alarm_rows(engine):
    """catalog rows of the module's codes, generated from HOOKS_V1's settings() x fire_fields() and metric_codes()"""
    al = engine.alarms; out = []
    for a, ss in sorted(al.settings().items()):
        for s in ss:
            for f, u in al.fire_fields():
                out.append(dict(code=fire_code(a, s, f), store='ROWS', clock='event', exact_k='0', scope='coin', unit=u,
                                meaning='%s fire, setting %s: %s' % (a, s, f)))
    for code, scope, unit, meaning in metric_rows(engine):
        out.append(dict(code=code, store='ROWS', clock='event', exact_k='0', scope=scope, unit=unit, meaning=meaning))
    return out


def catalog(engine):
    """the catalog lab3.write checks the rows against, as lab3.write.load_catalog gives it ({code: kind, clock, exact_k, scope}), made
    from the generated rows (CATALOG_V1 live codes of the engine's blocks + CATALOG_SEAL_V1 bookkeeping codes): never a typed list"""
    out = {}
    for r in CAT.live_rows(engine.blocks()) + CAT.seal_rows() + alarm_rows(engine):
        if r['store'] in ('CLOCK', 'ROWS'):
            out[r['code']] = {'kind': r['store'], 'clock': int(r['clock']) if str(r['clock']).isdigit() else r['clock'],
                              'exact_k': str(r['exact_k']) == '1', 'scope': r['scope']}
    return out


def _np(f, v):
    import numpy as np
    dt = {'te': np.int64, 'tl': np.int64, 'n': np.int32}.get(f, np.float64)
    return np.array(v, dt)
