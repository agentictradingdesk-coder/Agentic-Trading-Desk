#!/usr/bin/env python3
"""day_complete_y52_v1.py (LAYERS for the year line, 14 Oct 2026; PAPER F258; the owner 17:05 Berlin) = code/day_complete_v28.py
(the day check the year's day build runs; its home copy, the home pinned whole by its MANIFEST), imported whole, plus ONLY
one change: the purpose register, whose unit column the HEALTH RANGE check (v20 read_units) and v19's purpose kinds read, is
registers/METRIC_CLOCK_FIFTHS_V3.tsv (6113f7f3051b7a81) in place of V2 (f0d591017d6df718): V2 with A5 S01 to S06 share -> ratio (CARD_A5_V3
rules 8 to 10: never clipped, can pass 1). Job 12166: A5 S02 reached 1.0119 on 10 Sep 2025 and v28 failed a correct day on RANGE. Every other
rule, row and verdict is v28's. USE: every mode of v28."""
import os, sys, hashlib, importlib.util
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'                   # the home's maker points it at the home's code
if not os.path.isdir(CODE):
    CODE = os.path.dirname(os.path.abspath(__file__))
V28_FILE = os.path.join(CODE, 'day_complete_v28.py')           # no sha16 pin here: the home's copy of v28 has the home's own sha16; the home is pinned whole (run_day --l0-pin, its MANIFEST)
PURPOSE3, PURPOSE3_SHA16 = 'METRIC_CLOCK_FIFTHS_V3.tsv', '6113f7f3051b7a81'


def _sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def _load(name, path, want):
    s = _sha16(path)
    if s != want:
        raise SystemExit('STOP %s: sha16 %s, %s expected' % (path, s, want))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m


V28 = _load('day_complete_v28', V28_FILE, _sha16(V28_FILE))
V19 = V28.V19
V19.PURPOSE, V19.PURPOSE_SHA16 = PURPOSE3, PURPOSE3_SHA16                                  # the one change


def main():
    print('Y52 V1: the purpose register %s (%s) in place of V2; v28 %s (%s)' % (PURPOSE3, PURPOSE3_SHA16, V28_FILE, _sha16(V28_FILE)), flush=True)
    return V28.main()


if __name__ == '__main__':
    sys.exit(main())
