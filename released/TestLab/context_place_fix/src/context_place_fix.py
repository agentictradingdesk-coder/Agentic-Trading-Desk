"""context_place_fix: the CONTEXT price picture, edition CONTEXT_V0_2, every window ENDING AT minute t (close of t included).

Usage: python -B src/context_place_fix.py <COIN>    (COIN one of guard_v9g.COINS)
Copy of context_v0_1.py numbers() price picture with the window ending at minute k instead of k-1 (rulings 2, 3):
points x[k-W], x[k-W+s], ..., x[k]; net = x[k] - x[k-W]. The coin's place takes its range from 3-second prices
(ruling 5): high = max of the minute highs, low = min of the minute lows over minutes k-W .. k, close = last 3-second
price of minute k. Ranks recomputed (frozen at the previous midnight, as V0_1 FR). Every read goes through guard_v9g,
allowed days only; a refused day's minutes carry the paths' last value as V0_1 load() does (ffill), and the
3-second range is NaN there, so a place window reaching into one is NaN (ruling 3 point 5).
Writes numbers/CONTEXT_V0_2/<COIN>/price_picture.parquet, CONTEXT_V0_2/coin=<COIN>/day=<D>/CONTEXT.parquet (the V0_1
lines with the price picture rows rebuilt) and links TABLE/coin=<COIN>/day=<D>/CONTEXT.parquet to them; one receipt row.
Exit 0 done, 2 refused (no or unknown coin), 3 a failed read or write.
"""
import datetime
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from numpy.lib.stride_tricks import sliding_window_view

SRC = Path(__file__).resolve().parent  # src/settings.json placed by the TESTLAB seat (R13; ruling 6)
KEYS = ('guard_dir', 'one_place')  # the guard_v9g folder; the ONE_PLACE root
ONE = ''  # set from settings.json one_place
NUM = ''  # ONE + /numbers
EDITION = 'CONTEXT_V0_2'
OLD = 'CONTEXT_V0_1'
TF = (('1h', 60, 1, 15, 30), ('4h', 240, 5, 60, 30), ('24h', 1440, 15, 240, 30), ('3d', 4320, 60, 720, 90),
      ('7d', 10080, 60, 1440, 90))  # name, minutes, inside step, speed step, rank days (V0_1 TF)
STATS = ('fall', 'rise', 'place', 'newlows', 'newhighs', 'since_low', 'since_high', 'eff')
CHUNK = 20000
BINS = 20  # 3-second bins per minute
DAY = 86400
LAG_CHECK = ('volatility, liquidity, events: V0_1 wmean sums minutes k-W .. k-1 and the events 15-minute total ends at '
             'k-1, so the same one-minute lag is present there by its code; left as V0_1 (ruling 3 point 4), their '
             'lines copied unchanged and still sourced from V0_1')
HOME = Path(__file__).resolve().parent.parent


class Refused(Exception):
    """A coin outside the guard's coins, or no argument: exit 2."""


# ---------------- L3 compute ----------------

def net_at(x: np.ndarray, W: int) -> np.ndarray:
    """x[k] - x[k-W]; NaN for k < W"""
    x = np.asarray(x, float)
    out = np.full(len(x), np.nan)
    if W < len(x):
        out[W:] = x[W:] - x[:-W]
    return out


