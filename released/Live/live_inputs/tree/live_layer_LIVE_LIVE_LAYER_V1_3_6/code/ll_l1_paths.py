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
