"""ll_l3_price.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; ARCHITECTURE.md 6.1, layer L3; V1.1 livelayer_v1_price.py, BUILD1 22 Oct
2026, ARCH_LIVE_LAYER_V3 716edd7fed95a3b3 s2 'PRICE (3 s bins ...) by make_price_past_v1's rule'). THE PRICE BLOCK of the live engine: one
3 s bin of one coin, from the trades whose EXCHANGE time is in the bin, by the daily build's own rule, imported by sha16, never copied:
  make_price_past_v1 7271bdff18991347 (team/LAYERS/scripts/price_v1) -> px3s_tardis_v3 1c377c48 (day_bins_lm: rows sorted by (ts, id),
  ids deduped keeping the first, amount 0 dropped) -> px3s_v2.bins_3s_v2 c835e40ae004cdd2 (team/PRICES/code/e_px2): bin k = t_ms // 3000,
  te = 3 (k + 1) s, close = the last trade, tl = its ms, n, buy/sell USD (is_buyer_maker -> sell), hi, lo.
The engine calls bin_row() on a CLOSED bin's rows (no look-ahead: only rows whose exchange time is in [te - 3 s, te)); bins_3s_v2 is the
function that runs, the module file is checked by sha16 before import (a mismatch: ImportError, named; ll_l2_pins.load_rule).
KNOWN LIMIT (named, not hidden): the build dedupes ids over the whole day; live dedupes inside the bin and over the engine's recent-id
window (the closed-bin keep). A repeated id more than the keep apart is a DATA TIE matter (both rows counted live).
V1.2: the module the engine and the seal (copies in code/ until V1.4) import as PRC; the names they read on it that V1.1's price module
defined are imported here from their one place (US, BIN_US, sha16_file: ll_l0_base; PX3S_V2_SHA16, MAKE_PRICE_PAST_SHA16, load_rule,
pins: ll_l2_pins), so their PRC.<name> lines stay as they were. engine_v16's bin_row_t joins this module in V1.4 (the engine's edition)."""
from ll_l0_base import US, BIN_US, sha16_file                                   # noqa: F401 (PRC.US, PRC.BIN_US, PRC.sha16_file)
from ll_l2_pins import PX3S_V2_SHA16, MAKE_PRICE_PAST_SHA16, load_rule, pins     # noqa: F401 (read as PRC.<name> by the copies)

__all__ = ['US', 'BIN_US', 'sha16_file', 'PX3S_V2_SHA16', 'MAKE_PRICE_PAST_SHA16', 'load_rule', 'pins', 'bin_of', 'bin_row', 'iface_value']


def bin_of(t_ex_us):
    """the bin index j (te = 3 s x j) of a trade: the first multiple of 3 s after its exchange ms, as bins_3s_v2 (k = t_ms // 3000, te = 3 (k + 1))"""
    return (t_ex_us // 1000) // 3000 + 1


def bin_row(rows):
    """a closed bin's trades (dicts: t_ex_us, id, px, qty, buyer_maker) -> (te_s, tl_ms, px, n, buy, sell, hi, lo) by bins_3s_v2, or None
    when no trade is kept. As day_bins_lm: sort by (ts, id), keep the first of each id, drop amount 0."""
    if not rows:
        return None
    V = load_rule()
    srt = sorted(rows, key=lambda r: (r['t_ex_us'], r['id']))
    seen = set(); g = []
    for r in srt:
        if r['qty'] == 0:
            continue
        if r['id'] in seen:
            continue
        seen.add(r['id'])
        g.append(((r['t_ex_us'] // 1000), float(r['px']), float(r['qty']), bool(r['buyer_maker'])))
    if not g:
        return None
    out = V.bins_3s_v2(g)
    if len(out) != 1:
        raise AssertionError('one bin gave %d rows: rows of two bins were handed' % len(out))
    return out[0]


def iface_value(row):
    """the interface's PRICE value (tl_us, px, n) (livelayer_iface_v1), from a bins_3s_v2 row; an empty bin (None, None, 0)"""
    if row is None:
        return (None, None, 0)
    return (int(row[1]) * 1000, float(row[2]), int(row[3]))
