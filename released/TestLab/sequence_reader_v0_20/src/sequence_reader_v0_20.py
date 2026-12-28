"""sequence_reader_v0_20 (lab tool): sequence_reader_v0_18's chain with two sources swapped, plus v0_19's LEGS3 and TEXT3.

use: python -I sequence_reader_v0_20.py read COIN DAY HH:MM LO HI --out OUT_DIR

ask Job 1: TODAY_HIGH, TODAY_LOW, YDAY_HIGH, YDAY_LOW from numbers/REGFIX_C11_V0_1/COIN.parquet (C11.S01, C11.S02,
C11.S06, C11.S07), sign +1 for all four (ruling 1); a NaN level gets no row (Example 3). NAUTILUS.S09, D3.S09, D3.S10
still from REG_UNIT. ask Job 2: SWINGS unchanged. ask Job 3: CONTEXT from CONTEXT_V0_2 price_picture.
v0_18's modules are loaded from the lab tool's own src (unchanged); only v0_14's levels step is replaced by levels() below,
a copy of it with the swaps. v0_19's LEGS3/TEXT3 step runs on v0_20's own LEGS and TEXT2 (Design step 3). Every read goes
through guard_v9g as v0_18 loads it. A refused coin-day: guard text, exit 2, nothing written.
"""
import calendar
import hashlib
import json
import os
import sys
import time
from typing import Any

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

TOOL = 'sequence_reader_v0_20'
LAB_SRC = (os.path.join('testlab', 'tools', 'sequence_reader_v0_18', 'src'),
           os.path.join('testlab', 'tools', 'sequence_reader_v0_19', 'src'))
USAGE = 'use: read COIN DAY HH:MM LO HI --out OUT_DIR\n'
EXIT_USAGE, EXIT_INPUT = 2, 3
REGFIX = 'REGFIX_C11_V0_1'                         # ask Job 1
CONTEXT = 'CONTEXT_V0_2'                           # ask Job 3
REGFIX_LEVELS = (('TODAY_HIGH', 'C11.S01'), ('TODAY_LOW', 'C11.S02'), ('YDAY_HIGH', 'C11.S06'), ('YDAY_LOW', 'C11.S07'))
REGFIX_SIGN = 1.0                                  # ruling 1: (level - close)/close*100 for all four
REG_KEEP = ('NAUTILUS.S09', 'D3.S09', 'D3.S10')    # ask Job 1: still from REG_UNIT
HASH_NOTE = 'v0_20: levels from REGFIX_C11_V0_1 (sign +1 all four), context from CONTEXT_V0_2, swings unchanged'


class Chain:
    """the lab modules, loaded once per call"""
    v18: Any = None
    v19: Any = None


def find_lab_src():
    """the folders of v0_18's and v0_19's src, searched above this file and the working folder (never a fixed ../..)"""
    found = []
    for rel in LAB_SRC:
        for s in (os.path.dirname(os.path.abspath(__file__)), os.getcwd()):
            p = s
            hit = None
            while hit is None:
                f = os.path.join(p, rel)
                if os.path.isdir(f):
                    hit = f
                up = os.path.dirname(p)
                if up == p:
                    break
                p = up
            if hit is not None:
                found.append(hit)
                break
    return found if len(found) == len(LAB_SRC) else None


def load():
    """import v0_18 (and its chain, which loads guard_v9g) and v0_19 from the lab tools' src"""
    if Chain.v18 is None:
        dirs = find_lab_src()
        if dirs is None:
            return False
        for d in dirs:
            if d not in sys.path:
                sys.path.insert(0, d)
        import sequence_reader_v0_18  # pyright: ignore[reportMissingImports]
        import sequence_reader_v0_19  # pyright: ignore[reportMissingImports]
        Chain.v18, Chain.v19 = sequence_reader_v0_18, sequence_reader_v0_19
    return True


