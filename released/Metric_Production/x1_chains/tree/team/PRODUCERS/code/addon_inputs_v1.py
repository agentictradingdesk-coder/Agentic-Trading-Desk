"""addon_inputs_v1.py (EDGE1, edition 3, 18 Oct 2026; MX4; editions 1 f39e71f0, 2 6e726e6d kept; DRAFT for EDGE2's review; layer 0 only by
the JUDGE). EDITION 3 = REVIEW_LEAD_EDGE2_INPUTS_V1 (ddf7aa09b1529464) IN1 to IN4: IN1 two B rows at one (name, coin, as_of): the LAST in
file order is kept and the grid carries a 'tie' mask (REALCHECK's TIE_IN_OURS; the card decides); IN2 a history file present with a wrong
sha16 is REFUSED (only a missing file is day_ok False); IN3 carry_in(x1_root, group, D_prev) reads D-1's MANIFEST_X1 '# files': refused
when it names a CARRY that is gone or differs, None only when D-1 has no manifest or names no CARRY; IN4 sources_of(packs) gives the raw
files' (name, sha16) for the manifest.
THE INPUTS OF THE ADD-ON PRODUCERS: builds inp (PRODUCER_BUILD_WORKPACKAGE_V1 section 3; the lead's rulings of 20:2xZ) so a producer never
opens a file. Every function reads only what it is asked for; the day job (MX6) calls them inside a runner job.
  roster(D, roster_root)                       -> [(coin, binance symbol)] of the week's ROSTER_<monday>.csv (basic_c7.roster's rule 5 code,
                                                  copied), None when missing (NO_ROSTER); the year root's roster folder (METRIC_AUDIT J16034)
  year_grid(D, group, names, coins, b_root, grid='minute')
                                               -> {Snn: dict(value, empty, reasons, stale, known_at, has, rows[, value_txt])}: B's file read
                                                  by a name filter AFTER its MANIFEST_L0BIN parquet_sha16 is checked (InputRefused otherwise);
                                                  rows = the coins in roster order, then MARKET when the name has MARKET rows; empty is an int8
                                                  code into reasons (1-based; 0 = valued); has False = no row (NO_ROW), empty 0 and value NaN there
  year_hist(D, group, names, coins, b_root, ndays, grid='minute')
                                               -> the same with a leading day axis for D - ndays .. D - 1, plus 'days' and 'day_ok' (the file
                                                  there and its sha16 right); a missing day = has False on all its rows
  x1_grid(D, group, names, coins, x1_root, grid) and x1_hist(...): the same over the add-on's own files (MANIFEST_X1_<D>_<G> checked)
  packs(D, stream, coins, store, packs_dir)    -> {coin: the reader's own pack dict} through the year's reader CLASSES (Reader(coin, store=,
                                                  symbol=, packs=).pack(D)); the packs live in the job's temporary folder (V4 section 6)
  carry_out(x1_root, group, D, arrays)         -> (path, sha16): X1/carry/<GROUP>/<D>.npz (no pickle, uncompressed), temp then os.link
  carry_in(x1_root, group, D_prev)             -> the arrays of D-1's CARRY as D-1's MANIFEST_X1 '# files' names it (bytes, sha16),
                                                  refused when gone or different (V4 section 4, EDGE2 C3, IN3); None when no CARRY is named
  write_stats(x1_root, group, D, table) / read_stats(x1_root, group, D, ndays): X1/stats/<GROUP>/<D>.npz, D's own statistics known at
                                                  24:00 of D; read back for D - ndays .. D - 1 (contract edition 5, NEEDS['stats'])
  write_fit(x1_root, group, D, table, known_at_us) / read_fit(x1_root, group, D): X1/fit/<GROUP>/<D>.npz of {label: array}, known_at
                                                  stamped (before D, else refused), its sha16 for D's manifest and seal. EDITION 1 KEEPS FITS AS
                                                  .npz, not V4 section 5's Parquet in B's schema (a fit is not a grid; the lab reads no fit yet):
                                                  for EDGE2 and the owner to confirm
"""
import datetime as _dt
import hashlib
import importlib
import os

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

