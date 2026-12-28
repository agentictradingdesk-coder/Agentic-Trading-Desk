"""hl_l3_coins.py (Live/feed V1.6, LIVE4 31 Oct 2026; layer L3, FEED-HL): which coins the recorder subscribes. hl_name (a feed symbol ->
Hyperliquid's coin name, the one mapping rule) moved verbatim from feed_hl_v1; coin_set (the roster first, then the keep-list coins,
each mapped and kept only when Hyperliquid lists it) moved verbatim from release_v17_1/feed_v17_hl_main (HL.hl_name -> hl_name,
HL.M -> M: the same functions). Exchange-specific: a new exchange's copy writes its own name rule here."""
from hl_l0_base import M


def hl_name(sym, listed):
    """a feed symbol -> the Hyperliquid coin name, or None: BTCUSDT -> BTC; 1000PEPEUSDT -> kPEPE (Hyperliquid's 1000-unit coins)."""
    b = sym[:-4] if sym.endswith('USDT') else sym
    for c in (b, ('k' + b[4:]) if b.startswith('1000') else None):
        if c and c in listed: return c
    return None


def coin_set(settings, keep_symbols, listed):
    """-> (coins in order: the signed set first, then keep coins not in it; feed symbols not on Hyperliquid)."""
    syms = M.union_symbols(settings['symbols'], keep_symbols)
    coins = []
    for x in syms:
        c = hl_name(x, listed)
        if c and c not in coins: coins.append(c)
    return coins, [x for x in syms if not hl_name(x, listed)]