def path_stats_at(x: np.ndarray, W: int, s: int, rows: np.ndarray) -> dict[str, np.ndarray]:
    """for each k in rows: the window ENDING AT k, points x[k-W], ..., x[k] at step s (oldest first)"""
    x = np.asarray(x, float)
    rows = np.asarray(rows, np.int64)
    npts = W // s + 1
    out = {k: np.full(len(rows), np.nan) for k in STATS}
    back = s * np.arange(npts - 1, -1, -1)
    for a in range(0, len(rows), CHUNK):
        rk = rows[a:a + CHUNK]
        idx = rk[:, None] - back[None, :]
        ok = (idx >= 0).all(1)
        P = x[np.clip(idx, 0, None)]
        good = np.asarray(ok & np.isfinite(P).all(1), bool)
        P = np.where(good[:, None], P, 0.0)
        rmax = np.maximum.accumulate(P, 1)
        rmin = np.minimum.accumulate(P, 1)
        lo, hi, last = P.min(1), P.max(1), P[:, -1]
        span = np.where(hi > lo, hi - lo, 1.0)
        steps = np.abs(np.diff(P, axis=1)).sum(1)
        vals = {'fall': (P - rmax).min(1), 'rise': (P - rmin).max(1),
                'place': np.where(hi > lo, 100 * (last - lo) / span, np.nan),
                'newlows': (P[:, 1:] < rmin[:, :-1]).sum(1), 'newhighs': (P[:, 1:] > rmax[:, :-1]).sum(1),
                'since_low': np.argmin(P[:, ::-1], 1) * s, 'since_high': np.argmax(P[:, ::-1], 1) * s,
                'eff': np.where(steps > 0, np.abs(last - P[:, 0]) / np.where(steps > 0, steps, 1.0), np.nan)}
        for k, v in vals.items():
            v = np.asarray(v, float)
            v[~good] = np.nan
            out[k][a:a + CHUNK] = v
    return out


