"""labmaker_read_v1.py (LAB3, maker of kanban 6.18; reviewers TREE, LAB4; 20 Oct 2026). SEAM 1 of PLAN_618 V3 7cca1751: the rows
tv2/derived_v2.py 186b86ff read_rows gives (name, coin, as_of_us, known_at_us, v, x, day), made from lab_days cells through the ONE
reader lab3.days (Days(root, 'build').read(code, field, days, coins); LAB2 6.12a, API frozen LAB1 07:39:35Z).
A row of day d = a point the cells show (o != ABSENT): as_of = t_k - o, its first cell gives known_at (field k: exact_k codes only,
else REFUSED by name) and v; only points with as_of inside day d (D-1's points seen in D's first hour belong to D-1's file).
x = v when v is not NaN (a STALE row keeps its value), else null. T4 (TREE's planted world) plants empty rows with NO reason: the cell
holds them as v NaN, e 0, the same as a NaN value; lab_v3 holds no NaN value and no reasonless empty in the 6 codes (J27053, J27054:
3 days), so NaN reads as empty. NAMED: a real NaN value of these codes would read null here.
v: '' (derived_v2 uses x only past read_rows: lines 69, 70, 73; named in the plan). SEAM 2: any_rows = Days.coins_with_rows(code, day).
Standard: numpy + polars (derived_v2's own frame type)."""
import datetime
import numpy as np
import polars as pl

US = 1_000_000
DAY_US = 86_400 * US
I64MIN = -9223372036854775808


class Refused(Exception):
    pass


def day_start_us(D):
    return int(datetime.datetime.strptime(str(D), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US


def _day_coins(dy, code, D):
    return list(dy.index(str(D), dy.part_of(code, str(D)))['coins'])


def read_rows_cells(dy, part, names, days, coins=None, not_coins=()):
    """derived_v2.read_rows(root, days, part, names, coins, not_coins) from lab_days cells; a day with no part for the code is skipped
    (read_rows skips a missing file)"""
    out = {k: [] for k in ('name', 'coin', 'as_of_us', 'known_at_us', 'x', 'day')}
    for nm in names:
        code = '%s.%s' % (part, nm)
        for D in days:
            try:
                cs = _day_coins(dy, code, D)
            except LookupError:
                continue
            if coins is not None:
                cs = [c for c in cs if c in set(coins)]
            cs = [c for c in cs if c not in set(not_coins)]
            if not cs:
                continue
            o = dy.read(code, 'o', [D], cs)[0]
            v = dy.read(code, 'v', [D], cs)[0]
            e = dy.read(code, 'e', [D], cs)[0]
            try:
                k = dy.read(code, 'k', [D], cs)[0]
            except LookupError as ex:
                raise Refused('%s %s: no exact known_at (field k): derived_v2 checks F1 known_at <= as_of exactly; the catalog must '
                              'mark this code exact_k (PLAN_618 V3): %s' % (code, D, ex))
            steps = o.shape[1]; step = DAY_US // steps; d0 = day_start_us(D)
            t = d0 + step * np.arange(steps, dtype=np.int64)
            for ci, c in enumerate(cs):
                seen = o[ci] != I64MIN
                if not seen.any():
                    continue
                idx = np.nonzero(seen)[0]
                asof = t[idx] - o[ci][idx]
                first = {}
                for j, a in zip(idx.tolist(), asof.tolist()):
                    if d0 <= a < d0 + DAY_US and a not in first:
                        first[a] = j
                for a, j in sorted(first.items()):
                    val = float(v[ci][j]); has_val = not np.isnan(val)
                    out['name'].append(nm); out['coin'].append(c); out['as_of_us'].append(int(a))
                    out['known_at_us'].append(int(k[ci][j])); out['x'].append(val if has_val else None); out['day'].append(str(D))
    f = pl.DataFrame(out, schema={'name': pl.String, 'coin': pl.String, 'as_of_us': pl.Int64, 'known_at_us': pl.Int64,
                                  'x': pl.Float64, 'day': pl.String})
    return f.with_columns(pl.lit('').alias('v')).select('name', 'coin', 'as_of_us', 'known_at_us', 'v', 'x', 'day')


def any_rows_cells(dy, code, days):
    """seam 2: {day: coins with at least one kept row of that day}, derived_v2 lines 344 to 350's any_rows"""
    out = {}
    for D in days:
        try:
            out[str(D)] = set(dy.coins_with_rows(code, str(D)))
        except LookupError:
            out[str(D)] = set()
    return out
