"""labmaker_day_v6.py (LAB3, v6 = v5 12a1e3d9 + the LAB inputs name PCT of D when --pct part (a PCT rewritten after LAB makes LAB StaleInput at read, lab3.days). v5 = v4 cf80210d + --pct part reads labmaker_pct_v2 (f1..f4 made from the lean row's c_* by levels_bin_v4's rule: lean tables drop them, TREE's cuts_f reads them; J31805). v4 = v3 28bae71d + ARCH 14 rev 22 (signed 14:42 Berlin): a day holds BASE (to 19 Jul) or BASE.<G> parts (from 20 Jul), never both: the coins, prev_open and the inputs read every base part of the day (base_parts), both kinds on one day refused, none refused (LAB3 finding 12:31Z). v3 = v2 1f98df7d + --pct part: the % rows from part PCT of the in root (labmaker_pct_v1.load_part, table PCT24, EDGE2 09:16:21Z: no group column, the group is the metric prefix; LAB1 item 09:01:50Z); --pct <root> keeps the old pct24 folder (the 181 days). v2 = v1 f211147b + a stored code whose part lacks the asked field is REFUSED, never read as empty (LAB3 09:0xZ: v1 caught every LookupError, so a code stored with the other kind (WORD vs NUMBER) would read all-empty). maker of kanban 6.18; reviewers TREE, LAB4; 20 Oct 2026). THE DAY DRIVER of the LAB values maker
(PLAN_618 V4 3eeec17d): day D's parts LAB and LABTOP from lab_days inputs only, through the ONE reader lab3.days (purpose 'build',
fixed here in code) and the ONE writer lab3.write (via labmaker_write_v1). TREE's computation is used AS IS: tv2/derived_v2.build_derived
(the 47 lab readings); its two reads are swapped for the time of the call, never edited:
  read_rows -> labmaker_read_v1.read_rows_cells (seam 1), any_rows -> A1.S08 | A1.S09 Days.coins_with_rows (seam 2; needs TREE's
  derived_v2 with the module function any_rows: a derived_v2 without it is REFUSED by name, it would read A1.parquet).
Inputs, as build_day_v5 c7d44170 takes them (lines 105 to 180), read instead from cells:
  coins: build_s2_day_v1.day_coins' rule: a coin with a kept row in any BASE code of D, onboard on or before D, never MARKET, sorted;
  st: the 95 stored readings (stored_v2.readings_v2) at the 1,440 minute ends = column j x (steps / 1440) of their CLOCK code (minute
      j = 5 s column 12 j = 30 s column 2 j, ARCH 14.3); role COIN its own row, role BTC or MARKET that coin's row for every coin;
      NUMBER: v (NaN where empty), WORD: the word text of w ('' where empty or absent); a code no part of D holds: every cell empty;
  prev_open: D-1 has a BASE part (build_day_v5: the binary day D-1 exists);
  cuts: CUTS from the caller (GP.cuts_f over the % rows; for the proof days the % root pct24_y52v3 as build_day_v5; in production part
      PCT, 6.19); none_for: DV.none_table(registers).
USE as a module: make_day(dy, D, READ, onboard, cuts, none_for) -> (coins, der, prev_open); then labmaker_write_v1.write_lab_parts.
CLI: python3 -B labmaker_day_v3.py --in-root R --out-root O --day D --tv2 DIR --lab3 DIR --lab DIR --reg DIR --roster CSV --pct ROOT|part
     --epath a:b:c     EXIT 0 written; 3 refused (named); the out root is never the in root unless --same-root."""
import argparse
import datetime
import os
import sys
import contextlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS_MIN = 1440
PURPOSE = 'build'                                   # fixed by the caller in code (ARCH 14.4); never an argument


class Refused(Exception):
    pass


def shift(D, n):
    return (datetime.datetime.strptime(str(D), '%Y%m%d') + datetime.timedelta(days=n)).strftime('%Y%m%d')


def base_parts(dy, D, need=True):
    """ARCH 14 rev 22: the base parts of day D: ['BASE'] or every BASE.<G> (sorted); both kinds on one day refused (never a guess);
    none: refused when need, else []"""
    ps = dy.parts(str(D)); whole = 'BASE' in ps; groups = sorted(p for p in ps if p.startswith('BASE.'))
    if whole and groups:
        raise Refused('%s: both BASE and %s in %s: refused, never a guess (ARCH 14 rev 22)' % (D, groups[:3], dy.root))
    out = ['BASE'] if whole else groups
    if need and not out:
        raise Refused('%s: no part BASE or BASE.<G> in %s' % (D, dy.root))
    return out


