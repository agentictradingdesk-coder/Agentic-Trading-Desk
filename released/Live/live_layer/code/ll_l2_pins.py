"""ll_l2_pins.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; ARCHITECTURE.md 6.1, layer L2): the by-path loads of other teams' code,
each refused unless its sha16 is the pinned one. V1.2 holds the PRICE rule's (moved verbatim from livelayer_v1_price.py: PX3S_V2_SHA16,
MAKE_PRICE_PAST_SHA16, load_rule, pins); SCOUT's alarms, c22, NAUTILUS and B1-B3 still load in their V1.3 modules (copies in code/).
  load_rule(e_px2=None)          px3s_v2 from e_px2, env LIVELAYER_E_PX2 or ll_l1_paths.E_PX2_DEFAULT; ImportError (named) when its sha16
                                 is not PX3S_V2_SHA16; cached for the process (the first folder wins, as V1.1)
  pins(e_px2=None, maker=None)   {file name: sha16} of the rule's files for the seal's sources (the maker, env LIVELAYER_PRICE_MAKER or
                                 MAKER_DEFAULT, is read for its sha16 only, when it is there)
V1.4 (LIVE4_LL 6 Nov 2026): the band table's rule code (PCTMAKER pct_maker, pct_inputs, band_maker; EDGE1 levels_bin_v1-v4, levels_x1_v1;
prod_FIFTHS_v11, fifths_rule_v2), each file pinned by sha16 (PCT_RULE_PINS: the released pct tool's bytes, VENDOR.tsv):
  load_pct_rule(dirs=None)       found in ll_l1_paths.PCT_RULE_DIRS, every pin checked, four loaded by path (the rest by their own imports),
                                 every loaded module's file checked again (ImportError named) -> namespace PM, PIN, LX, L4, PF, BM, pins;
                                 cached for the process (the table child only)
V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A5, A10):
  PCT_RULE_PINS also pins pct_rule_v2.py (levels_bin rows_for imports it) and lab3/days.py (the reader of the own and seed days);
  PCT_DATA_PINS pins the 8 registers prod_FIFTHS_v11.Rules opens (found by an audit hook; the released PCT_V1_4's bytes): a changed
  file refuses the table child (ImportError named) before any module loads.
  load_kit, KIT_PINS             the live kit's pinned by-path load, defined at L1 (ll_l1_paths: the guard ll_l1_inputs uses it; imports
                                 go down only) and named here for the callers of the pins"""
import importlib.util, os, sys, types
from ll_l0_base import sha16_file
from ll_l1_paths import E_PX2_DEFAULT, KIT_PINS, MAKER_DEFAULT, PCT_RULE_DIRS, TREE_DIR, load_kit   # noqa: F401 (load_kit, KIT_PINS: V1.4.1, kept here by name)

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


PCT_RULE_PINS = {'pct_maker.py': 'b49acc2ef2e056e4', 'pct_inputs.py': '2ba0c968bcf64098', 'band_maker.py': 'f4baec4be1bf0d18',
                 'levels_bin_v1.py': '846a2e2f06ea6275', 'levels_bin_v2.py': '6e69c22aaf1f1441', 'levels_bin_v3.py': '560150d90ec836d2',
                 'levels_bin_v4.py': '9838b624546fbc7a', 'levels_x1_v1.py': 'f1a69822318f1b14', 'prod_FIFTHS_v11.py': '1381ad35013f8de3',
                 'fifths_rule_v2.py': '1057542b1307362f'}
PCT_RULE_PINS.update({'pct_rule_v2.py': '4991e0b5145a3b5c', 'lab3/days.py': 'd394a80cc0c896db'})   # V1.4.1 (R1 A5)
PCT_DATA_PINS = {'testbed/e1_market_weather/E1_MEASURES_V2.tsv': '187b040cbbb3e0e9',                  # V1.4.1 (R1 A5): what Rules() opens
                 'testbed/value_audit/registers/FIFTHS_NONE_V1.tsv': 'ac919f485af5ca18',
                 'testbed/value_audit/registers/FIFTHS_NONE_VALUE_V2.tsv': '4e50e3fa3e1a7cb8',
                 'testbed/value_audit/registers/FIFTHS_NO_V1.tsv': '9ca84509810e0f79',
                 'testbed/value_audit/registers/L0B_METRIC_CATALOGUE_V2.tsv': 'cc46a73a1ea5a486',
                 'testbed/value_audit/registers/METRIC_CLOCK_FIFTHS_V2.tsv': 'f0d591017d6df718',
                 'testbed/value_audit/registers/SETTINGS_FIFTHS_V9.tsv': 'ede04319e989965e',
                 'testbed/value_audit/registers/SETTINGS_LEVELS_V5.tsv': 'ab5f3b5b1da52cfa'}
