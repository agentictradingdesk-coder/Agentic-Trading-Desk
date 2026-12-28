"""livelayer_v1_price.py (BUILD1, 22 Oct 2026; ARCH_LIVE_LAYER_V3 716edd7fed95a3b3 s2 'PRICE (3 s bins ...) by make_price_past_v1's rule').
THE PRICE BLOCK of the live engine: one 3 s bin of one coin, from the trades whose EXCHANGE time is in the bin, by the daily build's own
rule, imported by sha16, never copied:
  make_price_past_v1 7271bdff18991347 (team/LAYERS/scripts/price_v1) -> px3s_tardis_v3 1c377c48 (day_bins_lm: rows sorted by (ts, id),
  ids deduped keeping the first, amount 0 dropped) -> px3s_v2.bins_3s_v2 c835e40ae004cdd2 (team/PRICES/code/e_px2): bin k = t_ms // 3000,
  te = 3 (k + 1) s, close = the last trade, tl = its ms, n, buy/sell USD (is_buyer_maker -> sell), hi, lo.
The engine calls bin_row() on a CLOSED bin's rows (no look-ahead: only rows whose exchange time is in [te - 3 s, te)); bins_3s_v2 is the
function that runs, the module file is checked by sha16 before import (a mismatch: ImportError, named).
KNOWN LIMIT (named, not hidden): the build dedupes ids over the whole day; live dedupes inside the bin and over the engine's recent-id
window (the closed-bin keep). A repeated id more than the keep apart is a DATA TIE matter (both rows counted live)."""
import hashlib, importlib.util, os, sys

PX3S_V2_SHA16 = 'c835e40ae004cdd2'
MAKE_PRICE_PAST_SHA16 = '7271bdff18991347'
E_PX2_DEFAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'PRICES', 'code', 'e_px2')
MAKER_DEFAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'LAYERS', 'scripts', 'price_v1', 'make_price_past_v1.py')
US = 1_000_000
BIN_US = 3 * US


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


_V = None


def load_rule(e_px2=None):
    """px3s_v2 from its home, after its sha16 check -> the module (cached)"""
    global _V
    if _V is not None:
        return _V
    d = e_px2 or os.environ.get('LIVELAYER_E_PX2') or E_PX2_DEFAULT
    p = os.path.join(d, 'px3s_v2.py')
    got = sha16_file(p)
    if got != PX3S_V2_SHA16:
        raise ImportError('%s is %s, not the pinned %s: refused (the PRICE rule is imported by sha16)' % (p, got, PX3S_V2_SHA16))
    sp = importlib.util.spec_from_file_location('livelayer_px3s_v2_%s' % got, p)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    _V = m
    return m


def pins(e_px2=None, maker=None):
    """{file name: sha16} of the rule's files, for the seal's sources (the maker is read for its sha16 only)"""
    d = e_px2 or os.environ.get('LIVELAYER_E_PX2') or E_PX2_DEFAULT
    out = {'px3s_v2.py': sha16_file(os.path.join(d, 'px3s_v2.py'))}
    mk = maker or os.environ.get('LIVELAYER_PRICE_MAKER') or MAKER_DEFAULT
    if os.path.isfile(mk):
        out['make_price_past_v1.py'] = sha16_file(mk)
    return out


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
