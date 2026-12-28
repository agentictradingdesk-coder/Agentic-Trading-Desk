"""pt_l0_metrics.py (Live/paper_trading V1.0, L0, a LIVE4 helper, 1 Nov 2026): THE METRIC REGISTRY. One row of METRICS.tsv (the home
root) per tradable metric: code, part, field, unit, step, notes. A new metric is one row: no code (REGISTER.tsv P01).
  load_registry(path) -> {code: MetricRow}       refuses a bad header, a code twice, a step not 'event' or a whole number (BAD_METRICS)
  check_row(row, index)                          the row against its part's index.json (a dict): refuses NOT_IN_READINGS,
                                                 STEP_MISMATCH, FIELD_NOT_TRADABLE
Readings parts (ROWS, CLOCK): the code must be in index['readings'], its kind ROWS for step 'event' and CLOCK with that step otherwise,
and the field 'v' (S1 trades numbers). The PRICE part (kind BIN): the code is PRICE.<field>, field px, hi or lo, step 3."""
from dataclasses import dataclass

from pt_l0_base import Refused

METRIC_COLS = ('code', 'part', 'field', 'unit', 'step', 'notes')
PRICE_FIELDS = ('px', 'hi', 'lo')
PRICE_STEP = 3


@dataclass(frozen=True)
class MetricRow:
    code: str
    part: str
    field: str
    unit: str
    step: object      # 'event' or seconds (int)
    notes: str


def _step(text, where):
    t = text.strip()
    if t == 'event':
        return t
    if t.isdigit() and int(t) > 0:
        return int(t)
    raise Refused('BAD_METRICS', '%s: step %r is not event or whole seconds' % (where, text))


def load_registry(path):
    with open(path, encoding='utf-8') as f:
        lines = [l.rstrip('\n') for l in f if l.strip() and not l.startswith('#')]
    if not lines or tuple(lines[0].split('\t')) != METRIC_COLS:
        raise Refused('BAD_METRICS', '%s: header must be %s' % (path, '\t'.join(METRIC_COLS)))
    out = {}
    for i, l in enumerate(lines[1:], 2):
        c = l.split('\t')
        if len(c) != len(METRIC_COLS) or not all(x.strip() for x in c[:5]):
            raise Refused('BAD_METRICS', '%s row %d: %d columns or an empty cell' % (path, i, len(c)))
        if c[0] in out:
            raise Refused('BAD_METRICS', '%s: code %s twice' % (path, c[0]))
        out[c[0]] = MetricRow(c[0], c[1], c[2], c[3], _step(c[4], '%s row %d' % (path, i)), c[5])
    return out


def check_row(row, index):
    if index.get('kind') == 'BIN':
        if row.field not in PRICE_FIELDS or row.code != 'PRICE.' + row.field or row.step != PRICE_STEP:
            raise Refused('FIELD_NOT_TRADABLE', '%s: a PRICE row is PRICE.<px|hi|lo>, field px, hi or lo, step 3' % row.code)
        if row.field not in index.get('bins', {}):
            raise Refused('NOT_IN_READINGS', '%s: field %s not in the PRICE index bins' % (row.code, row.field))
        return
    r = index.get('readings', {}).get(row.code)
    if r is None:
        raise Refused('NOT_IN_READINGS', '%s not in %s index.json readings' % (row.code, row.part))
    want = 'ROWS' if row.step == 'event' else 'CLOCK'
    if r.get('kind') != want or (want == 'CLOCK' and r.get('step') != row.step):
        raise Refused('STEP_MISMATCH', '%s: METRICS.tsv step %r, the part has kind %s step %r' % (row.code, row.step, r.get('kind'), r.get('step')))
    if row.field != 'v' or 'v' not in r.get('fields', []):
        raise Refused('FIELD_NOT_TRADABLE', '%s: field %r (S1 trades the value v)' % (row.code, row.field))
