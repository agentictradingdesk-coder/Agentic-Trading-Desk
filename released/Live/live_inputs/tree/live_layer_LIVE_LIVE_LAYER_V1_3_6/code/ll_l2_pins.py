"""ll_l2_pins.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; ARCHITECTURE.md 6.1, layer L2): the by-path loads of other teams' code,
each refused unless its sha16 is the pinned one. V1.2 holds the PRICE rule's (moved verbatim from livelayer_v1_price.py: PX3S_V2_SHA16,
MAKE_PRICE_PAST_SHA16, load_rule, pins); SCOUT's alarms, c22, NAUTILUS and B1-B3 still load in their V1.3 modules (copies in code/).
  load_rule(e_px2=None)          px3s_v2 from e_px2, env LIVELAYER_E_PX2 or ll_l1_paths.E_PX2_DEFAULT; ImportError (named) when its sha16
                                 is not PX3S_V2_SHA16; cached for the process (the first folder wins, as V1.1)
  pins(e_px2=None, maker=None)   {file name: sha16} of the rule's files for the seal's sources (the maker, env LIVELAYER_PRICE_MAKER or
                                 MAKER_DEFAULT, is read for its sha16 only, when it is there)"""
import importlib.util, os
from ll_l0_base import sha16_file
from ll_l1_paths import E_PX2_DEFAULT, MAKER_DEFAULT

PX3S_V2_SHA16 = 'c835e40ae004cdd2'
MAKE_PRICE_PAST_SHA16 = '7271bdff18991347'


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
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)   # pyright: ignore[reportArgumentType, reportOptionalMemberAccess]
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
