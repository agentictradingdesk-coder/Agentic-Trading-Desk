"""prod_FLOWX_v1.py (PB4, edition 1, 18 Oct 2026; DRAFT in PB4's sandbox for METRIC_AUDIT's tests; placed in layer 0 only by the lead and
the JUDGE). THE FLOWX PRODUCER (trade flow, Binance USD-M: trades, aggTrades, book_ticker) on the 5 s grid, to the contract of
PRODUCER_BUILD_WORKPACKAGE_V1 section 3 (addon_contract_v1 6fe95d01f164365f) from the cards team/RAWCHECK/notes/BUILD/FLOWX (CARDS below:
every card and PRODUCER_FLOWX at edition 6, BED 18 Oct 2026). F17 is LOW: not built.
EDITION 4 (EDGE1, 19 Oct 2026; kanban 4.20; the owner's YES 21:10 Berlin and his rule 21:29 Berlin: 'a few minutes missing a day is
accepted; a minute we cannot rebuild is UNKNOWN (marked), never a wrong value'). The archive's trades files drop some trades on busy
weekday minutes; Binance's 1-min klines and the year's B1 count them (EDGE2 J20260369, J20260372: the file + the rows below = the kline
in every minute of 25 and 26 Sep, ETH and BTC). So phase A completes D's trades tape from D's aggTrades (add_rows):
- an aggTrade (its value and id range good, as agg_tape; a repeated agg id once) with NONE of its ids in the trades file adds ONE row
  (add 1): stamp T, its side (is_buyer_maker: the taker sold), its price, its whole quantity;
- an aggTrade with SOME of its ids missing (partly missing) adds ONE gap row (add 2): stamp T, its side, its price, quantity = its
  quantity less the quantity of its trades present in the file (each id once), only when above 0 and none of its present rows is bad;
- every added row: arrival = the latest arrival of the first trade id present after the aggTrade's last id (no lookahead; the day's
  last arrival when none), never before T nor before the arrival of its own present trades; no trade id (-1: the aggTrades' own
  arrivals, F1 to F10 and check b stay ed3's); line = the line of the present row with the largest id up to its last id (-1 when none),
  so it sorts right after that row; the tape's scales raised only when an added value needs finer ones (exact);
- added rows carry dollars and amounts (and their price for raw check a's close, C13 S01, only), never a trade COUNT nor presence:
  they are in every sum of dollars or amounts (check a, F11 to F15); they are never in the live spans of B1 rule 9 (an added row was
  not received: the seen state stays the file's, so no NO_FILE, SHORT_HISTORY, TRADES_HOLE, THIN_FEED or BAD_INPUT of ed3 goes away),
  reader v6's minute counts (the thin state), F16's last 1,000 trades or the CARRY's count head and tail. A CARRY with no added row
  is ed3's, byte for byte.
Then phase B compares raw check a and c with the year at D's minute ends (raw_checks' own comparisons, _e4_minutes); a coin-minute
still different where our value stands is a HOLE, by its cause (EDGE1 main 20:2xZ, EDGE2's finding 1):
- check a (B1 S01, S02, C13 S01 the close: the trades tape): a hole of the coin's trades tape: its live spans are cut over the open
  (m - 60 s, m + 60 s), so every value whose window touches the minute is UNKNOWN with B1 rule 9's TRADES_HOLE (a span window starting
  less than 60 s after the minute too); the points m - 60 s and m + 60 s keep their state;
- check c (C13 S05, the book mid in force): a hole of the coin's book: no mid is in force over the open (m - 60 s, m + 60 s), so S14
  and S15 (the only names on the book mid) are BOOK_HOLE where their 61 mid times touch it; every trades value stays;
no new reason, the cards unchanged. A test that plants the seen state (inp['plant_seen'], the cards' 'seen state planted') gets
neither cut: the planted state is the test's own, so both cuts share one guard (BED 20:37Z); the rows still name the holes.
Where ours is already empty the minute is 'lost' (by cause too). A value whose window reaches back
to 00:00 keeps its card's own rule: S11 (F11) is checked at its point, so after a hole it is valued again with GAPS=<n> counting the
unseen points; S13 (F13) is UNKNOWN only for the quarter hour whose first 10 s the cut touches. raw_checks names the added rows per
coin-day and minute (not_in and gap apart), the holes and the lost minutes by cause ('ed4 unknown a', 'ed4 unknown c'), compares the
rest as before, and refuses at RAWC_BAD_HOURS (4) UTC hours holding a hole or lost minute of either cause (the gross guard) or on any
check b difference, as before.
REV B (EDGE1 main 21:1xZ, staged for LAB1's ruling on option (b); ed4 b430ab1c without it): a coin whose aggTrades file of D is
NO_FILE (no zip: nothing to rebuild its dropped trades from), or whose trades file is, keeps its holes and lost minutes UNKNOWN as above
(TRADES_HOLE, BOOK_HOLE) and is named per coin ('ed4 unknown a, no aggTrades': '<coin> <n> minutes'; 'ed4 unknown c, ...' for the book),
but those minutes do NOT count in RAWC_BAD_HOURS: the gross guard counts the hours of the coins with both files only. A BROKEN or EMPTY
file is a file (it counts). Nothing else changes.
REV C (BED 21:55:43Z, EDGE1 main 22:0xZ; needed for the rebuild): the COMPARED differences of every coin (a valued minute off the year
that is no hole or lost minute; none by construction) count in RAWC_BAD_HOURS, a coin missing a file included: only that coin's holes
and lost minutes leave the guard, so a wrong value on it counts as on any coin and 4 hours of them stop the day. Nothing else changes.

HOW (every rule is a card's; the line names it):
- inputs only through inp (a producer never opens a file): inp['packs']['trades'][coin] (prod_reader_trades_v2: t, arr, side, px, units,
  bad, dup, line, id, meta has/pp/qp/rows), inp['packs']['agg_trades'][coin] (the aggTrades reader, not written yet: agg_id, T, px, qty,
  first_id, last_id, maker, meta has or status, pp, qp), inp['packs']['book_ticker'][coin] (prod_reader_book_ticker_v2 or v3: t, arr,
  bid_px, ask_px, bad, meta status, pp), inp['fit']['FLOWX'] = {'floor_usd': {coin: float or NaN}} (the fit table of D, O-FLOWX-2 B).
- R1 (rows with no stamp, the readers' -1): trades, aggTrades and book rows follow the C13 family: the row is passed over, in no window,
  never in force, no flag (prod_C13_v3 50cb8805 line 142; PRODUCER_FLOWX ed5 implementation, F14 E14, F15 E13).
- seen (B1 rule 9, CARD_B1_V7 4a44d707 and prod_B1_v3 Tape.part, last1000; alive and thin of prod_reader_liquidations_v6 on the same trades
  rows): NO_FILE, SHORT_HISTORY, TRADES_HOLE, THIN_FEED, BAD_INPUT in that order; a point window (60 s) at u only, a longer window through
  [start, u]; the thin state of a minute is reader v6's rule C (base = the median of D-1's minute counts, the state carried from D-1's
  depth-0 run), so it is set in phase B from the CARRY.
- exact: dollars, sums, signs and floors on the readers' integers; one float64 at the end.
- phase A (D's packs only, days in parallel): the D rows of every card, the values at the points 00:00:05 to 24:00:00 from D's rows alone,
  D's minute counts, live spans, bad rows, D's p99 of aggTrade dollars (for the fit table of D + 1) and the tails for the CARRY.
- phase B (day after day): the CARRY of D - 1 in; the seen state; every point whose window reaches into D - 1 recomputed from the CARRY's
  rows and D's rows (the 00:00:00 point with D's rows at exactly 00:00:00.000000 among them, EDGE2 C4); F3, F12 (the pour needs V_D) and
  the MARKET names; the CARRY of D out (its sha16 is the day job's).
OUTPUT (addon_contract_v1 edition 3, e855bb88f6a1848f): names = {Snn: dict(value, empty, stale, known_at, flags, flag_args)}: scope coin
[len(coins) x 17,280], scope market (S04, S05, S07 to S09) [1 x 17,280]; flag_args = {'AGG_IDS_MISSING=<n>': int64, 'COVERAGE=<n>',
'GAPS=<n>', 'N=<n>': int64, 'PERIOD=<hh_mm>': str 'hh:mm'} where the bit is set (C1).
"""
import math
import os
import sys
from fractions import Fraction

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (_HERE, os.path.join(_HERE, '..', '..', 'EDGE1', 'proposals', 'addon')):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.append(_p)
import addon_grid_v3 as G          # noqa: E402  (K: a9a28f89a107e236)
import addon_contract_v1 as C      # noqa: E402  (6fe95d01f164365f)

GROUP = 'FLOWX'
EDITION = 4      # ed4 (EDGE1, 19 Oct 2026; kanban 4.20): the docstring head. ed3 below.
ED4_REV = 'c'    # ed4 rev c = rev b (holes and lost minutes of a coin missing a file out of the guard) + REV C (BED: every compared one in)
# ed3 (EDGE1, 19 Oct 2026; the owner 13:19 and 13:25 Berlin: FLOWX built now): = d69d17ca6c041a99 (PB4) with ONLY raw_checks'
                 # refusal by the hour rule (EDGE1 ruling 11:23Z, POSX's): a day is refused at RAWC_BAD_HOURS or more UTC hours holding a
                 # minute that differs in checks a or c, pooled over coins; check b (aggTrades against trades) refuses on any difference, as
                 # before; the differing hours are a row ('hours a c', 'ALL'); no value is touched
RAWC_BAD_HOURS = 4
_B = 'team/RAWCHECK/notes/BUILD/FLOWX/'
CARDS = {
    'F1': (_B + 'F1_V1.yaml', '686738d8c85f86fd'), 'F2': (_B + 'F2_V1.yaml', 'a2b21d4048c4d9c4'),
    'F3': (_B + 'F3_V1.yaml', '6fb7fa5caa301525'), 'F4': (_B + 'F4_V1.yaml', '65d8bff968892174'),
    'F5': (_B + 'F5_V1.yaml', '5f7d4155b0644d23'), 'F6': (_B + 'F6_V1.yaml', '948a022832cc7376'),
    'F7': (_B + 'F7_V1.yaml', '2d5252ee0e8f24d1'), 'F8': (_B + 'F8_V1.yaml', 'bc172a073f5e5289'),
    'F9': (_B + 'F9_V1.yaml', '7e9df05058db38ee'), 'F10': (_B + 'F10_V1.yaml', '855df1d09c42dc31'),
    'F11': (_B + 'F11_V1.yaml', 'dc21769ca1967e94'), 'F12': (_B + 'F12_V1.yaml', '006cbcfc0cdbb652'),
    'F13': (_B + 'F13_V1.yaml', '26b929723cf21ae9'), 'F14': (_B + 'F14_V1.yaml', '686746062e7bc32f'),
    'F15': (_B + 'F15_V1.yaml', 'e18a3ecfdec017d3'), 'F16': (_B + 'F16_V1.yaml', '31de27de8341f47e'),
    'F17': (_B + 'F17_V1.yaml', 'fcbd561e211610b4'), 'PRODUCER': (_B + 'PRODUCER_FLOWX_V1.yaml', 'e77a0317e602160a'),
}

US = 1_000_000
STEP = 5 * US
MIN = 60 * US
DAY = 86_400 * US
NP = 17_280
BIG = 1 << 52