import addon_contract_v1 as C

YEAR_ROSTER_ROOT = '${DATA_DRIVE}/judge_scratch/work_ARCH/roots/root_year52/volat-agent/forensics'   # METRIC_AUDIT J16034
B_ROOT = '${HOME_DIR}/volat_store/l0bin_y52'
X1_ROOT = '${HOME_DIR}/volat_store/l0bin_y52_x1'
READERS = {                                    # stream -> (module, class): the year's reader editions (fast ones where tested equal)
    'book_ticker': ('prod_reader_book_ticker_v3', 'BookTickerReader'),
    'trades': ('prod_reader_trades_v2', 'TradesReader'),
    'book_snapshot_25': ('prod_reader_book_snapshot_25_v5', 'BookReader'),   # SPEED edit 2 (19 Oct): v4 + the row rules on level arrays (J18342)
    'liquidations': ('prod_reader_liquidations_v7', 'LiqReader'),
    'derivative_ticker': ('prod_reader_derivative_ticker_v2', 'DerivativeTickerReader'),
    'hl_derivative_ticker': ('prod_reader_hl_derivative_ticker_v3', 'HlDerivativeTickerReader'),
    'agg_trades': ('prod_reader_agg_trades_v3', 'AggTradesReader'),            # MX5, PB4's keys; 19 Oct: edition 2, the E rule (J23886); 20 Oct: edition 3, the roots (P2, PASS EDGE2 07:56:20Z, BED 08:47:20Z)
    'binance_metrics': ('prod_reader_binance_metrics_v1', 'BinanceMetricsReader'),   # MX5
    'deribit_dvol': ('prod_reader_deribit_dvol_v1', 'DvolReader'),             # MX5, PB3's keys (prod_reader_deribit_dvol_v1 363a8362)
    'dvol': ('prod_reader_deribit_dvol_v1', 'DvolReader'),
}


class InputRefused(Exception):
    pass


def sha16(path):
    return C.sha16(path)


def monday(D):
    d = _dt.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - _dt.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, roster_root=YEAR_ROSTER_ROOT):
    """basic_c7.roster (team/RAWCHECK/code/rawcheck/basic_c7.py lines 62 to 69), the same lines: [(coin, binance symbol)] or None"""
    import csv
    p = os.path.join(roster_root, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]


def day_shift(D, k):
    d = _dt.date(int(D[:4]), int(D[4:6]), int(D[6:])) + _dt.timedelta(days=k)
    return d.strftime('%Y%m%d')


_MAN = {}


def _manifest_sha(day_dir, group, kind):
    """the parquet_sha16 a day's manifest names for a group: MANIFEST_L0BIN.tsv (B) or MANIFEST_X1_<D>_<G>.tsv (X1)"""
    if kind == 'B':
        p = os.path.join(day_dir, 'MANIFEST_L0BIN.tsv')
        if p not in _MAN:
            if not os.path.isfile(p):
                return None
            lines = [l for l in open(p).read().splitlines() if l and not l.startswith('#')]
            head = lines[0].split('\t')
            _MAN[p] = {r.split('\t')[head.index('group')]: r.split('\t')[head.index('parquet_sha16')] for r in lines[1:]}
        return _MAN[p].get(group)
    D = os.path.basename(day_dir).split('=')[-1]
    p = os.path.join(day_dir, 'MANIFEST_X1_%s_%s.tsv' % (D, group))
    if not os.path.isfile(p):
        return None
    lines = open(p).read().splitlines()
    return dict(zip(lines[1].split('\t'), lines[2].split('\t'))).get('parquet_sha16')


_CHECKED = {}


