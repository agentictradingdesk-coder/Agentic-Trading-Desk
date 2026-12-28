#!/usr/bin/env python3
"""intel_day V2 (QUANT 2026-10-27; ARCHITECTURE_INTEL_DAY_V2.md): READ ONLY daily summary for the intelligence dashboard.
For a complete day D: every listed coin's value at the end of D (or the 3 named arithmetic steps: change first->last, day sum, market
median) and its band p from the day's BAND part (14-day window, already built). Writes <out_dir>/day=<D>/INTEL_<D>.json for the face
and RECEIPT_INTEL_<D>.json. Never recomputes a percentile. Every rule and code comes from the settings file.
  python3 -B intel_day_v2.py run --day D --settings settings/intel_day_v2.json [--out-dir X] [--rebuild]
  python3 -B intel_day_v2.py check --day D --settings settings/intel_day_v2.json"""
import argparse, datetime, hashlib, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.environ.get('INTEL_F') or os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))   # .../forensics
LAB_CODE = os.path.join(F, 'team', 'LAB3', 'code')
for p in (LAB_CODE, os.path.join(LAB_CODE, 'lab')):
    if p not in sys.path:
        sys.path.insert(0, p)
import pct_rule_v2 as PR   # noqa: E402  the band words: imported, never re-made

try:
    from lab3 import days as DY
    MISSING = DY.NotBuilt
except Exception:                                   # tests without lab3 importable still name one exception type
    class MISSING(LookupError):
        pass

NO_BAND, NO_SIZE, ABSENT = -128, 0, 127


class Refused(RuntimeError):
    pass


# ---------- pure parts (unit tested) ----------
def last_present(a, steps):
    """(value, minute) of the last non-NaN step; minute = step k x (1440 / steps); (None, None) when none"""
    idx = np.flatnonzero(~np.isnan(a))
    if idx.size == 0:
        return None, None
    k = int(idx[-1]); return float(a[k]), int(round(k * 1440 / steps))


def change_first_last(a):
    idx = np.flatnonzero(~np.isnan(a))
    if idx.size < 2 or a[idx[0]] == 0:
        return None
    return float(a[idx[-1]] / a[idx[0]] - 1)


def day_sum(a):
    if np.all(np.isnan(a)):
        return None
    return float(np.nansum(a))


def hour_sums(a, hours=24):
    """24 sums of the day's steps, one per UTC hour (steps split evenly; NaN skipped); an hour with no present step -> None, never 0"""
    if a.size % hours:
        raise Refused('%d steps do not split into %d hours' % (a.size, hours))
    out = []
    for h in a.reshape(hours, -1):
        out.append(None if np.all(np.isnan(h)) else float(np.nansum(h)))
    return out


def band_word(p):
    p = int(p)
    if p == NO_BAND:
        return None, 'NO_BAND'
    if p == NO_SIZE:
        return None, 'NO_SIZE'
    if p == ABSENT:
        return None, 'NOT_LISTED'
    return PR.label(p), None


def _locked(day, S):
    for lo, hi, why in S.get('locked_ranges', []):
        if int(lo) <= int(day) <= int(hi):
            return why
    return None


