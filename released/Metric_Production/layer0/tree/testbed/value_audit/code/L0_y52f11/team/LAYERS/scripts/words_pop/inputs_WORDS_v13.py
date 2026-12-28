#!/usr/bin/env python3
"""inputs_WORDS_v13.py (LAYERS, 10 Oct 2026, ARCH FOR LAYERS 12:56:12Z: 26 Sep r11's WORDS stopped on 25 Sep's rewritten C1F keep).
EDITION 13 = edition 12 (inputs_WORDS_v12.py 71575c05ab0b4627) with ONE change, in c1f_of only: in a source, THE NEWEST ROW naming the keep
decides, not the first in string order. Newest = the highest table number (KEEPS_days_<d>_<n>.tsv and KEEPS_prep_<d>_<n>.tsv, n read as a
number, no suffix = 0; so _16 is after _5, which string order put first), then the table's mtime. The keep's sha16 must equal that row's
(else STOP, naming the row); an older row with another sha16 is a keep since rewritten, noted, never a stop. Sources in their order as
before: the first source holding any row naming the keep decides. Every other line is edition 12's. EDITION 12 FOLLOWS.
inputs_WORDS_v12.py (LAYERS for the JUDGE, 8 Oct 2026, FOR LAYERS 12:25:04Z). EDITION 12 = edition 11 (inputs_WORDS_v11.py
3b12a256d1a64544, never installed) with ONE change: a POP day on or after C1F_FROM with no C1F keep in any source does NOT stop: its C1F
S25 rows are empty with the reason POP_NO_KEEP (the owner's CHAIN v8 rule: a value finding never stops the chain; the day check lists it),
noted in the builder's notes (WORDS' notes) as 'POP C1F <d>: POP_NO_KEEP'. A wrong sha16 still stops. EDITION 11 FOLLOWS.
inputs_WORDS_v11.py (LAYERS for the JUDGE, 8 Oct 2026, FOR LAYERS 12:14:15Z, rule K). PAPER F258. The JUDGE's 'inputs_WORDS v9' (the
names v9 and v10 are taken: this is the next edition). EDITION 11 = edition 10 (work_WRD7/guard/inputs_WORDS_v10.py a69719ed28249898, taken
by a plain import from its folder and checked by its sha16: every read, guard, row and STOP of it and of edition 8) with ONE change, in the
populations only: the POP day d (each of the 14 days before D) is given its own Y2 S10 and C1F S25 rows, read as D's are, in place of
edition 8's empty ones (inputs_WORDS_v8.py line 312: Y2={d: S10 empty}, C1F={d: S25 empty}; its docstring lines 23-24: 'their
populations are not built: DAY's qc and the percent level of alarm_burst_ret are FEW_VALUES').
  Y2 of d: edition 8's by_fid(d, 'Y2', ('S10',)) on the l0b root (WRD_L0B: a pool's wrd_l0b_<D> links the 14 days before to their
    finals); a day before Y2_FROM (20260720, the first Y2 part) is a day the input does not reach: its S10 stays empty (edition 8's rule).
  C1F of d: the C1F keep of d, from the first of: the pool's own keep (WRD_SD/work_WRD/keeps/c1f/C1F_<d>.pkl.gz, as D's); then each
    source of WRD_POP_SOURCES (default work_WRD7/keeps_chain, then work_JUDGE/keeps_snap_<d>/wrd_keeps) through its summary rows
    KEEPS_days_<d>*.tsv and KEEPS_prep_<d>*.tsv naming work_WRD/keeps/c1f/C1F_<d>.pkl.gz, the file's sha16 checked against the row (else
    STOP); a day before C1F_FROM (20260723, the first C1F keep held) keeps edition 8's empty rows; a later day with no source: STOP.
  Every other input, of D and of the populations, and D's own Y2 and C1F: edition 10's. The market build (pop=False): edition 10's.
  import inputs_WORDS_v11 as IB; IB.build(D, W, pop=...), IB.LOG   (as edition 10)"""
