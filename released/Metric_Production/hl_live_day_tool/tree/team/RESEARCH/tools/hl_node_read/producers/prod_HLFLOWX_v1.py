"""prod_HLFLOWX_v1 (BUILD4, 24 Oct 2026; producer-design V1.3 step 5; PRODUCERS_HL_PLAN V1.3: builder BUILD4, tester TEST1): Hyperliquid
trade flow every 5 s, from the node fills. Built from the signed cards (LAB1 07:33:14Z + QUANT 07:35:04Z) in RAWCHECK/notes/BUILD/HLFLOWX:
PRODUCER_HLFLOWX_V1.yaml, HF1_V1..HF4_V1.yaml, ARCH_HLFLOWX_V1.md, with the HLPX family rulings that go into the cards' edition 2 at
landing (STRATEGY 08:08:18Z: the add-on contract grid, the same for HLFLOWX; LAB1 08:06:23Z: D-1's tail not complete = HOLE; D-1 not
built = HOLE). Interface: INTERFACE_HLFLOWX_V1.md (this folder). Where code and cards differ, the cards win and this file is the defect.
  CLOCK  u_k = D 00:00:00 + 5 s x k, k = 0..17,279; as_of = known_at = u (MODEL_AVAILABLE_AT, 1 s delay). A row with block time b is in
         bin k = ceil((b - D0 + 1 s) / 5 s): u_k - 6 s < b <= u_k - 1 s. S01, S02 read bin k; S03-S13 read bins k-11..k, block time in
         (u_k - 61 s, u_k - 1 s]; D-1's last 61 s (its own file) fill bins -11..0.
  ROWS   PERP rows of mapped coins only. Taker rows (taker = true): S01, S02 (by side), S03-S06 (net, by |start_position| x px), S12 (one
         per tid). Every account row: S07-S11 (dir split), S13 (distinct accounts).
  EMPTY  HOLE (all names) when the window touches a HOLE hour of D or D-1, D-1's last second when its tail is not complete, or D-1 time when
         D-1 is not built; NO_HISTORY instead on 20250901 for windows starting before D0; S11 NO_TRADE on a 0 denominator; else a real 0.
  Vectorised: rows binned once into a flat (coin, bin) index; np.bincount for sums and counts; rolling 60 s sums by a cumulative sum over
  the bin axis; S13 by merging each (coin, account)'s covered intervals into a difference array; the only Python loop is over coins in
  raw_check."""
import datetime as dt
import os

import numpy as np

STEP_US, DELAY_US, N_PTS, WIN = 5_000_000, 1_000_000, 17_280, 12            # WIN: bins of a 60 s window
DAY_US, HOUR_US = 86_400_000_000, 3_600_000_000
BACK_US = {5: 6_000_000, 60: 61_000_000}                                       # window (u - back, u - 1 s]
NB = N_PTS + WIN - 1                                                          # bins -11..17279 stored at index k + 11
FIRST_DAY = '20250901'
GROUP, EDITION = 'HLFLOWX', 1
NAMES = tuple('S%02d' % i for i in range(1, 14))
LABELS = {'S01': 'hl_taker_buy_usd_5s', 'S02': 'hl_taker_sell_usd_5s', 'S03': 'hl_taker_net_usd_60s_pos_lt10k',
          'S04': 'hl_taker_net_usd_60s_pos_10k_100k', 'S05': 'hl_taker_net_usd_60s_pos_100k_1m', 'S06': 'hl_taker_net_usd_60s_pos_ge1m',
          'S07': 'hl_open_long_usd_60s', 'S08': 'hl_open_short_usd_60s', 'S09': 'hl_close_long_usd_60s', 'S10': 'hl_close_short_usd_60s',
          'S11': 'hl_new_money_share_60s', 'S12': 'hl_trades_ge1m_60s', 'S13': 'hl_active_accounts_60s'}
KINDS = dict({n: 'float' for n in NAMES}, S12='whole', S13='whole')
WINDOW_S = dict({n: 60 for n in NAMES}, S01=5, S02=5)
MAX_STALENESS_S = WINDOW_S
EDGES_USD = np.array([0.0, 1e4, 1e5, 1e6])                                    # HF2 groups, left closed
BIG_USD = 1_000_000.0                                                         # HF4 S12, >=
CARDS = {'PRODUCER_HLFLOWX_V1': 'team/RAWCHECK/notes/BUILD/HLFLOWX/PRODUCER_HLFLOWX_V1.yaml',
         'HF1': 'team/RAWCHECK/notes/BUILD/HLFLOWX/HF1_V1.yaml', 'HF2': 'team/RAWCHECK/notes/BUILD/HLFLOWX/HF2_V1.yaml',
         'HF3': 'team/RAWCHECK/notes/BUILD/HLFLOWX/HF3_V1.yaml', 'HF4': 'team/RAWCHECK/notes/BUILD/HLFLOWX/HF4_V1.yaml',
         'ARCH': 'team/RAWCHECK/notes/BUILD/HLFLOWX/ARCH_HLFLOWX_V1.md'}