def roll_max(a: np.ndarray, L: int) -> np.ndarray:
    """max over a[k-L+1 .. k]; NaN when the window is not complete or holds a NaN (van Herk / Gil-Werman blocks)"""
    n = len(a)
    out = np.full(n, np.nan)
    if L > n:
        return out
    m = -(-n // L) * L
    b = np.full(m, -np.inf)
    b[:n] = np.where(np.isfinite(a), a, -np.inf)
    B = b.reshape(-1, L)
    pre = np.maximum.accumulate(B, 1).ravel()
    suf = np.maximum.accumulate(B[:, ::-1], 1)[:, ::-1].ravel()
    k = np.arange(L - 1, n)
    out[L - 1:] = np.maximum(suf[k - L + 1], pre[k])
    bad = np.r_[0, np.cumsum(~np.isfinite(a))]
    out[L - 1:][(bad[k + 1] - bad[k - L + 1]) > 0] = np.nan
    return out


def place_3s(hi: np.ndarray, lo: np.ndarray, cl: np.ndarray, W: int) -> np.ndarray:
    """ruling 5: 100 (close of k - low) / (high - low) over minutes k-W .. k from the 3-second minute highs and lows"""
    H, Lo = roll_max(hi, W + 1), -roll_max(-lo, W + 1)
    ok = np.isfinite(H) & np.isfinite(Lo) & np.isfinite(cl) & (H > Lo)
    return np.where(ok, 100 * (cl - Lo) / np.where(ok, H - Lo, 1.0), np.nan)


def frozen_rank(day_start: dict[int, int], data_days: set[int], x: np.ndarray, win: int,
                days: list[int]) -> np.ndarray:
    """0..100 mid-rank of each minute of a day against the previous win UTC days' minutes, frozen at the previous
    midnight, at least 7 days with data (as V0_1 FR via size_speed_v0_4), on values rounded to 1e-9"""
    x = np.round(np.asarray(x, float), 9)
    out = np.full(len(x), np.nan)
    for dd in days:
        if sum(1 for p in range(dd - win, dd) if p in data_days) < 7:
            continue
        a = day_start.get(dd - win, 0) if dd - win in day_start else max(0, day_start[dd] - win * 1440)
        ref = x[a:day_start[dd]]
        ref = np.sort(ref[np.isfinite(ref)])
        if not len(ref):
            continue
        v = x[day_start[dd]:day_start[dd] + 1440]
        r = 100 * (np.searchsorted(ref, v, 'left') + np.searchsorted(ref, v, 'right')) / (2 * len(ref))
        out[day_start[dd]:day_start[dd] + 1440] = np.where(np.isfinite(v), r, np.nan)
    return out


def ffill(x: np.ndarray) -> np.ndarray:
    idx = np.where(np.isfinite(x), np.arange(len(x)), 0)
    return x[np.maximum.accumulate(idx)]


def residue_path(v: np.ndarray, r: int) -> np.ndarray:
    """V0_1 market path: the running sum along each residue of r, NaN before its first known value"""
    n = len(v)
    m = -(-n // r) * r
    z = np.zeros(m)
    f = np.zeros(m, bool)
    z[:n] = np.where(np.isfinite(v), v, 0.0)
    f[:n] = np.isfinite(v)
    acc = np.cumsum(z.reshape(-1, r), 0).ravel()[:n]
    seen = np.cumsum(f.reshape(-1, r), 0).ravel()[:n] > 0
    return np.where(seen, acc, np.nan)


def running_sum(v: np.ndarray) -> np.ndarray:
    """V0_1 BTC path: cumsum with NaN as 0, NaN before the first known value"""
    out = np.cumsum(np.where(np.isfinite(v), v, 0.0))
    out[np.cumsum(np.isfinite(v)) == 0] = np.nan
    return out


# ---------------- L2 readers ----------------

def read_settings() -> dict[str, str]:
    """src/settings.json, read once: a missing file, key or folder is refused, no default (configuration, ruling 7)"""
    path = SRC / 'settings.json'
    try:
        with path.open() as fh:
            S = json.load(fh)
    except (OSError, ValueError) as exc:
        raise Refused('settings %s: %s' % (path.name, exc)) from exc
    for k in KEYS:
        if not isinstance(S.get(k), str) or not os.path.isdir(S[k]):
            raise Refused('settings key %s missing or not a folder' % k)
    global ONE, NUM
    ONE, NUM = S['one_place'], S['one_place'] + '/numbers'
    return S


def load_guard(guard_dir: str) -> Any:
    if guard_dir not in sys.path:
        sys.path.insert(0, guard_dir)
    import guard_v9g  # pyright: ignore[reportMissingImports]
    return guard_v9g


def d0_of(day: str) -> int:
    return int(np.datetime64(day, 's').astype(np.int64))


class Grid:
    """one coin's continuous minute grid from its first to its last allowed day; refused days stay NaN"""

    def __init__(self, days: list[str]):
        self.days = days
        self.d0 = [d0_of(d) for d in days]
        self.g0 = self.d0[0] + 60
        self.n = (self.d0[-1] + DAY - self.g0) // 60 + 1
        self.t = self.g0 + 60 * np.arange(self.n, dtype=np.int64)
        self.dayno = [d // DAY for d in self.d0]
        self.start = {dn: (dn * DAY + 60 - self.g0) // 60 for dn in range(self.dayno[0], self.dayno[-1] + 1)}
        self.rows = np.concatenate([np.arange(self.start[dn], self.start[dn] + 1440) for dn in self.dayno])

    def put(self, t: np.ndarray, v: np.ndarray, x: np.ndarray) -> None:
        ok = (t % 60 == 0) & (t >= self.g0) & (t <= self.t[-1])
        i = (t[ok] - self.g0) // 60
        x[i[::-1]] = v[ok][::-1]  # the first of duplicated t wins


def read_series(guard_v9g: Any, grid: Grid, f: str, coin: str, col: str) -> np.ndarray:
    """one column of one numbers file over every allowed day: the guard reads one coin-day per call (ruling 6 point 3),
    guard_v9g is the module load_guard imported by name (ruling 7 point 1)"""
    x = np.full(grid.n, np.nan)
    for day in grid.days:
        df = guard_v9g.open_numbers(f, coin, day, ['t', col])
        grid.put(np.asarray(df['t'].to_numpy(), np.int64), np.asarray(df[col].to_numpy(), float), x)
    return x


def load_paths(G: Any, grid: Grid, coin: str, names: list[str]) -> dict[str, np.ndarray]:
    """the three V0_1 paths as load() builds them: the coin path forward-filled over minutes with no mid (NaN only
    before the first), the market and BTC paths summed with a missing minute as 0, so a refused day inside a long
    window carries the last value as V0_1 does"""
    mid =read_series(G, grid, '%s/MID_%s.parquet' % (NUM, coin), coin, 'mid')
    lp = 100 * np.log(ffill(mid))
    f2 = '%s/NUM_%s_dim2_coin_vs_market.parquet' % (NUM, coin)
    if os.path.exists(f2):
        m15 = read_series(G, grid, f2, coin, 'market_ex.v15')
    else:
        m15 = read_series(G, grid, '%s/NUM_%s_price_words.parquet' % (NUM, coin), coin, 'market.v15')
    b1 = read_series(G, grid, '%s/NUM_%s_dim3_market.parquet' % (NUM, coin), coin, names[2].lower() + '.v1')
    return {names[0]: lp, names[1]: residue_path(m15, 15), names[2]: running_sum(b1)}


def load_minutes_3s(G: Any, grid: Grid, coin: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """ruling 5: per minute the 3-second high, low and last price, read once per run of consecutive allowed days"""
    hi, lo, cl = (np.full(grid.n, np.nan) for _ in range(3))
    runs: list[list[int]] = []
    for d in grid.d0:
        if runs and d == runs[-1][1] + DAY:
            runs[-1][1] = d
        else:
            runs.append([d, d])
    for a, b in runs:
        _, p = G.prices(coin, a, b + DAY)
        p = np.asarray(p, float)
        m = len(p) // BINS
        Q = sliding_window_view(p[:m * BINS], BINS)[::BINS]  # one row per minute, its 20 bins, the last ends at the minute
        i0 = (a + 60 - grid.g0) // 60
        hi[i0:i0 + m] = np.fmax.reduce(Q, 1)
        lo[i0:i0 + m] = np.fmin.reduce(Q, 1)
        cl[i0:i0 + m] = Q[:, -1]
    return hi, lo, cl


# ---------------- price picture ----------------

def price_picture(grid: Grid, paths: dict[str, np.ndarray], px: tuple[np.ndarray, np.ndarray, np.ndarray],
                  columns: list[str]) -> dict[str, np.ndarray]:
    rows = grid.rows
    data_days = set(grid.dayno)
    D: dict[str, np.ndarray] = {'t': grid.t[rows]}
    coin_path = next(iter(paths))
    for nm, x in paths.items():
        for w, W, s, sp, days in TF:
            s2 = max(s, 15) if nm == 'market' else s
            net = net_at(x, W)
            ch = net - np.r_[np.full(sp, np.nan), net[:-sp]]
            st = path_stats_at(x, W, s2, rows)
            if nm == coin_path:
                st['place'] = place_3s(px[0], px[1], px[2], W)[rows]
            eff = np.full(grid.n, np.nan)
            eff[rows] = st['eff']
            D['%s_%s_net' % (nm, w)] = net[rows]
            D['%s_%s_rank' % (nm, w)] = frozen_rank(grid.start, data_days, np.abs(net), days, grid.dayno)[rows]
            D['%s_%s_change' % (nm, w)] = ch[rows]
            D['%s_%s_crank' % (nm, w)] = frozen_rank(grid.start, data_days, np.abs(ch), days, grid.dayno)[rows]
            D['%s_%s_erank' % (nm, w)] = frozen_rank(grid.start, data_days, eff, days, grid.dayno)[rows]
            for k in STATS:
                D['%s_%s_%s' % (nm, w, k)] = st[k]
    return {c: D[c] for c in columns}


def write_numbers(coin: str, D: dict[str, np.ndarray]) -> str:
    out = '%s/%s/%s' % (NUM, EDITION, coin)
    os.makedirs(out, exist_ok=True)
    f = out + '/price_picture.parquet'
    tb = pa.table({c: pa.array(np.asarray(v, np.int64) if c == 't' else np.asarray(v, np.float64)) for c, v in D.items()})
    pq.write_table(tb, f + '.tmp', row_group_size=1440, compression='zstd')
    os.replace(f + '.tmp', f)
    return f


# ---------------- lines (V0_1 words, unchanged) ----------------

def size_word(r: np.ndarray) -> np.ndarray:
    return np.where(~np.isfinite(r), 'rank not known', np.where(r < 10, 'unusually small', np.where(
        r < 75, 'within usual', np.where(r < 90, 'large', np.where(r < 98, 'very large', 'huge')))))


def ago(m: np.ndarray) -> np.ndarray:
    m = np.asarray(m, float)
    z = np.nan_to_num(m)
    d, h, mi = (z // 1440).astype(int), ((z % 1440) // 60).astype(int), (z % 60).astype(int)
    return np.where(~np.isfinite(m), '?', np.where(m >= 1440, [f'{a}d {b}h' for a, b in zip(d, h, strict=True)], np.where(
        m >= 60, [f'{a}h {b}m' for a, b in zip(h, mi, strict=True)], [f'{c} min' for c in mi])))


def fmt(v: np.ndarray, nd: int = 2) -> np.ndarray:
    return np.where(np.isfinite(v), np.char.mod('%%.%df' % nd, np.nan_to_num(v)), '?')


def pct(x: np.ndarray) -> np.ndarray:
    return (np.exp(x / 100.0) - 1) * 100.0


def cat(*parts: Any) -> np.ndarray:
    out = np.asarray(parts[0]).astype(str)
    for p in parts[1:]:
        out = np.char.add(out, np.asarray(p).astype(str))
    return out


def picture_text(w: str, g: dict[str, np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    """V0_1 lines(): the text and class of one path and window"""
    net, r, ch, cr, ef, er = pct(g['net']), g['rank'], g['change'], g['crank'], g['eff'], g['erank']
    known = np.isfinite(net)
    side = np.where(net > 0, 'up', np.where(net < 0, 'down', 'flat'))
    sw = size_word(r)
    bf = np.where(np.sign(ch) == np.sign(net), 'building', 'fading')
    ins = np.where(~np.isfinite(er), 'inside not ranked', np.where(er >= 75, 'clean', np.where(er < 25, 'choppy', 'usual inside')))
    txt = cat(w + ': ', side, ' ', fmt(net, 2), '%, ', sw, ' (rank ', fmt(r, 0), '); ',
              bf, ' ', fmt(ch, 2), ' points (', size_word(cr), '); ',
              ins, ' (eff ', fmt(ef, 2), ', rank ', fmt(er, 0), '); ',
              'deepest fall ', fmt(pct(g['fall']), 2), '%, highest rise ', fmt(pct(g['rise']), 2), '%; ',
              'now at ', fmt(g['place'], 0), '% of the range; ', fmt(g['newlows'], 0), ' new lows, ',
              fmt(g['newhighs'], 0), ' new highs; ', 'low ', ago(g['since_low']), ' ago, high ', ago(g['since_high']), ' ago')
    txt = np.where(known, txt, w + ': not known (window not complete)')
    return txt, np.where(known, sw, 'not known')


def picture_rows(coin: str, D: dict[str, np.ndarray], sel: np.ndarray, names: list[str],
                 schema: pa.Schema) -> pa.Table:
    t = D['t'][sel]
    n = len(t)
    labels = {names[0]: 'coin price', names[1]: 'market (other coins)'}
    cols: dict[str, list[Any]] = {f.name: [] for f in schema}
    for nm in names:
        for w, *_ in TF:
            g = {k: D['%s_%s_%s' % (nm, w, k)][sel] for k in ('net', 'rank', 'change', 'crank', 'eff', 'erank') + STATS}
            txt, cls = picture_text(w, g)
            val = {'minute_t': t.tolist(), 'part': ['INTO'] * n, 'row_t': t.tolist(), 'tool': ['context'] * n,
                   'dim': ['price picture'] * n, 'edition': [EDITION] * n,
                   'source_file': ['numbers/%s/%s/price_picture.parquet' % (EDITION, coin)] * n, 'column': [nm] * n,
                   'label': [labels.get(nm, nm)] * n, 'window': [w] * n, 'class': cls.tolist(), 'text': txt.tolist(),
                   'offset': [-1] * n, 'availability': ['SHOWN_UNPROVEN'] * n, 'causal': ['UNPROVEN'] * n}
            for c in cols:
                cols[c].extend(val.get(c, [None] * n))
    return pa.table({f.name: pa.array(cols[f.name], type=f.type) for f in schema}, schema=schema)


def write_lines(G: Any, coin: str, D: dict[str, np.ndarray], grid: Grid, names: list[str]) -> list[str]:
    """per allowed day: the V0_1 lines with the price picture rebuilt, edition V0_2; then TABLE linked to them"""
    links = []
    dayno = (D['t'] - 60) // DAY
    for day, dn in zip(grid.days, grid.dayno, strict=True):
        d8 = day.replace('-', '')
        old = '%s/%s/coin=%s/day=%s/CONTEXT.parquet' % (ONE, OLD, coin, d8)
        with pq.ParquetFile(old) as pf:
            schema = pf.schema_arrow
            tb = pf.read(columns=schema.names)
        dims = np.asarray(tb.column('dim').to_numpy(zero_copy_only=False))
        rest = tb.filter(pa.array(dims != 'price picture'))
        k = schema.get_field_index('edition')
        rest = rest.set_column(k, schema.field(k), pa.array([EDITION] * rest.num_rows, type=schema.field(k).type))
        new = pa.concat_tables([picture_rows(coin, D, dayno == dn, names, schema), rest])
        out = '%s/%s/coin=%s/day=%s' % (ONE, EDITION, coin, d8)
        os.makedirs(out, exist_ok=True)
        pq.write_table(new, out + '/CONTEXT.parquet.tmp', compression='zstd')
        os.replace(out + '/CONTEXT.parquet.tmp', out + '/CONTEXT.parquet')
        tab = G.path(coin, day, 'CONTEXT')
        os.makedirs(os.path.dirname(tab), exist_ok=True)
        tmp = tab + '.link.tmp'
        if os.path.lexists(tmp):
            os.remove(tmp)
        os.symlink(out + '/CONTEXT.parquet', tmp)
        os.replace(tmp, tab)
        links.append(d8)
    return links


# ---------------- receipt ----------------

def write_receipt(row: dict[str, Any]) -> None:
    f = HOME / 'receipts' / 'receipts.parquet'
    f.parent.mkdir(exist_ok=True)
    rows: list[dict[str, Any]] = []
    if f.exists():
        with pq.ParquetFile(str(f)) as pf:
            rows = pf.read(columns=pf.schema_arrow.names).to_pylist()
    rows.append(row)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    tb = pa.table({k: pa.array([None if r.get(k) is None else str(r.get(k)) for r in rows], pa.string()) for k in keys})
    pq.write_table(tb, str(f) + '.tmp')
    os.replace(str(f) + '.tmp', f)


def run(G: Any, coin: str) -> dict[str, Any]:
    days = sorted(d for c, d in G.ALLOWED_CD if c == coin)
    grid = Grid(days)
    v01 = '%s/%s/%s/price_picture.parquet' % (NUM, OLD, coin)
    before = os.stat(v01)
    first = G.open_numbers(v01, coin, days[0], None)
    columns = list(map(str, first.columns))
    names = [c[:-len('_1h_net')] for c in columns if c.endswith('_1h_net')]
    paths = load_paths(G, grid, coin, names)
    D = price_picture(grid, paths, load_minutes_3s(G, grid, coin), columns)
    f = write_numbers(coin, D)
    links = write_lines(G, coin, D, grid, names)
    after = os.stat(v01)
    return {'days_written': len(links), 'rows_written': len(D['t']), 'numbers_file': f,
            'table_links': 'TABLE CONTEXT linked to %s for %d days (%s .. %s)' % (EDITION, len(links), links[0], links[-1]),
            'v01_before': '%d %d' % (before.st_size, before.st_mtime_ns),
            'v01_after': '%d %d' % (after.st_size, after.st_mtime_ns),
            'v01_unchanged': (before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns)}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    started = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    clock = time.perf_counter()
    row: dict[str, Any] = {'tool': 'context_place_fix', 'edition': EDITION, 'command': ' '.join(['python', '-B', *sys.argv]),
                           'started_utc': started, 'coin': args[0] if args else '', 'lag_check': LAG_CHECK}
    code = 0
    try:
        if len(args) != 1:
            raise Refused('one argument: the coin')
        G = load_guard(read_settings()['guard_dir'])
        if args[0] not in G.COINS:
            raise Refused('coin not one of guard_v9g.COINS')
        row.update(run(G, args[0]))
        row['result'] = 'done'
    except Refused as exc:
        row.update(result='refused', reason=str(exc), rows_written=0)
        code = 2
    except (OSError, KeyError, ValueError, IndexError, pa.ArrowException) as exc:
        row.update(result='failed', reason='%s: %s' % (type(exc).__name__, exc))
        code = 3
    row['finished_utc'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    row['run_s'] = round(time.perf_counter() - clock, 1)
    write_receipt(row)
    if code:
        sys.stderr.write('REFUSED: %s\n' % row['reason'])
    return code


if __name__ == '__main__':  # pragma: no cover: run as the one command, a child process the line count does not see
    sys.exit(main())
