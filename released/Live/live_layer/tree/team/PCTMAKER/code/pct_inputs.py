"""pct_inputs.py (EDGE2, kanban 6.19; PLAN_6_19_V1 T1, risk R1): the % rule's input rows of a code-day rebuilt from lab_days, so the
year's summarizer (levels_bin_v2.summarize_fast, imported by the maker, never re-made) reads the same rows it read from l0bin or X1.
A row of day D answers first at the first step end t_k with as_of <= t_k and known_at <= t_k (lab3/write.py _answers): there
as_of = t_k - o. Each distinct as_of of day D seen in D's cells is one row: its value v (NaN and a reason: an empty row), its known_at
= k (exact_k codes) or t_k - a (whole seconds; a row shown on D was known before D's end, so the rule's late test never changes).
A row overtaken inside one step never shows: LOST here, counted by LAB2's P0 against the source rows (p0_steps_v1).
rows_from_days(rd, code, day, coins) -> columns name, coin, as_of_us, value_kind (1 number, 0 empty), value_f64, known_at_us
(the summarizer's READ_COLS), coins in the order asked, rows by as_of; name = the code's last dot part (X1.<G>.<Sxx> -> Sxx)."""
import datetime
import numpy as np

US = 1_000_000
I32MIN = -2147483648
I64MIN = -9223372036854775808


def _d0(day):
    return int(datetime.datetime.strptime(str(day), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US


def rows_from_days_np(rd, code, day, coins):
    """the same rows as rows_from_days, as numpy columns (name, coin: object arrays of shared strings), with no per-row Python
    (EDGE2 6.19 speed: a COST day shows up to 4.4M rows); rows_from_days = this, as lists (test_rows_np_v1: equal on every case)"""
    day = str(int(day))
    pt = rd.part_of(code, day)
    r = rd.index(day, pt)['readings'][code]
    o = rd.read(code, 'o', [day], coins)[0]
    v = rd.read(code, 'v', [day], coins)[0]
    a = rd.read(code, 'a', [day], coins)[0]
    k = rd.read(code, 'k', [day], coins)[0] if 'k' in r['fields'] else None
    n = o.shape[1]; step = 86400 // n
    t = _d0(day) + step * US * np.arange(n, dtype=np.int64)
    lo, hi = _d0(day), _d0(day) + 86400 * US
    name = code.rsplit('.', 1)[1]
    parts = {c: [] for c in ('coin', 'as_of_us', 'value_f64', 'known_at_us')}
    for ci, coin in enumerate(coins):
        ok = o[ci] != I64MIN
        asof = np.where(ok, t - o[ci], I64MIN)
        keep = ok & (asof >= lo) & (asof < hi)                       # a D-1 row in D's first hour belongs to D-1
        if not keep.any():
            continue
        idx = np.flatnonzero(keep)
        first = idx[np.unique(asof[idx], return_index=True)[1]]   # the first step showing each as_of (sorted by as_of)
        kn = k[ci, first].astype(np.int64) if k is not None else t[first] - a[ci, first].astype(np.int64) * US
        parts['coin'].append(np.full(len(first), coin, object)); parts['as_of_us'].append(asof[first].astype(np.int64))
        parts['value_f64'].append(v[ci, first].astype(np.float64)); parts['known_at_us'].append(kn)
    cat = lambda c, dt: np.concatenate(parts[c]) if parts[c] else np.zeros(0, dt)
    out = {'coin': cat('coin', object), 'as_of_us': cat('as_of_us', np.int64), 'value_f64': cat('value_f64', np.float64),
           'known_at_us': cat('known_at_us', np.int64)}
    out['name'] = np.full(len(out['coin']), name, object)
    out['value_kind'] = np.where(np.isnan(out['value_f64']), 0, 1).astype(np.int64)
    return out


def rows_from_days(rd, code, day, coins):
    """lists (as edition 1 gave them), from rows_from_days_np; value_f64 stays a float64 array"""
    r = rows_from_days_np(rd, code, day, coins)
    out = {c: [x if isinstance(x, str) else x for x in r[c].tolist()] for c in ('name', 'coin', 'as_of_us', 'value_kind', 'known_at_us')}
    out['value_f64'] = r['value_f64']
    return out
