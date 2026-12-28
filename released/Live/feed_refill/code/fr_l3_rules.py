"""fr_l3_rules.py (Live/feed_refill V1.2, LIVE4 31 Oct 2026; layer L3): the refill's rules as pure functions: exact decimals from
E notation, the output folder never inside the live feed or sealed/, the seen-time window. V1.1's functions (run_vision_refill_v1.py),
verbatim."""
import decimal
import os

from fr_l0_base import FORBIDDEN


def dec_plain(dec, text):
    """Binance daily files write some numbers in E notation (1.174164E7, 27 Oct J20262743): turn them into the plain decimal text
    exactly (Decimal, no float), then the signed dec. Plain text passes through unchanged."""
    s = text.strip()
    if 'e' in s.lower():
        try: d = decimal.Decimal(s)
        except decimal.InvalidOperation: raise ValueError('not a plain decimal: %r' % text)
        if not d.is_finite(): raise ValueError('not a plain decimal: %r' % text)
        s = format(d, 'f')
    return dec(s)


def check_out(out):
    a = os.path.abspath(out)
    for bad in FORBIDDEN:
        if bad in a: raise ValueError('refused: out %s is inside the live feed tree or sealed/' % a)
    return a


def pick(holes, seen_from=None, seen_to=None):
    """keep the holes whose seen time is inside [seen_from, seen_to) (None = open end)."""
    out = {}
    for s, hs in holes.items():
        k = [h for h in hs if (seen_from is None or h[2] >= seen_from) and (seen_to is None or h[2] < seen_to)]
        if k: out[s] = k
    return out