def day_coins(dy, D, onboard):
    """build_s2_day_v1.day_coins on cells: a coin with a kept row in any base code of D (BASE, or every BASE.<G>), onboard <= D,
    never MARKET, sorted"""
    have = set()
    for part in base_parts(dy, D):
        for r in dy.index(str(D), part)['readings'].values():
            have |= set(r.get('coins_with_rows', ()))
    day = '%s-%s-%s' % (str(D)[:4], str(D)[4:6], str(D)[6:])
    return sorted(c for c in have if c != 'MARKET' and c in onboard and (onboard[c] or '') <= day)


def lab_inputs(dy, D, same_root, pct):
    """v6: the inputs LAB and LABTOP of D record (lab3.write checks them at read: a changed input = StaleInput, named): every base part
    of D, and PCT when the cuts come from part PCT (--pct part); None when the out root is not the in root (a proof root holds no inputs)"""
    if not same_root:
        return None
    return base_parts(dy, D) + (['PCT'] if pct == 'part' else [])


def minute_cols(a):
    """(rows, steps) at 60, 30 or 5 s -> (rows, 1440): column j x (steps / 1440) (ARCH 14.3: minute j = 30 s 2 j = 5 s 12 j)"""
    steps = a.shape[1]
    if steps % STEPS_MIN:
        raise Refused('%d steps is not a clock of 60, 30 or 5 s' % steps)
    return a[:, ::steps // STEPS_MIN]


def stored_from_cells(dy, D, coins, READ):
    """{name: array coins x 1440} as build_day_v5's st (NUMBER float NaN empty; WORD object '' empty)"""
    D = str(D); n = len(coins); st = {}
    for g, name, kind, part, c, role in READ:
        code = '%s.%s' % (part, c)
        owners = list(coins) if role == 'COIN' else [role]
        fld = 'v' if kind == 'NUMBER' else 'w'
        try:
            pt = dy.part_of(code, D)
        except LookupError:                               # no part of D holds the code: every cell NO_ROW_KNOWN, as build_day_v5
            pt = None
        if pt is not None and fld not in dy.index(D, pt)['readings'][code]['files']:
            raise Refused('%s %s: READINGS_V2 reads it as %s (field %s); part %s holds fields %s: refused, never read as empty'
                          % (code, D, kind, fld, pt, sorted(dy.index(D, pt)['readings'][code]['files'])))
        a = None if pt is None else minute_cols(dy.read(code, fld, [D], owners)[0])
        if a is None:
            st[name] = np.full(n * STEPS_MIN, np.nan) if kind == 'NUMBER' else np.array([''] * (n * STEPS_MIN), dtype=object)
            continue
        if role != 'COIN':
            a = np.repeat(a, n, axis=0)
        if kind == 'NUMBER':
            st[name] = np.asarray(a, dtype=float).reshape(-1)
        else:
            words = dy.words(code, D)
            txt = np.array([''] + list(words), dtype=object)                 # id -1 (absent) -> index 0 -> ''
            ids = np.asarray(a, dtype=np.int64).reshape(-1)
            if ids.size and ids.max() >= len(words):
                raise Refused('%s %s: word id %d, the part lists %d words' % (code, D, int(ids.max()), len(words)))
            st[name] = txt[ids + 1]
    return st


def any_rows_from(dy):
    """seam 2: derived_v2.any_rows(root, days) -> {day: coins with an A1 S08 / S09 kept row that day}"""
    def f(root, days):
        out = {}
        for d in days:
            s = set()
            for code in ('A1.S08', 'A1.S09'):
                try:
                    s |= set(dy.coins_with_rows(code, str(d)))
                except LookupError:
                    pass
            out[d] = s
        return out
    return f


@contextlib.contextmanager
def swapped(DV, dy, M):
    if not callable(getattr(DV, 'any_rows', None)):
        raise Refused('derived_v2 %s has no module function any_rows (seam 2): it would read A1.parquet itself; land TREE 3024f513'
                      % getattr(DV, '__file__', '?'))
    old = DV.read_rows, DV.any_rows
    DV.read_rows = lambda root, days, part, names, coins=None, not_coins=(): M.read_rows_cells(dy, part, names, days, coins=coins,
                                                                                                not_coins=not_coins)
    DV.any_rows = any_rows_from(dy)
    try:
        yield
    finally:
        DV.read_rows, DV.any_rows = old


def make_day(DV, M, dy, D, READ, onboard, cuts, none_for, coins=None):
    """-> (coins, der {name: (vals, why)}, prev_open)"""
    D = str(D)
    if coins is None:
        coins = day_coins(dy, D, onboard)
    if not coins:
        raise Refused('%s: no coin' % D)
    prev_open = bool(base_parts(dy, shift(D, -1), need=False))
    st = stored_from_cells(dy, D, coins, READ)
    d0 = M.day_start_us(D)
    grid = [d0 + m * 60 * M.US for m in range(STEPS_MIN)]
    with swapped(DV, dy, M):
        der = DV.build_derived(D, coins, dy.root, grid, st, prev_open, onboard, cuts, none_for)
    return coins, der, prev_open


def main(argv=None):
    import csv
    ap = argparse.ArgumentParser()
    for k in ('in-root', 'out-root', 'day', 'tv2', 'lab3', 'lab', 'reg', 'roster', 'pct', 'epath'):
        ap.add_argument('--' + k, required=True)
    ap.add_argument('--same-root', action='store_true')
    a = ap.parse_args(argv)
    if os.path.realpath(a.in_root) == os.path.realpath(a.out_root) and not a.same_root:
        print('REFUSED: out root is the in root (give --same-root for production)'); return 3
    sys.path[:0] = [HERE, a.lab3, a.tv2] + a.epath.split(':')
    from lab3 import days as DY, write as W, lab_readings as LR
    from tv2 import derived_v2 as DV, stored_v2 as S2, grades_pct as GP
    import labmaker_read_v1 as M, labmaker_write_v1 as MW
    import pct_read_v1 as PRD
    sha = lambda p: __import__('hashlib').sha256(open(p, 'rb').read()).hexdigest()[:16]
    for p in (os.path.join(HERE, 'labmaker_pct_v2.py'), DV.__file__, S2.__file__, GP.__file__, M.__file__, MW.__file__, os.path.abspath(__file__), W.__file__, DY.__file__):
        print('CODE %s %s' % (sha(p), p), flush=True)
    D = a.day
    READ = S2.readings_v2(os.path.join(a.lab, 'READINGS_V2.tsv'))
    rows_r = [ln.rstrip('\n').split('\t') for ln in open(os.path.join(a.lab, 'READINGS_V2.tsv')) if not ln.startswith('#')][1:]
    kinds = {r[1]: r[2] for r in rows_r if len(r) > 3 and r[3].strip() in ('derived', 'rule')}
    with open(a.roster) as fh:
        onboard = {r['coin']: (r.get('onboard_date') or '') for r in csv.DictReader(l for l in fh if not l.startswith('#'))}
    dy = DY.Days(a.in_root, PURPOSE)
    parts = sorted(set(p for g, n, k, p, c, r in READ))
    try:
        if a.pct == 'part':                       # part PCT of D in the in root, through lab3.tb (one reader)
            import labmaker_pct_v2 as MP              # v5: the fifths made from a lean table's own c_* (LAB3 16:13Z)
            prow = MP.load_part(dy, D, parts, 14, 'PCT24')
        else:
            prow = GP.load(a.pct, D, parts, 14)
        cuts = GP.cuts_f(prow, PRD.CUTS_CODES)
        coins, der, prev_open = make_day(DV, M, dy, D, READ, onboard, cuts, DV.none_table(a.reg))
    except (Refused, M.Refused, DV.Refused, LookupError) as e:
        print('REFUSED %s: %s' % (D, e)); return 3
    print('DAY %s coins %d prev_open %s readings %d' % (D, len(coins), prev_open, len(der)), flush=True)
    inputs = lab_inputs(dy, D, a.same_root, a.pct)      # v6: + PCT when its cuts come from part PCT (LAB3 17:13Z: a rewritten PCT makes LAB stale, named); v4: every base part of D; a part's inputs are parts of ITS root (STALE_INPUT); a proof root has no BASE
    ix, it = MW.write_lab_parts(a.out_root, D, coins, der, kinds, W.write_part, LR.split_top, inputs=inputs)
    print('WROTE LAB %s LABTOP %s' % (ix.get('_sha16', '?') if isinstance(ix, dict) else ix, it.get('_sha16', '?') if isinstance(it, dict) else it))
    return 0


if __name__ == '__main__':
    sys.exit(main())