def check_pct_data(tree=None):
    """V1.4.1: the registers the rule reads, each against its pin -> ['<file> is <got>, not <pin>', ...] ([] = all pinned bytes)"""
    tree = tree or TREE_DIR
    out = []
    for f, want in sorted(PCT_DATA_PINS.items()):
        p = os.path.join(tree, f); got = sha16_file(p) if os.path.isfile(p) else 'MISSING'
        if got != want:
            out.append('%s is %s, not the pinned %s' % (f, got, want))
    return out


_R = None
PCT_RULE_LOAD = ('levels_x1_v1.py', 'prod_FIFTHS_v11.py', 'pct_maker.py', 'band_maker.py')   # loaded by path, in this order; the rest by their own imports


def load_pct_rule(dirs=None):
    """V1.4: the band table's rule modules, each file's sha16 checked before and each loaded module's file after -> namespace (cached).
    The modules put their own folders on sys.path as they do in the pct tool (levels_x1_v1: pctx and pct; prod_FIFTHS_v11: its own);
    lab3 and LAB3's lab come from livelayer_v1_band_v1._imports (the band child calls it first)"""
    global _R
    if _R is not None:
        return _R
    dirs = [os.path.abspath(d) for d in (dirs or PCT_RULE_DIRS)]
    bad = check_pct_data()
    if bad:
        raise ImportError('the band table rule registers changed: %s: refused (V1.4.1, PCT_DATA_PINS)' % '; '.join(bad))
    path = {}
    for n, want in sorted(PCT_RULE_PINS.items()):
        p = next((os.path.join(d, n) for d in dirs if os.path.isfile(os.path.join(d, n))), None)
        got = sha16_file(p) if p else 'MISSING'
        if got != want:
            raise ImportError('%s is %s, not the pinned %s: refused (the band table rule is imported by sha16)' % (p or n, got, want))
        path[n] = p
    mods = {}
    for n in PCT_RULE_LOAD:
        name = n[:-3]; m = sys.modules.get(name)
        if m is None:
            sp = importlib.util.spec_from_file_location(name, path[n])
            m = importlib.util.module_from_spec(sp); sys.modules[name] = m   # pyright: ignore[reportArgumentType]
            sp.loader.exec_module(m)                                        # pyright: ignore[reportOptionalMemberAccess]
        mods[name] = m
    if 'pct_rule_v2' not in sys.modules:                                    # V1.4.1 (R1 A5): rows_for imports it by name; loaded here from its pinned file
        sp = importlib.util.spec_from_file_location('pct_rule_v2', path['pct_rule_v2.py'])
        m = importlib.util.module_from_spec(sp); sys.modules['pct_rule_v2'] = m   # pyright: ignore[reportArgumentType]
        sp.loader.exec_module(m)                                            # pyright: ignore[reportOptionalMemberAccess]
    for n, want in sorted(PCT_RULE_PINS.items()):                           # every pinned module that is loaded came from a pinned file
        m = sys.modules.get(n[:-3].replace('/', '.'))                       # lab3/days.py: the module lab3.days
        if m is not None and sha16_file(m.__file__) != want:
            raise ImportError('%s was loaded from %s (%s), not the pinned %s: refused' % (n, m.__file__, sha16_file(m.__file__), want))
    _R = types.SimpleNamespace(PM=mods['pct_maker'], PIN=mods['pct_maker'].PIN, LX=mods['levels_x1_v1'], L4=sys.modules['levels_bin_v4'],
                               PF=mods['prod_FIFTHS_v11'], BM=mods['band_maker'], pins={n: PCT_RULE_PINS[n] for n in path})
    return _R
