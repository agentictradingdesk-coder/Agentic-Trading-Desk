"""pt_l5_referee_v2.py (Live/paper_trading V2_0, L5, REPLAY for STRATEGY, 22 Nov 2026): THE REFEREE. A decision file and the stored 3 s
prices in; one row per admitted decision and grid point out (SCOPE 5 and 7). Asked for by the owner: nothing may look ahead.
  Referee(Config).run(decisions, source) -> rows, sorted by (decision_us, decision_id, target_u, window_min)
      Each grid point (target k, window W) is its own replay of the same decisions with its own case book (pt_l3_case_v2).
      reason: TARGET, STOP, TIME (outcomes); NO_FILL, STALE, GAP, NO_DATA (fill_v2's words: no fill), PATH_HOLE, PATH_END, SUPPORT_UNAVAILABLE, NOT_LISTED, NO_COST (no net, EMPTY);
      SKIPPED_CASE with skip BUSY, WON or TWO_LOSSES. Every row carries decision_us, known_at_us, fill and exit te and known times.
  audit_prefix(brain, cuts, full_cut) -> [(SELECTION_NEEDS_LATER_ROWS, cut, detail)]: the brain's decisions with t <= cut must be the same
      when the brain sees only data up to cut (F3): catches "top k of a period" and "best of a case" without trusting any column.
CLI (exit 0 done, 2 refused):
  python3 -B pt_l5_referee_v2.py referee --decisions D.parquet --research-days ROOT --window FIRST LAST --seal-day S
      --delay-s 6 --fill-code <released fill_v2.py> --fill-sha256 <pinned> --lag-us N --hole-s N --targets 1,1.5,2 --stop-u 1 --windows-min 15,30,45,60
      --costs COSTS.tsv --out NEW_FOLDER   (lab3 and cost_table on PYTHONPATH: tree/team/LAB3/code, tree/tools/costs)     last line: REFEREE DONE ... or REFUSED <CODE>: ...
  python3 -B pt_l5_referee_v2.py audit --brain-cmd "<cmd with {cut} and {out}>" --decisions D.parquet --window F L --seal-day S --out NEW"""
import argparse
import hashlib
import importlib.util
import inspect
import json
import os
import shlex
import subprocess
import sys
from dataclasses import dataclass

from pt_l0_base import EDITION, US, Refused
from pt_l1_decisions_v2 import COLS, UNIT_SCHEMA, load_decisions, write_decisions  # noqa: F401  (COLS: the decision columns, named for readers)
from pt_l2_research_v2 import CutView, PlantedPriceSource, ResearchPriceSource  # noqa: F401  (PlantedPriceSource: the tests' source)
from pt_l2_inputs import _sha16 as _sha16_bytes
from pt_l3_case_v2 import CaseBook
from pt_l3_units_v2 import fill_at, net_units, walk
from pt_l0_tables_v2 import read_table, write_table
OUT_COLS = ('decision_id', 'case_id', 'coin', 'side', 'decision_us', 'known_at_us', 'unit_pct', 'target_u', 'window_min', 'reason', 'skip',
            'fill_te_us', 'fill_known_us', 'fill_px', 'exit_te_us', 'exit_known_us', 'exit_px', 'net_units')
# the table files (Parquet, pt_l0_tables_v2)
_INT = {'side', 'decision_us', 'known_at_us', 'window_min', 'fill_te_us', 'fill_known_us', 'exit_te_us', 'exit_known_us', 'rows', 'cut_us', 't_us'}
_FLOAT = {'unit_pct', 'target_u', 'fill_px', 'exit_px', 'net_units'}
OUT_SCHEMA = tuple((c, 'int' if c in _INT else 'float' if c in _FLOAT else 'str') for c in OUT_COLS)
REFUSED_SCHEMA = (('decision_id', 'str'), ('code', 'str'), ('detail', 'str'))
SUMMARY_SCHEMA = (('target_u', 'float'), ('window_min', 'int'), ('reason', 'str'), ('rows', 'int'))
OPP_SCHEMA = (('t_us', 'int'),)
DIFF_SCHEMA = (('code', 'str'), ('cut_us', 'int'), ('detail', 'str'))
OUT_FILES = ('ADMITTED.parquet', 'REFUSED.parquet', 'TRADES.parquet', 'SUMMARY.parquet')


