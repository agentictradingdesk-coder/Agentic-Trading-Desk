#!/usr/bin/env python3
"""inputs_WORDS_v10.py (WRD7 for the JUDGE, 7 Oct 2026, FOR ALL 17:06:39Z (d), FOR WRD7 17:13:27Z GO (d): THE MISS GUARD). PAPER F258.
EDITION 10 = edition 9 (1210e7bb6ada1ce7, T5 job 9320 SAME) with only edition 8 taken by a plain import (its folder appended to sys.path, its
sha16 checked) instead of importlib.util.spec_from_file_location, which the builder's import guard cannot name (test pool 9339: STOP). EDITION 9 = inputs_WORDS_v8.py (ARC, work_ARC/im_ed/drivers, 3ebca2116fb819ae, imported whole and checked by its sha16: every read, row,
key and STOP of it) with ONE change: an input of a day the build holds is never turned into empty rows. Edition 8 turns six misses into
'empty NO_FILE' rows with only a note (a silent wrong value when the file exists elsewhere or was not made: r9's lesson):
  C1btc keep (c1_days, D-28 to D+1), C4btc keep (c4_days, D-14 to D), C7 (c7_days: neither the l0b file nor keeps/c7, D-14 to D),
  the l0b files of C2, C5, D5, Z2 (D-14 to D) and Z1 (D) (basic_days), C13 of D-1 and D (closes), TP keep of a day with fires (fs_tp).
Edition 9 STOPS (SystemExit, nothing written) on each of them for a day on or after the first day the 37-coin build holds it:
  KEEPS_FROM = 20260622 for the keeps (keeps37's first C1btc; every keep of the chain days is made, WRD7 backfill), L0B_FROM = 20260706
  for the l0b files (volat_l0b's first 37-coin day). A day before them is a day the input does not reach (the card's 'a day an input does
  not reach is never filled': its rows stay empty NO_FILE, as edition 8). On 20 and 21 Jul no input is missing, so the rows are edition 8's.
  import inputs_WORDS_v10 as IB; IB.build(D, W, pop=...), IB.LOG   (as edition 8)"""
import hashlib, os, sys
V8_DIR = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_ARC/im_ed/drivers'; V8_SHA16 = 'f91c4a785e865f97'
if V8_DIR not in sys.path:
    sys.path.append(V8_DIR)
import inputs_WORDS_v8 as M8
if hashlib.sha256(open(M8.__file__, 'rb').read()).hexdigest()[:16] != V8_SHA16:
    raise SystemExit('STOP: %s is not edition 8 %s' % (M8.__file__, V8_SHA16))
KEEPS_FROM, L0B_FROM = '20260622', '20260706'
_c1, _c4, _c7, _basic, _closes, _fstp = M8.c1_days, M8.c4_days, M8.c7_days, M8.basic_days, M8.closes, M8.fs_tp


def _guard(fn, kinds, first):
    """run edition 8's reader; any of its notes of a miss (the words in kinds) for a day on or after first STOPS"""
    def run(*a, **k):
        n0 = len(M8.LOG); r = fn(*a, **k)
        for s in M8.LOG[n0:]:
            d = s.split(' ')[1].rstrip(':') if len(s.split(' ')) > 1 else ''
            if any(w in s for w in kinds) and d.isdigit() and len(d) == 8 and d >= first:
                raise SystemExit('STOP (miss guard, inputs_WORDS_v9): %s' % s)
        return r
    return run


M8.c1_days = _guard(_c1, ('no keep',), KEEPS_FROM)
M8.c4_days = _guard(_c4, ('no keep',), KEEPS_FROM)
M8.c7_days = _guard(_c7, ('neither an l0b file nor a keep',), L0B_FROM)
M8.basic_days = _guard(_basic, ('no l0b file',), L0B_FROM)
M8.closes = _guard(_closes, ('no l0b file',), L0B_FROM)
M8.fs_tp = _guard(_fstp, ('no keep for',), KEEPS_FROM)
build, LOG, note = M8.build, M8.LOG, M8.note
