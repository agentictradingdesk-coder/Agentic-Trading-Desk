"""ll_l1_paths.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; ARCHITECTURE.md 6.1, layer L1): THE ONE PLACE of the default folders
of other teams' code the live layer's modules fall back on when no env names them. V1.1 kept each default in its own module, relative to
that module's place in tree/team/LIVELAYER/<code|indicators|flow> (PATCHES_V1.json); code/ sits at the home's top, so the same folders
are named here relative to THIS file, in the same form (os.path.join of this file's folder and '..' parts: each default names the same
file as V1.1's, by os.path.abspath). The env override names and their order are unchanged and stay where they were read (each module:
env first, then this default). Nothing here reads the env, the disk or the clock.
  default             env read first (by)                       V1.1 line
  FEED_CODE_DEFAULT   LIVELAYER_FEED_CODE (feed_v5)              livelayer_v1_feed_v5.py FEED_CODE_DEFAULT
  E_PX2_DEFAULT       LIVELAYER_E_PX2 (ll_l2_pins)               livelayer_v1_price.py E_PX2_DEFAULT
  MAKER_DEFAULT       LIVELAYER_PRICE_MAKER (ll_l2_pins)         livelayer_v1_price.py MAKER_DEFAULT
  LAB3_DEFAULT        LIVELAYER_LAB3 (seal_v9, band_v1)          livelayer_v1_seal_v9.py LAB3_DEFAULT, livelayer_v1_band_v1.py LAB3
  PCTMAKER_DEFAULT    none (band_v1)                             livelayer_v1_band_v1.py PCTMAKER
  ALARMS_TEAM         LIVELAYER_SCOUT_ALARMS, _C22, _CARDS       livelayer_v1_alarms_v4.py R (the team folder the three are under)
  PRODUCER_DIR        LIVELAYER_PRODUCERS (flow_v1)              livelayer_v1_flow_v1.py PRODUCER_DIR (B1-B3)
  NAUTILUS_DEFAULT    LIVELAYER_NAUTILUS (ind_v2)                livelayer_v1_ind_v2.py PRODUCER_DEFAULT
The live service sets only the settings' env block (LIVELAYER_C22, _SCOUT_ALARMS, _LAB3, _FEED_CODE, _E_PX2), so it runs on
MAKER_DEFAULT, PCTMAKER_DEFAULT, ALARMS_TEAM (the cards), PRODUCER_DIR and NAUTILUS_DEFAULT (DESIGN R4; tests/ll/test_paths_v1.py)."""
import os

CODE = os.path.dirname(os.path.abspath(__file__))
FEED_CODE_DEFAULT = os.path.join(CODE, '..', 'tree', 'team', 'FEED', 'code')
E_PX2_DEFAULT = os.path.join(CODE, '..', 'tree', 'team', 'PRICES', 'code', 'e_px2')
MAKER_DEFAULT = os.path.join(CODE, '..', 'tree', 'team', 'LAYERS', 'scripts', 'price_v1', 'make_price_past_v1.py')
LAB3_DEFAULT = os.path.join(CODE, '..', 'tree', 'team', 'LAB3', 'code')
PCTMAKER_DEFAULT = os.path.join(CODE, '..', 'tree', 'team', 'PCTMAKER', 'code')
ALARMS_TEAM = os.path.join(CODE, '..', 'tree', 'team')
PRODUCER_DIR = os.path.join(CODE, '..', 'tree', 'testbed', 'value_audit', 'code', 'L0_y52f11', 'value_audit', 'code')
NAUTILUS_DEFAULT = (os.path.join(CODE, '..', 'tree', 'testbed', 'value_audit', 'code', 'L0_y52f11', 'value_audit', 'code') + '/'
                    'prod_NAUTILUS_v4.py')
# V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A10): the shared live kit's vendored folder (REGISTER LK-R0; loaded by path in ll_l2_pins.load_kit)
KIT_DIR = os.path.join(CODE, '..', 'tree', 'team', 'LIVE4', 'homes', 'live_kit', 'code')
TREE_DIR = os.path.join(CODE, '..', 'tree')
KIT_PINS = {'lk_l0_proc.py': '41b98da44035cfe9', 'lk_l1_settings.py': '11552fe3155dfa3a', 'lk_l4_child.py': 'a408fecfa849d706'}   # live kit V1.0.1 (RELEASE_LIVE_LIVE_KIT_V1_0_1.json 9172617d4da857be)
KIT_DEPS = {'lk_l4_child': ('lk_l0_proc',)}


def load_kit(name, kit_dir=None):
    """V1.4.1 (R1 A10): the live kit's module name (lk_l1_settings, lk_l4_child) by path from KIT_DIR, its sha16 checked against KIT_PINS
    before it runs (ImportError named); its kit imports loaded first the same way; cached in sys.modules under its own name (no sys.path change)"""
    import hashlib, importlib.util, sys
    m = sys.modules.get(name)
    if m is not None:
        return m
    for dep in KIT_DEPS.get(name, ()):
        load_kit(dep, kit_dir)
    p = os.path.join(kit_dir or KIT_DIR, name + '.py')
    got = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16] if os.path.isfile(p) else 'MISSING'
    if got != KIT_PINS.get(name + '.py'):
        raise ImportError('%s is %s, not the pinned %s: refused (the live kit is vendored by sha16, REGISTER LK-R0)' % (p, got, KIT_PINS.get(name + '.py')))
    sp = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(sp); sys.modules[name] = m   # pyright: ignore[reportArgumentType]
    sp.loader.exec_module(m)                                        # pyright: ignore[reportOptionalMemberAccess]
    return m
# V1.4 (LIVE4_LL 6 Nov 2026): the folders of the band table's rule code, copied once from the released pct tool (VENDOR.tsv V1.4 rows),
# in the pct tool's own order (pct.sh CODEPATH): lab3, EDGE1's pctx and pct, LAB3's lab, value_audit (prod_FIFTHS_v11), PCTMAKER
PCT_RULE_DIRS = tuple(os.path.join(CODE, '..', 'tree', *p) for p in (
    ('team', 'LAB3', 'code'), ('team', 'BED', 'seats', 'EDGE1', 'proposals', 'pctx'), ('team', 'BED', 'seats', 'EDGE1', 'proposals', 'pct'),
    ('team', 'LAB3', 'code', 'lab'), ('testbed', 'value_audit', 'code'), ('team', 'PCTMAKER', 'code')))