def load_fill(path, sha256):
    """THE LAB'S ONE FILL (STRATEGY 22 Nov 2026): the released fill_v2 module, imported by its path when its bytes have the pinned sha256
    (no copy); else Refused FILL_MISSING or FILL_CHANGED"""
    if not path or not os.path.isfile(path):
        raise Refused('FILL_MISSING', repr(path))
    with open(path, 'rb') as f:
        got = hashlib.sha256(f.read()).hexdigest()
    if got != sha256:
        raise Refused('FILL_CHANGED', '%s has sha256 %s, pinned %s' % (path, got, sha256))
    spec = importlib.util.spec_from_file_location('fill_v2_pinned_%s' % sha256[:16], path)
    if spec is None or spec.loader is None:
        raise Refused('FILL_MISSING', 'no import spec for %s' % path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def fill_waits(FV):
    """(own delay, wait, stale) of fill_v2.fill: its own defaults, read from the function (one definition)"""
    p = inspect.signature(FV.fill).parameters
    return p['delay_us'].default, p['max_wait_us'].default, p['stale_us'].default


@dataclass(frozen=True)
class Config:
    delay_us: int          # DELAY_S of the entry ruler settings, in us (the one fill setting)
    fill: object           # the fill_v2 module (load_fill)
    lag_us: int
    hole_us: int
    cost_pct: dict
    targets: tuple
    stop_u: float
    windows_min: tuple


class Referee:
    def __init__(self, cfg):
        self.c = cfg

    def _outcome(self, d, p, target_u, window_us):
        c = self.c
        row: dict = {'reason': None, 'fill_te_us': None, 'fill_known_us': None, 'fill_px': None, 'exit_te_us': None, 'exit_known_us': None,
               'exit_px': None, 'net_units': None}
        if not p.listed:
            row['reason'] = 'NOT_LISTED'; return row
        own_delay, wait, _ = fill_waits(c.fill)
        status, fi = fill_at(c.fill, d.coin, p.te, p.tl, p.px, p.hi, p.lo, d.decision_us, d.side, c.delay_us)
        wait_end = d.decision_us + c.delay_us + own_delay + wait            # the latest instant fill_v2 can decide (its wait rule)
        if status != 'FILLED' or fi is None:
            if status in ('NO_FILL', 'NO_DATA') and p.support_end_us < wait_end:
                row['reason'] = 'SUPPORT_UNAVAILABLE'; return row
            row.update(reason=status, exit_known_us=wait_end + c.lag_us); return row   # RPV2A F3: known when fill_v2 can know it, + lag
        fte, fpx = p.te[fi], p.px[fi]
        row.update(fill_te_us=fte, fill_known_us=fte + c.lag_us, fill_px=fpx)
        reason, i, xpx = walk(p.te, p.px, p.hi, p.lo, fi, d.side, d.unit_pct, target_u, c.stop_u, window_us, c.hole_us, p.support_end_us)
        row['reason'] = reason
        if reason in ('TARGET', 'STOP', 'PATH_HOLE'):
            row.update(exit_te_us=p.te[i], exit_known_us=p.te[i] + c.lag_us)
        elif reason == 'TIME':
            row.update(exit_te_us=p.te[i], exit_known_us=max(p.te[i], fte + window_us) + c.lag_us)
        elif reason == 'PATH_END':
            row['exit_known_us'] = fte + window_us + c.lag_us
        if reason in ('TARGET', 'STOP', 'TIME'):
            if d.coin not in c.cost_pct:
                row.update(reason='NO_COST', exit_px=None); return row
            row['exit_px'] = xpx
            row['net_units'] = net_units(d.side, fpx, xpx, d.unit_pct, c.cost_pct[d.coin])
        return row

    def run(self, decisions, source):
        c = self.c
        own_delay, wait, stale = fill_waits(c.fill)
        span = c.delay_us + own_delay + wait + max(c.windows_min) * 60 * US + c.hole_us + 3 * US
        back = stale + 3 * US                    # bins before the decision: fill_v2's stale check reads the last trade at or before t + DELAY_S
        books = {(k, w): CaseBook() for k in c.targets for w in c.windows_min}
        out = []
        for d in decisions:                      # in time order (load_decisions sorts): one path a decision, every grid point on it
            path = source.path(d.coin, d.decision_us - back, d.decision_us + span)
            for k in c.targets:
                for w in c.windows_min:
                    book = books[(k, w)]
                    base = {'decision_id': d.decision_id, 'case_id': d.case_id, 'coin': d.coin, 'side': d.side, 'decision_us': d.decision_us,
                            'known_at_us': d.known_at_us, 'unit_pct': d.unit_pct, 'target_u': k, 'window_min': w, 'skip': ''}
                    why = book.skip(d.case_id, d.decision_us)
                    if why:
                        base.update(reason='SKIPPED_CASE', skip=why, fill_te_us=None, fill_known_us=None, fill_px=None, exit_te_us=None,
                                    exit_known_us=None, exit_px=None, net_units=None)
                        out.append(base); continue
                    base.update(self._outcome(d, path, k, w * 60 * US))
                    if base['reason'] != 'NOT_LISTED':          # RPV2A B2: a pending entry, NO_FILL and unknown paths hold the case until known
                        book.trade(d.case_id, d.decision_us, base['exit_known_us'], base['reason'])
                    out.append(base)
        out.sort(key=lambda r: (r['decision_us'], r['decision_id'], r['target_u'], r['window_min']))
        return out


def audit_prefix(brain, cuts, full_cut):
    """brain(cut_us) -> decisions as sortable tuples whose first item is the decision time. cuts = the OPPORTUNITY schedule fixed before
    selection (every moment the brain could have decided), never the full run's own decisions (RPV2A F2: a best-of choice passes a
    schedule taken from its own output); every cut is run, no cap."""
    full = sorted(brain(full_cut))
    diffs = []
    for c in sorted(set(cuts)):
        part = sorted(brain(c))
        exp = [x for x in full if x[0] <= c]
        if part != exp:
            diffs.append(('SELECTION_NEEDS_LATER_ROWS', c, 'with data to %d the brain gives %d decisions at or before it, %r; with all data %d, %r'
                          % (c, len(part), part[:2], len(exp), exp[:2])))
    return diffs


# ---- files (L5 writes through these only) ----
def _file16(p):
    with open(p, 'rb') as f:
        return _sha16_bytes(f.read())




def summary(rows):
    cnt = {}
    for r in rows:
        key = (r['target_u'], r['window_min'], r['reason'] + (':' + r['skip'] if r['skip'] else ''))
        cnt[key] = cnt.get(key, 0) + 1
    return [{'target_u': k[0], 'window_min': k[1], 'reason': k[2], 'rows': n} for k, n in sorted(cnt.items())]


def load_costs(costs_path):
    """the one cost definition: cost_table.read_costs (tree/tools/costs) -> {coin: cost_pct}"""
    import cost_table   # on the import path set by paper_trading.sh
    cost, _ = cost_table.read_costs(costs_path)
    return {k: v for k, v in cost.items() if v == v}


def main(argv):
    ap = argparse.ArgumentParser(prog='pt_l5_referee_v2.py')
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('referee')
    for k in ('decisions', 'research-days', 'costs', 'out', 'targets', 'windows-min'):
        r.add_argument('--' + k, required=True)
    r.add_argument('--window', nargs=2, type=int, required=True)
    for k in ('seal-day', 'delay-s', 'lag-us', 'hole-s'):
        r.add_argument('--' + k, type=int, required=True)
    r.add_argument('--fill-code', required=True, help='the released fill_v2.py (imported by path, never copied)')
    r.add_argument('--fill-sha256', required=True, help='its pinned sha256: other bytes refuse FILL_CHANGED')
    r.add_argument('--stop-u', type=float, required=True)
    r.add_argument('--unit-ref', help='decision_id<TAB>unit_pct of the case tools (pt_l1_cases_v2): a different unit refuses UNIT_MISMATCH')
    a = sub.add_parser('audit')
    for k in ('brain-cmd', 'decisions', 'out'):
        a.add_argument('--' + k, required=True)
    a.add_argument('--window', nargs=2, type=int, required=True)
    a.add_argument('--seal-day', type=int, required=True)
    a.add_argument('--opportunities', required=True, help='Parquet, one column t_us (int64): every moment the brain could decide, fixed before selection')
    r.add_argument('--audit-receipt', help='AUDIT.json of the audit command for these exact decision bytes: without it the run is EXPLORATORY')
    x = ap.parse_args(argv)
    try:
        if os.path.exists(x.out):
            raise Refused('RUN_EXISTS', x.out)
        if x.cmd == 'audit':
            return _audit(x)
        unit_ref = None
        if x.unit_ref:
            unit_ref = {r['decision_id']: r['unit_pct'] for r in read_table(x.unit_ref, UNIT_SCHEMA)}
        audit = check_receipt(x.audit_receipt, x.decisions) if x.audit_receipt else 'AUDIT_NOT_RUN'
        ok, bad = load_decisions(x.decisions, x.window, x.seal_day, unit_ref)
        cfg = Config(x.delay_s * US, load_fill(x.fill_code, x.fill_sha256), x.lag_us, x.hole_s * US, load_costs(x.costs),
                     tuple(float(v) for v in x.targets.split(',')), x.stop_u, tuple(int(v) for v in x.windows_min.split(',')))
        src = ResearchPriceSource(x.research_days, x.window, x.seal_day)
        rows = Referee(cfg).run(ok, src)
    except Refused as e:
        print('REFUSED %s' % e); return 2
    os.makedirs(x.out)
    write_decisions(os.path.join(x.out, 'ADMITTED.parquet'), [dict(d.__dict__, side='long' if d.side > 0 else 'short') for d in ok])
    write_table(os.path.join(x.out, 'REFUSED.parquet'), REFUSED_SCHEMA, [dict(zip(('decision_id', 'code', 'detail'), b)) for b in bad])
    write_table(os.path.join(x.out, 'TRADES.parquet'), OUT_SCHEMA, rows)
    write_table(os.path.join(x.out, 'SUMMARY.parquet'), SUMMARY_SCHEMA, summary(rows))
    here = os.path.dirname(os.path.abspath(__file__))
    man = {'edition': EDITION, 'audit': audit, 'eligible_for_research_money': audit.startswith('PASSED'), 'settings': {k: v for k, v in vars(x).items()},
           'inputs': {'decisions': _file16(x.decisions), 'costs': _file16(x.costs), 'unit_ref': _file16(x.unit_ref) if x.unit_ref else None,
                      'fill_code': x.fill_code, 'fill_sha256': x.fill_sha256},
           'modules': {n: _file16(os.path.join(here, n)) for n in sorted(os.listdir(here)) if n.endswith('.py')},
           'days_opened': sorted(src.opened_days),
           'outputs': {n: _file16(os.path.join(x.out, n)) for n in OUT_FILES}}
    with open(os.path.join(x.out, 'MANIFEST.json.tmp'), 'w') as f:
        json.dump(man, f, indent=1, sort_keys=True)
    os.replace(os.path.join(x.out, 'MANIFEST.json.tmp'), os.path.join(x.out, 'MANIFEST.json'))
    print('REFEREE DONE: %d admitted, %d refused, %d rows, %s | %s' % (len(ok), len(bad), len(rows), 'ELIGIBLE (audit passed)' if audit.startswith('PASSED') else 'EXPLORATORY (no audit receipt: not for research money)', x.out))
    return 0


def audit_with_view(brain, cuts, full_cut, source, lag_us):
    """the audit of a brain that reads ONLY through the provider: brain(view) -> decisions; each cut gives the brain a CutView at that cut,
    the full run a CutView at full_cut. A brain that reads files by itself cannot use this path, so it cannot get an eligible receipt."""
    return audit_prefix(lambda c: brain(CutView(source, c, lag_us)), cuts, full_cut)


def write_receipt(path, decisions, brain_cmd, opportunities, n_cuts, diffs, provider='NONE'):
    """the audit receipt: bound to the exact decision bytes, the brain command and the opportunity schedule (RPV2A F1)"""
    rec = {'edition': EDITION, 'verdict': 'FAILED' if diffs else 'PASSED', 'decisions_sha16': _file16(decisions), 'brain_cmd': brain_cmd,
           'opportunities_sha16': _file16(opportunities), 'cuts': n_cuts, 'differences': len(diffs), 'provider': provider}
    with open(path + '.tmp', 'w') as f:
        json.dump(rec, f, indent=1, sort_keys=True)
    os.replace(path + '.tmp', path)
    return rec


def check_receipt(receipt_path, decisions):
    """-> 'PASSED <receipt sha16>' or Refused AUDIT_MISMATCH / AUDIT_FAILED: a receipt of other bytes never makes a run eligible"""
    with open(receipt_path, encoding='utf-8') as f:
        rec = json.load(f)
    if rec.get('decisions_sha16') != _file16(decisions):
        raise Refused('AUDIT_MISMATCH', 'receipt names decisions %s, the file is %s' % (rec.get('decisions_sha16'), _file16(decisions)))
    if rec.get('provider') != 'CUT_VIEW':
        raise Refused('AUDIT_NO_PROVIDER', 'the brain did not read through the provider (CutView): EXPLORATORY only')
    if rec.get('verdict') != 'PASSED' or rec.get('differences') != 0:
        raise Refused('AUDIT_FAILED', '%s with %s differences' % (rec.get('verdict'), rec.get('differences')))
    return 'PASSED %s' % _file16(receipt_path)


def _audit(x):
    """runs the brain command once with all data and once per decision minute; the command writes a decision file at {out}"""
    full_ok, _ = load_decisions(x.decisions, x.window, x.seal_day)
    os.makedirs(x.out)

    def brain(cut):
        p = os.path.join(x.out, 'cut_%d.parquet' % cut)
        argv = [a.replace('{cut}', str(cut)).replace('{out}', p) for a in shlex.split(x.brain_cmd)]
        subprocess.run(argv, check=True)
        ok, _ = load_decisions(p, x.window, x.seal_day)
        return [(d.decision_us, d.coin, d.case_id, d.side, d.unit_pct) for d in ok]
    opp = sorted({r['t_us'] for r in read_table(x.opportunities, OPP_SCHEMA) if r['t_us'] is not None})
    end = max(opp + [d.decision_us for d in full_ok]) + 1 if (opp or full_ok) else 0
    diffs = audit_prefix(brain, opp, end)
    write_table(os.path.join(x.out, 'AUDIT_DIFFS.parquet'), DIFF_SCHEMA, [dict(zip(('code', 'cut_us', 'detail'), dfl)) for dfl in diffs])
    write_receipt(os.path.join(x.out, 'AUDIT.json'), x.decisions, x.brain_cmd, x.opportunities, len(opp), diffs)
    print('AUDIT %s | %s' % ('FAILED SELECTION_NEEDS_LATER_ROWS' if diffs else 'PASSED', x.out))
    return 2 if diffs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