COLS = ('block_time_us', 'block_number', 'coin', 'px', 'sz', 'side', 'taker', 'start_position', 'dir', 'tid', 'account')
# HF3: dir word -> kind. 0 open long, 1 open short, 2 close long, 3 close short, 4 flip long>short, 5 flip short>long, 6 ADL, 9 UNMAPPED
DIR_KIND = {'Open Long': 0, 'Open Short': 1, 'Close Long': 2, 'Close Short': 3, 'Long > Short': 4, 'Short > Long': 5,
            'Liquidated Cross Long': 2, 'Liquidated Isolated Long': 2, 'Liquidated Cross Short': 3, 'Liquidated Isolated Short': 3,
            'Auto-Deleveraging': 6}
UNMAPPED = 9


def day0_us(day):
    return int(dt.datetime.strptime(day, '%Y%m%d').replace(tzinfo=dt.timezone.utc).timestamp()) * 1_000_000


def grid(day):
    """the 17,280 points u of day D (addon_contract_v1.grid), int64 microseconds"""
    return day0_us(day) + STEP_US * np.arange(N_PTS, dtype=np.int64)


# ---------------------------------------------------------------- the rows, once
def _table(fills):
    """a pyarrow table of the fills (a dict of arrays is wrapped once), or None"""
    if fills is None:
        return None
    import pyarrow as pa
    t = fills if hasattr(fills, 'column') else pa.table({k: np.asarray(v) for k, v in fills.items()})
    return t if t.num_rows else None


