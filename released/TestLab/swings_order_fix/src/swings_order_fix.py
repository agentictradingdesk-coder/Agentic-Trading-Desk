"""swings_order_fix V0.2: rebuilds the swing points of SWINGS_V0_1 so that start, p1, p2, p3 fall strictly in time, alternate in
kind and are each the extreme minute bar of their own span, and writes the edition SWINGS_V0_2 (numbers, lines, optional link).

Usage: python -B src/swings_order_fix.py --coin COIN [--days YYYYMMDD,...] --out ROOT [--link]
Reads only through guard_v9g (open_numbers, ALLOWED_CD): numbers/SWINGS_V0_1/COIN/SWINGS_NUM.parquet and numbers/MID_COIN.parquet.
Day d0 owns the minutes (d0, d0+86400]. Exit 0 done, 2 refused (bad coin, day not allowed, column missing), 3 a step failed.
"""
import argparse
import datetime
import json
import os
import sys
import time
from typing import Any

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))  # ruling 5 point 1: the guard folder is in settings.json beside the code
OLD = 'SWINGS_V0_1'
NEW = 'SWINGS_V0_2'
FILE = 'SWINGS'
SIZES = (('s', 'small', 0.25), ('m', 'medium', 0.5), ('l', 'large', 1.0))  # ruling 1 point 1
POINTS = ('start', 'p1', 'p2', 'p3')
DIALS = ('dir', 'age', 'size', 'back')
KEEP_LEGS = 8  # legs held when the points are rebuilt; only the newest four points are written
CONTEXT_DAYS = 10  # allowed days before each asked day (ruling 29), read for the points only (no row written)
DAY = 86400
MIN = 60
CAUSE = ('six_layers_v0_1.swings_one, line 108 "q = L - k ... P[k][1][io] = ... TALL[pt[qq]]": p1..p3 are the k-th stored-dial run '
         'before the running one, but a run is cut at every gap or age jump (line 83 brk), so runs of the same direction follow each '
         'other and kinds repeat, and the point minute of line 98-101 is the FIRST bar equal to a price rebuilt from close and back '
         '(line 82), searched up to 3000 minutes back, which can be a bar later than the start or not the extreme of its span')
LINE_COLS = (('minute_t', pa.int64()), ('part', pa.string()), ('row_t', pa.int64()), ('tool', pa.string()), ('dim', pa.string()),
             ('edition', pa.string()), ('source_file', pa.string()), ('column', pa.string()), ('label', pa.string()),
             ('window', pa.string()), ('class', pa.string()), ('text', pa.string()), ('offset', pa.int64()),
             ('availability', pa.string()), ('causal', pa.string()))
ALLOWED: set[int] | None = None  # ruling 27: the coin's allowed day numbers, set by run() before build(); None = not set


class Refused(Exception):
    """an input the tool refuses before any output (exit 2)"""


def load_guard() -> None:
    """puts the guard folder of settings.json (ruling 5 point 1) at the front of sys.path and imports guard_v9g once (ruling 7)"""
    with open(os.path.join(HERE, 'settings.json')) as fh:
        folder = json.load(fh).get('guard', '')
    if not folder or not os.path.isfile(os.path.join(folder, 'guard_v9g.py')):
        raise Refused(f'REFUSED: the guard cannot be loaded from {folder} (settings.json key guard)')
    if folder not in sys.path:
        sys.path.insert(0, folder)
    import guard_v9g  # pyright: ignore[reportMissingImports]  # noqa: F401


def dash(day: str) -> str:
    """YYYYMMDD -> YYYY-MM-DD (the guard's form)"""
    return f'{day[:4]}-{day[4:6]}-{day[6:]}'


