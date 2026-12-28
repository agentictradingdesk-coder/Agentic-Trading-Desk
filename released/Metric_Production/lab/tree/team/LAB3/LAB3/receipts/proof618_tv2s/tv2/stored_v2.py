"""OWNER: TREE (card TABLES-V2, step S2). stored_v2: the 95 stored readings of READINGS_V2 (source 'L0 <part> <name> <role>') for every
coin and minute end of a day, from BINARY layer 0 (EDGE1 l0bin_v1 03b4f29f: <root>/day=<D>/<part>.parquet), by C1's own rules
(nowread_v3 c5f10e73, read from its code):
  - Reader.coin_day: a row is kept when its name has no dot and as_of, known_at are integers; its reason = stale_why(empty_reason,
    stale) ('<why>;STALE', or 'STALE', when stale is 1);
  - Reader.series(coin, part, name, u, u): the rows of the days day(u - 1 h) and day(u) only (so 00:01 to 00:59 also see D-1, and the
    midnight end D+1 00:00 also sees D+1);
  - Series.at: the as-of rule (asof_v2.py, tests A1 to A8);
  - moment(): no row -> value '', age '', reason NO_ROW_KNOWN; a row -> its value text, age '%.0f' % ((u - known_at) / 1e6), its reason;
  - the value text is the file's own (l0bin's re-make rule: EMPTY '', FLOAT the float's text, WHOLE the integer's text, else value_txt).
The table cells then as lab.build_minute.convert: NUMBER -> float(text) or empty; WORD -> the text or empty; age -> int; reason -> its
REASONS code. The fifth (_f) is step S3, not here. Gate: equal to the v5b tables on every stored reading, every cell (job, real days)."""
import datetime
import os

import numpy as np
import polars as pl

from . import asof_v2 as A                         # the package beside (lab.tables_v2, or a seat copy of it)

US = 1_000_000
DAY_US = 86_400 * US


def readings_v2(path):
    """[(group, name, kind, part, code, role)] for the 95 stored readings, in READINGS_V2 order"""
    out = []
    for ln in open(path):
        if ln.startswith('#') or ln.startswith('group\t') or not ln.strip():
            continue
        g, n, k, src = ln.rstrip('\n').split('\t')[:4]
        if src.startswith('L0 '):
            _, part, code, role = src.split(' ')
            out.append((g, n, k, part, code, role))
    return out


def reasons(path):
    """{reason text: code} from a REASONS_V<n>.tsv (code 0 = no reason, '')"""
    out = {}
    for ln in open(path):
        if ln.startswith('#') or ln.startswith('code\t') or not ln.strip('\n'):
            continue
        c, t = (ln.rstrip('\n').split('\t') + [''])[:2]
        out[t] = int(c)
    return out


def day_start_us(D):
    t = datetime.datetime.strptime(D, '%Y%m%d').replace(tzinfo=datetime.timezone.utc)
    return int(t.timestamp()) * US


def shift(D, n):
    return (datetime.datetime.strptime(D, '%Y%m%d') + datetime.timedelta(days=n)).strftime('%Y%m%d')


def value_text():
    """layer 0's value text re-made from the binary (l0bin_v1's own proof rule)"""
    k = pl.col('value_kind')
    return (pl.when(k == 0).then(pl.lit(''))
            .when(k == 1).then(pl.col('value_f64').cast(pl.String))
            .when(k == 2).then(pl.col('value_f64').cast(pl.Int64).cast(pl.String))
            .otherwise(pl.col('value_txt').fill_null('')))


def reason_text():
    """nowread_v3.stale_why(empty_reason, stale): '<why>;STALE' or 'STALE' when stale is 1, else the reason"""
    er = pl.col('empty_reason').cast(pl.String).fill_null('')
    return (pl.when(pl.col('stale') == 1).then(pl.when(er != '').then(er + pl.lit(';STALE')).otherwise(pl.lit('STALE')))
            .otherwise(er))


ROW_SCHEMA = {'name': pl.String, 'coin': pl.String, 'as_of_us': pl.Int64, 'known_at_us': pl.Int64, 'v': pl.String, 'why': pl.String,
              'day': pl.String}


def load_rows(root, days, part, names, whos):
    """the kept rows of one part on the given days (C1's coin_day: a name with no dot, integer as_of and known_at), with value text v,
    reason why and the day of the file"""
    fr = []
    for d in days:
        p = os.path.join(root, 'day=%s' % d, '%s.parquet' % part)
        if not os.path.exists(p):
            continue
        fr.append(pl.scan_parquet(p)
                  .with_columns(pl.col('name').cast(pl.String), pl.col('coin').cast(pl.String))
                  .filter(pl.col('name').is_in(names) & pl.col('coin').is_in(whos))
                  .filter(~pl.col('name').str.contains('.', literal=True))
                  .filter(pl.col('as_of_us').is_not_null() & pl.col('known_at_us').is_not_null())
                  .select('name', 'coin', 'as_of_us', 'known_at_us', value_text().alias('v'), reason_text().alias('why'))
                  .with_columns(pl.lit(d).alias('day'))
                  .collect())
    return pl.concat(fr) if fr else pl.DataFrame(schema=ROW_SCHEMA)


