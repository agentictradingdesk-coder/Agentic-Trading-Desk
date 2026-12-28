"""pt_l1_decisions_v2.py (Live/paper_trading V2_0, L1, REPLAY for STRATEGY, 22 Nov 2026): THE DECISION FILE and its admission (SCOPE 5, F1).
A Parquet table, one decision a row,
columns exactly SCHEMA (pt_l0_tables_v2: fixed types, zstd, dictionary strings), written only by write_decisions:
  decision_id str  case_id str  coin str  decision_us int  known_at_us int  unit_pct float  unit_known_at_us int  selection_end_us int
  side str (long|short)  score str  source str
A text file, or other columns or types, refuses BAD_HEADER; a null cell refuses its row (BAD_ROW). Times are whole microseconds UTC. A row is admitted only when known_at_us, unit_known_at_us and selection_end_us are all <= decision_us
(nothing the row used was known after its decision), its day is inside the caller window, and its unit is finite and > 0.
Run-level refusals (Refused, nothing read): BAD_WINDOW, OUTSIDE_WINDOW (the window reaches the seal day, a setting), BAD_HEADER.
Row-level refusals (returned, one per row, the first rule that fails in this order): BAD_ROW, DUP_ID, NONINTEGRAL_TIME, BAD_SIDE, BAD_UNIT,
DAY_OUTSIDE_WINDOW, STAMP_AFTER_DECISION, UNIT_AFTER_DECISION, SELECTION_AFTER_DECISION, UNIT_MISMATCH (unit_ref given: the unit the case
tools wrote for this decision, SCOPE 5 unit). No date constant here: the window and the seal day are the caller's settings."""
import datetime
import math
import re
from dataclasses import dataclass

from pt_l0_base import Refused, day_start_us
from pt_l0_tables_v2 import read_table, write_table
from pt_l1_settings import SIDES

COLS = ('decision_id', 'case_id', 'coin', 'decision_us', 'known_at_us', 'unit_pct', 'unit_known_at_us', 'selection_end_us', 'side',
        'score', 'source')
TIMES = ('decision_us', 'known_at_us', 'unit_known_at_us', 'selection_end_us')
SCHEMA = tuple((c, 'int' if c in TIMES else 'float' if c == 'unit_pct' else 'str') for c in COLS)
UNIT_SCHEMA = (('decision_id', 'str'), ('unit_pct', 'float'))   # the unit reference of the case tools (UNIT_MISMATCH)
INT_RE = re.compile(r'^-?[0-9]+$')


@dataclass(frozen=True)
class Dec:
    decision_id: str
    case_id: str
    coin: str
    decision_us: int
    known_at_us: int
    unit_pct: float
    unit_known_at_us: int
    selection_end_us: int
    side: int
    score: str
    source: str


def day_of_us(t_us):
    """the UTC day YYYYMMDD of an instant"""
    return int(datetime.datetime.fromtimestamp(t_us // 1_000_000, datetime.timezone.utc).strftime('%Y%m%d'))


def check_window(window, seal_day):
    """(first, last) YYYYMMDD real days, first <= last, last < seal_day (the settings' RESEARCH_SEAL_DAY) -> (first, last)"""
    try:
        f, l, s = int(window[0]), int(window[1]), int(seal_day)
        day_start_us(f); day_start_us(l); day_start_us(s)
    except (TypeError, ValueError, IndexError) as e:
        raise Refused('BAD_WINDOW', '%r with seal %r: %s' % (window, seal_day, e))
    if f > l:
        raise Refused('BAD_WINDOW', 'first %d after last %d' % (f, l))
    if l >= s:
        raise Refused('OUTSIDE_WINDOW', 'last day %d is on or after the seal day %d' % (l, s))
    return f, l


def _row_refusal(r, seen, window, unit_ref):
    if r['decision_id'] in seen:
        return 'DUP_ID', r['decision_id']
    if any(not INT_RE.match(r[k]) for k in TIMES):
        return 'NONINTEGRAL_TIME', ' '.join('%s=%s' % (k, r[k]) for k in TIMES)
    if r['side'] not in SIDES:
        return 'BAD_SIDE', r['side']
    try:
        u = float(r['unit_pct'])
    except ValueError:
        return 'BAD_UNIT', r['unit_pct']
    if not math.isfinite(u) or u <= 0:
        return 'BAD_UNIT', r['unit_pct']
    t = {k: int(r[k]) for k in TIMES}
    if not window[0] <= day_of_us(t['decision_us']) <= window[1]:
        return 'DAY_OUTSIDE_WINDOW', 'day %d, window %d..%d' % (day_of_us(t['decision_us']), window[0], window[1])
    if t['known_at_us'] > t['decision_us']:
        return 'STAMP_AFTER_DECISION', 'known_at %d > decision %d' % (t['known_at_us'], t['decision_us'])
    if t['unit_known_at_us'] > t['decision_us']:
        return 'UNIT_AFTER_DECISION', 'unit_known_at %d > decision %d' % (t['unit_known_at_us'], t['decision_us'])
    if t['selection_end_us'] > t['decision_us']:
        return 'SELECTION_AFTER_DECISION', 'selection_end %d > decision %d' % (t['selection_end_us'], t['decision_us'])
    if unit_ref is not None:
        ref = unit_ref.get(r['decision_id'])
        if ref is None or float(ref) != u:
            return 'UNIT_MISMATCH', 'file %r, case tools %r' % (r['unit_pct'], ref)
    return None


def write_decisions(path, rows):
    """the one writer of a decision file: rows are dicts with every column of COLS (text or typed values; times to int, unit to float,
    the rest to str); -> path"""
    def typed(c, v):
        if v is None:
            return None
        return int(v) if c in TIMES else float(v) if c == 'unit_pct' else str(v)
    write_table(path, SCHEMA, [{c: typed(c, r[c]) for c in COLS} for r in rows])
    return path


def load_decisions(path, window, seal_day, unit_ref=None):
    """-> (admitted [Dec] sorted by (decision_us, decision_id), refused [(decision_id, code, detail)] in file order)"""
    window = check_window(window, seal_day)
    try:
        table = read_table(path, SCHEMA)
    except Refused as e:
        raise Refused('BAD_HEADER', '%s: the decision file must be Parquet with columns %s (%s)' % (path, SCHEMA, e))
    ok, bad, seen = [], [], set()
    for n, t in enumerate(table, 2):
        if any(t[c] is None for c in COLS):
            bad.append(('row%d' % (n - 1), 'BAD_ROW', 'null in %s' % [c for c in COLS if t[c] is None]))
            continue
        r = {c: (repr(t[c]) if c == 'unit_pct' else str(t[c])) for c in COLS}
        why = _row_refusal(r, seen, window, unit_ref)
        seen.add(r['decision_id'])
        if why:
            bad.append((r['decision_id'], why[0], why[1]))
            continue
        ok.append(Dec(r['decision_id'], r['case_id'], r['coin'], int(r['decision_us']), int(r['known_at_us']), float(r['unit_pct']),
                      int(r['unit_known_at_us']), int(r['selection_end_us']), (1 if r['side'] == 'long' else -1), r['score'], r['source']))
    ok.sort(key=lambda d: (d.decision_us, d.decision_id))
    return ok, bad