def d0_of(day: str) -> int:
    """unix s of 00:00Z of YYYYMMDD"""
    return int(datetime.datetime.strptime(day, '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp())


def plan_days(coin: str, days_arg: str | None) -> tuple[list[str], list[str]]:
    """-> (asked days, context days before them), YYYYMMDD. Refuses an unknown coin or a day not allowed, before any output."""
    import guard_v9g  # pyright: ignore[reportMissingImports]
    if coin not in guard_v9g.COINS:
        raise Refused(f'REFUSED: coin {coin} is not one of the guard coins {sorted(guard_v9g.COINS)}')
    allowed = sorted(d.replace('-', '') for c, d in guard_v9g.ALLOWED_CD if c == coin)
    asked = sorted(set(days_arg.split(','))) if days_arg else allowed
    for d in asked:
        if len(d) != 8 or not d.isdigit() or (coin, dash(d)) not in guard_v9g.ALLOWED_CD:
            raise Refused(f'REFUSED: day {d} of {coin} is not one of the guard allowed coin-days (ALLOWED_CD), no row written')
    # ruling 29 point 1: the first rows of EVERY asked day are placed with the bars of the CONTEXT_DAYS allowed days before it,
    # not only the first asked day (a later asked day had its days before it unread, so its day-start points differed)
    starts = [d0_of(d) for d in asked]
    context = [d for d in allowed if d not in asked and any(s - CONTEXT_DAYS * DAY <= d0_of(d) < s for s in starts)]
    return asked, context


def read_days(path: str, coin: str, days: list[str], cols: list[str] | None) -> dict[str, np.ndarray]:
    """-> {column: array} of the days through guard_v9g.open_numbers, one call per day (ruling 5 point 2), sorted by t; a missing
    column is refused"""
    import guard_v9g  # pyright: ignore[reportMissingImports]
    parts = []
    for d in days:
        try:
            parts.append(guard_v9g.open_numbers(path, coin, dash(d), cols))
        except guard_v9g.NotAllowedDay as e:
            raise Refused(f'REFUSED by the guard: {e}') from None
    names = list(parts[0].columns) if parts else ['t'] + (cols or [])
    for need in ['t'] + (cols or []):
        if need not in names:
            raise Refused(f'REFUSED: column {need} missing in {path}')
    out = {c: np.concatenate([p[c].to_numpy() for p in parts]) if parts else np.zeros(0) for c in names}
    order = np.argsort(out['t'], kind='stable')
    return {c: v[order] for c, v in out.items()}


def legs_of(t: np.ndarray, ok: np.ndarray, d: np.ndarray, age: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """the legs as the stored dials give them -> (leg number per row, -1 where no state; direction per leg; confirming row per leg).
    A run of rows breaks at a gap, an age jump or a change of direction; runs of the same direction in a row are one leg."""
    n = len(t)
    leg = np.full(n, -1, np.int64)
    dirs: list[float] = []
    conf: list[int] = []
    for i in range(n):
        if not ok[i]:
            continue
        cont = i > 0 and ok[i - 1] and t[i] - t[i - 1] == MIN and d[i] == d[i - 1] and age[i] == age[i - 1] + 1
        if cont or (dirs and d[i] == dirs[-1]):
            leg[i] = len(dirs) - 1
            continue
        dirs.append(float(d[i]))
        ct = int(t[i] - MIN * int(age[i]))
        conf.append(int(np.searchsorted(t, ct, 'right')) - 1)
        leg[i] = len(dirs) - 1
    return leg, np.asarray(dirs, float), np.asarray(conf, np.int64)


class Bars:
    """the minute bars as two filled arrays: a missing high is -inf, a missing low +inf, so a missing bar is never an extreme.
    With t (ruling 18): read holds the days read (guard edges (d0, d0+86400]), to tell a minute on a day not allowed.
    Ruling 26 point 2: allowed holds the coin's allowed days (d0 // 86400, from guard_v9g.ALLOWED_CD); when not given, the
    allowed days of the guard coins whose allowed days hold every read day."""

    def __init__(self, hi: np.ndarray, lo: np.ndarray, t: np.ndarray | None = None, allowed: set[int] | None = None):
        self.hi = np.where(np.isfinite(hi), hi, -np.inf)
        self.lo = np.where(np.isfinite(lo), lo, np.inf)
        self.t = None if t is None else np.asarray(t, np.int64)
        self.read = np.zeros(0, np.int64) if self.t is None else np.unique((self.t - 1) // DAY)
        self.allowed = allowed if allowed is not None else guard_allowed({int(x) for x in self.read})

    def unread(self, tm: int) -> bool:
        """rulings 16, 18 and 26: minute tm lies on a day between the first and last read day that is NOT ALLOWED for the coin;
        a day simply not read is never unread"""
        if self.t is None or not len(self.read) or self.allowed is None:
            return False
        day = (tm - 1) // DAY
        return int(self.read[0]) <= day <= int(self.read[-1]) and day not in self.allowed

    def best(self, high: bool, a: int, b: int) -> int:
        """-> row of the highest high (high) or lowest low in rows a..b, first one on a tie; -1 if none is a bar"""
        if b < a:
            return -1
        if high:
            j = a + int(np.argmax(self.hi[a:b + 1]))
            return j if np.isfinite(self.hi[j]) else -1
        j = a + int(np.argmin(self.lo[a:b + 1]))
        return j if np.isfinite(self.lo[j]) else -1

    def px(self, high: bool, j: int) -> float:
        """-> the bar's high or low"""
        return float(self.hi[j] if high else self.lo[j])


def allowed_days(coin: str) -> set[int]:
    """-> the coin's allowed days as d0 // 86400, from guard_v9g.ALLOWED_CD (ruling 26 point 2)"""
    import guard_v9g  # pyright: ignore[reportMissingImports]
    return {d0_of(d.replace('-', '')) // DAY for c, d in guard_v9g.ALLOWED_CD if c == coin}


def guard_allowed(read: set[int]) -> set[int] | None:
    """-> the allowed days of the guard coins whose allowed days hold every read day, when the guard is loaded; else None"""
    g = sys.modules.get('guard_v9g')
    if g is None or not read:
        return None
    out: set[int] = set()
    for coin in {c for c, _ in g.ALLOWED_CD}:
        days = allowed_days(coin)
        if read <= days:
            out |= days
    return out


def better(B: Bars, high: bool, j: int, k: int) -> bool:
    """row j is strictly more extreme than row k"""
    return B.px(high, j) > B.px(high, k) if high else B.px(high, j) < B.px(high, k)


def place(B: Bars, dirs: np.ndarray, conf: np.ndarray, m: int, i: int,
          conf_t: np.ndarray | None = None) -> tuple[list[int], list[bool], int]:
    """first placement of the points of legs m-KEEP_LEGS+1..m at row i: each the extreme of its kind after the point before, up to
    its confirming row (the newest up to i) -> (rows, is-high, lower bound). Ruling 12 point 1: a leg whose span has no bar keeps
    its place with row -1 (not known); every other point stays as placed, nothing is dropped. Ruling 18 (the only change to the
    placement before ruling 15): a point whose own minute is on a refused day, i.e. its leg is confirmed (conf_t) on such a day, is
    not known; every other point is the extreme over the read (allowed) bars of its span, as before."""
    j0 = max(0, m - KEEP_LEGS + 1)
    lb = int(conf[j0 - 1]) if j0 > 0 else -1
    xs: list[int] = []
    ks: list[bool] = []
    cf = legs_conf(conf, m)
    for j in range(j0, m + 1):
        high = bool(dirs[j] < 0)
        prev = floor_of(xs, cf, lb, len(xs))  # ruling 19 point 1: an unknown point still bounds the next span
        end = i if j == m else min(int(conf[j]), i)
        own_unread = conf_t is not None and B.unread(int(conf_t[j]))
        xs.append(-1 if own_unread else B.best(high, prev + 1, end))
        ks.append(high)
    return xs, ks, lb


def legs_conf(conf: np.ndarray, m: int) -> list[int]:
    """-> the confirming row of each leg whose point place() keeps for leg m (legs m-KEEP_LEGS+1..m), one per point"""
    return [int(c) for c in conf[max(0, m - KEEP_LEGS + 1):m + 1]]


def floor_of(xs: list[int], cf: list[int], lb: int, k: int) -> int:
    """ruling 19 point 1: -> the row after which point k's span starts: max(last known row, confirming row of the nearest
    unknown leg before k), or lb when there is no point before k"""
    b = lb
    for q in range(k):
        b = max(b, xs[q] if xs[q] >= 0 else cf[q])
    return b


def ceil_of(xs: list[int], cf: list[int], k: int, i: int) -> int:
    """ruling 19 point 1: -> the row before which point k's span ends: the next point's row when known, the confirming row of
    its leg when not known, i + 1 for the newest point"""
    if k + 1 >= len(xs):
        return i + 1
    return xs[k + 1] if xs[k + 1] >= 0 else cf[k + 1]


def last_known(xs: list[int], lb: int) -> int:
    """-> the newest known row of the points (row >= 0), or lb when none is known"""
    return next((x for x in reversed(xs) if x >= 0), lb)


def repair(B: Bars, xs: list[int], ks: list[bool], lb: int, i: int, cf: list[int] | None = None) -> int:
    """moves each known point to the extreme of its span (between its neighbours; the newest up to row i) until none moves;
    in place. Ruling 12 point 2: a pair whose high is not above its low stays (list_bad counts it), never removed. Ruling 19:
    a neighbour that is not known bounds the span by its leg's confirming row (cf). Ruling 26 point 1: -> the number of known
    neighbouring pairs whose high is not strictly above its low, after the moves."""
    moved = True
    while moved:
        moved = False
        for k in range(len(xs)):
            if xs[k] < 0:
                continue
            if cf is None:
                a = last_known(xs[:k], lb) + 1
                b = next((x for x in xs[k + 1:] if x >= 0), i + 1) - 1
            else:
                a = floor_of(xs, cf, lb, k) + 1
                b = ceil_of(xs, cf, k, i) - 1
            p = B.best(ks[k], a, b)
            if p >= 0 and better(B, ks[k], p, xs[k]):
                xs[k] = p
                moved = True
    bad = 0
    for k in range(len(xs) - 1):
        if xs[k] < 0 or xs[k + 1] < 0 or ks[k] == ks[k + 1]:
            continue
        hi, lo = (k, k + 1) if ks[k] else (k + 1, k)
        bad += int(not B.px(True, xs[hi]) > B.px(False, xs[lo]))
    return bad


class Out:
    """the rebuilt points of one size: price and row of start, p1, p2, p3 and ext per row"""

    def __init__(self, n: int):
        self.px = {p: np.full(n, np.nan) for p in POINTS + ('ext',)}
        self.row = {p: np.full(n, -1, np.int64) for p in POINTS + ('ext',)}

    def put(self, B: Bars, i: int, xs: list[int], ks: list[bool], ext: int) -> None:
        """writes the newest four points and ext at row i"""
        for n_, name in enumerate(POINTS):
            k = len(xs) - 1 - n_
            if k >= 0 and xs[k] >= 0:
                self.px[name][i] = B.px(ks[k], xs[k])
                self.row[name][i] = xs[k]
        if ext >= 0 and ks:
            self.px['ext'][i] = B.px(not ks[-1], ext)
            self.row['ext'][i] = ext


def extreme_points(B: Bars, leg: np.ndarray, dirs: np.ndarray, conf: np.ndarray, conf_t: np.ndarray | None = None) -> Out:
    """the points of every row, using only bars up to that row: rebuilt at each new leg or when the start is beaten, else only the
    running extreme (ext) moves (ruling 18: as before ruling 15)."""
    n = len(leg)
    out = Out(n)
    xs: list[int] = []
    ks: list[bool] = []
    ext = -1
    cur = -2
    lb = -1
    for i in range(n):
        m = int(leg[i])
        if m < 0:
            cur = -2
            continue
        if m != cur or (xs and xs[-1] >= 0 and better(B, ks[-1], i, xs[-1])):
            xs, ks, lb = place(B, dirs, conf, m, i, conf_t)
            repair(B, xs, ks, lb, i, legs_conf(conf, m))
            ext = B.best(not ks[-1], last_known(xs, lb) + 1, i) if xs else -1
            cur = m
        elif xs and B.best(not ks[-1], i, i) == i and \
                (ext < 0 or better(B, not ks[-1], i, ext)):
            ext = i
        out.put(B, i, xs, ks, ext)
    return out


def list_bad(t: np.ndarray, px: dict[str, np.ndarray], tt: dict[str, np.ndarray]) -> np.ndarray:
    """rows whose point list is out of order (ruling 4): a known point time not strictly before the known one after it, the newest
    after the row minute, or kinds not alternating (a high not above a neighbouring low)"""
    bad = np.zeros(len(t), bool)
    last = np.full(len(t), np.iinfo(np.int64).max)
    first = np.full(len(t), -1, np.int64)
    for p in POINTS:
        kn = tt[p] != -1
        bad |= kn & (tt[p] >= last)
        last = np.where(kn, tt[p], last)
        first = np.where((first == -1) & kn, tt[p], first)
    bad |= (first != -1) & (first > t)
    signs = []
    for a, b in zip(POINTS, POINTS[1:], strict=False):
        both = (tt[a] != -1) & (tt[b] != -1)
        s = np.where(both, np.sign(px[b] - px[a]), np.nan)
        bad |= both & (s == 0)
        signs.append(s)
    for s1, s2 in zip(signs, signs[1:], strict=False):
        bad |= np.isfinite(s1) & np.isfinite(s2) & (s1 == s2)
    return bad


def build(cols: dict[str, np.ndarray], allowed: set[int] | None = None) -> dict[str, np.ndarray]:
    """-> the new point columns per size over all rows given; allowed: the coin's allowed days (ruling 26 point 2), else the
    module-level ALLOWED that run() sets (ruling 27), else Bars' own default"""
    t = cols['t'].astype(np.int64)
    B = Bars(cols['high'].astype(float), cols['low'].astype(float), t, allowed if allowed is not None else ALLOWED)
    new: dict[str, np.ndarray] = {}
    for k, _, _ in SIZES:
        d, age = cols[f'dir_{k}'], cols[f'age_{k}']
        ok = np.isfinite(d) & np.isfinite(age) & np.isfinite(cols[f'size_{k}']) & np.isfinite(cols['close'])
        leg, dirs, conf = legs_of(t, ok, d, age)
        rows = np.flatnonzero(leg >= 0)
        first = rows[np.unique(leg[rows], return_index=True)[1]]  # the row that opened each leg (legs_of numbers them 0, 1, ...)
        conf_t = t[first] - MIN * age[first].astype(np.int64)  # the confirming minute of each leg, as legs_of computes it
        out = extreme_points(B, leg, dirs, conf, conf_t)
        for p in POINTS + ('ext',):
            r = out.row[p]
            new[f'{p}_px_{k}'] = out.px[p]
            new[f'{p}_t_{k}'] = np.where(r >= 0, t[np.maximum(r, 0)], -1).astype(np.int64)
    return new


def write_parquet(table: pa.Table, path: str) -> None:
    """writes once through a .tmp file and a rename"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pq.write_table(table, path + '.tmp', compression='zstd')
    os.replace(path + '.tmp', path)


def leg_text(name: str, d: float, age: float, px: dict[str, float], tt: dict[str, int], now: int) -> tuple[str, str]:
    """-> (text, class) of one minute and size"""
    if not np.isfinite(d) or not np.isfinite(age):
        return f'{name} swings: not known (no price bar or no swing size at this minute)', 'not known'
    up = d > 0
    a, b = ('low', 'high') if up else ('high', 'low')
    s = f'{name} swings: {"up" if up else "down"} leg, confirmed {int(age)} min ago'
    if tt['start'] == -1:
        return s + '; where it started is not known', ('up leg' if up else 'down leg')
    s += f'; from the {a} {px["start"]:.10g} ({(now - tt["start"]) // MIN} min ago)'
    if tt['ext'] != -1:
        s += f' to the {b} so far {px["ext"]:.10g} ({(now - tt["ext"]) // MIN} min ago)'
    before = [f'{(b, a)[n % 2]} {px[p]:.10g} ({(now - tt[p]) // MIN} min ago)' for n, p in enumerate(POINTS[1:]) if tt[p] != -1]
    if before:
        s += '; before: ' + ', '.join(before)
    return s, ('up leg' if up else 'down leg')


def lines_of(coin: str, t: np.ndarray, cols: dict[str, np.ndarray], new: dict[str, np.ndarray]) -> pa.Table:
    """the table lines of the rows given: one per minute and size, sorted by minute_t, column, label"""
    rows: list[tuple[int, str, str, str, str]] = []
    for k, name, x in SIZES:
        label = f'{name} swings ({x:g} dial)'
        for i in range(len(t)):
            px = {p: float(new[f'{p}_px_{k}'][i]) for p in POINTS + ('ext',)}
            tt = {p: int(new[f'{p}_t_{k}'][i]) for p in POINTS + ('ext',)}
            txt, cls = leg_text(name, float(cols[f'dir_{k}'][i]), float(cols[f'age_{k}'][i]), px, tt, int(t[i]))
            rows.append((int(t[i]), name, label, cls, txt))
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    n = len(rows)
    mt = [r[0] for r in rows]
    data = {'minute_t': mt, 'part': ['INTO'] * n, 'row_t': mt, 'tool': ['swings'] * n, 'dim': ['swing points'] * n,
            'edition': [NEW] * n, 'source_file': [f'numbers/{NEW}/{coin}/{FILE}_NUM.parquet'] * n, 'column': [r[1] for r in rows],
            'label': [r[2] for r in rows], 'window': ['NOW'] * n, 'class': [r[3] for r in rows], 'text': [r[4] for r in rows],
            'offset': [-1] * n, 'availability': ['SHOWN_UNPROVEN'] * n, 'causal': ['UNPROVEN'] * n}
    return pa.table(data, schema=pa.schema(list(LINE_COLS)))


def write_all(args: argparse.Namespace, asked: list[str], cols: dict[str, np.ndarray], new: dict[str, np.ndarray],
              names: list[str]) -> tuple[str, int, int]:
    """writes the numbers of the asked days, the lines per day and the links -> (numbers path, lines written, links made)"""
    t = cols['t'].astype(np.int64)
    keep = np.zeros(len(t), bool)
    for d in asked:
        keep |= (t > d0_of(d)) & (t <= d0_of(d) + DAY)
    full = {c: (new[c] if c in new else cols[c])[keep] for c in names}
    num = os.path.join(args.out, 'numbers', NEW, args.coin, f'{FILE}_NUM.parquet')
    write_parquet(pa.table(full), num)
    lines = links = 0
    tk = full['t']
    new_kept = {c: v[keep] for c, v in new.items()}  # new spans the context days too; cut it to the asked rows like full
    for d in asked:
        sel = (tk > d0_of(d)) & (tk <= d0_of(d) + DAY)
        tab = lines_of(args.coin, tk[sel], {c: v[sel] for c, v in full.items()}, {c: v[sel] for c, v in new_kept.items()})
        p = os.path.join(args.out, NEW, f'coin={args.coin}', f'day={d}', f'{FILE}.parquet')
        write_parquet(tab, p)
        lines += tab.num_rows
        if args.link:
            ln = os.path.join(args.out, 'TABLE', f'coin={args.coin}', f'day={d}', f'{FILE}.parquet')
            os.makedirs(os.path.dirname(ln), exist_ok=True)
            if os.path.lexists(ln):
                os.remove(ln)
            os.symlink(os.path.abspath(p), ln)
            links += 1
    return num, lines, links


def clock_mismatch(mid_path: str, coin: str, asked: list[str], t: np.ndarray) -> int:
    """-> days whose V0_1 minutes differ from the MID file's minutes"""
    n = 0
    for d in asked:
        mt = read_days(mid_path, coin, [d], ['mid'])['t'].astype(np.int64)
        own = np.unique(t[(t > d0_of(d)) & (t <= d0_of(d) + DAY)])
        mt = np.unique(mt)
        same = len(own) == len(mt) and bool(pc.call_function('all', [pc.call_function('equal', [pa.array(own), pa.array(mt)])]).as_py())
        n += int(not same)
    return n


def write_receipt(out: str, fields: dict[str, Any]) -> None:
    """one receipt parquet per run under OUT/SWINGS_V0_2/receipts"""
    stamp = time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())
    p = os.path.join(out, NEW, 'receipts', f'{fields["coin"]}_{stamp}_{os.getpid()}.parquet')
    write_parquet(pa.table({k: [v] for k, v in fields.items()}), p)


def run(args: argparse.Namespace) -> int:
    """the one command: read, rebuild, write, receipt"""
    t0 = time.monotonic()
    load_guard()
    import guard_v9g  # pyright: ignore[reportMissingImports]
    asked, context = plan_days(args.coin, args.days)
    src = os.path.join(guard_v9g.NUM, OLD, args.coin, f'{FILE}_NUM.parquet')
    mid = os.path.join(guard_v9g.NUM, f'MID_{args.coin}.parquet')
    cols = read_days(src, args.coin, sorted(context + asked), None)
    names = list(cols)
    for need in ['t', 'close', 'high', 'low'] + [f'{x}_{k}' for x in DIALS for k, _, _ in SIZES] + \
            [f'{p}_{w}_{k}' for p in POINTS for w in ('px', 't') for k, _, _ in SIZES]:
        if need not in cols:
            raise Refused(f'REFUSED: column {need} missing in {src}')
    global ALLOWED  # ruling 27: run() calls build(cols) with one argument and gives Bars the allowed days through ALLOWED
    ALLOWED = allowed_days(args.coin)
    new = build(cols)
    t = cols['t'].astype(np.int64)
    keep = np.zeros(len(t), bool)
    for d in asked:
        keep |= (t > d0_of(d)) & (t <= d0_of(d) + DAY)
    bad_old, bad_new = counts(cols, new, keep)
    mism = clock_mismatch(mid, args.coin, asked, t)
    num, lines, links = write_all(args, asked, cols, new, names)
    unknown = sum(int((new[f'{p}_t_{k}'][keep] == -1).sum()) for p in POINTS for k, _, _ in SIZES)
    write_receipt(args.out, {'coin': args.coin, 'days_in': len(asked), 'days_out': len(asked), 'minutes': int(keep.sum()),
                             'lists_out_of_order_v0_1': bad_old, 'lists_out_of_order_v0_2': bad_new, 'points_not_known': unknown,
                             'cause': CAUSE, 'clock_mismatch_days': mism, 'numbers_path': num, 'lines_written': lines,
                             'links_made': links, 'secs': round(time.monotonic() - t0, 3)})
    print(f'{args.coin}: {int(keep.sum())} minutes, bad lists V0_1 {bad_old} -> V0_2 {bad_new}, {lines} lines, {links} links')
    return 0


def counts(cols: dict[str, np.ndarray], new: dict[str, np.ndarray], keep: np.ndarray) -> tuple[int, int]:
    """-> (bad lists of V0_1, bad lists of V0_2) on the asked rows"""
    t = cols['t'].astype(np.int64)[keep]
    old_n = new_n = 0
    for k, _, _ in SIZES:
        old_n += int(list_bad(t, {p: cols[f'{p}_px_{k}'][keep] for p in POINTS},
                              {p: cols[f'{p}_t_{k}'][keep].astype(np.int64) for p in POINTS}).sum())
        new_n += int(list_bad(t, {p: new[f'{p}_px_{k}'][keep] for p in POINTS}, {p: new[f'{p}_t_{k}'][keep] for p in POINTS}).sum())
    return old_n, new_n


def main(argv: list[str] | None = None) -> int:
    """entry: exit 0 done, 2 refused, 3 a step failed"""
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--coin', required=True)
    ap.add_argument('--days')
    ap.add_argument('--out', required=True)
    ap.add_argument('--link', action='store_true')
    args = ap.parse_args(argv)
    try:
        return run(args)
    except Refused as e:
        print(str(e), file=sys.stderr)
        return 2
    except OSError as e:
        print(f'FAILED: a write or read step: {e}', file=sys.stderr)
        return 3


if __name__ == '__main__':
    sys.exit(main())