def levels(coin, a, b):
    """v0_14's levels, copied; the four day levels read from REGFIX (sign +1), the place from CONTEXT_V0_2"""
    V18 = Chain.v18
    assert V18 is not None
    V14, G = V18.V14, V18.G
    cost = V14.V11.cost_of(coin)
    sc = ['t', 'close'] + [f'{f}_{x}_{k}' for k in V14.SIZES for _, f in V14.SWING_POINTS for x in ('px', 't')]
    SW = V14.numbers_window(f'{G.NUM}/SWINGS_V0_1/{coin}/SWINGS_NUM.parquet', coin, a, b, sc)
    RG = V14.numbers_window(f'{G.NUM}/REG_{V14.reg_unit(coin)}.parquet', coin, a, b, ['t', *REG_KEEP])
    RF = V14.numbers_window(f'{G.NUM}/{REGFIX}/{coin}.parquet', coin, a, b, ['t'] + [c for _, c in REGFIX_LEVELS])
    cc = ['t'] + [f'coin_{w}_{k}' for w in V14.CTX_WIN for k in V14.CTX_KEYS]
    CX = V14.numbers_window(f'{G.NUM}/{CONTEXT}/{coin}/price_picture.parquet', coin, a, b, cc)
    M: Any = pd.DataFrame({'t': np.arange(int(a), int(b) + 1, 60, dtype=np.int64)})
    M = M.merge(SW, on='t', how='left').merge(RG, on='t', how='left').merge(RF, on='t', how='left').merge(CX, on='t', how='left')
    rows = []
    for k in V14.SIZES:
        for typ, f in V14.SWING_POINTS:
            px, pt = M[f'{f}_px_{k}'].to_numpy(float), M[f'{f}_t_{k}'].to_numpy(float)
            ok = np.isfinite(px) & np.isfinite(pt) & (pt > 0)
            rows.append(pd.DataFrame({'m_t': M.t[ok], 'type': typ, 'size': k, 'level_px': px[ok], 'level_t': pt[ok].astype(np.int64),
                                      'dist_pct': (px[ok] - M.close.to_numpy(float)[ok]) / M.close.to_numpy(float)[ok] * 100}))
    for typ, col in REGFIX_LEVELS:
        v = M[col].to_numpy(float)
        ok = np.isfinite(v)
        rows.append(pd.DataFrame({'m_t': M.t[ok], 'type': typ, 'size': '', 'level_px': np.nan, 'level_t': -1,
                                  'dist_pct': REGFIX_SIGN * v[ok]}))
    v, c = M['NAUTILUS.S09'].to_numpy(float), M.close.to_numpy(float)
    ok = np.isfinite(v) & np.isfinite(c) & (c > 0)
    rows.append(pd.DataFrame({'m_t': M.t[ok], 'type': 'VWAP', 'size': '', 'level_px': v[ok], 'level_t': -1, 'dist_pct': (v[ok] - c[ok]) / c[ok] * 100}))
    for typ, col, sgn in (('BID_WALL', 'D3.S09', -1.0), ('ASK_WALL', 'D3.S10', 1.0)):
        v = M[col].to_numpy(float)
        ok = np.isfinite(v)
        rows.append(pd.DataFrame({'m_t': M.t[ok], 'type': typ, 'size': '', 'level_px': np.nan, 'level_t': -1, 'dist_pct': sgn * v[ok] / 100}))
    L: Any = pd.concat(rows, ignore_index=True)
    L['m_t'] = L.m_t.astype(np.int64)
    L['dist_costs'] = L.dist_pct / cost
    L['side'] = np.where(L.dist_costs.abs() < V14.AT_COSTS, 'at', np.where(L.dist_costs > 0, 'above', 'below'))
    L['confirmed'] = L.type.isin(V14.CONFIRMED)
    L['cost_pct'] = cost
    L = L.sort_values(['m_t', 'type', 'size']).reset_index(drop=True)
    C: Any = L[L.confirmed]
    up: Any = C[C.dist_costs > 0].sort_values('dist_costs').groupby('m_t').head(1).set_index('m_t')
    dn: Any = C[C.dist_costs < 0].sort_values('dist_costs', ascending=False).groupby('m_t').head(1).set_index('m_t')
    N: Any = pd.DataFrame({'m_t': M.t.to_numpy(np.int64), 'close': M.close.to_numpy(float)})
    N['room_up_costs'] = N.m_t.map(up.dist_costs)
    N['room_up_type'] = N.m_t.map(up.type + ':' + up['size'].astype(str))
    N['room_down_costs'] = -N.m_t.map(dn.dist_costs)
    N['room_down_type'] = N.m_t.map(dn.type + ':' + dn['size'].astype(str))
    near = V14.NEAR_COSTS
    N['near_above'] = N.m_t.map(C[(C.dist_costs > 0) & (C.dist_costs <= near)].groupby('m_t').size()).fillna(0).astype(int)
    N['near_below'] = N.m_t.map(C[(C.dist_costs < 0) & (C.dist_costs >= -near)].groupby('m_t').size()).fillna(0).astype(int)
    for k in V14.SIZES:
        e = L[(L.type == 'E') & (L['size'] == k)].set_index('m_t')
        N[f'E_{k}_costs'] = N.m_t.map(e.dist_costs)
    for w in V14.CTX_WIN:
        for q in V14.CTX_KEYS:
            N[f'{q}_{w}'] = M[f'coin_{w}_{q}'].to_numpy(float)
    N['cost_pct'] = cost
    return L, N