def segments(D, grid):
    """C1's two-day window (Reader.series): the minute ends u whose (u - 1 h, u] reaches D-1 read D-1 and D; u at or after D+1 00:00
    reads D and D+1; every other u reads D only"""
    d0 = day_start_us(D)
    return [([shift(D, -1), D], [u for u in grid if u - 3600 * US < d0]),
            ([D], [u for u in grid if u - 3600 * US >= d0 and u < d0 + DAY_US]),
            ([D, shift(D, 1)], [u for u in grid if u >= d0 + DAY_US])]


def days_needed(D, grid):
    """the binary days the grid's minute ends read (D-1 only for 00:00 to 00:59, D+1 only for a minute end at D+1 00:00)"""
    return sorted({d for days, us in segments(D, grid) if us for d in days})


def answers(rows, D, grid):
    """frame(name, coin, u_us, known_at_us, v, why): C1's answer for every series with a row and every minute end (null known_at: none)"""
    out = []
    for days, us in segments(D, grid):
        if not us:
            continue
        sub = rows.filter(pl.col('day').is_in(days)).drop('day')
        if sub.height == 0:
            continue
        a = A.asof_grid(sub, us)
        got = a.join(sub.with_row_index('row').with_columns(pl.col('row').cast(pl.Int64)).drop('name', 'coin'), on='row', how='left')
        out.append(got.select('name', 'coin', 'u_us', 'known_at_us', 'v', 'why'))
    if not out:
        return pl.DataFrame(schema={'name': pl.String, 'coin': pl.String, 'u_us': pl.Int64, 'known_at_us': pl.Int64, 'v': pl.String,
                                    'why': pl.String})
    return pl.concat(out)


class Refused(Exception):
    pass


def rint_age(expr_us):
    """'%.0f' % (us / 1e6) in whole numbers: the quotient rounded half to even; exact for |us| < 2**52 / 1e6 * 1e6 (ages far below that,
    so the double's own rounding cannot cross a half), no float on the way (test T3)"""
    q = expr_us // US
    r = expr_us - q * US
    up = (r > US // 2) | ((r == US // 2) & (q % 2 == 1))
    return (q + up.cast(pl.Int64)).cast(pl.Int32)


def build_stored(D, coins, root, readings, codes, grid):
    """{group: frame(coin, ts_end, then per stored reading r_v or r_w, r_a, r_e)} for every coin of the day and minute end of grid;
    an empty reason outside the codes refuses the day (named, with its count)"""
    whos = sorted(set(coins) | {'BTC', 'MARKET'})
    by_part = {}
    for g, n, k, part, code, role in readings:
        by_part.setdefault(part, set()).add(code)
    need = days_needed(D, grid)
    ans = {}
    for part in sorted(by_part):
        rows = load_rows(root, need, part, sorted(by_part[part]), whos)
        ans[part] = answers(rows, D, grid)
    base = pl.DataFrame({'coin': [c for c in coins for _ in grid], 'ts_end': [u for _ in coins for u in grid]},
                        schema={'coin': pl.String, 'ts_end': pl.Int64})
    nrk = codes['NO_ROW_KNOWN']
    out, bad = {}, {}
    for g, n, k, part, code, role in readings:
        s = ans[part].filter(pl.col('name') == code).drop('name').rename({'u_us': 'ts_end'})
        if role == 'COIN':
            col = base.join(s, on=['coin', 'ts_end'], how='left', maintain_order='left')
        else:
            col = base.join(s.filter(pl.col('coin') == role).drop('coin'), on='ts_end', how='left', maintain_order='left')
        has = pl.col('known_at_us').is_not_null()
        vv = pl.col('v')
        if k == 'NUMBER':
            val = pl.when(has & (vv != '')).then(vv.cast(pl.Float64, strict=False)).otherwise(None).alias(n + '_v')
            nan = col.filter(has & (vv != '') & vv.cast(pl.Float64, strict=False).is_null())
            if nan.height:
                bad[('NOT_A_NUMBER', n, nan['v'][0])] = nan.height
        else:
            val = pl.when(has & (vv != '')).then(vv).otherwise(None).alias(n + '_w')
        age = pl.when(has).then(rint_age(pl.col('ts_end') - pl.col('known_at_us'))).otherwise(None).alias(n + '_a')
        rc = pl.when(has).then(pl.col('why').replace_strict(codes, default=None, return_dtype=pl.Int64)).otherwise(pl.lit(nrk))
        unk = col.filter(has & pl.col('why').replace_strict(codes, default=None, return_dtype=pl.Int64).is_null())
        if unk.height:
            bad[('UNKNOWN_REASON', n, unk['why'][0])] = unk.height
        cols = col.select(val, age, rc.cast(pl.UInt8).alias(n + '_e'))
        out[g] = base.hstack(cols) if g not in out else out[g].hstack(cols)
    if bad:
        raise Refused('DAY %s REFUSED: %s' % (D, '; '.join('%s %s %r x%d' % (a, b, c, m) for (a, b, c), m in sorted(bad.items()))))
    return out
