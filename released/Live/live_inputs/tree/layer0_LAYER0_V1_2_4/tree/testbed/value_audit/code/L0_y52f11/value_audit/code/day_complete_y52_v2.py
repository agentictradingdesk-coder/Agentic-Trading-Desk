#!/usr/bin/env python3
"""day_complete_y52_v2.py (LAYERS, 18 Oct 2026; PAPER F258; the 20 Jul 2026 FAIL of 15459 and 15464; ARCH 04:55:19Z (2): it lands WITH the
drivers' fill fix of A5, B1, B2, B3, never alone) = day_complete_y52_v1.py (the home's own copy, not pinned here: the home's MANIFEST pins it; LAYERS 20 Oct: the 18 Oct draft pinned the
f11 copy 5f6f10d1 and pointed CODE at L0_y52f11, so any other home stopped), imported whole, plus ONLY two proof paths for
v17's pack_filled (E3: a FILLED hole coin-minute is closed when the part's trades pack is a real file of a fill root):
  (1) the year's fill root ${DATA_DRIVE}/volat_year_20250910/packs/fill (the year's DB2_PACKS_ROOT) joins v17's FILL_ROOTS (the
      test-era ${DATA_DRIVE}/judge_scratch/packs_l0b_fill, v17 line 1328);
  (2) when the links folders a part records (parts/<P>.inputs.tsv, kind links) hold no trades pack of the coin, the folder of the same
      name under the year drivers' WORK (${DATA_DRIVE}/volat_year_20250910/work/work_DB2/links, where a driver_links driver makes its
      own links: drive_l0b_A5v3_day.py line 18) is read the same way.
The rule is v17's, unchanged: every pack found must resolve (realpath) to a real file under a fill root's trades_v1/, one at least; a pack
of the recording (packs/trades_v1, the holes left in) stays 'not proven' and its clean values stay a FAULT. USE: every mode of v28."""
import csv
import hashlib
import importlib.util
import os
import sys

CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'                   # the home's maker points it at the home's code (as y52_v1)
if not os.path.isdir(CODE):
    CODE = os.path.dirname(os.path.abspath(__file__))
V1_FILE = os.path.join(CODE, 'day_complete_y52_v1.py')        # no sha16 pin here (as y52_v1 pins v28): each home's copy of y52_v1 has its own sha16 (source 3f73dd67, f11 5f6f10d1, f12 d8b30234); the home is pinned whole by its MANIFEST
YEAR_FILL = '${DATA_DRIVE}/volat_year_20250910/packs/fill'
YEAR_LINKS = '${DATA_DRIVE}/volat_year_20250910/work/work_DB2/links'


def _sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def _load(name, path, want):
    s = _sha16(path)
    if s != want:
        raise SystemExit('STOP %s: sha16 %s, %s expected' % (path, s, want))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m


if not os.path.isfile(V1_FILE):                                                         # EDGE1 07:30:40Z note (b): STOP by name
    raise SystemExit('STOP %s: no day_complete_y52_v1.py there; y52_v2 runs only inside a made home (its CODE points at the home)' % V1_FILE)
V1 = _load('day_complete_y52_v1', V1_FILE, _sha16(V1_FILE))   # its own sha16: this load CHECKS NOTHING (LAB4, EDGE1 07:2x to 07:30Z); the home's MANIFEST pin is the check
V17 = sys.modules['day_complete_v17']
V17.FILL_ROOTS = tuple(V17.FILL_ROOTS) + (YEAR_FILL,)                                    # (1)
_V17_PACK_FILLED = V17.pack_filled


def _links_of(ctx, P):
    ip = os.path.join(ctx['dir'], 'parts', P + '.inputs.tsv')
    if not os.path.isfile(ip):
        return []
    return [r.get('path') or '' for r in csv.DictReader(open(ip), delimiter='\t') if r.get('kind') == 'links']


def pack_filled(ctx, P, coin):
    """v17's pack_filled with the year's fill root (1); when it finds no trades pack in the part's links folders, the same test on the
    folders of the same names under YEAR_LINKS (2). (True, the real path) or (False, why)"""
    ok, why = _V17_PACK_FILLED(ctx, P, coin)
    if ok or not why.startswith('no trades_v1'):
        return ok, why
    alt = [os.path.join(YEAR_LINKS, os.path.basename(os.path.normpath(x))) for x in _links_of(ctx, P) if x]
    tops = [os.path.join(os.path.realpath(x), 'trades_v1') + os.sep for x in V17.FILL_ROOTS if os.path.isdir(x)]
    rel = os.path.join('trades_v1', V17.coin_base(ctx, coin), ctx['D'] + '.npz'); got = []
    for L in alt:
        q = os.path.join(L, rel)
        if not os.path.lexists(q):
            continue
        rp = os.path.realpath(q)
        if not (os.path.isfile(rp) and not os.path.islink(rp) and any(rp.startswith(t) for t in tops)):
            return False, '%s resolves to %s (a driver\'s own links folder)' % (q, rp)
        got.append(rp)
    if not got:
        return False, '%s; nor in the drivers\' folders %s' % (why, ' '.join(alt)[:200])
    return True, got[0]


V17.pack_filled = pack_filled                                                            # (2), called by v17's check_named


def main():
    print('Y52 V2: the year fill root %s and the drivers\' links folders %s as E3 fill proof paths (v17 rule unchanged); v1 %s (%s)' % (
        YEAR_FILL, YEAR_LINKS, V1_FILE, _sha16(V1_FILE)), flush=True)
    return V1.main()


if __name__ == '__main__':
    sys.exit(main())