def def_hash_of(v18_hash, v19_notes):
    return hashlib.sha256(json.dumps([TOOL, v18_hash, *v19_notes, REGFIX, CONTEXT, REGFIX_SIGN, HASH_NOTE]).encode()).hexdigest()[:12]


def parse(a):
    """-> (coin, day, hhmm, lo, hi, out) or None (as v0_19)"""
    if len(a) != 8 or a[0] != 'read' or a[6] != '--out':
        return None
    try:
        lo, hi = int(a[4]), int(a[5])
    except ValueError:
        return None
    if not lo < 0 <= hi:
        return None
    return a[1], a[2], a[3], lo, hi, os.path.abspath(a[7])


def minute_end(day, hhmm):
    """t0: the END of minute HH:MM of DAY, int64 unix seconds"""
    h, m = hhmm.split(':')
    return int(calendar.timegm(time.strptime(day, '%Y-%m-%d'))) + int(h) * 3600 + int(m) * 60


def main(argv):
    got = parse(argv)
    if got is None:
        sys.stderr.write(USAGE)
        return EXIT_USAGE
    coin, day, hhmm, lo, hi, out = got
    if not load():
        sys.stderr.write('the lab tools sequence_reader_v0_18 / v0_19 were not found\n')
        return EXIT_INPUT
    V18, V19 = Chain.v18, Chain.v19
    assert V18 is not None and V19 is not None
    G = V18.G
    if coin not in G.COINS or (coin, day) not in G.ALLOWED_CD:
        try:
            V18.refuse(coin, day)
        except SystemExit as e:
            return int(e.code) if isinstance(e.code, int) else EXIT_USAGE
        return EXIT_USAGE
    try:
        t0 = minute_end(day, hhmm)
    except ValueError:
        sys.stderr.write(USAGE)
        return EXIT_USAGE
    dh = def_hash_of(V18.DEF_HASH, V19.HASH_NOTES)
    V18.V14.levels = levels                       # the one step swapped (ask Job 1 and 3)
    V18.TOOL, V18.DEF_HASH = TOOL, dh
    V18.OUTDIR = out
    V18.V5.BASEDIR = os.path.join(out, 'BASE')
    tag = f'{coin}_{day}_{hhmm.replace(":", "")}'
    V18.run(coin, t0, lo, hi, tag)
    V19.TOOL = TOOL
    try:
        legs = V19.read_named(os.path.join(out, f'{tag}_LEGS.parquet'), V19.LEGS_NEED)
        text2 = V19.read_named(os.path.join(out, f'{tag}_TEXT2.parquet'), V19.TEXT2_NEED)
    except V19.InputError as e:
        sys.stderr.write(f'{e}\n')
        return EXIT_INPUT
    l3, l3_rows = V19.legs3_table(legs, dh)
    t3 = V19.text3_table(text2, l3_rows, dh)
    assert isinstance(l3, pa.Table) and isinstance(t3, pa.Table)
    pq.write_table(l3, os.path.join(out, f'{tag}_LEGS3.parquet'))
    pq.write_table(t3, os.path.join(out, f'{tag}_TEXT3.parquet'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