def _checked_file(root, D, group, kind):
    day_dir = os.path.join(root, 'day=%s' % D)
    f = os.path.join(day_dir, '%s.parquet' % group)
    if not os.path.isfile(f):
        return None
    want = _manifest_sha(day_dir, group, kind)
    st = os.stat(f)
    key = (f, st.st_size, st.st_mtime)
    if key not in _CHECKED:
        _CHECKED[key] = sha16(f)
    if want is None or _CHECKED[key] != want:
        raise InputRefused('%s: sha16 %s, the manifest names %s' % (f, _CHECKED[key], want))
    return f


def _grid_from_file(f, D, names, coins, grid):
    u = C.grid(D, grid)
    step = C.STEP_US[grid]
    d0 = C.day0_us(D)
    t = pq.read_table(f, columns=['name', 'coin', 'as_of_us', 'value_kind', 'value_f64', 'value_txt', 'known_at_us', 'stale', 'empty_reason'],
                      filters=[('name', 'in', list(names))])
    out = {}
    nd, ni = [], None
    if t.num_rows:
        nm = t.column('name').unify_dictionaries().combine_chunks()
        nd, ni = nm.dictionary.to_pylist(), nm.indices.to_numpy(zero_copy_only=False)
    for s in names:
        ts = t.filter(pa.array(ni == nd.index(s))) if (t.num_rows and s in nd) else t.slice(0, 0)
        cc = ts.column('coin').unify_dictionaries().combine_chunks() if ts.num_rows else None
        labels = cc.dictionary.to_pylist() if ts.num_rows else []
        used = set(labels[i] for i in np.unique(cc.indices.to_numpy(zero_copy_only=False))) if ts.num_rows else set()   # a filter keeps the whole dictionary
        rows = list(coins) + (['MARKET'] if 'MARKET' in used and 'MARKET' not in coins else [])
        pos = {c: i for i, c in enumerate(rows)}
        R, P = len(rows), len(u)
        val = np.full((R, P), np.nan); emp = np.zeros((R, P), np.int8); stale = np.zeros((R, P), np.int8)
        ka = np.full((R, P), -1, np.int64); has = np.zeros((R, P), bool)
        reasons = []
        txt = None
        if ts.num_rows:
            lab_pos = np.array([pos.get(c, -1) for c in labels], np.int64)
            ri = lab_pos[cc.indices.to_numpy(zero_copy_only=False)]
            off = ts.column('as_of_us').to_numpy() - d0
            pj = off // step
            ok = (ri >= 0) & (pj >= 0) & (pj < P) & (off % step == 0)   # only rows ON the asked grid (METRIC_AUDIT2 FIX 22:16:38Z:
            #   a 5 s name read on the minute grid kept the minute's last row, mm:55, in place of the minute end)
            pos = np.flatnonzero(ok)
            ri, pj = ri[ok], pj[ok]
            flat = ri * P + pj
            cnt = np.bincount(flat, minlength=R * P)
            tie = (cnt > 1).reshape(R, P)
            _, first_rev = np.unique(flat[::-1], return_index=True)
            last = len(flat) - 1 - first_rev                       # IN1: the last row in file order at each point
            ri, pj, pos = ri[last], pj[last], pos[last]
            ok = np.zeros(len(ok), bool); ok[pos] = True
            val[ri, pj] = ts.column('value_f64').to_numpy()[pos]
            ka[ri, pj] = ts.column('known_at_us').to_numpy()[pos]
            stale[ri, pj] = ts.column('stale').to_numpy()[pos]
            has[ri, pj] = True
            er = ts.column('empty_reason').unify_dictionaries().combine_chunks()
            ed = er.dictionary.to_pylist()
            eidx = er.indices.to_numpy(zero_copy_only=False)
            reasons = sorted(set(ed[i] for i in np.unique(eidx[ok]) if ed[i]))
            code = np.array([0 if (not w or w not in reasons) else reasons.index(w) + 1 for w in ed], np.int8)
            emp[ri, pj] = code[eidx][pos]
            kinds = ts.column('value_kind').to_numpy()[pos]
            if (kinds == 3).any():
                txt = np.full((R, P), '', dtype=object)
                tv = np.array(ts.column('value_txt').to_pylist(), dtype=object)[pos]
                w = kinds == 3
                txt[ri[w], pj[w]] = tv[w]
        o = dict(value=val, empty=emp, reasons=reasons, stale=stale, known_at=ka, has=has, rows=rows,
                 tie=tie if ts.num_rows else np.zeros((R, P), bool))
        if txt is not None:
            o['value_txt'] = txt
        out[s] = o
    return out