def _arrays(day, fills, prev_fills, coin_map, prev_built=True):
    """the rows of D's window (D0 - 61 s, D0 + 24 h - 6 s] as numpy columns: D-1's rows from its own file, D's rows; PERP rows of mapped
    coins only. -> dict or None. coin -> index into the sorted mapped HL coins; text columns dictionary-encoded by pyarrow"""
    import pyarrow as pa, pyarrow.compute as pc
    d0 = day0_us(day); hl = sorted(k for k, v in coin_map.items() if v is not None)
    parts = []
    for t, lo, hi in ((_table(prev_fills) if prev_built else None, d0 - BACK_US[60], d0 - 1),
                      (_table(fills), d0 - BACK_US[60], d0 + DAY_US - BACK_US[5])):
        if t is None:
            continue
        b = t.column('block_time_us')
        m = pc.and_(pc.greater(b, lo), pc.less_equal(b, hi))
        m = pc.and_(m, pc.is_in(t.column('coin'), value_set=pa.array(hl, pa.string())))
        if 'coin_kind' in t.column_names:
            m = pc.and_(m, pc.equal(t.column('coin_kind'), 'PERP'))
        parts.append(t.select(list(COLS)).filter(m))
    if not parts:
        return None
    t = pa.concat_tables(parts) if len(parts) > 1 else parts[0]
    if t.num_rows == 0:
        return None
    num = lambda k, dt_: t.column(k).to_numpy(zero_copy_only=False).astype(dt_)

    def enc(k):
        d = t.column(k).combine_chunks().dictionary_encode()
        return d.indices.to_numpy(zero_copy_only=False).astype(np.int64), d.dictionary.to_pylist()
    a = {'b': num('block_time_us', np.int64), 'bn': num('block_number', np.int64), 'px': num('px', np.float64),
         'sz': num('sz', np.float64), 'sp': num('start_position', np.float64), 'tid': num('tid', np.int64),
         'taker': num('taker', bool)}
    cc, cd = enc('coin'); cix = np.array([hl.index(c) for c in cd], np.int64); a['ci'] = cix[cc]
    sc, sd = enc('side'); a['buy'] = np.array([s == 'B' for s in sd], bool)[sc]
    dc, dd = enc('dir'); a['dk'] = np.array([DIR_KIND.get(w, UNMAPPED) for w in dd], np.int64)[dc]; a['dir_words'] = (dc, dd)
    a['acc'], _ = enc('account')
    a['k'] = -((-(a['b'] - d0 + DELAY_US)) // STEP_US)                         # ceil((b - D0 + 1 s) / 5 s)
    a['g'] = a['ci'] * NB + a['k'] + (WIN - 1)
    a['hl'] = hl
    return a


def _bin(g, w, n):
    return np.bincount(g, weights=w, minlength=n) if len(g) else np.zeros(n)


def _roll(x):
    """(coins, NB) per-bin sums -> (coins, N_PTS) sums over bins k-11..k"""
    c = np.cumsum(np.pad(x, ((0, 0), (1, 0))), axis=1)
    return c[:, WIN:] - c[:, :-WIN]


def split(a):
    """HF3 edition 3 per row, from the account's own position change (never the dir word: the node writes the Liquidated word on both
    rows of a liquidation trade): p0 = start_position, p1 = p0 + sz (side B) or p0 - sz (side A); open_long = (max(p1,0) - max(p0,0))+,
    close_long = (max(p0,0) - max(p1,0))+, open_short = (max(-p1,0) - max(-p0,0))+, close_short = (max(-p0,0) - max(-p1,0))+.
    -> ol, os, cl, cs (coins, every row), unm (dir not a market-trade word: kept out of S07-S10, kept in raw check c), dis (a market
    word disagreeing with the position change: counted DIR_DISAGREE, still counted by position)"""
    p0 = a['sp']; p1 = p0 + np.where(a['buy'], a['sz'], -a['sz'])
    L0, L1, S0, S1 = np.maximum(p0, 0), np.maximum(p1, 0), np.maximum(-p0, 0), np.maximum(-p1, 0)
    ol, cl = np.maximum(L1 - L0, 0), np.maximum(L0 - L1, 0); os_, cs = np.maximum(S1 - S0, 0), np.maximum(S0 - S1, 0)
    k = a['dk']; unm = k == UNMAPPED
    o, c = (ol > 0) | (os_ > 0), (cl > 0) | (cs > 0)
    agree = np.select([k == 0, k == 1, k == 2, k == 3, k == 4, k == 5, k == 6],
                      [(ol > 0) & ~c & (os_ == 0), (os_ > 0) & ~c & (ol == 0), (cl > 0) & ~o & (cs == 0), (cs > 0) & ~o & (cl == 0),
                       (cl > 0) & (ol == 0) & (cs == 0), (cs > 0) & (os_ == 0) & (cl == 0), c & ~o], True)
    return ol, os_, cl, cs, unm, ~agree & ~unm


def _distinct_60s(ci, acc, k, ncoin):
    """S13: per coin and point, the number of distinct accounts with a row in bins k-11..k (each (coin, account)'s covered points merged
    into intervals, counted by a difference array)"""
    out = np.zeros((ncoin, N_PTS))
    if not len(ci):
        return out
    na = int(acc.max()) + 1                                                    # one int64 key (coin, account, bin): a 1-D unique
    key = np.unique((ci.astype(np.int64) * na + acc) * NB + (k + WIN - 1))
    kb = key % NB - (WIN - 1); ca = key // NB; c = ca // na; ac = ca % na      # sorted by coin, account, bin
    new = np.r_[True, (c[1:] != c[:-1]) | (ac[1:] != ac[:-1]) | (kb[1:] > kb[:-1] + WIN)]
    seg = np.cumsum(new) - 1
    start = kb[new]; end = np.maximum.reduceat(kb, np.nonzero(new)[0]) + WIN - 1   # covered points [first bin, last bin + 11]
    cs_ = c[new]
    start = np.clip(start, 0, N_PTS); end = np.clip(end, -1, N_PTS - 1)
    ok = end >= start
    diff = np.zeros((ncoin, N_PTS + 1))
    np.add.at(diff, (cs_[ok], start[ok]), 1); np.add.at(diff, (cs_[ok], end[ok] + 1), -1)
    del seg
    return np.cumsum(diff, axis=1)[:, :N_PTS]


# ---------------------------------------------------------------- empties
def hole_points(day, hole_hours, prev_hole_hours, prev_built, prev_tail_complete=True, back_us=BACK_US[5], tail=None):
    """bool[17280]: the window (u - back, u - 1 s] touches a HOLE hour [H:00, H+1:00) of D or of D-1, D-1's last second when its tail is
    not complete, or D-1 time when D-1 is not built (on 20250901 that is NO_HISTORY instead, see no_history)"""
    u = grid(day); d0 = day0_us(day); lo = u - back_us; hi = u - DELAY_US
    spans = [(d0 + h * HOUR_US, d0 + (h + 1) * HOUR_US) for h in hole_hours or ()]
    if prev_built:
        spans += [(d0 - DAY_US + h * HOUR_US, d0 - DAY_US + (h + 1) * HOUR_US) for h in prev_hole_hours or ()]
        if not prev_tail_complete:                                              # D-1's tail cut: (its own last block time, D0)
            pl = (tail or {}).get('prev_last_block_us')
            spans.append((d0 - DELAY_US if pl is None else int(pl) + 1, d0))
    elif day > FIRST_DAY:
        spans.append((d0 - DAY_US, d0))
    if tail and tail.get('own_complete') is False:                             # D's own tail cut: (its own last block time, D+1 00:00)
        spans.append((int(tail['own_last_block_us']) + 1, d0 + DAY_US))
    hole = np.zeros(N_PTS, bool)
    for a_, z in spans:
        hole |= (hi >= a_) & (lo < z - 1)
    return hole


def no_history(day, back_us):
    """bool[17280]: on the first day, the windows that start before 1 Sep 2025 00:00:00"""
    if day > FIRST_DAY:
        return np.zeros(N_PTS, bool)
    return grid(day) - back_us < day0_us(day)


# ---------------------------------------------------------------- the day
BATCH_ROWS = 1_500_000                                                        # rows per coin batch (memory bar 2.5 GB, crash day 17.6M rows)


def _batches(fills, coin_map):
    """the mapped HL coins in batches of at most BATCH_ROWS rows of D (a coin larger than that is a batch alone), in sorted order"""
    hl = sorted(k for k, v in coin_map.items() if v is not None)
    t = _table(fills)
    if t is None:
        return [hl] if hl else []
    import pyarrow.compute as pc
    vc = pc.value_counts(t.column('coin')); cnt = dict(zip(vc.field('values').to_pylist(), vc.field('counts').to_pylist()))
    out, cur, n = [], [], 0
    for c in hl:
        k = cnt.get(c, 0)
        if cur and n + k > BATCH_ROWS:
            out.append(cur); cur, n = [], 0
        cur.append(c); n += k
    return out + ([cur] if cur else [])


def compute_day(day, fills, prev_fills, hole_hours, prev_hole_hours, coin_map, prev_built=True, prev_tail_complete=True, tail=None):
    """the day, coin batch by coin batch (each batch's rows read once; the values of a coin never depend on another coin)"""
    import pyarrow as pa
    out = {}
    for b in _batches(fills, coin_map):
        out.update(_compute(day, fills, prev_fills, hole_hours, prev_hole_hours, {c: coin_map[c] for c in b}, prev_built, prev_tail_complete,
                            tail))
        pa.default_memory_pool().release_unused()                              # the batch's filtered rows go back to the system
    return out


def _compute(day, fills, prev_fills, hole_hours, prev_hole_hours, coin_map, prev_built=True, prev_tail_complete=True, tail=None):
    hl = sorted(k for k, v in coin_map.items() if v is not None); nc = len(hl); n = nc * NB
    a = _arrays(day, fills, prev_fills, coin_map, prev_built)
    V = {}
    if a is None:
        z = np.zeros((nc, N_PTS))
        V = {nm: z.copy() for nm in NAMES}; unm = z.copy(); dsg = z.copy()
    else:
        usd = a['px'] * a['sz']; g = a['g']
        tk = a['taker'] & (a['dk'] != UNMAPPED)                                # PRODUCER_HLFLOWX_V5 (e): trades = market-trade rows only
        V['S01'] = _bin(g[tk & a['buy']], usd[tk & a['buy']], n).reshape(nc, NB)[:, WIN - 1:]
        V['S02'] = _bin(g[tk & ~a['buy']], usd[tk & ~a['buy']], n).reshape(nc, NB)[:, WIN - 1:]
        grp = np.searchsorted(EDGES_USD, np.abs(a['sp'][tk]) * a['px'][tk], side='right') - 1
        net = np.where(a['buy'][tk], usd[tk], -usd[tk])
        G = _bin(g[tk] * 4 + grp, net, n * 4).reshape(nc, NB, 4)
        for j in range(4):
            V['S%02d' % (3 + j)] = _roll(G[:, :, j])
        ol, os_, cl, cs, um, dis = split(a)
        mk = ~um                                                               # market-trade words only (UNMAPPED never in S07-S10)
        for nm, x in (('S07', ol), ('S08', os_), ('S09', cl), ('S10', cs)):
            V[nm] = _roll(_bin(g[mk], x[mk] * a['px'][mk], n).reshape(nc, NB))
        unm = _roll(_bin(g, um.astype(float), n).reshape(nc, NB))
        dsg = _roll(_bin(g, dis.astype(float), n).reshape(nc, NB))
        big = tk & (usd >= BIG_USD)
        if big.any():
            _, first = np.unique(np.stack([a['ci'][big], a['tid'][big]]), axis=1, return_index=True)
            V['S12'] = _roll(_bin(g[big][first], None, n).reshape(nc, NB).astype(float))
        else:
            V['S12'] = np.zeros((nc, N_PTS))
        V['S13'] = _distinct_60s(a['ci'], a['acc'], a['k'], nc)
    den = V['S07'] + V['S08'] + V['S09'] + V['S10']
    with np.errstate(invalid='ignore', divide='ignore'):
        V['S11'] = np.where(den > 0, (V['S07'] + V['S08']) / np.where(den > 0, den, 1), np.nan)
    holes = {w: hole_points(day, hole_hours, prev_hole_hours, prev_built, prev_tail_complete, BACK_US[w], tail) for w in (5, 60)}
    nohist = {w: no_history(day, BACK_US[w]) for w in (5, 60)}
    u = grid(day); out = {}
    for i, c in enumerate(hl):
        o = {'u_us': u, 'empty_reason': {}, 'stale': np.zeros(N_PTS, np.int8)}
        for nm in NAMES:
            w = WINDOW_S[nm]; v = np.array(V[nm][i], np.float64); e = np.full(N_PTS, '', object)
            if nm == 'S11':
                e[~np.isfinite(v)] = 'NO_TRADE'
            e[nohist[w]] = 'NO_HISTORY'; e[holes[w]] = 'HOLE'
            v[e != ''] = np.nan
            o[nm] = v; o['empty_reason'][nm] = e
        um_i = np.where(holes[60] | nohist[60], 0, np.rint(unm[i])).astype(np.int64)
        ds_i = np.where(holes[60] | nohist[60], 0, np.rint(dsg[i])).astype(np.int64)
        o['unmapped'] = um_i; o['dir_disagree'] = ds_i
        fl = np.full(N_PTS, '', object); fl[um_i > 0] = 'UNMAPPED_DIR'
        fl[(ds_i > 0) & (um_i > 0)] = 'UNMAPPED_DIR,DIR_DISAGREE'; fl[(ds_i > 0) & (um_i == 0)] = 'DIR_DISAGREE'
        o['flags'] = fl
        out[coin_map[c]] = o
    return out


# ---------------------------------------------------------------- raw check (independent path: searchsorted on the grid, per-coin scans)
def _words(tb, k, default=None):
    """a text column as an object array of its words, built from pyarrow's dictionary (no Python string per row)"""
    if k not in tb.column_names:
        return np.full(tb.num_rows, default, object)
    d = tb.column(k).combine_chunks().dictionary_encode()
    return np.asarray(d.dictionary.to_pylist() + [None], dtype=object)[np.where(d.indices.is_null().to_numpy(zero_copy_only=False), -1,
                                                                                 d.indices.fill_null(0).to_numpy(zero_copy_only=False))]


def raw_check(day, out, fills, prev_fills, hole_hours, coin_map, positions=None, prev_built=True, rel=1e-6, prev_hole_hours=(),
              prev_tail_complete=True, tail=None):
    """the producer card's (a)-(d) before any write. -> {'ok', 'lines', 'named'}"""
    import pyarrow.compute as pc
    lines, named, ok = [], [], True
    d0 = day0_us(day); ug = grid(day)
    t = _table(fills)
    inv = {k: v for k, v in coin_map.items() if v is not None}
    # (a) per coin, sum S01 + S02 over the valued points = sum px x sz of the taker PERP rows in those points' windows
    rows = []
    for tb, lo, hi in ((_table(prev_fills) if prev_built else None, d0 - BACK_US[5], d0 - 1), (t, d0 - BACK_US[5], d0 + DAY_US - BACK_US[5])):
        if tb is None:
            continue
        b = tb.column('block_time_us').to_numpy(zero_copy_only=False)
        m = (b > lo) & (b <= hi) & tb.column('taker').to_numpy(zero_copy_only=False).astype(bool)
        m &= _words(tb, 'coin_kind', 'PERP') == 'PERP'
        m &= np.isin(_words(tb, 'dir'), list(DIR_KIND))                       # (e) market-trade words only
        cn = _words(tb, 'coin')
        rows.append((b[m], cn[m], tb.column('px').to_numpy(zero_copy_only=False)[m] * tb.column('sz').to_numpy(zero_copy_only=False)[m]))
    b = np.concatenate([r[0] for r in rows]) if rows else np.zeros(0, np.int64)
    cn = np.concatenate([r[1] for r in rows]) if rows else np.zeros(0, object)
    usd = np.concatenate([r[2] for r in rows]) if rows else np.zeros(0)
    pt = np.searchsorted(ug - DELAY_US, b, side='left')                       # the first point whose u - 1 s >= b
    names = sorted(inv); code = {c: i for i, c in enumerate(names)}
    ccode = np.array([code.get(x, -1) for x in cn.tolist()], np.int64) if len(cn) < 50_000 else _codes(cn, code)
    for hc, oc in sorted(inv.items()):
        o = out.get(oc)
        if o is None:
            lines.append('(a) %s NOT WRITTEN: REFUSED' % oc); ok = False; continue
        val = o['empty_reason']['S01'] == ''
        keep = (ccode >= 0) & (pt < N_PTS)
        keep[keep] &= val[pt[keep]]
        break
    sums = np.bincount(ccode[keep], weights=usd[keep], minlength=len(names)) if len(cn) and out else np.zeros(len(names))
    for hc, oc in sorted(inv.items()):
        o = out.get(oc)
        if o is None:
            lines.append('(a) %s NOT WRITTEN: REFUSED' % oc); ok = False; continue
        val = o['empty_reason']['S01'] == ''
        want = float(sums[code[hc]]); got = float(np.nansum(o['S01'][val]) + np.nansum(o['S02'][val]))
        good = abs(got - want) <= rel * max(abs(want), 1.0)
        ok &= good
        lines.append('(a) %s S01+S02 %.6f raw %.6f %s' % (oc, got, want, 'MATCH' if good else 'DIFFER'))
    # (b) one taker row per tid
    if t is not None:
        tid = t.column('tid').to_numpy(zero_copy_only=False); tk = t.column('taker').to_numpy(zero_copy_only=False).astype(bool)
        u_all = np.unique(tid); u_tk, n_tk = np.unique(tid[tk], return_counts=True)
        zero = np.setdiff1d(u_all, u_tk); two = u_tk[n_tk > 1]
        lines.append('(b) tids %d, taker rows %d, tids with 0 taker rows %d, with 2+ %d' % (len(u_all), int(tk.sum()), len(zero), len(two)))
        if len(zero) or len(two):
            named.append('(b) tids without one taker row: 0 rows %s; 2+ rows %s' % (zero[:20].tolist(), two[:20].tolist()))
        dw = _words(t, 'dir'); kinds = _words(t, 'coin_kind', 'PERP')
        w, cnt = np.unique(dw[(kinds == 'PERP') & ~np.isin(dw, list(DIR_KIND))], return_counts=True)
        for x, y in zip(w, cnt):
            named.append('(c) UNMAPPED dir %r: %d rows' % (x, y))
        sz = t.column('sz').to_numpy(zero_copy_only=False); sp = np.abs(t.column('start_position').to_numpy(zero_copy_only=False))
        fl = np.nonzero((kinds == 'PERP') & np.isin(dw, ['Long > Short', 'Short > Long']) & (sz < sp))[0]
        for i in fl[:50]:
            named.append('(c) flip %r shorter than its position: tid %d sz %g |start_position| %g (a close only, by position)' % (dw[i], tid[i], sz[i], sp[i]))
        if len(fl) > 50:
            named.append('(c) flip rows shorter than their position: %d in all' % len(fl))
    # (c) per coin, snapshot interval and side: opened - closed coins = change of open interest
    if positions is not None and t is not None:
        ok &= _check_oi(day, t, _table(positions), inv, lines, named)
    # (d) every name of every coin: EMPTY HOLE exactly on the points whose window touches a HOLE span (TEST1 09:15:01Z), never a value
    ug1 = ug - DELAY_US
    hrs = [(0, h) for h in (hole_hours or [])]                                # (day offset, hour): independent of hole_points
    if prev_built:
        hrs += [(-1, h) for h in list(prev_hole_hours or [])]
    spans = [(d0 + off * DAY_US + h * HOUR_US, d0 + off * DAY_US + (h + 1) * HOUR_US) for off, h in hrs]
    tl = dict(tail or {})
    if prev_built and prev_tail_complete is False:
        spans += [((d0 - DELAY_US) if tl.get('prev_last_block_us') is None else tl['prev_last_block_us'] + 1, d0)]
    if tl.get('own_complete') is False:
        spans += [(tl['own_last_block_us'] + 1, d0 + DAY_US)]
    if not prev_built and day != FIRST_DAY:
        spans += [(d0 - DAY_US, d0)]
    want = {}
    for w in (5, 60):
        m = np.zeros(N_PTS, bool)
        for a_, z in spans:                                                     # the points u with u - 1 s >= a and u - back < z
            i0 = np.searchsorted(ug1, a_, side='left'); i1 = np.searchsorted(ug - BACK_US[w], z, side='left')
            m[i0:i1] = True
        want[w] = m
    for oc, o in sorted(out.items()):
        for nm in NAMES:
            e = np.asarray(o['empty_reason'][nm], object) == 'HOLE'; v = np.asarray(o[nm], float)
            bad = int((e != want[WINDOW_S[nm]]).sum()); valued = int(np.isfinite(v[want[WINDOW_S[nm]]]).sum())
            if bad or valued:
                ok = False
                lines.append('(d) %s %s HOLE points %d, expected %d, valued inside HOLE %d: REFUSED' % (
                    oc, nm, int(e.sum()), int(want[WINDOW_S[nm]].sum()), valued))
    lines.append('(d) HOLE hours %s: %d points (5 s names), %d (60 s names) per coin' % (list(hole_hours or []), int(want[5].sum()), int(want[60].sum())))
    return {'ok': bool(ok), 'lines': lines, 'named': named}


def _codes(words, code):
    """object words -> int codes by code (-1 when absent), through np.unique (one Python step per distinct word)"""
    u, inv_ = np.unique(words.astype(str), return_inverse=True)
    return np.array([code.get(x, -1) for x in u.tolist()], np.int64)[inv_]


def _check_oi(day, t, P, inv, lines, named):
    """raw check (c): per coin and snapshot interval [b_k, b_k+1) and per side, sum of opened - closed coins over the fills of those blocks
    equals the change of the long (short) open interest between the snapshots, within 1e-9 relative plus one size step"""
    ok = True
    bn = P.column('block_number').to_numpy(zero_copy_only=False); co = _words(P, 'coin')
    szi = P.column('szi').to_numpy(zero_copy_only=False).astype(float)
    tc = _words(t, 'coin'); tb = t.column('block_number').to_numpy(zero_copy_only=False); kinds = _words(t, 'coin_kind', 'PERP')
    dw = t.column('dir').combine_chunks().dictionary_encode()
    a = {'dk': np.array([DIR_KIND.get(w, UNMAPPED) for w in dw.dictionary.to_pylist()], np.int64)[dw.indices.to_numpy(zero_copy_only=False)],
         'sz': t.column('sz').to_numpy(zero_copy_only=False).astype(float), 'sp': t.column('start_position').to_numpy(zero_copy_only=False).astype(float),
         'buy': _words(t, 'side') == 'B'}
    ol, os_, cl, cs, _, dis = split(a)                                         # every perp row, UNMAPPED included (PRODUCER V3 (c))
    if dis.any():
        named.append('(c) DIR_DISAGREE rows: %d (liquidation counterparties expected)' % int((dis & (kinds == 'PERP')).sum()))
    names = sorted(inv); code = {c: i for i, c in enumerate(names)}
    fc = np.where(kinds == 'PERP', _codes(tc, code), -1); pc_ = _codes(co, code)
    fo = np.lexsort((tb, fc)); fcs = fc[fo]; fb = tb[fo]
    po = np.argsort(pc_, kind='mergesort'); pcs = pc_[po]
    srt = {k: x[fo] for k, x in (('ol', ol), ('os', os_), ('cl', cl), ('cs', cs))}   # slices summed directly (a running sum drifts)
    szs = a['sz'][fo]
    for hc, oc in sorted(inv.items()):
        ci = code[hc]
        p0, p1 = np.searchsorted(pcs, ci, 'left'), np.searchsorted(pcs, ci, 'right')
        bnc, szc = bn[po[p0:p1]], szi[po[p0:p1]]
        snaps = np.unique(bnc)
        if len(snaps) < 2:
            continue
        L = np.array([szc[(bnc == s) & (szc > 0)].sum() for s in snaps]); S = np.array([-szc[(bnc == s) & (szc < 0)].sum() for s in snaps])
        f0, f1 = np.searchsorted(fcs, ci, 'left'), np.searchsorted(fcs, ci, 'right')
        zz = szs[f0:f1]; step = float(zz[zz > 0].min()) if (zz > 0).any() else 0.0
        for k in range(len(snaps) - 1):
            r0 = f0 + np.searchsorted(fb[f0:f1], snaps[k], 'left'); r1 = f0 + np.searchsorted(fb[f0:f1], snaps[k + 1], 'left')
            sm = {x: srt[x][r0:r1].sum() for x in srt}
            dl, ds = float(sm['ol'] - sm['cl']), float(sm['os'] - sm['cs'])
            for side, d_f, d_oi in (('long', dl, L[k + 1] - L[k]), ('short', ds, S[k + 1] - S[k])):
                good = abs(d_f - d_oi) <= 1e-9 * max(abs(d_oi), 1.0) + step
                ok &= good
                if not good:
                    lines.append('(c) %s %s blocks [%d, %d): fills %.6f, OI change %.6f DIFFER' % (oc, side, snaps[k], snaps[k + 1], d_f, d_oi))
        lines.append('(c) %s %d snapshot intervals checked' % (oc, len(snaps) - 1))
    return ok


# ---------------------------------------------------------------- write (lab3 ONE FORMAT, candidate store only after release + START PASS)
LAB3_CODE = os.path.realpath(os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', '..', '..', 'LAB3', 'code'))
CANDIDATE_ROOT = '${HOME_DIR}/volat_store/candidate_days'
VALUE_KIND = {'float': 1, 'whole': 2}
CATALOG = {'X1.HLFLOWX.%s' % n: {'kind': 'CLOCK', 'clock': 5, 'exact_k': False, 'scope': 'coin'} for n in NAMES}   # until METRICS_V1 rows land


def _rows(out_day, day, name, coin):
    o = out_day[coin]; v = np.asarray(o[name], np.float64); e = o['empty_reason'][name]; n = len(v)
    ok = e == ''
    bits = np.full(n, None, object); bits[ok] = v[ok].view(np.uint64).tolist() if ok.any() else []
    return {'day': np.full(n, int(day), np.int64), 'as_of_us': o['u_us'], 'known_at_us': o['u_us'],
            'value_kind': np.where(ok, VALUE_KIND[KINDS[name]], 0).astype(np.int64), 'value_bits': bits,
            'value_txt': np.full(n, None, object), 'empty_reason': np.where(ok, '', e).astype(object), 'stale': np.zeros(n, np.int64)}


def write_day(day, out, root, coins, sources, prev_out=None, seal=None, catalog=None):
    """the part X1.HLFLOWX of day D through lab3.write.write_part (D-1's rows first when prev_out is given, as HLPX)"""
    if LAB3_CODE not in os.sys.path:
        os.sys.path.insert(0, LAB3_CODE)
    from lab3 import write as W
    prev = str(W._prev(int(day)))
    codes = {}
    for n in NAMES:
        per = {}
        for c in coins:
            parts = ([_rows(prev_out, prev, n, c)] if prev_out is not None and c in prev_out else []) + ([_rows(out, day, n, c)] if c in out else [])
            if parts:
                per[c] = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
        code = {'step': 5, 'kind': 'NUMBER', 'rows': per}
        if prev_out is None:
            code['no_prev'] = True
        codes['X1.HLFLOWX.%s' % n] = code
    return W.write_part(root, int(day), 'X1.HLFLOWX', codes, list(coins), catalog=catalog or CATALOG, sources=sources, seal=seal)


# ---------------------------------------------------------------- one day from the reader
READ_COLS = ['block_time_us', 'block_number', 'coin', 'coin_kind', 'px', 'sz', 'side', 'taker', 'start_position', 'dir', 'tid', 'account']


def inputs_of(day, coin_map, purpose='research', cols_root=None):
    """D's and D-1's fills through hl_node_read.read and its manifests (HLPX's inputs_of with the HLFLOWX columns)"""
    here = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    if here not in os.sys.path:
        os.sys.path.insert(0, here)
    import hl_node_read as HN
    import prod_HLPX_v1 as PX
    from labcore import ids
    prev = (dt.datetime.strptime(day, '%Y%m%d') - dt.timedelta(days=1)).strftime('%Y%m%d')
    root = cols_root or HN.OUT_ROOT; hl = sorted(k for k, v in coin_map.items() if v is not None)
    got = {}
    for d in (day, prev):
        m = PX.manifest_of(d, root)
        if m is None:
            got[d] = (None, None, None); continue
        p = os.path.join(root, 'fills', 'day=%s' % d, 'part.parquet')
        if ids.sha16_file(p) != m['part_sha16']:
            raise ValueError('fills %s: converted file sha16 differs from its manifest: refused' % d)
        got[d] = (HN.read(d, 'fills', READ_COLS, hl, purpose=purpose, root=root), m['hole_hours'], m)
    if got[day][0] is None:
        raise FileNotFoundError('fills %s not converted: refused' % day)
    src = {}
    for d in (day, prev):
        m = got[d][2]
        if m is not None:
            src['hl_node_cols/fills/day=%s/part.parquet' % d] = m['part_sha16']
            src.update({'hl_node_data/node_fills_by_block/%s' % k: v['sha16'] for k, v in m['raw'].items()})
    pm, dm = got[prev][2], got[day][2]
    for d, m in ((day, dm), (prev, pm)):
        if m is not None and ('tail_complete' not in m or 'own_last_block_time_us' not in m):
            raise ValueError('fills %s: manifest without tail_complete / own_last_block_time_us: refused (LAB1 08:15Z)' % d)
    tail = {'own_complete': bool(dm['tail_complete']), 'own_last_block_us': int(dm['own_last_block_time_us']),
            'prev_last_block_us': int(pm['own_last_block_time_us']) if pm else None}
    return dict(fills=got[day][0], hole_hours=got[day][1], prev_fills=got[prev][0], prev_hole_hours=got[prev][1] or [],
                prev_built=got[prev][0] is not None, prev_tail_complete=bool(pm['tail_complete']) if pm else True, tail=tail, sources=src)


def run_day(day, coin_map, root=CANDIDATE_ROOT, purpose='research', cols_root=None, write=True, positions=None):
    """compute, raw_check, then (write=True) write day D; refused before any write when the raw check fails -> (out, raw_check, index)"""
    I = inputs_of(day, coin_map, purpose, cols_root)
    out = compute_day(day, I['fills'], I['prev_fills'], I['hole_hours'], I['prev_hole_hours'], coin_map, I['prev_built'],
                      I['prev_tail_complete'], I['tail'])
    rc = raw_check(day, out, I['fills'], I['prev_fills'], I['hole_hours'], coin_map, positions, I['prev_built'],
                   prev_hole_hours=I['prev_hole_hours'], prev_tail_complete=I['prev_tail_complete'], tail=I['tail'])
    if not rc['ok']:
        raise ValueError('HLFLOWX %s raw_check failed, nothing written: %s' % (day, '; '.join(l for l in rc['lines'] if 'DIFFER' in l or 'REFUSED' in l)[:800]))
    ix = write_day(day, out, root, sorted(out), I['sources']) if write else None
    return out, rc, ix