SEEN5 = ['NO_FILE', 'SHORT_HISTORY', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT']
SEEN4 = ['NO_FILE', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT']                 # edition 6 (F1 to F5): SHORT_HISTORY cannot fire on a time window
AGGF = ['AGG_IDS_MISSING=<n>', 'AGG_NOT_IN_TRADES']
AGGF6 = AGGF + ['NO_RATE_BASE', 'DUPLICATE_ROW']
MKT = SEEN5 + ['NO_HISTORY', 'NO_ROSTER', 'ALL_COINS_EMPTY']
MKT6 = SEEN4 + ['NO_HISTORY', 'NO_ROSTER', 'ALL_COINS_EMPTY']
MKTF6 = ['COVERAGE=<n>', 'AGG_IDS_MISSING:<coin_n>', 'AGG_NOT_IN_TRADES:<coins>', 'NO_RATE_BASE:<coins>', 'DUPLICATE_ROW:<coins>',
         'BAD_INPUT:<coins>']                                                  # B1 rule 18 per coin counted ('BTC=1|ETH=2', 'BTC|ETH')


def _n(label, reasons, flags, mx, kind='float', scope='coin'):
    return dict(label=label, scope=scope, grid='5s', kind=kind, decimals=None, reasons=list(reasons), flag_words=list(flags), phase='B',
                max_staleness_s=mx)


NAMES = {
    'S01': _n('bn_whale_agg_net_usd_5m', SEEN4 + ['NO_HISTORY'], AGGF6, 300),
    'S02': _n('bn_retail_agg_net_usd_5m', SEEN4 + ['NO_HISTORY'], AGGF6, 300),
    'S03': _n('bn_whale_agg_net_change_usd_5m', SEEN4 + ['NO_HISTORY'], AGGF6, 300),
    'S04': _n('bn_whale_agg_breadth_5m', MKT6, MKTF6, 300, scope='market'),
    'S05': _n('bn_whale_agg_change_breadth_5m', MKT6, MKTF6, 300, scope='market'),
    'S06': _n('bn_whale_agg_net_usd_last1000', SEEN5 + ['NO_HISTORY'], AGGF6, 3600),
    'S07': _n('bn_whale_agg_block_breadth', MKT, MKTF6, 3600, scope='market'),
    'S08': _n('bn_whale_agg_block_p10_usd', MKT, MKTF6, 3600, scope='market'),
    'S09': _n('bn_whale_agg_block_sell_share', MKT, MKTF6, 3600, scope='market'),
    'S10': _n('bn_agg_trade_count_1m', ['NO_ROSTER'] + SEEN4, AGGF6, 60, kind='whole'),
    'S11': _n('bn_cvd_taker_net_usd_day', ['NO_ROSTER'] + SEEN4, ['GAPS=<n>', 'NO_RATE_BASE', 'DUPLICATE_ROW'], 60),
    'S12': _n('bn_vpin_taker_50b', ['NO_ROSTER'] + SEEN4 + ['NO_HISTORY'], ['NO_RATE_BASE', 'DUPLICATE_ROW'], 86400),
    'S13': _n('bn_qh_first10s_taker_imb', ['NO_ROSTER'] + SEEN4 + ['NO_TRADES'], ['PERIOD=<hh_mm>', 'NO_RATE_BASE', 'DUPLICATE_ROW'], 905),
    'S14': _n('bn_kyle_lambda_bps_per_musd_60m', SEEN4 + ['BOOK_HOLE', 'ZERO_FLOW_VAR'], ['SKIPPED_BAD_ROW', 'NO_RATE_BASE', 'DUPLICATE_ROW'], 30),
    'S15': _n('bn_amihud_bps_per_musd_60m', SEEN4 + ['BOOK_HOLE', 'NO_VOLUME'], ['N=<n>', 'SKIPPED_BAD_ROW', 'NO_RATE_BASE', 'DUPLICATE_ROW'], 30),
    'S16': _n('bn_roll_spread_bps_1000t', SEEN5 + ['NONNEG_COV'], ['NO_RATE_BASE', 'DUPLICATE_ROW'], 3600),
}
MARKET_NAMES = ('S04', 'S05', 'S07', 'S08', 'S09')
# the internal reason codes of each name (1..5 = SEEN5, then the name's own), mapped to the card's list at the output
INTW = {s: SEEN5 + ['NO_HISTORY'] for s in ('S01', 'S02', 'S03', 'S06', 'S12')}
INTW.update({s: SEEN5 + ['NO_HISTORY', 'NO_ROSTER', 'ALL_COINS_EMPTY'] for s in MARKET_NAMES})
INTW.update(S10=list(SEEN5), S11=list(SEEN5), S13=SEEN5 + ['NO_TRADES'], S14=SEEN5 + ['BOOK_HOLE', 'ZERO_FLOW_VAR'],
            S15=SEEN5 + ['BOOK_HOLE', 'NO_VOLUME'], S16=SEEN5 + ['NONNEG_COV'])
COIN_NAMES = tuple(s for s in NAMES if s not in MARKET_NAMES)
STALE_WORDS = ('TRADES_HOLE', 'THIN_FEED')

NEEDS = dict(
    readers={'trades': ['t', 'arr', 'side', 'px', 'units', 'bad', 'dup', 'line', 'id'],
             'agg_trades': ['agg_id', 'T', 'px', 'qty', 'first_id', 'last_id', 'maker'],
             'book_ticker': ['t', 'arr', 'bid_px', 'ask_px', 'bad']},
    year={'B1': ['S01', 'S02'], 'C13': ['S01', 'S05']},          # the raw check only (PRODUCER_FLOWX raw_check)
    addon={}, files={}, window_days=30, carry=True, stats={'FLOWX': 30}, chunk=True)        # the floor: fit() from 30 days of stats()

# windows (cards' words)
W_F1 = 300 * US        # F1, F2: (u - 300 s, u]
W_F10 = 60 * US        # F10: (u - 60 s, u]
N_F6 = 1000            # F6: the last 1,000 aggTrades
N_F16 = 1000           # F16: the last 1,000 trades
W_BAR = 60 * US        # F14, F15: bars of 60 s
N_BAR = 60             # 60 bars
CAP_BOOK = 30 * US     # F14, F15: a book row stamped more than 30 s before t is BOOK_HOLE
QH = 900 * US          # F13: quarter hours
QH_BIN = 10 * US       # F13: the first 10 s
N_VPIN = 50            # F12: the last 50 buckets, V = D-1's volume / 50
W_SEEN = 60 * US       # B1 rule 9: a trade in [u - 60 s, u] received by u
THIN_START, THIN_RECOVER, THIN_RUN = 0.01, 0.20, 5      # prod_reader_liquidations_v6 LiqReader (rule C)
HIST_US = 3600 * US + 2 * MIN                            # the time tail the CARRY keeps (F14, F15's hour, its seen points)
TAIL_N = 1000          # the count tails (F6, F16)


def day0(D):
    return C.day0_us(D)


def points(D):
    """the written points of D: 00:00:00, 00:00:05, ..., 23:59:55"""
    return C.grid(D, '5s')


# ---------------------------------------------------------------------------------------------------------------- statuses and tapes
def status(pack):
    """'OK', 'EMPTY' or 'NO_FILE' of a reader pack (a missing pack is NO_FILE)"""
    if pack is None:
        return 'NO_FILE'
    m = pack.get('meta', {}) or {}
    st = m.get('status')
    if st in ('OK', 'EMPTY', 'NO_FILE'):
        return st
    if st == 'BROKEN':
        return 'NO_FILE'                                                                     # the aggTrades reader's BROKEN (open for EDGE1)
    if not m.get('has', False):
        return 'NO_FILE'
    n = m.get('rows')
    if n is None:
        k = next((k for k in ('t', 'T') if k in pack), None)
        n = len(pack[k]) if k else 0
    return 'OK' if n else 'EMPTY'


def _i64(a):
    return np.asarray(a, dtype=np.int64)


def _rescale(a, k):
    """an int64 array times 10^k (k >= 0), refused at 2^62"""
    a = _i64(a)
    if k == 0 or not len(a):
        return a.copy()
    f = 10 ** int(k)
    if len(a) and int(np.abs(a).max()) * f >= (1 << 62):
        raise OverflowError('rescale beyond 2^62')
    return a * f


def trades_tape(pack):
    """D's trade rows, the stampless passed over (R1, C13 family): dict t, arr, side, px, units, qty, bad, dup, line, id, pp, qp"""
    st = status(pack)
    keys = ('t', 'arr', 'side', 'px', 'units', 'bad', 'dup', 'line', 'id')
    if st != 'OK':
        z = {k: np.zeros(0, np.int64) for k in keys}
        z['bad'] = np.zeros(0, bool); z['dup'] = np.zeros(0, bool); z['side'] = np.zeros(0, np.int8)
        z.update(qty=np.zeros(0, np.int64), pp=0, qp=0, status=st, add=np.zeros(0, np.int8))
        return z
    m = pack['meta']
    t, a = _i64(pack['t']), _i64(pack['arr'])
    keep = (t >= 0) & (a >= 0)                                                             # M:r1_no_stamp_passed_over
    out = {k: np.asarray(pack[k])[keep] for k in keys if k in pack}
    if 'id' not in out:
        out['id'] = np.full(int(keep.sum()), -1, np.int64)
    out['t'], out['arr'] = t[keep], a[keep]
    out['units'] = _i64(out['units']); out['px'] = _i64(out['px'])
    out['bad'] = np.asarray(out['bad'], bool); out['dup'] = np.asarray(out['dup'], bool)
    out['side'] = np.asarray(out['side'], np.int8); out['line'] = _i64(out['line']); out['id'] = _i64(out['id'])
    good = ~out['bad'] & (out['px'] > 0)
    q = np.zeros(len(out['t']), np.int64)
    q[good] = out['units'][good] // out['px'][good]                                        # units = px x amount (the reader)
    out.update(qty=q, pp=int(m.get('pp', 0)), qp=int(m.get('qp', 0)), status=st, add=np.zeros(len(out['t']), np.int8))
    return out


def add_rows(tt, tpack, apack, d0):
    """ED. 4 (the docstring head): D's trades tape completed from D's aggTrades: a not_in aggTrade adds one row of its whole quantity
    (add 1), a partly missing one a gap row (add 2). -> (tape, e4: n_notin, n_gap, T_notin, T_gap (their stamps), rescaled, no_ids)"""
    z = np.zeros(0, np.int64)
    e4 = dict(n_notin=np.int64(0), n_gap=np.int64(0), T_notin=z, T_gap=z, rescaled=np.int64(0), no_ids=np.int64(0))
    if tt.get('status') != 'OK' or tpack is None or status(apack) != 'OK':
        return tt, e4
    fid = _i64(tpack['id']) if 'id' in tpack else z
    ok = fid >= 0
    if not ok.any():                                                                         # no trade ids: presence cannot be told, nothing added
        e4['no_ids'] = np.int64(1)
        return tt, e4
    # the trades FILE's rows (stampless, bad and repeated rows are present too), each id once (its first row)
    fpx, fun, fbad = _i64(tpack['px']), _i64(tpack['units']), np.asarray(tpack['bad'], bool)
    uid, first = np.unique(fid[ok], return_index=True)
    io = np.flatnonzero(ok)[first]
    ubad = fbad[io] | (fpx[io] <= 0)
    uq = np.where(ubad, 0, fun[io] // np.where(fpx[io] > 0, fpx[io], 1)).astype(np.int64)  # the amount at the file's qp (units = px x amount)
    cq = np.concatenate([[0], np.cumsum(uq)]).astype(np.int64)
    cb = np.concatenate([[0], np.cumsum(ubad)]).astype(np.int64)
    T = _i64(apack['T']); keep = T >= 0
    if 'badk' in apack:
        keep &= (np.asarray(apack['badk'], np.int64) & 3) == 0                               # a bad value or id range: passed over (as agg_tape)
    elif 'bad' in apack:
        keep &= ~np.asarray(apack['bad'], bool)
    f, l = _i64(apack['first_id']), _i64(apack['last_id'])
    apx, aq = _i64(apack['px']), _i64(apack['qty'])
    keep &= (f >= 0) & (l >= f) & (apx > 0) & (aq > 0)
    ki = np.flatnonzero(keep)
    if not len(ki):
        return tt, e4
    _, fa = np.unique(_i64(apack['agg_id'])[ki], return_index=True)
    ki = np.sort(ki[fa])                                                                     # a repeated agg id once, in file order
    T, f, l, apx, aq = T[ki], f[ki], l[ki], apx[ki], aq[ki]
    side = np.where(np.asarray(apack['maker'], bool)[ki], -1, 1).astype(np.int8)            # M:side_maker_true_taker_sold
    lo = np.searchsorted(uid, f, 'left'); hi = np.searchsorted(uid, l, 'right')
    cnt = hi - lo; nids = l - f + 1
    sq = cq[hi] - cq[lo]; anybad = (cb[hi] - cb[lo]) > 0
    ma = apack.get('meta') or {}
    ppa, qpa = int(ma.get('pp', 0)), int(ma.get('qp', 0))
    pp, qp = int(tt['pp']), int(tt['qp'])
    qs = max(qp, qpa)                                                                        # the gap at a scale both hold exactly
    q_need = aq * 10 ** (qs - qpa)
    gapq = q_need - sq * 10 ** (qs - qp)
    notin = cnt == 0
    gap = (cnt > 0) & (cnt < nids) & (~anybad) & (gapq > 0)
    sel = notin | gap
    if not sel.any():
        return tt, e4
    T, f, l, apx, side = T[sel], f[sel], l[sel], apx[sel], side[sel]
    kind = np.where(notin[sel], 1, 2).astype(np.int8)
    q = np.where(notin[sel], q_need[sel], gapq[sel])                                         # at 10^qs
    pp2 = pp if (ppa <= pp or not np.any(apx % 10 ** (ppa - pp))) else ppa                    # the tape's scales, raised only when needed
    qp2 = qp if (qs <= qp or not np.any(q % 10 ** (qs - qp))) else qs
    out = dict(tt)
    if pp2 > pp or qp2 > qp:
        out['px'] = _rescale(out['px'], pp2 - pp); out['qty'] = _rescale(out['qty'], qp2 - qp)
        out['units'] = _rescale(out['units'], pp2 + qp2 - pp - qp)
        out['pp'], out['qp'] = pp2, qp2
        e4['rescaled'] = np.int64(1)
    px_add = apx * 10 ** (pp2 - ppa) if pp2 >= ppa else apx // 10 ** (ppa - pp2)
    q_add = q * 10 ** (qp2 - qs) if qp2 >= qs else q // 10 ** (qs - qp2)
    if int(np.abs(px_add).max()) * int(np.abs(q_add).max()) >= (1 << 62):
        raise OverflowError('ed4 add_rows: an added row beyond 2^62 units')
    # the arrival (no lookahead): the first present id after the last id; never before T or the aggTrade's own present trades
    tid, tarr, tln = _i64(tt['id']), _i64(tt['arr']), _i64(tt['line'])
    okt = tid >= 0
    o = np.lexsort((tarr[okt], tid[okt]))
    sid, sarr, sln = tid[okt][o], tarr[okt][o], tln[okt][o]
    last = int(tarr.max()) if len(tarr) else -1
    a_next = np.full(len(T), last, np.int64); a_own = np.full(len(T), -1, np.int64); line = np.full(len(T), -1, np.int64)
    if len(sid):
        j = np.searchsorted(sid, l, 'right')
        has = j < len(sid)
        nid = sid[np.minimum(j, len(sid) - 1)]
        k = np.searchsorted(sid, nid, 'right') - 1                                           # that id's latest arrival
        a_next = np.where(has, sarr[np.maximum(k, 0)], last)
        lo2 = np.searchsorted(sid, f, 'left'); hi2 = np.searchsorted(sid, l, 'right')
        own = hi2 > lo2
        if own.any():
            a_own[own] = _range_max(sarr, lo2[own], hi2[own])
        p = hi2 - 1                                                                          # the present row with the largest id up to l
        line = np.where(p >= 0, sln[np.maximum(p, 0)], -1)
    arr = np.maximum(np.maximum(a_next, a_own), T)
    n = len(T)
    add = dict(t=T, arr=arr, side=side, px=px_add, units=px_add * q_add, qty=q_add, bad=np.zeros(n, bool), dup=np.zeros(n, bool),
               line=line, id=np.full(n, -1, np.int64), add=kind)
    for kk in TT_KEYS:
        out[kk] = np.concatenate([np.asarray(out[kk]), np.asarray(add[kk]).astype(np.asarray(out[kk]).dtype)])
    e4.update(n_notin=np.int64((kind == 1).sum()), n_gap=np.int64((kind == 2).sum()), T_notin=T[kind == 1], T_gap=T[kind == 2])
    return out, e4


def book_tape(pack):
    """D's book_ticker rows in file order, the stampless passed over (R1): t, arr, m2 (bid + ask at pp), bad, pp"""
    st = status(pack)
    if st != 'OK':
        return dict(t=np.zeros(0, np.int64), arr=np.zeros(0, np.int64), m2=np.zeros(0, np.int64), bad=np.zeros(0, bool), pp=0, status=st)
    t, a = _i64(pack['t']), _i64(pack['arr'])
    keep = (t >= 0) & (a >= 0)                                                             # M:r1_book_no_stamp_passed_over
    bad = np.asarray(pack['bad'], bool)[keep]
    m2 = _i64(pack['bid_px'])[keep] + _i64(pack['ask_px'])[keep]
    return dict(t=t[keep], arr=a[keep], m2=m2, bad=bad, pp=int(pack['meta'].get('pp', 0)), status=st)


def agg_tape(apack, tt):
    """D's aggTrades with their arrival from the trades by id (O-FLOWX-1 (a): the latest local_timestamp of first_trade_id..last_trade_id):
    T, aid, side (+1 the taker bought: maker false), dol (p x q at pp + qp), arr (-1: none of its ids in the trades), found, nids,
    first_id, last_id; rows with no T are passed over (R1)"""
    st = status(apack)
    if st != 'OK':
        z = {k: np.zeros(0, np.int64) for k in ('T', 'aid', 'side', 'dol', 'arr', 'found', 'nids', 'first_id', 'last_id', 'dup')}
        z.update(K=0, status=st)
        return z
    m = apack['meta']
    T = _i64(apack['T']); keep = T >= 0
    if 'badk' in apack:
        keep &= (np.asarray(apack['badk'], np.int64) & 3) == 0                               # a bad value or id range: passed over (open for BED)
    elif 'bad' in apack:
        keep &= ~np.asarray(apack['bad'], bool)
    T = T[keep]
    aid = _i64(apack['agg_id'])[keep]
    side = np.where(np.asarray(apack['maker'], bool)[keep], -1, 1).astype(np.int64)       # M:side_maker_true_taker_sold
    dol = _i64(apack['px'])[keep] * _i64(apack['qty'])[keep]                               # exact p x q at 10^(pp + qp)
    aidk = _i64(apack['agg_id'])[keep]
    o_ = np.argsort(aidk, kind='stable'); rep_ = np.zeros(len(aidk), bool)
    rep_[o_[1:]] = aidk[o_][1:] == aidk[o_][:-1]                                             # an agg id seen before in its file (B1 rule 17)
    f, l = _i64(apack['first_id'])[keep], _i64(apack['last_id'])[keep]
    arr, found = agg_arrivals(f, l, tt['id'], tt['arr'])
    dids = np.sort(tt['id'][tt['dup']]) if len(tt['id']) else np.zeros(0, np.int64)
    dupt = (np.searchsorted(dids, l, 'right') - np.searchsorted(dids, f, 'left')) > 0       # one of its trades a repeated row
    return dict(T=T, aid=aid, side=side, dol=dol, arr=arr, found=found, nids=l - f + 1, first_id=f, last_id=l, dup=(rep_ | dupt).astype(np.int64),
                K=int(m.get('pp', 0)) + int(m.get('qp', 0)), status=st)


def agg_arrivals(first, last, tid, tarr):
    """(arrival, found) of each id range [first, last]: the max arrival of the trade rows with those ids (-1 when none), and the number
    of distinct ids found"""
    first, last = _i64(first), _i64(last)
    n = len(first)
    arr = np.full(n, -1, np.int64); found = np.zeros(n, np.int64)
    ok = (tid >= 0)
    if not n or not ok.any():
        return arr, found
    o = np.argsort(tid[ok], kind='stable')
    ids, aa = tid[ok][o], tarr[ok][o]
    lo = np.searchsorted(ids, first, 'left'); hi = np.searchsorted(ids, last, 'right')
    uid = np.unique(ids)
    found = np.searchsorted(uid, last, 'right') - np.searchsorted(uid, first, 'left')
    has = hi > lo
    if has.any():
        # max over [lo, hi) for each range: ranges may overlap (repeated ids), so a sparse max by blocks of the sorted arrivals
        arr[has] = _range_max(aa, lo[has], hi[has])
    return arr, found.astype(np.int64)


def _range_max(a, lo, hi):
    """max of a[lo:hi] for each (lo, hi), hi > lo, vectorised by a sparse table on demand (log levels)"""
    a = _i64(a); n = len(a)
    lo = _i64(lo); hi = _i64(hi)
    ln = hi - lo
    lev = np.zeros(len(lo), np.int64)
    if len(lo):
        lev = np.floor(np.log2(np.maximum(ln, 1))).astype(np.int64)
    out = np.empty(len(lo), np.int64)
    table = [a]
    L = int(lev.max()) if len(lev) else 0
    for k in range(1, L + 1):
        prev = table[-1]; h = 1 << (k - 1)
        table.append(np.maximum(prev[:len(prev) - h], prev[h:]))
    for k in range(0, L + 1):
        sel = lev == k
        if sel.any():
            tk = table[k]
            out[sel] = np.maximum(tk[lo[sel]], tk[hi[sel] - (1 << k)])
    return out


# ------------------------------------------------------------------------------------------------------------- latest arrival
def latest_arrival(T, arr, u, lo_excl, hi_incl=None, K=16):
    """max arr_j over rows with arr_j <= u_p and lo_excl_p < T_j <= hi_incl_p (hi default u), per point; -1 when none. Rows by arrival:
    the K latest received are tried, the rest of the points by their T range (exact)"""
    T, arr, u = _i64(T), _i64(arr), _i64(u)
    lo = _i64(np.broadcast_to(lo_excl, u.shape)); hi = u if hi_incl is None else _i64(np.broadcast_to(hi_incl, u.shape))
    out = np.full(len(u), -1, np.int64)
    if not len(T) or not len(u):
        return out
    o = np.argsort(arr, kind='stable'); As, Ts = arr[o], T[o]
    j0 = np.searchsorted(As, u, 'right') - 1
    done = j0 < 0
    for k in range(K):
        j = j0 - k
        ok = (~done) & (j >= 0)
        jj = np.maximum(j, 0)
        hit = ok & (Ts[jj] > lo) & (Ts[jj] <= hi)
        out[hit] = As[jj[hit]]
        done |= hit | (j < 0)
    rest = np.flatnonzero(~done)
    if len(rest):
        ot = np.argsort(T, kind='stable'); Tt, At = T[ot], arr[ot]
        a = np.searchsorted(Tt, lo[rest], 'right'); b = np.searchsorted(Tt, hi[rest], 'right')
        for i, p in enumerate(rest):
            seg = At[a[i]:b[i]]
            seg = seg[seg <= u[p]]
            if len(seg):
                out[p] = int(seg.max())
    return out


def pt_index(times, u0, n=None, step=STEP):
    """the index of the first point u_i = u0 + i step at or after each time (ceil), clipped to [0, n]"""
    k = -((u0 - _i64(times)) // step)
    k = np.maximum(k, 0)
    return k if n is None else np.minimum(k, n)


# ---------------------------------------------------------------------------------------------------------------- the seen state
R = {w: i + 1 for i, w in enumerate(SEEN5)}      # internal codes 1..5 = SEEN5; the card codes are mapped at the output
R_NO_HISTORY, R_NO_ROSTER, R_ALL = 6, 7, 8          # internal codes of the card reasons outside SEEN5 are set per card


def merge_spans(s, e):
    """the union of closed spans [s, e] (reader v6: a trade stamped t and received a makes the coin alive on [max(t, a), t + 60 s])"""
    s, e = _i64(s), _i64(e)
    keep = s <= e
    s, e = s[keep], e[keep]
    if not len(s):
        return s, e
    o = np.argsort(s, kind='stable'); s, e = s[o], e[o]
    ce = np.maximum.accumulate(e)
    new = np.empty(len(s), bool); new[0] = True; new[1:] = s[1:] > ce[:-1]
    idx = np.flatnonzero(new)
    return s[idx], np.append(ce[idx[1:] - 1], ce[-1])


def live_spans(t, arr):
    t, arr = _i64(t), _i64(arr)
    return merge_spans(np.maximum(t, arr), t + W_SEEN)


def minute_counts(t, arr, d0):
    """reader v6: a trade counted in its minute of D when received by the minute's end (1,440 counts)"""
    t, arr = _i64(t), _i64(arr)
    m = (t - d0) // MIN
    ok = (m >= 0) & (m < 1440) & (arr <= d0 + (m + 1) * MIN)
    return np.bincount(m[ok], minlength=1440).astype(np.int64)[:1440]


def thin_run(cnt, base, on=False, good=0):
    """reader v6 rule C over D's 1,440 minutes from the state (on, good): (flags or None, (on, good) at the end); None when D has no
    trades file or the base (the median of D-1's minute counts) is missing or 0: thin is then off"""
    if cnt is None or base is None or not (base > 0):
        return None, (on, good)
    st = np.zeros(1440, bool)
    x = np.asarray(cnt, np.float64) / float(base)
    for i in range(1440):                                     # 1,440 steps a coin (the reader's own loop; a state machine)
        if x[i] < THIN_START:
            on, good = True, 0
        elif on:
            good = good + 1 if x[i] >= THIN_RECOVER else 0
            if good >= THIN_RUN:
                on, good = False, 0
        st[i] = on
    return st, (on, good)


class Seen:
    """B1 rule 9 for one coin (CARD_B1_V7; prod_B1_v3 Tape.part and last1000; reader v6 alive and thin). All times absolute (us).
    has_D: D's trades file is there; has_prev: D-1's (from the CARRY); spans: the merged live spans of the rows known (the CARRY's and
    D's); thin_starts: the starts of the thin minutes (D-1's depth-0 run, D's run from the carried state); bad: the bad trade rows (t, arr)"""

    def __init__(self, d0, has_D, has_prev, spans=None, thin_starts=None, bad_t=None, bad_arr=None, extra_ok=True):
        self.d0, self.has_D, self.has_prev = int(d0), bool(has_D), bool(has_prev)
        s, e = spans if spans is not None else (np.zeros(0, np.int64), np.zeros(0, np.int64))
        self.s, self.e = _i64(s), _i64(e)
        self.thin = np.unique(_i64(thin_starts if thin_starts is not None else []))
        bt = _i64(bad_t if bad_t is not None else []); ba = _i64(bad_arr if bad_arr is not None else [])
        o = np.argsort(bt, kind='stable'); self.bt, self.ba = bt[o], ba[o]

    def alive(self, P):
        P = _i64(P)
        if not len(self.s):
            return np.zeros(P.shape, bool)
        i = np.searchsorted(self.s, P, 'right') - 1
        return (i >= 0) & (self.e[np.maximum(i, 0)] >= P)

    def alive_all(self, a, P):
        a, P = _i64(a), _i64(P)
        if not len(self.s):
            return np.zeros(P.shape, bool)
        i = np.searchsorted(self.s, a, 'right') - 1
        return (i >= 0) & (self.e[np.maximum(i, 0)] >= P)

    def thin_between(self, k_lo, k_hi):
        """any thin minute of index k_lo..k_hi (minutes from 00:00 of D; negative = D-1)"""
        lo = self.d0 + _i64(k_lo) * MIN; hi = self.d0 + _i64(k_hi) * MIN
        return np.searchsorted(self.thin, hi, 'right') > np.searchsorted(self.thin, lo, 'left')

    def bad_count(self, lo_excl, hi_incl, recv):
        lo_excl, hi_incl, recv = _i64(lo_excl), _i64(hi_incl), _i64(recv)
        if not len(self.bt):
            return np.zeros(recv.shape, np.int64)
        n = np.searchsorted(self.bt, hi_incl, 'right') - np.searchsorted(self.bt, lo_excl, 'right')
        late = self.ba > self.bt
        if late.any():
            lt, la = self.bt[late], self.ba[late]
            for c0 in range(0, len(lt), 256):
                tt, aa = lt[c0:c0 + 256][None, :], la[c0:c0 + 256][None, :]
                n = n - ((tt > lo_excl[:, None]) & (tt <= hi_incl[:, None]) & (aa > recv[:, None])).sum(axis=1)
        return n

    def point(self, P, W=W_SEEN, nofile_extra=None, short=None):
        """the reason code (0 = seen) at each point P for a window of W <= 60 s: seen at P only (B1 rule 9's first sentence)"""
        P = _i64(P)
        nofile = np.full(P.shape, not self.has_D) | ((P - W < self.d0) & (not self.has_prev))                   # M:r9_no_file
        if nofile_extra is not None:
            nofile = nofile | nofile_extra
        hole = ~self.alive(P)                                                               # M:r9_alive_at_u
        k = (P - self.d0) // MIN - 1                                                        # the last full minute before P
        thin = self.thin_between(k, k)
        bad = self.bad_count(P - W, P, P) > 0
        return _first(nofile, hole, thin, bad, short)

    def span(self, a, P, bad_lo=None, nofile_extra=None, short=None):
        """the reason code at P for a window reaching back to a (a window over 60 s, or a count window from its oldest row's stamp):
        seen at every moment of [a, P], no thin minute, no bad row (O-B1-1 B; B3 rule 6, B2 rule 7)"""
        a, P = _i64(a), _i64(P)
        nofile = np.full(np.broadcast(a, P).shape, not self.has_D) | ((a < self.d0) & (not self.has_prev))
        if nofile_extra is not None:
            nofile = nofile | nofile_extra
        hole = ~self.alive_all(a, P)                                                        # M:r9_alive_through
        thin = self.thin_between((a - self.d0) // MIN - 1, (P - self.d0) // MIN - 1)       # M:r9_no_thin_minute
        bad = self.bad_count(a if bad_lo is None else _i64(bad_lo), P, P) > 0
        return _first(nofile, hole, thin, bad, short)


def _first(nofile, hole, thin, bad, short=None):
    """the first reason in B1's order: NO_FILE, SHORT_HISTORY, TRADES_HOLE, THIN_FEED, BAD_INPUT"""
    code = np.zeros(np.shape(hole), np.int8)
    for c, m in ((5, bad), (4, thin), (3, hole), (2, short), (1, nofile)):
        if m is not None:
            code = np.where(m, np.int8(c), code)
    return code.astype(np.int8)


# -------------------------------------------------------------------------------------------------------- shared window pieces
def _late_counts(Ts, As, u):
    """per point u (a uniform grid), the rows with T <= u < A (stamped, not yet received)"""
    u = _i64(u); n = len(u)
    L = np.zeros(n + 1, np.int64)
    if not len(Ts) or not n:
        return L[:n]
    lt = As > Ts
    if lt.any():
        g = int(u[1] - u[0]) if n > 1 else STEP
        a = pt_index(Ts[lt], int(u[0]), n, g); b = pt_index(As[lt], int(u[0]), n, g)
        ok = b > a
        np.add.at(L, a[ok], 1); np.add.at(L, b[ok], -1)
    return np.cumsum(L)[:n]


def last_n_windows(Ts, As, u, n, chunk=256):
    """the last n rows with T <= u and A <= u in the given order (Ts ascending along it, ties already ordered): yields (point slice,
    idx [pts x width] clipped, sel [pts x width] the chosen rows, the rows received per point)"""
    Ts, As, u = _i64(Ts), _i64(As), _i64(u)
    hi = np.searchsorted(Ts, u, 'right')
    L = _late_counts(Ts, As, u)
    tot = hi - L
    N = len(Ts)
    for c0 in range(0, len(u), chunk):
        sl = slice(c0, min(c0 + chunk, len(u)))
        h, l, uu = hi[sl], L[sl], u[sl]
        width = max(n + (int(l.max()) if len(l) else 0), 1)
        c = np.maximum(h - n - l, 0)
        idx = c[:, None] + np.arange(width)[None, :]
        valid = idx < h[:, None]
        idxc = np.minimum(idx, max(N - 1, 0))
        recv = valid & (As[idxc] <= uu[:, None]) if N else np.zeros(idx.shape, bool)
        r = np.cumsum(recv[:, ::-1], axis=1)[:, ::-1]
        sel = recv & (r <= n)                                                                 # M:last_n_received
        yield sl, idxc, sel, tot[sl]


def _first_sel(idxc, sel):
    """the index of the first chosen row of each point (-1 when none)"""
    has = sel.any(axis=1)
    j = np.argmax(sel, axis=1)
    return np.where(has, idxc[np.arange(len(j)), j], -1)


def floor_units(floor_usd, K):
    """the floor in the dollars' integer units, so dollars >= F is units >= ceil(F x 10^K), exact (None when no floor)"""
    if floor_usd is None:
        return None
    if not isinstance(floor_usd, Fraction):
        if not np.isfinite(floor_usd):
            return None
        floor_usd = Fraction(float(floor_usd))
    return int(math.ceil(floor_usd * (10 ** int(K))))


def _z(n, dt=np.int64):
    return np.zeros(n, dt)


# --------------------------------------------------------------------------------------------- F1, F2, F10: time windows on aggTrades
def v_agg_time(ag, u, W, kind, thr):
    """F1 (kind 'whale': dollars >= floor), F2 ('retail': dollars < floor), F10 ('count'): the aggTrades with T in (u - W, u] received
    by u (O-FLOWX-1 (a)): dict(exact int64 (dollar units at ag['K'], or a count), known (-1 none), ids_missing, not_in)"""
    u = _i64(u)
    T, A, dol, side = ag['T'], ag['arr'], ag['dol'], ag['side']
    rec = A >= 0
    if kind == 'count':
        cls = np.ones(len(T), bool)
    elif thr is None:
        cls = np.zeros(len(T), bool)
    elif kind == 'whale':
        cls = dol >= thr                                                                     # M:floor_at_or_over
    else:
        cls = dol < thr                                                                      # M:retail_under_floor
    s = rec & cls
    w = np.ones(int(s.sum()), np.int64) if kind == 'count' else side[s] * dol[s]
    if s.any():
        exact = G.window_stamped(T[s], A[s], w, u, W, integer=True)                         # M:window_open_start M:received_by_u
        miss = G.window_stamped(T[s], A[s], (ag['nids'] - ag['found'])[s], u, W, integer=True)
    else:
        exact = _z(len(u)); miss = _z(len(u))
    known = latest_arrival(T[s], A[s], u, u - W)
    dupw = G.window_stamped(T[s], A[s], ag['dup'][s], u, W, integer=True) if s.any() else _z(len(u))   # B1 rule 17: counted each time
    ni = (~rec) & cls
    not_in = G.window_stamped(T[ni], T[ni], np.ones(int(ni.sum()), np.int64), u, W, integer=True) if ni.any() else _z(len(u))
    return dict(exact=_i64(exact), known=known, ids_missing=_i64(miss), not_in=_i64(not_in) > 0, dup=_i64(dupw) > 0)


# ------------------------------------------------------------------------------------------------- F6: the last 1,000 aggTrades
def v_agg_last(ag, u, n, thr):
    """F6: the last n aggTrades with T <= u received by u, in (T, agg id) order: dict(exact (the whale net at or above the floor, units),
    known, ids_missing, not_in, t0 (the T of the oldest chosen), tot (the aggTrades received by u with T <= u))"""
    u = _i64(u)
    rec = ag['arr'] >= 0
    o = np.lexsort((ag['aid'][rec], ag['T'][rec]))                                          # M:order_T_then_agg_id
    Ts, As = ag['T'][rec][o], ag['arr'][rec][o]
    wh = _z(len(Ts))
    if thr is not None:
        dd, sd = ag['dol'][rec][o], ag['side'][rec][o]
        wh = np.where(dd >= thr, sd * dd, 0)                                                 # M:f6_floor_at_or_over
    miss = (ag['nids'] - ag['found'])[rec][o]
    dpr = ag['dup'][rec][o]
    nT = np.sort(ag['T'][~rec])
    exact, known, idsm, t0, tot = _z(len(u)), np.full(len(u), -1, np.int64), _z(len(u)), np.full(len(u), -1, np.int64), _z(len(u))
    dup = np.zeros(len(u), bool)
    for sl, idxc, sel, tt in last_n_windows(Ts, As, u, n):
        exact[sl] = np.where(sel, wh[idxc] if len(wh) else 0, 0).sum(axis=1)
        known[sl] = np.where(sel, As[idxc] if len(As) else -1, -1).max(axis=1)
        idsm[sl] = np.where(sel, miss[idxc] if len(miss) else 0, 0).sum(axis=1)
        f = _first_sel(idxc, sel)
        t0[sl] = np.where(f >= 0, Ts[np.maximum(f, 0)] if len(Ts) else -1, -1)
        tot[sl] = tt
        dup[sl] = np.where(sel, dpr[idxc] if len(dpr) else False, False).any(axis=1)                # B1 rule 17: a repeat counts each time
    not_in = (np.searchsorted(nT, u, 'right') - np.searchsorted(nT, t0, 'left')) > 0
    return dict(exact=exact, known=known, ids_missing=idsm, not_in=not_in & (t0 >= 0), t0=t0, tot=tot, dup=dup)


# ------------------------------------------------------------------------------------------------------------- F16: Roll
def roll_cov(p):
    """Roll's covariance of the price changes of each row of p [pts x m] (int prices): dp_i = 10^4 (p_i - p_(i-1)) / p_(i-1) bps, the
    pairs (dp_i, dp_(i-1)), i = 2..m-1, the sample covariance (denominator: the pairs less 1)"""
    p = np.asarray(p)
    num = (p[:, 1:] - p[:, :-1]).astype(np.float64)
    dp = 1e4 * num / p[:, :-1].astype(np.float64)
    a, b = dp[:, 1:], dp[:, :-1]
    k = a.shape[1]
    ca = a - a.mean(axis=1, keepdims=True); cb = b - b.mean(axis=1, keepdims=True)
    return (ca * cb).sum(axis=1) / (k - 1)                                                    # M:sample_cov_n_minus_1


def v_roll(tt, u, n):
    """F16 (edition 6): the last n good trades (bad false; a repeat counted each time, Y6) with t <= u received by u in (t, file, line)
    order (D-1's lines first): dict(value (2 sqrt(-cov), NaN when cov >= 0 or not n rows), nonneg (cov >= 0), known, t0, tot, anybad
    (always false: a bad row has no price, the coin's seen state gives BAD_INPUT), dup (a repeat among them))"""
    u = _i64(u)
    k = ~tt['bad'] & (np.asarray(tt['add']) == 0)                                           # M:f16_good_rows; ed4: the file's rows (a count)
    o = np.lexsort((tt['line'][k], tt['t'][k]))                                               # M:f16_order_t_then_line
    Ts, As, px, bd = tt['t'][k][o], tt['arr'][k][o], tt['px'][k][o], tt['dup'][k][o]
    dup = np.zeros(len(u), bool)
    val = np.full(len(u), np.nan); nonneg = np.zeros(len(u), bool); known = np.full(len(u), -1, np.int64)
    t0 = np.full(len(u), -1, np.int64); tot = _z(len(u)); anybad = np.zeros(len(u), bool)
    for sl, idxc, sel, ttot in last_n_windows(Ts, As, u, n):
        tot[sl] = ttot
        f = _first_sel(idxc, sel)
        t0[sl] = np.where(f >= 0, Ts[np.maximum(f, 0)] if len(Ts) else -1, -1)
        if not len(Ts):
            continue
        known[sl] = np.where(sel, As[idxc], -1).max(axis=1)
        dup[sl] = (sel & bd[idxc]).any(axis=1)
        full = sel.sum(axis=1) == n
        if full.any():
            ordc = np.argsort(sel[full], axis=1, kind='stable')[:, -n:]                       # the chosen n, in order
            pi = np.take_along_axis(idxc[full], ordc, axis=1)
            cv = roll_cov(px[pi])
            sv, sn = val[sl], nonneg[sl]
            sv[full] = np.where(cv < 0, 2.0 * np.sqrt(np.where(cv < 0, -cv, 0.0)), np.nan)
            sn[full] = ~(cv < 0)                                                             # M:f16_nonneg_cov
            val[sl], nonneg[sl] = sv, sn
    return dict(value=val, nonneg=nonneg, known=known, t0=t0, tot=tot, anybad=anybad, dup=dup)


# --------------------------------------------------------------------------------------------------------- F11: CVD since 00:00
def v_cvd(tt, u, d0):
    """F11's sum: good rows (bad false; a repeated row counted each time, edition 6 Y6) with T in (00:00:00 of D, u] received by u, each
    added at the first 5 s point at or after max(T, arr), kept to the day's end; exact; known the latest arrival counted (-1 none); dup:
    a repeated row counted by u"""
    u = _i64(u)
    g = (~tt['bad']) & (tt['t'] > d0)                                                         # M:f11_anchor_exclusive
    T, A = tt['t'][g], tt['arr'][g]
    w = tt['side'][g].astype(np.int64) * tt['units'][g]
    e = pt_index(np.maximum(T, A), int(u[0]), len(u))                                         # M:f11_entry_at_arrival
    inn = e < len(u)
    add = _z(len(u))
    np.add.at(add, e[inn], w[inn])
    km = np.full(len(u), -1, np.int64)
    np.maximum.at(km, e[inn], A[inn])
    dp = np.zeros(len(u), bool)
    dp[e[inn & tt['dup'][g]]] = True
    return dict(exact=np.cumsum(add), known=np.maximum.accumulate(km), dup=np.logical_or.accumulate(dp))


# ------------------------------------------------------------------------------------------- F13: the quarter hour's first 10 s
def v_qh(tt, u, d0):
    """F13 at the points u: b(u) = the last quarter-hour boundary b with b + 10 s <= u; the good rows with b <= T < b + 10 s received by u:
    dict(buy, sell (exact units), known, b, period (hhmm of b), dup (a repeated row counted: edition 6 Y6, counted each time))"""
    u = _i64(u)
    q_u = (u - d0 - QH_BIN) // QH                                                            # M:f13_serve_from_b_plus_10s
    g = ~tt['bad']
    T, A, sd, un = tt['t'][g], tt['arr'][g], tt['side'][g], tt['units'][g]
    dpr = tt['dup'][g]
    q = (T - d0) // QH
    inb = (T - (d0 + q * QH)) < QH_BIN                                                       # M:f13_bin_left_closed
    qmin = int(q_u.min()) if len(u) else 0; qmax = int(q_u.max()) if len(u) else 0
    inb &= (q >= qmin) & (q <= qmax)
    A, sd, un, q, dpr = A[inb], sd[inb], un[inb], q[inb], dpr[inb]
    key = (q - qmin) * BIG + A
    o = np.argsort(key, kind='stable'); key, sd, un, A, dpr = key[o], sd[o], un[o], A[o], dpr[o]
    cdp = np.concatenate([[0], np.cumsum(dpr)]).astype(np.int64)
    cb = np.concatenate([[0], np.cumsum(np.where(sd > 0, un, 0))]).astype(np.int64)
    cs = np.concatenate([[0], np.cumsum(np.where(sd < 0, un, 0))]).astype(np.int64)
    ku = (q_u - qmin) * BIG
    lo = np.searchsorted(key, ku, 'left'); hi = np.searchsorted(key, ku + u, 'right')        # M:f13_received_by_u
    known = np.where(hi > lo, A[np.maximum(hi - 1, 0)] if len(A) else -1, -1)
    b = d0 + q_u * QH
    hm = ((b - d0) % DAY) // MIN
    return dict(buy=cb[hi] - cb[lo], sell=cs[hi] - cs[lo], known=known, b=b, period=(hm // 60) * 100 + hm % 60, dup=(cdp[hi] - cdp[lo]) > 0)


# ---------------------------------------------------------------------------------------------- F14, F15: the 60 bars of 60 s
def _next_true(mask, stride=1):
    """nxt[i] = the smallest j >= i with j = i mod stride and mask[j] (len(mask) when none)"""
    n = len(mask); out = np.full(n, n, np.int64)
    idx = np.where(mask, np.arange(n), n)
    for r in range(stride):
        sub = idx[r::stride]
        out[r::stride] = np.minimum.accumulate(sub[::-1])[::-1] if len(sub) else sub
    return out


def mids_at(bk, times):
    """the book_ticker state in force at each time (CARD_C13_V4 rules 9, 11, 12: the last good row in file order stamped and received by
    t; a bad row never stands, the good one before it does, flagged; the age on the stamp, 30 s inclusive): (m2 int, ok, known, skipped)"""
    times = _i64(times)
    n = len(bk['t'])
    if not n:
        z = np.zeros(len(times), np.int64)
        return z, np.zeros(len(times), bool), np.full(len(times), -1, np.int64), np.zeros(len(times), bool)
    r = G.in_force(bk['t'], bk['arr'], bk['m2'].astype(np.float64), ~bk['bad'], times, CAP_BOOK, bad_ends=False, bad=bk['bad'])   # M:bad_never_stands
    ok = r['fresh_stamp']                                                                    # M:age_on_the_stamp
    row = np.maximum(r['row'], 0)
    m2 = np.where(ok, bk['m2'][row], 0)
    return m2, ok, np.where(ok, r['known_at'], -1), np.where(ok, r['skipped_bad'], False)


def v_bars(tt, bk, u, K):
    """F14 (lambda) and F15 (Amihud) values at the points u (a uniform 5 s grid) from the trades and book rows given: the 60 bars of 60 s
    ending at u (net and gross dollars of the good rows with T in the bar received by u), the 61 mids at u - 60 k s (k = 0..60), the
    slope with an intercept and the mean of |r| / DV over the bars with volume. Returns the values, the masks ZERO_FLOW_VAR and
    NO_VOLUME, known (the trades' and the mids' latest arrival), skipped, n15, and the mids' state on the 5 s times u0 - 3,600 s .. u_last"""
    u = _i64(u); npt = len(u)
    u0 = int(u[0]); E0 = u0 - N_BAR * W_BAR                                                 # the first block starts at u0 - 3,600 s
    nb = 720 + npt
    g = ~tt['bad']                                                                            # edition 6 Y6: a repeat counted each time
    T, A = tt['t'][g], tt['arr'][g]
    sn = tt['side'][g].astype(np.int64) * tt['units'][g]; ab = tt['units'][g]
    blk = -((E0 - T) // STEP) - 1                                                            # block (E0 + 5 s b, E0 + 5 s (b + 1)]
    inb = (blk >= 0) & (blk < nb)
    Bn = _z(nb); Ba = _z(nb); Bd = _z(nb)
    np.add.at(Bn, blk[inb], sn[inb]); np.add.at(Ba, blk[inb], ab[inb]); np.add.at(Bd, blk[inb], tt['dup'][g][inb].astype(np.int64))
    CBd = np.concatenate([[0], np.cumsum(Bd)]).astype(np.int64)
    CBn = np.concatenate([[0], np.cumsum(Bn)]).astype(np.int64); CBa = np.concatenate([[0], np.cumsum(Ba)]).astype(np.int64)
    j = np.arange(npt)[:, None]; k = np.arange(1, N_BAR + 1)[None, :]
    hi_i = 720 + j - 12 * (k - 1); lo_i = 720 + j - 12 * k                                  # M:bar_k_ends_60k_before_u
    X = CBn[hi_i] - CBn[lo_i]; XA = CBa[hi_i] - CBa[lo_i]
    late = (A > T) & inb
    if late.any():                                                                           # rows stamped by u, not received by u
        tl, al, sl, alb = T[late], A[late], sn[late], ab[late]
        a0 = pt_index(tl, u0, npt); a1 = pt_index(al, u0, npt)
        cnt = np.maximum(a1 - a0, 0); s = cnt > 0
        if s.any():
            rep = np.repeat(np.arange(int(s.sum())), cnt[s])
            off = np.arange(int(cnt[s].sum())) - np.repeat(np.cumsum(cnt[s]) - cnt[s], cnt[s])
            jj = a0[s][rep] + off
            kk = (u[jj] - tl[s][rep]) // W_BAR + 1
            ok = (kk >= 1) & (kk <= N_BAR)
            np.subtract.at(X, (jj[ok], kk[ok] - 1), sl[s][rep][ok]); np.subtract.at(XA, (jj[ok], kk[ok] - 1), alb[s][rep][ok])   # M:received_by_u
    known_tr = latest_arrival(T, A, u, u - N_BAR * W_BAR)
    times = E0 + STEP * np.arange(nb + 1)                                                    # the 5 s times u0 - 3,600 s .. u_last
    m2, okm, km, skm = mids_at(bk, times)
    mi = 720 + j - 12 * np.arange(0, N_BAR + 1)[None, :]                                     # the 61 mid times u - 60 k s, k = 0..60
    M = m2[mi].astype(np.float64)
    num = (m2[mi[:, :-1]] - m2[mi[:, 1:]]).astype(np.float64)                                # m(u - 60 (k - 1) s) - m(u - 60 k s), exact
    with np.errstate(invalid='ignore', divide='ignore'):
        Y = 1e4 * num / np.where(M[:, 1:] > 0, M[:, 1:], 1.0)                                 # M:y_from_the_bar_start
    scale = 1e6 * (10.0 ** K)                                                                # x in $M: dollars at 10^K
    lam = slope(X, Y) * scale
    ami, n15 = amihud(Y, XA)
    ami = ami * scale
    known = np.maximum(known_tr, km[mi].max(axis=1))
    jj = np.arange(npt)
    return dict(lam=lam, ami=ami, zero_var=X.max(axis=1) == X.min(axis=1), no_vol=n15 == 0, n15=n15.astype(np.int64),
                known=known, skipped=skm[mi].any(axis=1), times=times, okm=okm, km=km, skm=skm, dup=(CBd[720 + jj] - CBd[jj]) > 0)


def slope(X, Y):
    """the least squares slope WITH an intercept of each row (y on x), centered sums (F14)"""
    Xf = np.asarray(X).astype(np.float64); Y = np.asarray(Y, np.float64)
    Xc = Xf - Xf.mean(axis=-1, keepdims=True); Yc = Y - Y.mean(axis=-1, keepdims=True)
    with np.errstate(invalid='ignore', divide='ignore'):
        return (Xc * Yc).sum(axis=-1) / (Xc * Xc).sum(axis=-1)                                # M:slope_with_intercept


def amihud(R, DV):
    """the mean of |r| / DV over the bars with DV > 0 of each row, and their count (F15); a bar with DV = 0 is left out"""
    R = np.asarray(R, np.float64); DV = np.asarray(DV)
    pos = DV > 0                                                                             # M:zero_volume_bars_out
    n = pos.sum(axis=-1)
    with np.errstate(invalid='ignore', divide='ignore'):
        rat = np.where(pos, np.abs(R) / np.where(pos, DV, 1).astype(np.float64), 0.0)
        return rat.sum(axis=-1) / np.where(n > 0, n, 1), n


def c_bars(codes_ext, okm_ext, npt, nofile, codes_iv=None):
    """the reason of F14 and F15 at the npt points: the first in time of an unseen moment of [u - 3,600 s, u] and a mid time with no state
    in force (okm_ext False: BOOK_HOLE, code 6); at one time the seen reason first; NO_FILE (nofile) before all. codes_ext: the point
    codes on the 5 s times u0 - 3,600 s .. u_last (used at the window's first moment u - 3,600 s); codes_iv: the same with every moment
    of (t - 5 s, t] checked alive (edition 6, E15: seen at every moment), used at the window's later times"""
    j = np.arange(npt)
    if codes_iv is None:
        codes_iv = codes_ext
    nxi = np.concatenate([_next_true(codes_iv > 0), [len(codes_iv)]])
    first = codes_ext[j] > 0
    fs = np.where(first, j, nxi[j + 1])                                                      # M:seen_every_moment
    reason = np.where(first, codes_ext[j], codes_iv[np.minimum(fs, len(codes_iv) - 1)])
    fb = _next_true(~okm_ext, 12)[j]
    sbad = fs <= j + 720; bbad = fb <= j + 720
    use_s = sbad & (~bbad | (fs <= fb))                                                      # M:seen_first_at_one_time
    code = np.where(use_s, reason, np.int8(0))
    code = np.where(~use_s & bbad, np.int8(6), code)                                         # BOOK_HOLE
    return np.where(nofile, np.int8(1), code).astype(np.int8)


# --------------------------------------------------------------------------------------------------------------- F12: VPIN
def _B_at(x, Ca, Cb, Bb, buy):
    """the buy volume poured before the position x of the pour (x <= the total)"""
    x = _i64(x)
    i = np.searchsorted(Ca, x, 'left')
    i = np.minimum(i, max(len(Ca) - 1, 0))
    if not len(Ca):
        return np.zeros(len(x), np.int64)
    return np.where(x <= 0, 0, Bb[i] + np.where(buy[i], x - Cb[i], 0))


class _Pour:
    """the pour of rows (scaled volumes w = 50 v, in their order) into buckets of TV, without one entry a bucket (a row much larger than
    TV, e.g. D's volume far above D-1's, closes millions of buckets): a bucket inside one row has the imbalance TV; only the buckets a
    row end falls strictly inside (at most one a row) are computed. S(k) = the sum of the first k imbalances; closer(j) = the row
    closing bucket j"""

    def __init__(self, w, buy, TV):
        w = _i64(w); buy = np.asarray(buy, bool)
        self.w, self.buy, self.TV = w, buy, int(TV)
        self.Ca = np.cumsum(w); self.Cb = self.Ca - w; self.Bb = np.cumsum(np.where(buy, w, 0)) - np.where(buy, w, 0)
        tot = int(self.Ca[-1]) if len(self.Ca) else 0
        self.nfull = tot // TV if TV > 0 else 0
        b = self.Ca // TV if TV > 0 else np.zeros(0, np.int64)
        sb = np.unique(b[((self.Ca % TV) != 0) & (b < self.nfull)]) if TV > 0 else np.zeros(0, np.int64)
        Bs = _B_at(sb * TV, self.Ca, self.Cb, self.Bb, buy); Be = _B_at((sb + 1) * TV, self.Ca, self.Cb, self.Bb, buy)
        imb = np.abs(TV - 2 * (Be - Bs))                                                     # M:straddle_split
        self.sb = sb.astype(np.int64); self.cdef = np.concatenate([[0], np.cumsum(TV - imb)]).astype(np.int64)

    def S(self, k):
        k = _i64(k)
        return self.TV * k - self.cdef[np.searchsorted(self.sb, k, 'left')]

    def imb(self, k0, k1):
        k = np.arange(k0, k1, dtype=np.int64)
        return self.S(k + 1) - self.S(k)

    def closer(self, j):
        return np.searchsorted(self.Ca, (_i64(j) + 1) * self.TV, 'left')


class _CI:
    """CI[K] = the sum of the first K imbalances: the CARRY's m0 then D's pour"""

    def __init__(self, cimb, po):
        self.c = np.concatenate([[0], np.cumsum(_i64(cimb))]).astype(np.int64); self.m0 = len(cimb); self.po = po

    def __getitem__(self, K):
        K = np.asarray(K, np.int64)
        return np.where(K <= self.m0, self.c[np.minimum(K, self.m0)], self.c[self.m0] + self.po.S(np.maximum(K - self.m0, 0)))


def vpin_pour(w, buy, TV):
    return _Pour(w, buy, TV)


def vpin_rows(tt, d0):
    """F12's rows of D (phase A): the good rows (bad false; a repeat poured each time, edition 6 Y6) with T in D, in (T, line) order: T,
    A, v (qty units = units / px, Y3), buy, dup"""
    g = (~tt['bad']) & (tt['t'] >= d0) & (tt['t'] < d0 + DAY)                                # M:vpin_D1_rows_after_midnight_out
    o = np.lexsort((tt['line'][g], tt['t'][g]))
    return dict(T=tt['t'][g][o], A=tt['arr'][g][o], v=tt['qty'][g][o], buy=tt['side'][g][o] > 0, dup=tt['dup'][g][o])


def k_vpin(vp, u, cv, code, n=N_VPIN):
    """F12 at the points u (phase B). vp = vpin_rows of D; cv = the CARRY's part: dict(TV = D-1's volume (qty units at D's scale), imb =
    D-1's 50 imbalances at TV / 50, scaled by 50, known = the arrival closing bucket 50) or None; code = the seen codes at u. The rows
    with T <= u received by u poured in order on D-1's 50 buckets; S12 = the last 50 closed over 50 TV (scaled)"""
    u = _i64(u); npt = len(u)
    T, A, v, buy = vp['T'], vp['A'], vp['v'], vp['buy']
    val = np.full(npt, np.nan); known = np.full(npt, -1, np.int64)
    code = np.asarray(code, np.int8).copy()
    if cv is None:
        code[:] = 1                                                                          # X1: V_D needs D-1's trades: NO_FILE
        return dict(value=val, code=code, known=u.copy(), dup=np.zeros(npt, bool))
    TV = int(cv['TV'])
    if TV <= 0:
        code = np.where(code == 0, np.int8(6), code)                                         # NO_HISTORY: no V_D
        return dict(value=val, code=code, known=u.copy(), dup=np.zeros(npt, bool))
    w = n * _i64(v)                                                                            # bucket V = TV / n: scaled by n
    po = vpin_pour(w, buy, TV)
    Ca, Cb, Bb = po.Ca, po.Cb, po.Bb
    CI = _CI(cv['imb'], po)
    pm = np.maximum.accumulate(A) if len(A) else A
    N = len(T)
    hiT = np.searchsorted(T, u, 'right')
    z = hiT.copy()
    lt = A > T
    if lt.any():                                                                             # the first row stamped by u not received
        idx = np.flatnonzero(lt)
        a0 = pt_index(T[idx], int(u[0]), npt); a1 = pt_index(A[idx], int(u[0]), npt)
        cnt = np.maximum(a1 - a0, 0); s = cnt > 0
        if s.any():
            rep = np.repeat(np.arange(int(s.sum())), cnt[s])
            off = np.arange(int(cnt[s].sum())) - np.repeat(np.cumsum(cnt[s]) - cnt[s], cnt[s])
            np.minimum.at(z, a0[s][rep] + off, idx[s][rep])
    Cbx = np.concatenate([Cb, [int(Ca[-1]) if N else 0]]).astype(np.int64)
    Cz = Cbx[z]
    Vt = _z(npt)
    tl = hiT - z
    for c0 in range(0, npt, 512):
        sl = slice(c0, min(npt, c0 + 512))
        wd = int(tl[sl].max()) if npt else 0
        if wd <= 0:
            continue
        ii = z[sl][:, None] + np.arange(wd)[None, :]
        m = ii < hiT[sl][:, None]
        ii = np.minimum(ii, N - 1)
        m &= A[ii] <= u[sl][:, None]
        Vt[sl] = np.where(m, w[ii], 0).sum(axis=1)
    n0 = Cz // TV
    simple = ((Cz + Vt) // TV) == n0
    m0 = len(cv['imb'])
    nclosed = m0 + n0
    val_s = (CI[np.maximum(m0 + n0, n)] - CI[np.maximum(m0 + n0 - n, 0)]) / (n * TV)            # M:last_n_closed_open_out
    kn = np.where(n0 >= 1, pm[np.minimum(po.closer(np.maximum(n0 - 1, 0)), N - 1)] if po.nfull else -1, int(cv['known']))
    val[simple] = val_s[simple]; known[simple] = kn[simple]
    for p in np.flatnonzero(~simple):                                                         # a bucket closed by a row received late
        zz, hh = int(z[p]), int(hiT[p])
        tail = np.arange(zz, hh); tail = tail[A[tail] <= u[p]]
        x0 = int(Cz[p]); k0 = x0 // TV
        cw = np.cumsum(w[tail]); cb = np.cumsum(np.where(buy[tail], w[tail], 0))
        nend = (x0 + int(cw[-1])) // TV
        ks = np.arange(max(k0 + 1, nend - n + 1), nend + 1, dtype=np.int64)            # the last 50 buckets the tail closes
        Bz = int(_B_at(np.array([x0]), Ca, Cb, Bb, buy)[0]) if x0 > 0 else 0

        def Bc(x):                                                                           # the buy volume poured before x (x >= x0)
            j = np.minimum(np.searchsorted(cw, x - x0, 'left'), len(cw) - 1)
            before_w = cw[j] - w[tail][j]; before_b = cb[j] - np.where(buy[tail][j], w[tail][j], 0)
            return Bz + before_b + np.where(buy[tail][j], x - x0 - before_w, 0)
        ends = ks * TV; starts = ends - TV
        Bst = np.where(starts >= x0, Bc(np.maximum(starts, x0)), _B_at(np.minimum(starts, x0), Ca, Cb, Bb, buy))
        ims = np.abs(TV - 2 * (Bc(ends) - Bst))
        need = min(n - len(ims), m0 + k0)
        tot = int(ims.sum()) + (int(CI[m0 + k0] - CI[m0 + k0 - need]) if need > 0 else 0)
        val[p] = tot / (n * TV) if len(ims) + need >= n else np.nan
        nclosed[p] = m0 + nend
        jc = int(np.searchsorted(cw, int(ends[-1]) - x0, 'left'))                            # the tail row closing the last bucket
        known[p] = max(int(pm[zz - 1]) if zz > 0 else -1, int(A[tail][:jc + 1].max()))
    code = np.where((code == 0) & (nclosed < n), np.int8(6), code)                            # fewer than n closed (a kernel test with n < 50)
    val = np.where(code == 0, val, np.nan)
    known = np.where((code == 0) & (known >= 0), known, u)
    dm = np.asarray(vp.get('dup', np.zeros(N, bool)), bool)
    dup = np.zeros(npt, bool)
    if dm.any():                                                                             # a repeat among the last n closed buckets of D
        nD = nclosed - m0
        lo, hi = np.maximum(nD - n, 0) * TV, np.maximum(nD, 0) * TV
        dup = (np.searchsorted(Cb[dm], hi, 'left') - np.searchsorted(Ca[dm], lo, 'right')) > 0
    return dict(value=val, code=code.astype(np.int8), known=known, dup=dup & (code == 0))


def vpin_carry(vp):
    """the CARRY of F12 for D + 1: V = D's volume (vpin_rows: good rows, T in D) and D's 50 imbalances poured at V / 50 (scaled by 50), and
    the arrival closing bucket 50 (taken as the latest arrival poured)"""
    v, A = _i64(vp['v']), _i64(vp['A'])
    TV = int(v.sum()) if len(v) else 0
    if TV <= 0:
        return dict(TV=0, imb=np.zeros(N_VPIN, np.int64), known=-1)
    po = vpin_pour(50 * v, vp['buy'], TV)
    return dict(TV=TV, imb=po.imb(0, min(N_VPIN, po.nfull)).astype(np.int64), known=int(A.max()))


# ---------------------------------------------------------------------------------------------------------- the MARKET names
def _common_reason(code, ncoins):
    """per point, for the points with no coin valued: the coins' common reason, else ALL_COINS_EMPTY (8); NO_ROSTER (7) with no coin"""
    if ncoins == 0:
        return np.full(code.shape[1], 7, np.int8), np.zeros(code.shape[1], bool)
    same = (code == code[:1]).all(axis=0)
    out = np.where(same, code[0], np.int8(8)).astype(np.int8)
    allstale = np.isin(code, (3, 4)).all(axis=0)
    return out, allstale


def k_market(ex, code, known, u, how, stale_rule):
    """F4, F5, F7 (how 'breadth'), F9 ('sell_share'), F8 ('p10'), from the coins' exact grids [coins x points] (ex int, or Fraction-free
    int units at one scale), their codes and known_at: dict(value, code, stale, known, coverage). stale_rule 'common' (F4, F5: empty
    TRADES_HOLE or THIN_FEED, the common reason) or 'every' (F7 to F9: every coin's reason TRADES_HOLE or THIN_FEED)"""
    u = _i64(u)
    nc = ex.shape[0]
    v = code == 0
    n = v.sum(axis=0)
    npos = (v & (ex > 0)).sum(axis=0); nneg = (v & (ex < 0)).sum(axis=0)
    with np.errstate(invalid='ignore', divide='ignore'):
        if how == 'breadth':
            val = (npos - nneg) / np.where(n > 0, n, 1).astype(np.float64)                     # M:zero_counts_in_n
        elif how == 'sell_share':
            val = nneg / np.where(n > 0, n, 1).astype(np.float64)                              # M:zero_not_selling
        else:
            big = np.iinfo(np.int64).max
            srt = np.sort(np.where(v, ex, big), axis=0)
            k = np.maximum(-(-n // 10) - 1, 0)                                                 # M:nearest_rank_ceil_n_over_10
            val = srt[k, np.arange(len(u))].astype(np.float64) if nc else np.zeros(len(u))
    kn = np.where(v, known, -1).max(axis=0) if nc else np.full(len(u), -1, np.int64)
    cr, allstale = _common_reason(code, nc) if nc else (np.full(len(u), 7, np.int8), np.zeros(len(u), bool))
    out_code = np.where(n > 0, np.int8(0), cr).astype(np.int8)
    if stale_rule == 'common':
        stale = (out_code == 3) | (out_code == 4)
    else:
        stale = (n == 0) & allstale & (nc > 0)
    return dict(value=np.where(n > 0, val, np.nan), code=out_code, stale=stale.astype(np.int8),
                known=np.where((n > 0) & (kn >= 0), kn, u), coverage=np.where(n > 0, n, 0).astype(np.int64), exact_k=None)


# ------------------------------------------------------------------------------------------------------------- F3
def k_f3(ex1, code1, known1, ids1, notin1, u):
    """F3 = F1(u) - F1(u - 300 s) over F1's grids extended by D-1's last 60 points in front ([coins x (60 + points)]); F1(u)'s reason
    first (CARD_B1_V7 rule 6, O-B1-3 A); known_at the later of the two; the flags of both"""
    a = slice(60, None); b = slice(0, -60)
    code = np.where(code1[:, a] > 0, code1[:, a], code1[:, b]).astype(np.int8)               # M:f3_reason_of_u_first
    ex = ex1[:, a] - ex1[:, b]
    known = np.where(code == 0, np.maximum(known1[:, a], known1[:, b]), u[None, :])
    ids = np.where(code == 0, ids1[:, a] + ids1[:, b], 0)
    notin = np.where(code == 0, notin1[:, a] | notin1[:, b], False)
    return dict(exact=np.where(code == 0, ex, 0), code=code, known=known, ids=ids, notin=notin)


# ------------------------------------------------------------------------------------------------------------ the p99 and the floor
def p99_day(ag, d0):
    """the day's p99 of aggTrade dollars (numpy 'linear', exact): the aggTrades stamped in the day AND received by its 24:00 (F1 formula,
    BRIEF_FLOWX_V4_DELTA item 7); a Fraction of dollars, or None (no such aggTrade)"""
    sel = (ag['T'] >= d0) & (ag['T'] < d0 + DAY) & (ag['arr'] >= 0) & (ag['arr'] <= d0 + DAY)   # M:p99_received_by_24
    x = np.sort(ag['dol'][sel])
    n = len(x)
    if not n:
        return None
    h = Fraction(n - 1) * Fraction(99, 100)
    f = int(math.floor(h))
    lo = int(x[f]); hi = int(x[min(f + 1, n - 1)])
    return (Fraction(lo) + (h - f) * (hi - lo)) / (10 ** int(ag['K']))


def floor_from_p99s(p99s):
    """F_coin(D) from the 30 p99s of D-30 to D-1 (the median of 30: the mean of the 15th and 16th smallest); None when one is missing"""
    if len(p99s) != 30 or any(p is None for p in p99s):
        return None                                                                          # NO_HISTORY
    s = sorted(Fraction(p) for p in p99s)
    return (s[14] + s[15]) / 2


def floor_for(D, p99_by_day):
    """the floor of D from a {YYYYMMDD: p99} map: the days D-30 to D-1 only (parameters before D)"""
    import datetime as dt
    d = dt.datetime.strptime(str(D), '%Y%m%d')
    days = [(d - dt.timedelta(days=k)).strftime('%Y%m%d') for k in range(30, 0, -1)]        # M:floor_days_before_D
    return floor_from_p99s([p99_by_day.get(x) for x in days])


def stats(D, coins, partials, names):
    """D's own statistics (the day job writes X1/stats/FLOWX/<D>.npz, known at 24:00 of D): each coin's p99 of aggTrade dollars, exact
    (numerator and denominator; 0 = no aggTrade stamped in D and received by its 24:00)"""
    nu = [int(np.asarray(partials.get('coin.%s.p99.num' % c, 0)).item()) for c in coins]
    de = [int(np.asarray(partials.get('coin.%s.p99.den' % c, 0)).item()) for c in coins]
    return {'coins': np.array(list(coins), dtype='<U32'), 'p99_num': np.array(nu, np.int64), 'p99_den': np.array(de, np.int64)}


def fit(D, coins, inp):
    """F_coin(D) (O-FLOWX-2 B): the median of the coin's 30 daily p99s of D-30 to D-1 from inp['stats']['FLOWX'] ({day: table or None});
    a day missing or without the coin's p99 gives no floor (NO_HISTORY: den 0)"""
    st = (inp.get('stats') or {}).get(GROUP) or {}
    import datetime as dt
    d = dt.datetime.strptime(str(D), '%Y%m%d')
    days = [(d - dt.timedelta(days=k)).strftime('%Y%m%d') for k in range(30, 0, -1)]
    nu, de, us = [], [], []
    for c in coins:
        ps = []
        for x in days:
            t = st.get(x)
            if t is None:
                ps.append(None); continue
            cl = [str(y) for y in np.asarray(t['coins']).tolist()]
            if c not in cl or int(t['p99_den'][cl.index(c)]) <= 0:
                ps.append(None); continue
            j = cl.index(c)
            ps.append(Fraction(int(t['p99_num'][j]), int(t['p99_den'][j])))
        F = floor_from_p99s(ps)
        nu.append(F.numerator if F is not None else 0); de.append(F.denominator if F is not None else 0)
        us.append(float(F) if F is not None else np.nan)
    return {'coins': np.array(list(coins), dtype='<U32'), 'floor_num': np.array(nu, np.int64), 'floor_den': np.array(de, np.int64),
            'floor_usd': np.array(us, np.float64)}


# ===================================================================================================================== THE PHASES
TT_KEYS = ('t', 'arr', 'side', 'px', 'units', 'qty', 'bad', 'dup', 'line', 'id', 'add')   # ed4: add 0 the file's row, 1 not_in, 2 gap
AG_KEYS = ('T', 'aid', 'side', 'dol', 'arr', 'found', 'nids', 'first_id', 'last_id', 'dup')
BK_KEYS = ('t', 'arr', 'm2', 'bad')
HEAD_N = 3000          # the count head and tail (F6, F16: 1,000 rows and late rows)


class CarryError(Exception):
    pass


def _sub(d, m, keys):
    return {k: np.asarray(d[k])[m] for k in keys}


def _cat(a, b, keys):
    return {k: np.concatenate([np.asarray(a[k]), np.asarray(b[k])]) for k in keys}


def _floor_of(inp, coin):
    t = (inp.get('fit') or {}).get(GROUP) or {}
    if 'floor_den' in t:                                                                     # fit()'s table: exact
        cl = [str(y) for y in np.asarray(t['coins']).tolist()]
        if coin not in cl or int(t['floor_den'][cl.index(coin)]) <= 0:
            return None
        j = cl.index(coin)
        return Fraction(int(t['floor_num'][j]), int(t['floor_den'][j]))
    f = t.get('floor_usd')
    if f is None:
        return None
    if isinstance(f, dict):
        v = f.get(coin)
    else:
        v = np.asarray(f, np.float64)[list(inp['coins']).index(coin)]
    if v is None or (not isinstance(v, Fraction) and not np.isfinite(v)):
        return None
    return v


def _pack(inp, stream, coin):
    return ((inp.get('packs') or {}).get(stream) or {}).get(coin)


def _head_mask(t, line, cut, n, cnt=None):
    """rows with t < cut, or among the first n in (t, line) order; ed4: with cnt (the rows that count: the file's), the first n of those
    only, the other rows by the time cut alone (cnt None or all true: ed3's rule)"""
    m = t < cut
    if cnt is None or bool(np.all(cnt)):
        if len(t) > n:
            o = np.lexsort((line, t))
            m[o[:n]] = True
        else:
            m[:] = True
        return m
    ci = np.flatnonzero(cnt)
    if len(ci) > n:
        o = np.lexsort((line[ci], t[ci]))
        m[ci[o[:n]]] = True
    else:
        m[ci] = True
    return m


def _tail_mask(t, line, cut, n, cnt=None):
    m = t >= cut
    if cnt is None or bool(np.all(cnt)):
        if len(t) > n:
            o = np.lexsort((line, t))
            m[o[-n:]] = True
        else:
            m[:] = True
        return m
    ci = np.flatnonzero(cnt)
    if len(ci) > n:
        o = np.lexsort((line[ci], t[ci]))
        m[ci[o[-n:]]] = True
    else:
        m[ci] = True
    return m


def _book_cut(bk, lo_eff=None, hi_eff=None, margin=1000):
    """the file-order slice of book rows around an eff cut: a head (eff < hi_eff) or a tail (eff >= lo_eff), with margin rows"""
    n = len(bk['t'])
    if not n:
        return np.zeros(0, bool)
    eff = np.maximum(bk['t'], bk['arr'])
    idx = np.arange(n); m = np.zeros(n, bool)
    if hi_eff is not None:
        last = idx[eff < hi_eff]
        m[:(int(last.max()) + 1 + margin) if len(last) else margin] = True
    if lo_eff is not None:
        first = idx[eff >= lo_eff]
        m[max((int(first.min()) if len(first) else n) - margin, 0):] = True
    return m


def flatten(d, pre=''):
    """a nested dict of arrays, numbers, words and None -> a flat dict of numpy arrays (the partials' .npz between the phases; EDGE1
    20:51:52Z): None as '<key>.__none'"""
    out = {}
    for k, v in d.items():
        key = pre + str(k)
        if isinstance(v, dict):
            out.update(flatten(v, key + '.'))
        elif v is None:
            out[key + '.__none'] = np.array(True)
        else:
            a = np.asarray(v)
            if a.dtype == object:
                raise TypeError('%s: not a number, bool or word array' % key)
            out[key] = a
    return out


def unflatten(flat, pre):
    """the inverse of flatten for the keys under pre ('coin.BTC.'): 0-d arrays back to Python scalars"""
    out = {}
    for k, v in flat.items():
        if not k.startswith(pre):
            continue
        parts = k[len(pre):].split('.')
        node = out
        for p in parts[:-1]:
            node = node.setdefault(p, {})
        if parts[-1] == '__none':
            continue
        node[parts[-1]] = v.item() if (isinstance(v, np.ndarray) and v.ndim == 0) else v
    for k, v in flat.items():                                                                 # the Nones
        if k.startswith(pre) and k.endswith('.__none'):
            parts = k[len(pre):].split('.')[:-1]
            node = out
            for p in parts[:-1]:
                node = node.setdefault(p, {})
            node[parts[-1]] = None
    return out


def phase_a(D, coins, inp):
    """phase A of D (D's packs only; days in parallel; one call per chunk of coins: every key is 'coin.<COIN>.x' or 'all.x'): per coin the
    D rows phase B needs (every aggTrade: the floor is a fit, known only in phase B), the values that need no floor and no D-1 at the
    points 00:00:05 to 24:00:00, the seen pieces (minute counts, live spans, bad rows), D's p99, the heads and tails for the CARRY"""
    d0 = day0(D); ua = C.grid_a(D, '5s')
    out = {'all.D': np.array(str(D))}
    for c in coins:
        tt, e4 = add_rows(trades_tape(_pack(inp, 'trades', c)), _pack(inp, 'trades', c), _pack(inp, 'agg_trades', c), d0)   # ed4
        ag = agg_tape(_pack(inp, 'agg_trades', c), tt)
        fr = np.asarray(tt['add']) == 0                                                         # ed4: the file's rows (they count)
        bk = book_tape(_pack(inp, 'book_ticker', c))
        Kt = tt['pp'] + tt['qp']
        r = dict(st_t=tt['status'], st_a=ag['status'], st_b=bk['status'], pp=tt['pp'], qp=tt['qp'], Ka=ag['K'], ppb=bk['pp'])
        r['f10'] = v_agg_time(ag, ua, W_F10, 'count', None)
        r['rc'] = rc_minute(tt, bk, C.grid(D, 'minute'))                                        # the raw check (a), (c); 00:00 in phase B
        r['rcb'] = rc_agg(_pack(inp, 'agg_trades', c), tt)                                       # the raw check (b)
        r['f16'] = v_roll(tt, ua, N_F16)
        r['f11'] = v_cvd(tt, ua, d0)
        r['f13'] = v_qh(tt, ua, d0)
        fb = v_bars(tt, bk, ua, Kt)
        r['fb'] = {k: fb[k] for k in ('lam', 'ami', 'zero_var', 'no_vol', 'n15', 'known', 'skipped', 'okm', 'dup')}
        r['vp'] = vpin_rows(tt, d0)
        r['vpc'] = vpin_carry(r['vp'])
        s_, e_ = live_spans(tt['t'][fr], tt['arr'][fr])                                         # ed4: presence (B1 rule 9) is the file's rows
        r['spans'] = {'s': s_, 'e': e_}
        r['counts'] = minute_counts(tt['t'][fr], tt['arr'][fr], d0) if tt['status'] != 'NO_FILE' else None   # ed4: the file's rows
        r['e4'] = e4
        r['bad'] = {'t': tt['t'][tt['bad']], 'a': tt['arr'][tt['bad']]}
        p = p99_day(ag, d0)
        r['p99'] = {'num': p.numerator if p is not None else 0, 'den': p.denominator if p is not None else 0}
        r['ag'] = {k: ag[k] for k in AG_KEYS}
        r['tt_head'] = _sub(tt, _head_mask(tt['t'], tt['line'], d0 + HIST_US, HEAD_N, fr), TT_KEYS)
        r['tt_tail'] = _sub(tt, _tail_mask(tt['t'], tt['line'], d0 + DAY - HIST_US, HEAD_N, fr), TT_KEYS)
        r['bk_head'] = _sub(bk, _book_cut(bk, hi_eff=d0 + HIST_US), BK_KEYS)
        gb = (~np.asarray(bk['bad'], bool)) & (_i64(bk['t']) >= 0) & (_i64(bk['arr']) >= 0)
        r['bk_first'] = np.int64(np.maximum(_i64(bk['t']), _i64(bk['arr']))[gb].min()) if gb.any() else np.int64(d0 + 2 * DAY)   # F14 E10
        r['bk_tail'] = _sub(bk, _book_cut(bk, lo_eff=d0 + DAY - HIST_US), BK_KEYS)
        out.update(flatten(r, 'coin.%s.' % c))
    return out


# --------------------------------------------------------------------------------------------------------------------- the CARRY
def _prev_day(D):
    import datetime as dt
    return (dt.datetime.strptime(str(D), '%Y%m%d') - dt.timedelta(days=1)).strftime('%Y%m%d')


def carry_sha16(carry):
    """the sha16 of a CARRY (every array by sorted key: key, dtype, shape, bytes)"""
    import hashlib
    h = hashlib.sha256()
    for k in sorted(carry):
        a = np.ascontiguousarray(carry[k])
        h.update(('%s|%s|%s|' % (k, a.dtype.str, a.shape)).encode()); h.update(a.tobytes())
    return h.hexdigest()[:16]


_SCAL = ('has_t', 'has_a', 'has_b', 'pp', 'qp', 'Ka', 'ppb', 'base', 'thin_on', 'thin_good', 'vp_TV', 'vp_known', 'vp_qp', 'f1_K')
_TABS = {'tt': TT_KEYS, 'ag': AG_KEYS, 'bk': BK_KEYS, 'sp': ('s', 'e'), 'th': ('s',), 'bd': ('t', 'a'),
         'f1': ('exact', 'code', 'known', 'ids', 'notin', 'nrb', 'dup')}


def pack_carry(D, per):
    """{coin: carry dict} -> a dict of numpy arrays (npz without pickle): scalars per coin, tables with their coin index"""
    coins = list(per)
    out = {'D': np.array(str(D)), 'coins': np.array(coins, dtype='<U32')}
    for k in _SCAL:
        out['s_' + k] = np.array([float(per[c][k]) for c in coins], np.float64)
    out['vp_imb'] = np.array([per[c]['vp_imb'] for c in coins], np.int64).reshape(len(coins), N_VPIN)
    for t, keys in _TABS.items():
        ci = np.concatenate([np.full(len(per[c][t][keys[0]]), i, np.int64) for i, c in enumerate(coins)]) if coins else np.zeros(0, np.int64)
        out[t + '_ci'] = ci
        for k in keys:
            arrs = [np.asarray(per[c][t][k]) for c in coins]
            if t == 'tt' and k == 'add' and not any(len(a) and a.any() for a in arrs):
                continue                                                                     # ed4: no added row: ed3's CARRY, byte for byte
            out[t + '_' + k] = np.concatenate(arrs) if arrs else np.zeros(0)
    return out


def unpack_carry(car):
    """the inverse of pack_carry: {coin: carry dict}"""
    coins = [str(x) for x in np.asarray(car['coins']).tolist()]
    per = {}
    for i, c in enumerate(coins):
        d = {k: car['s_' + k][i] for k in _SCAL}
        for k in ('has_t', 'has_a', 'has_b', 'thin_on'):
            d[k] = bool(d[k])
        for k in ('pp', 'qp', 'Ka', 'ppb', 'thin_good', 'vp_TV', 'vp_known', 'vp_qp', 'f1_K'):
            d[k] = int(d[k])
        d['base'] = None if not (d['base'] > 0) else float(d['base'])
        d['vp_imb'] = np.asarray(car['vp_imb'][i], np.int64)
        for t, keys in _TABS.items():
            m = np.asarray(car[t + '_ci']) == i
            d[t] = {k: (np.asarray(car[t + '_' + k])[m] if (t + '_' + k) in car else np.zeros(int(m.sum()), np.int8)) for k in keys}   # ed4: no tt_add = file rows
        per[c] = d
    return per


def _tt_cast(d):
    out = {k: (np.asarray(d[k]) if k in d else np.zeros(len(np.asarray(d['t'])), np.int8)) for k in TT_KEYS}   # ed4: no 'add' = file rows
    for k in ('t', 'arr', 'px', 'units', 'qty', 'line', 'id'):
        out[k] = out[k].astype(np.int64)
    out['side'] = out['side'].astype(np.int8); out['bad'] = out['bad'].astype(bool); out['dup'] = out['dup'].astype(bool)
    out['add'] = out['add'].astype(np.int8)
    return out


def comb_tt(a, pa_, b, pb_):
    """the CARRY's trade rows (scales pa_ = (pp, qp)) before D's (pb_), at the larger scales; the carry's lines before D's"""
    pp, qp = max(pa_[0], pb_[0]), max(pa_[1], pb_[1])
    a, b = _tt_cast(a), _tt_cast(b)
    for d, (p_, q_) in ((a, pa_), (b, pb_)):
        d['px'] = _rescale(d['px'], pp - p_); d['qty'] = _rescale(d['qty'], qp - q_); d['units'] = _rescale(d['units'], pp + qp - p_ - q_)
    a['line'] = a['line'] - (1 << 40)
    out = _cat(a, b, TT_KEYS)
    out.update(pp=pp, qp=qp)
    return out


def comb_ag(a, Ka, b, Kb, tt_d):
    """the CARRY's aggTrades (their arrivals completed by D's trade rows by id) before D's, at the larger scale"""
    K = max(Ka, Kb)
    a = {k: _i64(a[k]) for k in AG_KEYS}; b = {k: _i64(b[k]) for k in AG_KEYS}
    a['dol'] = _rescale(a['dol'], K - Ka); b['dol'] = _rescale(b['dol'], K - Kb)
    if len(a['T']):
        arr2, f2 = agg_arrivals(a['first_id'], a['last_id'], tt_d['id'], tt_d['arr'])   # trades of D-1's aggTrades received after 24:00
        a['arr'] = np.maximum(a['arr'], arr2); a['found'] = np.minimum(a['found'] + f2, a['nids'])
    out = _cat(a, b, AG_KEYS)
    out['K'] = K
    return out


def comb_bk(a, ppa, b, ppb):
    pp = max(ppa, ppb)
    out = {k: np.concatenate([np.asarray(a[k]), np.asarray(b[k])]) for k in BK_KEYS}
    out['m2'] = np.concatenate([_rescale(a['m2'], pp - ppa), _rescale(b['m2'], pp - ppb)])
    out['t'] = _i64(out['t']); out['arr'] = _i64(out['arr']); out['bad'] = out['bad'].astype(bool)
    out['pp'] = pp
    return out


def _empty_cc():
    z = lambda keys: {k: np.zeros(0, np.int64) for k in keys}
    tt = z(TT_KEYS); tt['bad'] = np.zeros(0, bool); tt['dup'] = np.zeros(0, bool); tt['side'] = np.zeros(0, np.int8)
    bk = z(BK_KEYS); bk['bad'] = np.zeros(0, bool)
    return dict(has_t=False, has_a=False, has_b=False, pp=0, qp=0, Ka=0, ppb=0, base=None, thin_on=False, thin_good=0, vp_TV=0, vp_known=-1,
                vp_qp=0, f1_K=0, vp_imb=np.zeros(N_VPIN, np.int64), tt=tt, ag=z(AG_KEYS), bk=bk, sp=z(('s', 'e')), th=z(('s',)),
                bd=z(('t', 'a')), f1=dict(exact=np.zeros(60, np.int64), code=np.ones(60, np.int8), known=np.full(60, -1, np.int64),
                                           ids=np.zeros(60, np.int64), notin=np.zeros(60, bool), nrb=np.zeros(60, bool),
                                           dup=np.zeros(60, bool)), none=True)


def _shift(a, fill):
    """phase A's grid (00:00:05 .. 24:00:00) to the written grid (00:00:00 .. 23:59:55): written i = phase A's i - 1; i = 0 filled"""
    a = np.asarray(a)
    return np.concatenate([np.array([fill], dtype=a.dtype if a.dtype != bool else bool), a[:-1]])


def _blank(n_rows, name):
    fa = {}
    for w in NAMES[name]['flag_words']:
        p = C.flag_parts(w)
        if p[1] and p[2] == 'n':
            fa[w] = np.zeros((n_rows, NP), np.int64)
        elif p[1]:
            fa[w] = np.full((n_rows, NP), '', dtype='<U8')
    return dict(value=np.full((n_rows, NP), np.nan), empty=np.zeros((n_rows, NP), np.int8), stale=np.zeros((n_rows, NP), np.int8),
                known_at=np.zeros((n_rows, NP), np.int64), flags=np.zeros((n_rows, NP), np.uint16), flag_args=fa)


def _put(out, i, name, u, value, code, known, flags=None):
    """one coin's row of a name: value NaN where empty, known_at = u where empty, no flag on an empty row, stale on TRADES_HOLE and
    THIN_FEED empties (B1 rule 22)"""
    o = out[name]
    code = np.asarray(code, np.int8)
    valued = code == 0
    rs = NAMES[name]['reasons']
    m = np.array([0] + [rs.index(w) + 1 if w in rs else -1 for w in INTW[name]], np.int8)     # internal code -> the card's code
    cc = m[code]
    assert (cc >= 0).all(), '%s: a reason the card does not list' % name
    o['value'][i] = np.where(valued, value, np.nan)
    o['empty'][i] = cc
    o['stale'][i] = np.isin(code, (3, 4)).astype(np.int8)                                   # M:stale_on_hole_or_thin
    o['known_at'][i] = np.where(valued & (np.asarray(known) >= 0), known, u)
    fws = NAMES[name]['flag_words']
    for base, v in (flags or {}).items():
        w = next((x for x in fws if C.flag_parts(x)[0] == base), None)
        if w is None:
            continue                                                                         # a flag this name's card does not carry
        b = np.uint16(1 << fws.index(w))
        v = np.asarray(v)
        on = valued & ((v > 0) if v.dtype.kind in 'iuf' else (v != '') if v.dtype.kind == 'U' else v.astype(bool))
        o['flags'][i] = np.where(on, o['flags'][i] | b, o['flags'][i])
        if w in o['flag_args']:
            if v.dtype.kind == 'U' and v.dtype.itemsize > o['flag_args'][w].dtype.itemsize:
                o['flag_args'][w] = o['flag_args'][w].astype(v.dtype)
            o['flag_args'][w][i] = np.where(on, v, 0 if v.dtype.kind in 'iu' else '')


def _scaled(x, k):
    return _rescale(x, k) if k > 0 else _i64(x)


def phase_b(D, coins, partials, carry_in, inp):
    """phase B of D (day after day): (names, carry_out). The CARRY of D-1 in (refused when its sha16 is not inp['carry_sha16'] or it is not
    D-1's); the seen state; every point whose window reaches into D-1 from the CARRY's rows and D's; F3, F12, the MARKET names; the CARRY of D"""
    if carry_in is not None:
        if inp.get('carry_sha16') is not None and carry_sha16(carry_in) != inp['carry_sha16']:
            raise CarryError('the CARRY is not the one in the manifest of D-1 (EDGE2 C3)')                 # M:carry_sha_check
        if str(np.asarray(carry_in['D'])) != _prev_day(D):
            raise CarryError('the CARRY is of %s, not of D-1' % str(np.asarray(carry_in['D'])))
        per_in = unpack_carry(carry_in)
    else:
        per_in = {}
    d0 = day0(D); u = points(D); nc = len(coins)
    out = {s: _blank(nc, s) for s in COIN_NAMES}
    keep = {}
    per_out = {}
    after = {}
    t_ext = d0 - N_BAR * W_BAR + STEP * np.arange(720 + NP)                                  # 5 s times 23:00:00 of D-1 .. 23:59:55 of D
    for i, c in enumerate(coins):
        pa = unflatten(partials, 'coin.%s.' % c)
        has_cc = c in per_in
        cc = per_in[c] if has_cc else _empty_cc()
        prev_t, prev_a, prev_b = has_cc and cc['has_t'], has_cc and cc['has_a'], has_cc and cc['has_b']
        st_t, st_a, st_b = pa['st_t'], pa['st_a'], pa['st_b']
        # ---- the seen state (B1 rule 9): the thin run from the CARRY's base and state (reader v6 rule C, depth 1 for D, depth 0 out)
        base = cc['base'] if prev_t else None
        fl1, _ = thin_run(pa['counts'], base, cc['thin_on'], cc['thin_good'])
        fl0, end0 = thin_run(pa['counts'], base, False, 0)
        th = np.concatenate([_i64(cc['th']['s']), d0 + MIN * np.flatnonzero(fl1) if fl1 is not None else np.zeros(0, np.int64)])
        sp = merge_spans(np.concatenate([_i64(cc['sp']['s']), _i64(pa['spans']['s'])]), np.concatenate([_i64(cc['sp']['e']), _i64(pa['spans']['e'])]))
        bt = np.concatenate([_i64(cc['bd']['t']), _i64(pa['bad']['t'])]); ba = np.concatenate([_i64(cc['bd']['a']), _i64(pa['bad']['a'])])
        seen = Seen(d0, st_t != 'NO_FILE', prev_t, sp, th, bt, ba)
        planted = (inp.get('plant_seen') or {}).get(c)
        seen = planted or seen                                                                # tests only: the cards' 'seen state planted'
        nrb = st_t != 'NO_FILE' and not (base is not None and base > 0)                      # B1 rule 19: no thin base, thin off, flagged
        # ---- the rows of the CARRY and D's heads
        ttc = comb_tt(cc['tt'], (cc['pp'], cc['qp']), pa['tt_head'], (pa['pp'], pa['qp']))
        agc = comb_ag(cc['ag'], cc['Ka'], pa['ag'], pa['Ka'], pa['tt_head'])                    # every aggTrade of D: the floor is phase B's
        bkc = comb_bk(cc['bk'], cc['ppb'], pa['bk_head'], pa['ppb'])
        Ka = agc['K']; Kt = ttc['pp'] + ttc['qp']
        # ---- ed4: raw check a and c at D's minute ends; a coin-minute still different where our value stands is a HOLE: check a's
        # of the trades tape (its live spans cut over (m - 60 s, m + 60 s): TRADES_HOLE), check c's of the book (S14, S15 below)
        um = C.grid(D, 'minute')
        rc = _rc_day(pa, ttc, bkc, um, Kt)
        hl = _e4_minutes(inp, c, rc, seen.point(um), Kt, ttc['pp'], bkc['pp'])
        if len(hl['holes_a']) and planted is None:
            sp = cut_spans(sp, um[hl['holes_a']] - MIN, um[hl['holes_a']] + MIN)
            seen = Seen(d0, st_t != 'NO_FILE', prev_t, sp, th, bt, ba)
        floor = _floor_of(inp, c); thr = floor_units(floor, Ka)
        agg_nofile = (lambda a: (st_a == 'NO_FILE') | ((a < d0) & (not prev_a)))
        # ---- S01, S02 (F1, F2), S10 (F10): (u - W, u] on T, received by u
        for S, key, kind, W in (('S01', 'f1', 'whale', W_F1), ('S02', 'f2', 'retail', W_F1), ('S10', 'f10', 'count', W_F10)):
            if kind == 'count':                                                              # no floor: phase A's values, D-1's first windows here
                A = pa[key]
                ex = _shift(A['exact'], 0)
                kn, ids, ni, dp = _shift(A['known'], -1), _shift(A['ids_missing'], 0), _shift(A['not_in'], False), _shift(A['dup'], False)
                e = int(W // STEP)
                r = v_agg_time(agc, u[:e], W, kind, thr)
                ex[:e], kn[:e], ids[:e], ni[:e], dp[:e] = r['exact'], r['known'], r['ids_missing'], r['not_in'], r['dup']
            else:                                                                            # the floor F_coin(D) (a fit) splits whale and retail
                r = v_agg_time(agc, u, W, kind, thr)
                ex, kn, ids, ni, dp = r['exact'], r['known'], r['ids_missing'], r['not_in'], r['dup']
                kn = np.where(kn >= 0, np.maximum(kn, d0), -1)                                  # Y7: the floor is known at 24:00 of D-1
            if W > W_SEEN:
                code = seen.span(u - W, u, nofile_extra=agg_nofile(u - W))
                if thr is None:
                    code = np.where(code == 0, np.int8(6), code)                              # NO_HISTORY: no floor F_coin(D)
            else:
                code = seen.point(u, W, nofile_extra=agg_nofile(u - W))
            val = ex.astype(np.float64) if kind == 'count' else ex.astype(np.float64) / (10.0 ** Ka)
            _put(out, i, S, u, val, code, kn, {'AGG_IDS_MISSING': ids, 'AGG_NOT_IN_TRADES': ni, 'NO_RATE_BASE': np.full(NP, nrb),
                                                'DUPLICATE_ROW': dp})
            keep[(c, S)] = dict(ex=ex, code=code, kn=kn, ids=ids, ni=ni, K=Ka, nrb=np.full(NP, nrb), dup=dp)
        # ---- S06 (F6): the last 1,000 aggTrades
        r = v_agg_last(agc, u, N_F6, thr)                                                     # the whale mask needs the floor: phase B
        ex, kn, ids, ni, t0, tot, dp = r['exact'], r['known'], r['ids_missing'], r['not_in'], r['t0'], r['tot'], r['dup']
        kn = np.where(kn >= 0, np.maximum(kn, d0), -1)                                          # Y7: the floor is known at 24:00 of D-1
        reach = (tot < N_F6) | (t0 < d0)
        a = np.where(t0 >= 0, t0, u)
        code = seen.span(a, u, bad_lo=a - 1, nofile_extra=(st_a == 'NO_FILE') | (reach & (not (prev_a and prev_t))), short=tot < N_F6)
        if thr is None:
            code = np.where(code == 0, np.int8(6), code)
        _put(out, i, 'S06', u, ex.astype(np.float64) / (10.0 ** Ka), code, kn, {'AGG_IDS_MISSING': ids, 'AGG_NOT_IN_TRADES': ni,
                                                                               'NO_RATE_BASE': np.full(NP, nrb), 'DUPLICATE_ROW': dp})
        keep[(c, 'S06')] = dict(ex=ex, code=code, kn=kn, ids=ids, ni=ni, K=Ka, nrb=np.full(NP, nrb), dup=dp)
        # ---- S16 (F16): Roll on the last 1,000 trades
        A = pa['f16']
        val, nn, kn, t0, tot, ab, dp16 = (_shift(A['value'], np.nan), _shift(A['nonneg'], False), _shift(A['known'], -1), _shift(A['t0'], -1),
                                          _shift(A['tot'], 0), _shift(A['anybad'], False), _shift(A['dup'], False))
        need = np.flatnonzero(tot < N_F16)
        e = int(need.max()) + 1 if len(need) else 1
        r = v_roll(ttc, u[:e], N_F16)
        val[:e], nn[:e], kn[:e], t0[:e], tot[:e], ab[:e], dp16[:e] = r['value'], r['nonneg'], r['known'], r['t0'], r['tot'], r['anybad'], r['dup']
        reach = (tot < N_F16) | (t0 < d0)
        a = np.where(t0 >= 0, t0, u)
        code = seen.span(a, u, bad_lo=a - 1, nofile_extra=reach & (not prev_t), short=tot < N_F16)
        code = np.where((code == 0) & ab, np.int8(5), code)
        code = np.where((code == 0) & (nn | np.isnan(val)), np.int8(6), code)                 # NONNEG_COV
        _put(out, i, 'S16', u, val, code, kn, {'NO_RATE_BASE': np.full(NP, nrb), 'DUPLICATE_ROW': dp16})
        # ---- S11 (F11): the sum since 00:00:00 of D, the anchor 0 at 00:00:00
        A = pa['f11']
        ex, kn = _shift(A['exact'], 0), _shift(A['known'], -1)
        code = seen.point(u)
        uns = code != 0; uns[0] = False                                                       # ed6 E9: NO_FILE points are unseen points
        gaps = np.concatenate([[0], np.cumsum(uns)[:-1]])
        _put(out, i, 'S11', u, ex.astype(np.float64) / (10.0 ** (pa['pp'] + pa['qp'])), code, kn,
             {'GAPS': gaps, 'NO_RATE_BASE': np.full(NP, nrb), 'DUPLICATE_ROW': _shift(A['dup'], False)})
        # ---- S13 (F13): the quarter hour's first 10 s
        A = pa['f13']
        buy, sell, kn, b, per = (_shift(_scaled(A['buy'], Kt - pa['pp'] - pa['qp']), 0), _shift(_scaled(A['sell'], Kt - pa['pp'] - pa['qp']), 0),
                                 _shift(A['known'], -1), _shift(A['b'], 0), _shift(A['period'], 0))
        dp13 = _shift(A['dup'], False)
        r = v_qh(ttc, u[:2], d0)                                                              # 00:00:00 and 00:00:05 serve 23:45 of D-1
        buy[:2], sell[:2], kn[:2], b[:2], per[:2], dp13[:2] = r['buy'], r['sell'], r['known'], r['b'], r['period'], r['dup']
        code = seen.span(b, b + QH_BIN)
        code = np.where((code == 0) & (buy + sell == 0), np.int8(6), code)                  # NO_TRADES
        with np.errstate(invalid='ignore', divide='ignore'):
            v13 = (buy - sell).astype(np.float64) / np.where(buy + sell > 0, buy + sell, 1).astype(np.float64)
        ptxt = np.char.add(np.char.add(np.char.zfill((per // 100).astype(str), 2), ':'), np.char.zfill((per % 100).astype(str), 2))
        _put(out, i, 'S13', u, v13, code, kn, {'PERIOD': ptxt, 'NO_RATE_BASE': np.full(NP, nrb), 'DUPLICATE_ROW': dp13})   # PERIOD on valued rows only
        # ---- S14, S15 (F14, F15): the 60 bars of 60 s
        A = pa['fb']
        lam, ami, zv, nv, n15, kn, sk, dpb = (_shift(A['lam'], np.nan), _shift(A['ami'], np.nan), _shift(A['zero_var'], False),
                                              _shift(A['no_vol'], False), _shift(A['n15'], 0), _shift(A['known'], -1), _shift(A['skipped'], False),
                                              _shift(A['dup'], False))
        E = 733
        r = v_bars(ttc, bkc, u[:E], Kt)
        lam[:E], ami[:E], zv[:E], nv[:E], n15[:E], kn[:E], sk[:E], dpb[:E] = (r['lam'], r['ami'], r['zero_var'], r['no_vol'], r['n15'], r['known'],
                                                                            r['skipped'], r['dup'])
        okm_ext = np.concatenate([r['okm'][:720 + E], np.asarray(A['okm'], bool)[720 + E - 1:720 + NP - 1]])
        if len(hl['holes_c']) and planted is None:                                             # ed4: check c: a hole of the book
            okm_ext = okm_ext & ~cut_mask(t_ext, um[hl['holes_c']] - MIN, um[hl['holes_c']] + MIN)   # no mid in force there: BOOK_HOLE
        codes_ext = seen.point(t_ext)
        hole_iv = ~seen.alive_all(t_ext - STEP + 1, t_ext)                                      # ed6 E15: every moment of (t - 5 s, t]
        codes_iv = np.where(((codes_ext == 0) | (codes_ext > 3)) & hole_iv, np.int8(3), codes_ext).astype(np.int8)
        fsD = int(np.asarray(pa['bk_first']))                                                 # D's first good book row standing
        nof = ((st_t == 'NO_FILE') | (st_b == 'NO_FILE') | ((not prev_t) & (u - N_BAR * W_BAR <= d0))
               | ((not prev_b) & (u - N_BAR * W_BAR < fsD)))                                     # M:d1_book_needed (C13 rules 9, 11; E10)
        cbars = c_bars(codes_ext, okm_ext, NP, nof, codes_iv)
        c14 = np.where((cbars == 0) & zv, np.int8(7), cbars); c15 = np.where((cbars == 0) & nv, np.int8(7), cbars)
        fl = {'SKIPPED_BAD_ROW': sk, 'NO_RATE_BASE': np.full(NP, nrb), 'DUPLICATE_ROW': dpb}
        _put(out, i, 'S14', u, lam, c14, kn, fl)
        _put(out, i, 'S15', u, ami, c15, kn, dict(fl, N=n15))
        out['S14']['stale'][i] |= (c14 == 6).astype(np.int8); out['S15']['stale'][i] |= (c15 == 6).astype(np.int8)   # M:book_hole_stale1
        # ---- S12 (F12): VPIN, poured in phase B (V_D from the CARRY)
        vp = dict(pa['vp']); cv = None
        if prev_t:
            q = max(pa['qp'], cc['vp_qp'])
            vp['v'] = _rescale(vp['v'], q - pa['qp'])
            cv = dict(TV=int(_rescale(np.array([cc['vp_TV']]), q - cc['vp_qp'])[0]), imb=_rescale(cc['vp_imb'], q - cc['vp_qp']), known=cc['vp_known'])
        r = k_vpin(vp, u, cv, seen.point(u))
        kn12 = np.where(r['code'] == 0, np.maximum(r['known'], d0), r['known'])                   # Y7: V_D is known at 24:00 of D-1
        _put(out, i, 'S12', u, r['value'], r['code'], kn12, {'NO_RATE_BASE': np.full(NP, nrb), 'DUPLICATE_ROW': r['dup']})
        # ---- S03 (F3) = F1(u) - F1(u - 300 s), D-1's last 60 F1 points from the CARRY
        k1 = keep[(c, 'S01')]
        f1c = cc['f1']
        Kx = max(k1['K'], cc['f1_K'])
        cat = lambda a_, b_: np.concatenate([np.asarray(a_), np.asarray(b_)])
        ext_ex = np.concatenate([_scaled(f1c['exact'], Kx - cc['f1_K']), _scaled(k1['ex'], Kx - k1['K'])])
        ext_code = cat(np.asarray(f1c['code'], np.int8) if has_cc else np.ones(60, np.int8), k1['code']).astype(np.int8)
        r = k_f3(ext_ex[None, :], ext_code[None, :], cat(_i64(f1c['known']), k1['kn'])[None, :], cat(_i64(f1c['ids']), k1['ids'])[None, :],
                 cat(np.asarray(f1c['notin'], bool), k1['ni'])[None, :], u)
        e_nrb = cat(np.asarray(f1c['nrb'], bool), k1['nrb']); e_dup = cat(np.asarray(f1c['dup'], bool), k1['dup'])
        f3nrb = e_nrb[60:] | e_nrb[:-60]; f3dup = e_dup[60:] | e_dup[:-60]
        kn3 = np.where(r['known'][0] >= 0, np.maximum(r['known'][0], d0), -1)                  # ed6: the counted arrivals of both, at or after 00:00 of D
        _put(out, i, 'S03', u, r['exact'][0].astype(np.float64) / (10.0 ** Kx), r['code'][0], kn3,
             {'AGG_IDS_MISSING': r['ids'][0], 'AGG_NOT_IN_TRADES': r['notin'][0], 'NO_RATE_BASE': f3nrb, 'DUPLICATE_ROW': f3dup})
        keep[(c, 'S03')] = dict(ex=r['exact'][0], code=r['code'][0], kn=kn3, ids=r['ids'][0], ni=r['notin'][0], K=Kx, nrb=f3nrb, dup=f3dup)
        # ---- the CARRY of D for D + 1
        per_out[c] = _carry_coin(D, d0, pa, cc, has_cc, ttc, fl0, end0, sp, th, bt, ba, keep[(c, 'S01')])
        after[c] = dict(rc=rc, rcb=pa['rcb'], code=seen.point(um), kt=Kt, pp=ttc['pp'], ppb=bkc['pp'],
                        e4=dict(pa.get('e4') or {}, holes_a=_i64(hl['holes_a']), lost_a=_i64(hl['lost_a']), holes_c=_i64(hl['holes_c']),
                                lost_c=_i64(hl['lost_c'])),                                    # ed4: rc made before the values
                        files=np.array([st_t != 'NO_FILE', st_a != 'NO_FILE'], bool))         # rev b: the coin's trades, aggTrades file of D
    # ---- the MARKET names (from the coins' exact grids, internal codes and counted arrivals)
    for S, src, how, sr in (('S04', 'S01', 'breadth', 'every'), ('S05', 'S03', 'breadth', 'every'), ('S07', 'S06', 'breadth', 'every'),
                            ('S08', 'S06', 'p10', 'every'), ('S09', 'S06', 'sell_share', 'every')):
        out[S] = _blank(1, S)
        if nc:
            Km = max(keep[(c, src)]['K'] for c in coins)
            ex = np.stack([_scaled(keep[(c, src)]['ex'], Km - keep[(c, src)]['K']) for c in coins])
            cd = np.stack([keep[(c, src)]['code'] for c in coins]); kn = np.stack([keep[(c, src)]['kn'] for c in coins])
        else:
            Km = 0; ex = np.zeros((0, NP), np.int64); cd = np.zeros((0, NP), np.int8); kn = np.zeros((0, NP), np.int64)
        r = k_market(ex, cd, kn, u, how, sr)
        val = r['value'] / (10.0 ** Km) if how == 'p10' else r['value']
        fl = {'COVERAGE': r['coverage']}
        if any(C.flag_parts(w)[1] == ':' for w in NAMES[S]['flag_words']):                    # B1 rule 18: the counted coins' flags
            fl.update(coin_flags([str(c) for c in coins], [keep[(c, src)] for c in coins], cd))
        _put(out, 0, S, u, val, r['code'], r['known'], fl)
        out[S]['stale'][0] = r['stale']
    partials.update(flatten({'coin': after}, '__after_b__.'))                                  # raw_checks reads these (MX6)
    return out, pack_carry(D, per_out)


def coin_flags(names_, ks, cd):
    """B1 rule 18 on a MARKET row: per counted coin its flags ('AGG_IDS_MISSING' as 'BTC=1|ETH=2', the others as 'BTC|ETH'), and
    BAD_INPUT for a coin empty BAD_INPUT (the internal code 5) while others count"""
    out = {}
    def join(parts):
        acc = np.full(NP, '', dtype='<U1')
        for p in parts:
            acc = np.where(acc == '', p, np.where(p == '', acc, np.char.add(np.char.add(acc, '|'), p)))
        return acc
    v = cd == 0
    out['AGG_IDS_MISSING'] = join([np.where(v[j] & (k['ids'] > 0), np.char.add(nm + '=', k['ids'].astype(str)), '') for j, (nm, k) in enumerate(zip(names_, ks))])
    for w, key in (('AGG_NOT_IN_TRADES', 'ni'), ('NO_RATE_BASE', 'nrb'), ('DUPLICATE_ROW', 'dup')):
        out[w] = join([np.where(v[j] & np.asarray(k[key], bool), nm, '') for j, (nm, k) in enumerate(zip(names_, ks))])
    out['BAD_INPUT'] = join([np.where(cd[j] == 5, nm, '') for j, nm in enumerate(names_)])
    return out


def _carry_coin(D, d0, pa, cc, has_cc, ttc_head, fl0, end0, sp, th, bt, ba, k1):
    """one coin's CARRY of D: the tails (the CARRY's rows still needed and D's), the seen pieces, D's F1 points 23:55:00 to 23:59:55, F12's V"""
    end = d0 + DAY
    tt = comb_tt(cc['tt'], (cc['pp'], cc['qp']), pa['tt_tail'], (pa['pp'], pa['qp']))
    m = _tail_mask(tt['t'], tt['line'], end - HIST_US, HEAD_N, np.asarray(tt['add']) == 0) & (tt['t'] >= d0)   # X1: D's rows only, never D-1's; ed4: file rows count
    ttk = {k: tt[k][m] for k in TT_KEYS}
    o = np.argsort(ttk['line'], kind='stable'); ttk = {k: v[o] for k, v in ttk.items()}; ttk['line'] = np.arange(len(o), dtype=np.int64)
    ag = comb_ag(cc['ag'], cc['Ka'], pa['ag'], pa['Ka'], pa['tt_head'])
    m = (_tail_mask(ag['T'], ag['aid'], end - 2 * W_F1, HEAD_N) | ((ag['arr'] < 0) & (ag['T'] >= end - HIST_US))) & (ag['T'] >= d0)   # F6 X1: D's rows only, never D-1's
    agk = {k: ag[k][m] for k in AG_KEYS}
    bk = comb_bk(cc['bk'], cc['ppb'], pa['bk_tail'], pa['ppb'])
    m = _book_cut(bk, lo_eff=end - HIST_US)
    bkk = {k: bk[k][m] for k in BK_KEYS}
    old = min([end - HIST_US] + ([int(ttk['t'].min())] if len(ttk['t']) else []) + ([int(agk['T'].min())] if len(agk['T']) else [])) - 2 * MIN
    keep_sp = sp[1] >= old
    th0 = d0 + MIN * np.flatnonzero(fl0) if fl0 is not None else np.zeros(0, np.int64)
    th_all = np.concatenate([_i64(cc['th']['s']), th0])
    kb = bt >= old
    vpc = pa['vpc']
    K1 = k1['K']; v1 = k1['code'][-60:] == 0
    cnt = pa['counts']
    return dict(has_t=pa['st_t'] != 'NO_FILE', has_a=pa['st_a'] != 'NO_FILE', has_b=pa['st_b'] != 'NO_FILE',
                pp=tt['pp'], qp=tt['qp'], Ka=ag['K'], ppb=bk['pp'],
                base=float(np.median(cnt)) if cnt is not None else -1.0, thin_on=bool(end0[0]), thin_good=int(end0[1]),
                vp_TV=int(vpc['TV']), vp_known=int(vpc['known']), vp_qp=int(pa['qp']), f1_K=int(K1), vp_imb=_i64(vpc['imb']),
                tt=ttk, ag=agk, bk=bkk, sp={'s': sp[0][keep_sp], 'e': sp[1][keep_sp]}, th={'s': th_all[th_all >= old]},
                bd={'t': bt[kb], 'a': ba[kb]},
                f1=dict(exact=k1['ex'][-60:], code=k1['code'][-60:], known=np.where(v1, k1['kn'][-60:], -1), ids=np.where(v1, k1['ids'][-60:], 0),
                        notin=v1 & k1['ni'][-60:], nrb=v1 & k1['nrb'][-60:], dup=v1 & k1['dup'][-60:]))


def run_day(D, coins, inp, carry_in=None):
    """phase A then phase B of one day (tests, smoke): (names, carry_out, partials)"""
    pa = phase_a(D, coins, inp)
    inp_b = {k: v for k, v in inp.items() if k != 'packs'}                                  # phase B sees no packs (addon_contract_v1)
    if GROUP not in (inp_b.get('fit') or {}):                                               # the day job: fit() just before phase B
        inp_b['fit'] = dict(inp_b.get('fit') or {}); inp_b['fit'][GROUP] = fit(D, coins, inp_b)
    names, carry = phase_b(D, coins, pa, carry_in, inp_b)
    return names, carry, pa


# ================================================================================================= THE RAW CHECK (PRODUCER_FLOWX raw_check)
RC_HEAD = ['check', 'coin', 'compared', 'equal', 'differ', 'year_missing', 'year_empty', 'first_differ', 'ours', 'year']


def rc_minute(tt, bk, um):
    """(a) and (c) at the minute ends um: the taker buy and sell exact units of the good trade rows (bad false; a repeat counted each time,
    Y6) with T in (u - 60 s, u] received by u; the last such row's px in (t, line) order (-1 none); the book mid's m2 in force (C13 rules
    9, 11, 12) and its ok mask"""
    um = _i64(um)
    g = ~tt['bad']
    t, a, sd, un, px, ln = tt['t'][g], tt['arr'][g], tt['side'][g], tt['units'][g], tt['px'][g], tt['line'][g]
    buy = G.window_stamped(t[sd > 0], a[sd > 0], un[sd > 0], um, MIN, integer=True) if (sd > 0).any() else _z(len(um))
    sell = G.window_stamped(t[sd < 0], a[sd < 0], un[sd < 0], um, MIN, integer=True) if (sd < 0).any() else _z(len(um))
    o = np.lexsort((ln, t)); ts_, as_, ps_ = t[o], a[o], px[o]
    hi = np.searchsorted(ts_, um, 'right') - 1; lo = np.searchsorted(ts_, um - MIN, 'right')
    close = np.full(len(um), -1, np.int64)
    for j in range(len(um)):                                                                  # the last received row (a late row walks back)
        k = int(hi[j])
        while k >= int(lo[j]) and as_[k] > um[j]:
            k -= 1
        if k >= int(lo[j]):
            close[j] = ps_[k]
    m2, ok, _, _ = mids_at(bk, um)
    return dict(buy=_i64(buy), sell=_i64(sell), close=close, m2=_i64(m2), mok=np.asarray(ok, bool))


def rc_agg(apack, tt):
    """(b): every aggTrade (its value and id range good) against its trades by id (the good rows, each id once): their side and price
    are the aggTrade's and their dollars sum to its p x q. Counts: n, full (every id present), bad (a side, price or sum differing, among
    the full), first_bad (its agg id, -1 none), missing (some ids absent), not_in (none present)"""
    z = dict(n=0, full=0, bad=0, first_bad=-1, missing=0, not_in=0)
    if status(apack) != 'OK':
        return z
    m = apack['meta']; ppa, qpa = int(m.get('pp', 0)), int(m.get('qp', 0))
    keep = _i64(apack['T']) >= 0
    if 'badk' in apack:
        keep &= (np.asarray(apack['badk'], np.int64) & 3) == 0
    f, l, aid = _i64(apack['first_id'])[keep], _i64(apack['last_id'])[keep], _i64(apack['agg_id'])[keep]
    apx, aq = _i64(apack['px'])[keep], _i64(apack['qty'])[keep]
    aside = np.where(np.asarray(apack['maker'], bool)[keep], -1, 1)
    n = len(f)
    if not n:
        return z
    g = (~tt['bad']) & (~tt['dup']) & (tt['id'] >= 0)
    tid, tsd, tpx, tun = tt['id'][g], tt['side'][g], tt['px'][g], tt['units'][g]
    ppt, kt = int(tt['pp']), int(tt['pp']) + int(tt['qp'])
    o = np.argsort(f, kind='stable')
    j = np.searchsorted(f[o], tid, 'right') - 1
    inr = (j >= 0) & (tid <= l[o][np.maximum(j, 0)])
    j = o[np.maximum(j, 0)]
    cnt = np.bincount(j[inr], minlength=n)
    nids = l - f + 1
    full = cnt == nids
    sbad = np.zeros(n, bool); pbad = np.zeros(n, bool)
    np.logical_or.at(sbad, j[inr], tsd[inr] != aside[j[inr]])
    np.logical_or.at(pbad, j[inr], tpx[inr] * 10 ** ppa != apx[j[inr]] * 10 ** ppt)
    su = np.zeros(n, np.int64); np.add.at(su, j[inr], tun[inr])
    dbad = su * 10 ** (ppa + qpa) != apx * aq * 10 ** kt
    bad = full & (sbad | pbad | dbad)
    return dict(n=n, full=int(full.sum()), bad=int(bad.sum()), first_bad=int(aid[bad][0]) if bad.any() else -1,
                missing=int(((cnt > 0) & ~full).sum()), not_in=int((cnt == 0).sum()))


def _half_up(num, den, k):
    """num / den rounded to k decimals half up (a tie away from 0: CARD_B1_V7 rule 2), as a Fraction"""
    q = Fraction(int(num), int(den)) * 10 ** k
    s = -1 if q < 0 else 1
    return Fraction(s * int(abs(q) + Fraction(1, 2)), 10 ** k)


def _year_at(inp, Gn, S, c):
    """one coin's year minute-end row: (value, word or None per minute, 'NO_ROW' where the year has no row), or None when not handed"""
    g = (inp.get('year') or {}).get(Gn, {}).get(S)
    if g is None:
        return None
    rows = [str(x) for x in list(g.get('rows', inp.get('coins', [])))]
    if c not in rows:
        return None
    i = rows.index(c)
    words = list(g.get('reasons', []))
    e = np.asarray(g['empty'])[i]; v = np.asarray(g['value'])[i]; has = np.asarray(g.get('has', np.ones(v.shape, bool)))[i]
    w = np.array([None] + words, dtype=object)[e]
    return v, np.where(has, w, 'NO_ROW')


def _rc_row(what, c, y, ours, both_words, diffs=None, skip=None):
    """one (check, coin) row. ours[j] = (word or None, value or None). both_words: the year's empties are compared by their word (B1);
    else a year empty is not compared (counted year_empty: C13's own empties are not FLOWX's words)"""
    if y is None:
        return [what, c, 0, 0, 0, len(ours), 0, '', '', '']
    yv, yw = y
    n = eq = df = miss = ye = 0; first = ['', '', '']
    for j, (ow, ov) in enumerate(ours):
        if skip is not None and j in skip:
            continue                                                # ed4: a hole or lost minute, named apart
        if yw[j] == 'NO_ROW':
            miss += 1; continue
        if yw[j] is not None and not both_words:
            ye += 1; continue
        n += 1
        if ow is not None or yw[j] is not None:
            same = ow == yw[j]; os_, ys_ = (ow or 'valued'), (yw[j] or 'valued')
        else:
            same = ov is not None and float(ov) == float(yv[j]); os_, ys_ = ('%.12g' % ov if ov is not None else 'none'), '%.12g' % float(yv[j])
        eq += same; df += not same
        if not same and diffs is not None:
            diffs.append(j)                                         # ed3: the minute index, for the hour rule
        if not same and first[0] == '':
            first = ['%d' % j, os_, ys_]
    return [what, c, n, eq, df, miss, ye] + first


def _rc_day(pa, ttc, bkc, um, Kt):
    """ed4 (moved from the end of phase_b, the same arrays): phase A's raw check (a), (c) at the scales of the CARRY's rows and D's,
    its 00:00 minute from the CARRY's rows"""
    rc = {k: np.array(v, copy=True) for k, v in pa['rc'].items()}
    rc['buy'] = _rescale(_i64(rc['buy']), Kt - pa['pp'] - pa['qp']); rc['sell'] = _rescale(_i64(rc['sell']), Kt - pa['pp'] - pa['qp'])
    rc['close'] = np.where(_i64(rc['close']) >= 0, _rescale(_i64(rc['close']), ttc['pp'] - pa['pp']), -1)
    rc['m2'] = _rescale(_i64(rc['m2']), bkc['pp'] - pa['ppb'])
    r0 = rc_minute(ttc, bkc, um[:1])
    for k in rc:
        rc[k][0] = r0[k][0]
    return rc


def _e4_minutes(inp, c, rc, code, kt, pp, ppb):
    """ed4 (the owner 21:29 Berlin; split by cause, EDGE1 main 20:2xZ after EDGE2's finding 1): raw check a and c at D's minute ends
    (raw_checks' own comparisons) once the rows are added. Check a (B1 S01, S02 and C13 S01, the close: the trades tape): 'holes_a', the
    minutes where ours stands (a value) and the year differs (another value, or an empty word), 'lost_a' where ours is already empty and
    the year differs (a value, or another word). Check c (C13 S05, the book mid in force): 'holes_c', 'lost_c' alike. Nothing when the
    year is not handed (raw_checks then compares nothing either)"""
    nm = len(code)
    ha = np.zeros(nm, bool); la = np.zeros(nm, bool); hc = np.zeros(nm, bool); lc = np.zeros(nm, bool)
    for S, key in (('S01', 'buy'), ('S02', 'sell')):
        y = _year_at(inp, 'B1', S, c)
        if y is None:
            continue
        yv, yw = y
        for j in range(nm):
            if yw[j] == 'NO_ROW':
                continue
            if code[j]:
                if yw[j] is None or SEEN5[code[j] - 1] != yw[j]:
                    la[j] = True
                continue
            if yw[j] is not None or float(_half_up(int(rc[key][j]), 10 ** kt, 0)) != float(yv[j]):
                ha[j] = True
    for S in ('S01', 'S05'):
        y = _year_at(inp, 'C13', S, c)
        if y is None:
            continue
        yv, yw = y
        h_, l_ = (ha, la) if S == 'S01' else (hc, lc)                                       # the close: check a; the book mid: check c
        for j in range(nm):
            if yw[j] == 'NO_ROW' or yw[j] is not None:
                continue                                                                     # C13's own empties are not compared
            if S == 'S01':
                ov = float(Fraction(int(rc['close'][j]), 10 ** pp)) if rc['close'][j] >= 0 else None
            else:
                ov = float(Fraction(int(rc['m2'][j]), 2 * 10 ** ppb)) if rc['mok'][j] else None
            if ov is None:
                l_[j] = True
            elif ov != float(yv[j]):
                h_[j] = True
    la &= ~ha; lc &= ~hc
    fl = lambda m: np.flatnonzero(m).astype(np.int64)
    return dict(holes_a=fl(ha), lost_a=fl(la), holes_c=fl(hc), lost_c=fl(lc))


def cut_mask(t, lo, hi):
    """ed4: True at the times t strictly inside one of the open intervals (lo, hi) (a book hole: no mid in force there)"""
    t = _i64(t); m = np.zeros(len(t), bool)
    for a, b in zip(_i64(lo).tolist(), _i64(hi).tolist()):
        m |= (t > a) & (t < b)
    return m


def cut_spans(sp, lo, hi):
    """ed4: the closed live spans sp = (s, e) less the open intervals (lo, hi): what is left of each span (closed at the cut's ends),
    merged"""
    s, e = _i64(sp[0]), _i64(sp[1])
    lo, hi = _i64(lo), _i64(hi)
    if not len(s) or not len(lo):
        return s, e
    cuts = sorted(zip(lo.tolist(), hi.tolist()))
    S_, E_ = [], []
    for a, b in zip(s.tolist(), e.tolist()):
        segs = [(a, b)]
        for l_, h_ in cuts:
            if l_ >= b or h_ <= a:
                continue
            nxt = []
            for x, y in segs:
                if l_ < y and h_ > x:
                    if x <= l_:
                        nxt.append((x, l_))
                    if h_ <= y:
                        nxt.append((h_, y))
                else:
                    nxt.append((x, y))
            segs = nxt
        for x, y in segs:
            S_.append(x); E_.append(y)
    return merge_spans(np.array(S_, np.int64), np.array(E_, np.int64))


def _minute_text(T, d0):
    """ed4: 'j=n|...': added rows by the minute end j (0 = 00:00 of D) whose minute (j - 1 min, j] holds their stamp"""
    T = _i64(T if T is not None else [])
    if not len(T):
        return ''
    j = -((int(d0) - T) // MIN)
    u_, n_ = np.unique(j, return_counts=True)
    return '|'.join('%d=%d' % (a, b) for a, b in zip(u_.tolist(), n_.tolist()))



def raw_checks(D, coins, partials, carry_in, inp):
    """PRODUCER_FLOWX's raw check (e77a0317) at the year's minute ends of D, from what phase_b leaves in the partials (MX6): (a) the taker
    buy and sell dollars with T in (u - 60 s, u] received by u (repeats counted, Y6), rounded once to the whole dollar half up = B1 S01, S02
    (the year's empties by word against the seen state at u), and the last such row's price = C13 S01; (b) every aggTrade against its trades
    by id (side, price, dollars), with the counts of ids missing and absent; (c) the book mid in force = C13 S05. Refuse when any minute or
    aggTrade differs (the named cases of 22 to 24 Sep 2025 and the threshold are EDGE1's: not applied here).
    ED. 4: the minutes phase_b made HOLES or found lost (_e4_minutes) are not compared again in their own check: each coin's rows 'ed4
    unknown a' (check a: the trades tape) and 'ed4 unknown c' (check c: the book) name them (compared = holes, differ = lost;
    first_differ the holes, ours the lost minutes) and they count in the hours; 'ed4 added not_in' and
    'ed4 added gap' name the rows add_rows added (compared = their number; first_differ = 'j=rows|...' by the minute end j that holds their
    stamp). Refused at RAWC_BAD_HOURS UTC hours holding a differing, hole or lost minute (pooled), or on any check b difference.
    REV B: the minutes of a coin missing its trades or aggTrades file of D are named in 'ed4 unknown a, no aggTrades' ('ed4 unknown c,
    ...'; 'no trades file' when that one is missing): '<coin> <n> minutes', the minutes listed; they are not pooled in the hours.
    REV C (BED): a compared difference (dma, dmb) is pooled in the hours for every coin; the named rows list holes and lost minutes only."""
    ab = unflatten(partials, '__after_b__.')
    if not ab:
        raise ValueError('raw_checks reads what phase_b leaves in the partials: call phase_b on them first')
    rows = []
    dm = []                                                       # ed3: differing minute indices of checks a and c, pooled over coins
    d0 = day0(D)
    for c in coins:
        r = ab['coin'][c] if 'coin' in ab else unflatten(partials, '__after_b__.coin.%s.' % c)
        rc, kt, pp, ppb, code = r['rc'], int(r['kt']), int(r['pp']), int(r['ppb']), _i64(r['code'])
        nm = len(code)
        e4 = r.get('e4') or {}
        g4 = lambda k: [int(x) for x in np.atleast_1d(np.asarray(e4.get(k, np.zeros(0, np.int64)))).tolist()]
        ha, la, hc, lc = g4('holes_a'), g4('lost_a'), g4('holes_c'), g4('lost_c')
        skip_a, skip_c = set(ha) | set(la), set(hc) | set(lc)
        dma, dmb = [], []                                                                    # rev b: this coin's compared differences (a, c)
        for S, key in (('S01', 'buy'), ('S02', 'sell')):
            ours = [(SEEN5[code[j] - 1], None) if code[j] else (None, float(_half_up(int(rc[key][j]), 10 ** kt, 0))) for j in range(nm)]
            rows.append(_rc_row('a B1 %s' % S, c, _year_at(inp, 'B1', S, c), ours, True, dma, skip_a))
        ours = [(None, float(Fraction(int(rc['close'][j]), 10 ** pp)) if rc['close'][j] >= 0 else None) for j in range(nm)]
        rows.append(_rc_row('a C13 S01', c, _year_at(inp, 'C13', 'S01', c), ours, False, dma, skip_a))
        ours = [(None, float(Fraction(int(rc['m2'][j]), 2 * 10 ** ppb)) if rc['mok'][j] else None) for j in range(nm)]
        rows.append(_rc_row('c C13 S05', c, _year_at(inp, 'C13', 'S05', c), ours, False, dmb, skip_c))
        b = r['rcb']
        rows.append(['b aggTrades', c, int(b['full']), int(b['full']) - int(b['bad']), int(b['bad']), int(b['missing']), int(b['not_in']),
                     str(int(b['first_bad'])) if int(b['first_bad']) >= 0 else '', '', ''])
        tn, tg = e4.get('T_notin'), e4.get('T_gap')
        rows.append(['ed4 added not_in', c, int(np.size(tn)) if tn is not None else 0, 0, 0, 0, 0, _minute_text(tn, d0), '', ''])
        rows.append(['ed4 added gap', c, int(np.size(tg)) if tg is not None else 0, 0, 0, 0, 0, _minute_text(tg, d0), '', ''])
        txt = lambda js: ','.join('%d' % j for j in js)
        rows.append(['ed4 unknown a', c, len(ha), 0, len(la), 0, 0, txt(ha), txt(la), ''])
        rows.append(['ed4 unknown c', c, len(hc), 0, len(lc), 0, 0, txt(hc), txt(lc), ''])
        fl_ = np.asarray(r['files'], bool) if 'files' in r else np.ones(2, bool)
        dm += dma + dmb                                                                      # rev c (BED): a compared difference counts for every coin
        if bool(fl_.all()):                                                                  # rev b: a coin with both files counts in the hours
            dm += sorted(skip_a | skip_c)
        else:                                                                                # rev b: UNKNOWN as before, named, not in the hours
            why = 'no aggTrades' if not bool(fl_[1]) else 'no trades file'
            for cause, js in (('a', sorted(skip_a)), ('c', sorted(skip_c))):                # rev c: holes and lost minutes only
                if js:
                    rows.append(['ed4 unknown %s, %s' % (cause, why), c, len(js), 0, 0, 0, 0, '%s %d minutes' % (c, len(js)), txt(js), ''])
    hours = sorted({int(j) // 60 for j in dm})                     # ed3: the UTC hour of the day's minute index j (minute ends in order), j // 60
    if hours:
        rows.append(['hours a c', 'ALL', 24, 24 - len(hours), len(hours), 0, 0, ','.join('%d' % h for h in hours), '', ''])
    bad_b = any(int(x[4]) > 0 for x in rows if x[0] == 'b aggTrades')
    return dict(header=list(RC_HEAD), rows=rows, refuse=bool(bad_b or len(hours) >= RAWC_BAD_HOURS))