def year_grid(D, group, names, coins, b_root=B_ROOT, grid='minute'):
    f = _checked_file(b_root, D, group, 'B')
    if f is None:
        raise InputRefused('%s %s: no B file' % (D, group))
    return _grid_from_file(f, D, names, coins, grid)


def x1_grid(D, group, names, coins, x1_root=X1_ROOT, grid='minute'):
    f = _checked_file(x1_root, D, group, 'X1')
    if f is None:
        raise InputRefused('%s %s: no X1 file' % (D, group))
    return _grid_from_file(f, D, names, coins, grid)


def _hist(D, group, names, coins, root, ndays, grid, kind):
    days = [day_shift(D, -k) for k in range(ndays, 0, -1)]
    per, ok = [], []
    for d in days:
        f = _checked_file(root, d, group, kind)            # IN2: a present file with a wrong sha16 is refused, not a missing day
        ok.append(f is not None)
        per.append(_grid_from_file(f, d, names, coins, grid) if f else None)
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


def year_hist(D, group, names, coins, b_root=B_ROOT, ndays=1, grid='minute'):
    return _hist(D, group, names, coins, b_root, ndays, grid, 'B')


def x1_hist(D, group, names, coins, x1_root=X1_ROOT, ndays=1, grid='minute'):
    return _hist(D, group, names, coins, x1_root, ndays, grid, 'X1')


MEMORY_OK = {'book_ticker', 'book_snapshot_25'}  # readers whose memory=True gives the same pack without a pack file (book_ticker v3 edit 1, snapshot v2)


def packs(D, stream, coins, store, packs_dir, symbols=None, memory=False):
    """{coin: pack dict} through the year's reader class for the stream (READERS); symbols {coin: binance symbol} from roster();
    memory: no pack file written or read, for the readers in MEMORY_OK (the add-on day job's packs are temporary)"""
    mod, cls = READERS[stream]
    R = getattr(importlib.import_module(mod), cls)
    out = {}
    for c in coins:
        sym = (symbols or {}).get(c)
        kw = dict(symbol=sym, packs=packs_dir)
        if memory and stream in MEMORY_OK:
            kw['memory'] = True
        if store is not None:
            kw['store'] = store                             # None: the reader's own default store (its exact archive path)
        rd = R(c, **kw)
        pk = rd.pack(D)
        if stream == 'liquidations' and hasattr(rd, 'usdc_expected'):
            pk = dict(pk); pk['usdc_expected'] = bool(rd.usdc_expected(D))   # ruling 20:2xZ (1): the reader's own usdc_expected(D)
        if stream == 'book_snapshot_25' and hasattr(rd, 'levels') and pk.get('meta', {}).get('state') == 'ROWS':
            pk = dict(pk); pk.update(rd.levels(D))          # RUN1: the 25 levels [rows x 25] (bid_px, bid_qty, ask_px, ask_qty), kept out of pack()
        out[c] = pk
    return out


def sources_of(packs_by_stream):
    """IN4: [(stream/coin/file, sha16)] of every raw file the packs were built from (each pack's meta['manifest']), for the manifest"""
    out = []
    for stream, per in sorted(packs_by_stream.items()):
        for coin, pk in sorted(per.items()):
            for row in pk.get('meta', {}).get('manifest', []) or []:
                out.append(('%s/%s/%s' % (stream, coin, row[0]), row[2]))
    return out