def _median(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    n = len(xs); return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


# ---------- one day ----------
def build_day(src, day, S, steps=None):
    """src: coins(day), read(code, day, coins) -> (coins, steps) float, band(code, day, coins) -> (coins, steps) int8; MISSING raised
    for a part not built. steps: force the step count (tests); else the array's own width."""
    why = _locked(day, S)
    if why:
        raise Refused('%s: %s' % (day, why))
    coins = list(src.coins(day))
    out = {c: {} for c in coins}; reasons = {}
    for name in sorted(S['readings']):
        r = S['readings'][name]
        try:
            arr = src.read(r['code'], day, coins)
        except MISSING:
            for c in coins:
                out[c][name] = {'value': None, 'unit': r['unit'], 'minute': None, 'reason': 'UNAVAILABLE_PART_MISSING'}
            reasons['UNAVAILABLE_PART_MISSING'] = reasons.get('UNAVAILABLE_PART_MISSING', 0) + len(coins)
            continue
        n = steps or arr.shape[1]; step_min = 1440 / n
        bands = None
        if r.get('band'):
            try:
                bands = src.band(r['code'], day, coins)
            except MISSING:
                bands = None
        for i, c in enumerate(coins):
            a = arr[i]; cell = {'value': None, 'unit': r['unit'], 'minute': None, 'reason': None}
            if r['how'] == 'last':
                v, m = last_present(a, n)
                if v is None:
                    cell['reason'] = 'NO_VALUE'
                elif 1440 - m > max(S['max_age_min'], step_min):
                    cell.update(reason='STALE', minute=m)
                else:
                    cell.update(value=v, minute=m)
                if r.get('band'):
                    if bands is None:
                        cell.update(band=None, band_word=None, band_reason='UNAVAILABLE_PART_MISSING')
                    elif cell['minute'] is None or cell['value'] is None:
                        cell.update(band=None, band_word=None, band_reason=cell['reason'])
                    else:
                        b = bands[i]; k = min(int(cell['minute'] / (1440 / b.shape[0])), b.shape[0] - 1)
                        w, br = band_word(b[k])
                        cell.update(band=int(b[k]), band_word=w, band_reason=br)
            elif r['how'] == 'change_first_last':
                v = change_first_last(a); cell['value'] = v
                if v is None:
                    cell['reason'] = 'NO_VALUE'
            elif r['how'] == 'hour_sums':
                v = hour_sums(a); cell['value'] = v
                if all(x is None for x in v):
                    cell['value'] = None; cell['reason'] = 'NO_VALUE'
            elif r['how'] == 'sum':
                v = day_sum(a); cell['value'] = v
                if v is None:
                    cell['reason'] = 'NO_VALUE'
            else:
                raise Refused('reading %s: how %r not supported' % (name, r['how']))
            if cell['reason']:
                reasons[cell['reason']] = reasons.get(cell['reason'], 0) + 1
            out[c][name] = cell
    # a coin listed by the coins part but with NO value in any reading is not tracked that day (not roster): listed apart, not shown
    not_tracked = sorted(c for c in coins if all(out[c][n]['value'] is None for n in out[c]))
    for c in not_tracked:
        for n, cell in out[c].items():
            if cell['reason']:
                reasons[cell['reason']] -= 1
        del out[c]
    reasons = {k: v for k, v in reasons.items() if v}
    coins = [c for c in coins if c not in not_tracked]
    M = S['market']; market = {}
    for name in M.get('median_of', []):
        market[name] = {'value': _median(out[c][name]['value'] for c in coins), 'how': 'median of coins'}
    for name in M.get('sum_of', []):
        xs = [out[c][name]['value'] for c in coins if out[c][name]['value'] is not None]
        market[name] = {'value': float(sum(xs)) if xs else None, 'how': 'sum of coins'}
    for name in M.get('hour_sum_of', []):
        rows = [out[c][name]['value'] for c in coins if out[c][name]['value'] is not None]
        hs = [None if all(r[h] is None for r in rows) else float(sum(r[h] for r in rows if r[h] is not None)) for h in range(24)] if rows else None
        market[name] = {'value': hs, 'how': 'sum of coins, per UTC hour'}
    up = M.get('share_up')
    if up:
        xs = [out[c][up]['value'] for c in coins if out[c][up]['value'] is not None]
        market['UP'] = {'value': (sum(1 for x in xs if x > 0) / len(xs)) if xs else None, 'how': 'share of coins with %s > 0' % up}
    for k, v in market.items():
        if v['value'] is None:
            v['reason'] = 'NO_VALUE'
    status = 'PARTIAL' if reasons.get('UNAVAILABLE_PART_MISSING') else 'COMPLETE'
    return {'day': int(day), 'coins': out, 'market': market, 'sentence': _sentence(S, market), 'limits': S.get('limits', []),
            'grades': S.get('grades', 'NOT_GRADED'), 'not_tracked': not_tracked, 'reasons': dict(sorted(reasons.items())), 'status': status}


def _fmt(name, cell, S):
    v = cell.get('value')
    if v is None:
        return 'unavailable'
    unit = (S['readings'].get(name) or {}).get('unit', 'share' if name == 'UP' else '')
    if unit in ('ratio',) or name == 'UP':
        return '%+.1f%%' % (100 * v) if name != 'UP' else '%.0f%%' % (100 * v)
    if unit == 'usd':
        return '$%.1fM' % (v / 1e6)
    if unit == 'ratio_per_hour':
        return '%.4f%% per hour' % (100 * v)
    return '%.3g %s' % (v, unit)


def _sentence(S, market):
    t = S.get('sentence', '')
    for name, cell in market.items():
        if '{%s}' % name in t:                                         # hourly lists are never in the sentence
            t = t.replace('{%s}' % name, _fmt(name, cell, S))
    return t


# ---------- files ----------
def _sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def _clean(x):
    if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
        return None
    if isinstance(x, dict):
        return {k: _clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_clean(v) for v in x]
    return x


def run_day(src, day, S, out_dir, steps=None, code_shas=None, input_shas=None, rebuild=False, settings_sha16=None):
    ddir = os.path.join(out_dir, 'day=%d' % int(day))
    if os.path.exists(ddir):
        if not rebuild:
            raise Refused('%s exists: a committed day is not rewritten without --rebuild' % ddir)
    body = build_day(src, day, S, steps=steps)
    intel = json.dumps(_clean(body), sort_keys=True, indent=1, allow_nan=False).encode()
    receipt = {'day': int(day), 'intel_sha16': _sha16_bytes(intel), 'settings_sha16': settings_sha16, 'code_sha16s': code_shas or {},
               'input_index_sha16s': input_shas or {}, 'reasons': body['reasons'], 'status': body['status'], 'coins': len(body['coins'])}
    os.makedirs(out_dir, exist_ok=True)
    stamp = datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%S%fZ')   # telemetry: folder names only, never in values
    tmp = os.path.join(out_dir, '.tmp_%d_%s' % (int(day), stamp)); os.mkdir(tmp)
    with open(os.path.join(tmp, 'INTEL_%d.json' % int(day)), 'wb') as f:
        f.write(intel)
    with open(os.path.join(tmp, 'RECEIPT_INTEL_%d.json' % int(day)), 'w') as f:
        json.dump(_clean(receipt), f, sort_keys=True, indent=1, allow_nan=False)
    if os.path.exists(ddir):
        os.rename(ddir, '%s.aside_%s' % (ddir, stamp))                # moved aside, never deleted
    os.rename(tmp, ddir)
    return receipt


# ---------- the real source: lab_days through the ONE reader ----------
class LabSource:
    def __init__(self, S):
        from lab3 import tb as TB
        self.S = S; self.TB = TB
        self.rd = DY.Days(S['lab_root'], S.get('purpose', 'live'))
        self.parts = {}

    def coins(self, day):
        return list(self.rd.index(str(day), self.S['coins_part'])['coins'])

    def read(self, code, day, coins):
        a = self.rd.read(code, 'v', [str(day)], coins)[0]
        self.parts[code] = self.rd.part_of(code, str(day)); return a

    def band(self, code, day, coins):
        return self.TB.read_band(self.rd, code, [str(day)], coins)[0]

    def input_shas(self, day):
        out = {}
        for code, part in sorted(self.parts.items()):
            p = os.path.join(self.S['lab_root'], 'day=%s' % day, part, 'index.json')
            out[part] = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
        return out


def _file_sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=('run', 'check')); ap.add_argument('--day', required=True, type=int)
    ap.add_argument('--settings', required=True); ap.add_argument('--out-dir'); ap.add_argument('--rebuild', action='store_true')
    a = ap.parse_args(argv)
    S = json.load(open(a.settings)); out_dir = a.out_dir or S['out_dir']
    why = _locked(a.day, S)
    if why:
        print('REFUSED %s: %s' % (a.day, why)); return 3
    src = LabSource(S)
    if a.cmd == 'check':
        coins = src.coins(a.day); bad = []
        for name, r in sorted(S['readings'].items()):
            try:
                src.rd.part_of(r['code'], str(a.day))
            except Exception as e:
                bad.append('%s %s: %s' % (name, r['code'], e))
        print('CHECK day %s coins %d readings %d missing %d' % (a.day, len(coins), len(S['readings']), len(bad)))
        for b in bad:
            print('  MISSING', b)
        return 0 if not bad else 4
    codes = {os.path.basename(p): _file_sha16(p) for p in (os.path.abspath(__file__), PR.__file__)}
    rc = run_day(src, a.day, S, out_dir, code_shas=codes, rebuild=a.rebuild, settings_sha16=_file_sha16(a.settings))
    rcp = os.path.join(out_dir, 'day=%d' % a.day, 'RECEIPT_INTEL_%d.json' % a.day)
    rec = json.load(open(rcp)); rec['input_index_sha16s'] = src.input_shas(a.day)
    with open(rcp + '.tmp', 'w') as f:
        json.dump(rec, f, sort_keys=True, indent=1)
    os.replace(rcp + '.tmp', rcp)
    print(json.dumps(rec, sort_keys=True))
    return 0 if rec['status'] == 'COMPLETE' else 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