import glob, hashlib, os, sys
V10_DIR = os.environ.get('WRD_INPUTS_V10_DIR', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_WRD7/guard'); V10_SHA16 = '9080626af52769dd'
if V10_DIR not in sys.path:
    sys.path.append(V10_DIR)
import inputs_WORDS_v10 as M10
if hashlib.sha256(open(M10.__file__, 'rb').read()).hexdigest()[:16] != V10_SHA16:
    raise SystemExit('STOP: %s is not edition 10 %s' % (M10.__file__, V10_SHA16))
M8 = M10.M8
LOG, note = M10.LOG, M10.note
Y2_FROM, C1F_FROM = '20260720', '20260723'
REL = 'work_WRD/keeps/c1f/C1F_%s.pkl.gz'


def sources(d):
    v = os.environ.get('WRD_POP_SOURCES')
    return v.split(':') if v else ['${DATA_DRIVE}/judge_scratch/work_WRD7/keeps_chain', '${DATA_DRIVE}/judge_scratch/work_JUDGE/keeps_snap_%s/wrd_keeps' % d]


def table_no(t, d):
    """the table number of KEEPS_days_<d>[_<n>].tsv or KEEPS_prep_<d>[_<n>].tsv: n as a number, 0 with no suffix"""
    b = os.path.basename(t)[:-4]
    tail = b.split(d, 1)[1]
    return int(tail[1:]) if tail.startswith('_') and tail[1:].isdigit() else 0


def c1f_of(d):
    """the C1F keep of the population day d (module docstring), or edition 8's empty rows before C1F_FROM"""
    own = os.path.join(M8.KEEP, 'c1f', 'C1F_%s.pkl.gz' % d)
    if os.path.exists(own):
        note('POP C1F %s: the pool\'s own %s' % (d, own)); return M8.load(own)
    want = REL % d
    for src in sources(d):
        rows = []
        for t in glob.glob(os.path.join(src, 'KEEPS_days_%s*.tsv' % d)) + glob.glob(os.path.join(src, 'KEEPS_prep_%s*.tsv' % d)):
            for l in open(t):
                c = l.rstrip('\n').split('\t')
                if len(c) >= 2 and c[0] == want:
                    rows.append((table_no(t, d), os.path.getmtime(t), t, c[1]))
        p = os.path.join(src, want)
        if not rows or not os.path.exists(p):
            continue
        rows.sort()
        n_, m_, t, want16 = rows[-1]                                   # edition 13: the newest row decides
        s = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
        if s != want16:
            raise SystemExit('STOP: POP C1F of %s: %s has sha16 %s, the newest row (%s) says %s' % (d, p, s, os.path.basename(t), want16))
        old = sorted({os.path.basename(r[2]) for r in rows[:-1] if r[3] != s})
        note('POP C1F %s: %s sha16 %s (newest row of %s checked%s)' % (d, p, s, os.path.basename(t),
             '; rewritten since: ' + ','.join(old) if old else '')); return M8.load(p)
    if d < C1F_FROM:
        note('POP C1F %s: before C1F_FROM %s, not reached: empty' % (d, C1F_FROM)); return ({'S25': {}, 'S25.engine_off': {}}, '')
    note('POP C1F %s: POP_NO_KEEP (no keep in the pool nor in %s): empty' % (d, ':'.join(sources(d))))   # edition 12
    return ({'S25': {}, 'S25.engine_off': {}}, 'POP_NO_KEEP C1F %s' % d)


def y2_of(d):
    if d < Y2_FROM:
        note('POP Y2 %s: before Y2_FROM %s, not reached: empty' % (d, Y2_FROM)); return ({'S10': {}}, '')
    return M8.by_fid(d, 'Y2', ('S10',))


class _W(object):
    """the producer module with columns(d, sub) given d's own Y2 and C1F (every other name the module's own)"""
    def __init__(self, W):
        self._W = W

    def __getattr__(self, k):
        return getattr(self._W, k)

    def columns(self, d, sub, *a, **k):
        sub = dict(sub, Y2={d: y2_of(d)}, C1F={d: c1f_of(d)})
        return self._W.columns(d, sub, *a, **k)


def build(D, W, pop=True):
    if not pop:
        return M10.build(D, W, pop=False)
    note('INPUTS EDITION 13 %s: edition 10 %s with the POP days given their own Y2 S10 and C1F S25 (POP_NO_KEEP when none; the newest keep row decides)' % (
      hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:16], V10_SHA16))
    return M10.build(D, _W(W), pop=True)