def _save_npz(path, arrays):
    prob = C.check_carry(arrays)
    if prob:
        raise InputRefused('; '.join(prob))
    if os.path.exists(path):
        raise InputRefused('%s exists: never written over' % path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp_%d.npz' % os.getpid()
    np.savez(tmp, **arrays)
    os.link(tmp, path)
    os.unlink(tmp)
    return path, sha16(path)


def carry_out(x1_root, group, D, arrays):
    return _save_npz(os.path.join(x1_root, 'carry', group, '%s.npz' % D), arrays)


def carry_in(x1_root, group, D_prev, required=False):
    """IN3: the CARRY D-1's MANIFEST_X1 names, checked against its bytes and sha16; None when D-1's manifest names no CARRY, or when
    D-1 has no manifest and required is False; required (EDGE2 ONECMD O1: a group with NEEDS carry, D-1 at or after B's first day): D-1
    without a manifest is refused ('D-1 not built'), never read as a first day"""
    import addon_write_v1 as W
    row, files = W.manifest_of(x1_root, D_prev, group)
    if row is None and required:
        raise InputRefused('%s %s: D-1 not built (no MANIFEST_X1 for %s): refused, not a first day' % (group, day_shift(D_prev, 1), D_prev))
    if row is None or 'carry' not in files:
        return None
    rel, n, want = files['carry']
    p = os.path.join(x1_root, rel)
    if not os.path.isfile(p):
        raise InputRefused('D-1\'s manifest names the CARRY %s, which is not there: refused (not NO_CARRY)' % p)
    got = sha16(p)
    if got != want or os.path.getsize(p) != n:
        raise InputRefused('CARRY %s is %s, D-1\'s manifest names %s (a rerun of phase A?): refused' % (p, got, want))
    with np.load(p, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def write_fit(x1_root, group, D, table, known_at_us):
    """a fit known at or before 00:00 of D (EDGE2 ONECMD O4: a fit made from D-1's stats is known at 00:00 of D, not before)"""
    if not known_at_us <= C.day0_us(D):
        raise InputRefused('fit for %s known at %d, after 00:00 of D: refused (look-ahead)' % (D, known_at_us))
    t = dict(table); t['__known_at_us'] = np.array([known_at_us], np.int64)
    return _save_npz(os.path.join(x1_root, 'fit', group, '%s.npz' % D), t)


def write_stats(x1_root, group, D, table):
    """D's own statistics (the module's stats(), after phase_b): X1/stats/<GROUP>/<D>.npz, known at 24:00 of D (ruling 20:3xZ)"""
    t = dict(table); t['__known_at_us'] = np.array([C.day0_us(day_shift(D, 1))], np.int64)
    return _save_npz(os.path.join(x1_root, 'stats', group, '%s.npz' % D), t)


def read_stats(x1_root, group, D, ndays):
    """{day: dict or None} for D - ndays .. D - 1 (every one known by 24:00 of its day, before D)"""
    out = {}
    for k in range(ndays, 0, -1):
        d = day_shift(D, -k)
        p = os.path.join(x1_root, 'stats', group, '%s.npz' % d)
        if not os.path.isfile(p):
            out[d] = None; continue
        with np.load(p, allow_pickle=False) as z:
            t = {kk: z[kk] for kk in z.files}
        if int(t['__known_at_us'][0]) > C.day0_us(D):
            raise InputRefused('stats %s known after 00:00 of %s: refused' % (p, D))
        out[d] = t
    return out


def read_fit(x1_root, group, D):
    p = os.path.join(x1_root, 'fit', group, '%s.npz' % D)
    if not os.path.isfile(p):
        return None
    with np.load(p, allow_pickle=False) as z:
        t = {k: z[k] for k in z.files}
    if int(t['__known_at_us'][0]) > C.day0_us(D):                         # O4: known at 00:00 of D at the latest
        raise InputRefused('fit %s known after 00:00 of D: refused' % p)
    return t
