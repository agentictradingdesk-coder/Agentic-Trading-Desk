"""rf_fixtures_v2.py (Live/paper_trading V2_0, REPLAY for STRATEGY, 22 Nov 2026): planted data for the referee tests, built by hand.
Nothing here computes a result of the tool. The code under test is code/ of this home, or the folder named by PT_CODE (mutant runner).
Clock: whole microseconds UTC. Prices: 3 s bins (te = bin end), px = last price, hi, lo."""
import hashlib
import os
import sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = os.environ.get('PT_CODE') or os.path.join(HOME, 'code')
if CODE not in sys.path:
    sys.path.insert(0, CODE)

US = 1_000_000
S3 = 3 * US
D0 = 1758672000 * US             # 2025-09-24 00:00 UTC (hand: 20,355 days x 86,400 s)
DAY = 20250924
LAT = 9 * US                     # decision to the earliest fill: DELAY_S 6 s (the setting) + fill_v2's own 3 s delay
DELAY = 6 * US                   # DELAY_S of the entry ruler settings (STRATEGY 22 Nov: the lab's one fill, fill_v2.fill)
# the lab's one fill, imported by pinned path and sha256 (no copy): the released Alarm 07_Price_path fill_v2.py
def _settings_fill_code():
    """FILL_CODE of the home's Mac settings (the one place the path is written), when that file names one that exists here"""
    p = os.path.join(HOME, 'settings', 'SETTINGS_MAC_MINI.env')
    for line in (open(p).read().split('\n') if os.path.exists(p) else []):
        if line.startswith('FILL_CODE=') and os.path.exists(line[10:]):
            return line[10:]
    return ''


FILL_CODE = os.environ.get('PT_FILL_CODE') or _settings_fill_code() or os.path.join(HOME, 'fill', 'fill_rule.py')   # the public copy brings its own
with open(FILL_CODE, 'rb') as _f:
    FILL_SHA256 = hashlib.sha256(_f.read()).hexdigest()
LAG = 5 * US                     # KNOWN_LAG_US
SEAL = 20260401                  # the settings' RESEARCH_SEAL_DAY in these tests (a setting, never a code constant)
WINDOW = (20250901, 20260331)
COST_PCT = {'HYPE': 0.14962, 'SOL': 0.11267}   # COSTS_PER_COIN_V4 row hour_utc ALL / 100 (hand copy for the planted tests)
HEADER = ('decision_id', 'case_id', 'coin', 'decision_us', 'known_at_us', 'unit_pct', 'unit_known_at_us', 'selection_end_us', 'side',
          'score', 'source')


def flat_path(t0, n, px=100.0):
    """n bins ending t0 + 3 s .. t0 + 3 n s, flat at px"""
    return [(t0 + (i + 1) * S3, px, px, px) for i in range(n)]


def ramp(t0, start_px, steps, step_px):
    """bins after t0, each moving step_px from the last close: [(te, px, hi, lo)], hi/lo = max/min of the two closes"""
    out, p = [], start_px
    for i, s in enumerate(steps):
        q = round(p + s * step_px, 10)
        out.append((t0 + (i + 1) * S3, q, max(p, q), min(p, q)))
        p = q
    return out


def template(name):
    """the 5 templates: (coin, case_id, decision_us list, path list of bins). Unit 0.5 pct of 100 = 0.5 price; step 0.05 = 0.1 unit.
    Every path: flat 100 for 30 s around the decision, then up 20 steps (2 units) and on, so the 1, 1.5 and 2 unit targets are hit at known bins."""
    if name == 'HYPE':
        t = D0 + 3600 * US
        return 'HYPE', 'HYPE_case_20250924_0100', [t], flat_path(t - 60 * US, 30) + ramp(t + 30 * US, 100.0, [1] * 40, 0.05)
    if name == 'SOL':
        t = D0 + 7200 * US
        return 'SOL', 'SOL_case_20250924_0200', [t], flat_path(t - 60 * US, 30) + ramp(t + 30 * US, 100.0, [-1] * 12 + [1] * 60, 0.05)
    if name == 'TWO':
        t = D0 + 10800 * US
        p = flat_path(t - 60 * US, 30) + ramp(t + 30 * US, 100.0, [-1] * 11, 0.05)            # first try: stop (1 unit down = 99.5)
        last = p[-1][0]
        p += ramp(last, p[-1][1], [1] * 40, 0.05)
        return 'HYPE', 'HYPE_case_20250924_0300', [t, last + 30 * US], p
    if name == 'MIDNIGHT':
        t = D0 + 86400 * US - 120 * US                                                     # 23:58; the rise starts 00:00:30 the next day
        return 'SOL', 'SOL_case_20250924_2358', [t], flat_path(t - 60 * US, 70) + ramp(t + 150 * US, 100.0, [1] * 60, 0.05)
    if name == 'HOLE':
        t = D0 + 14400 * US
        p = flat_path(t - 60 * US, 30) + ramp(t + 30 * US, 100.0, [1] * 3, 0.05)
        gap = p[-1][0] + 60 * US                                                           # a 60 s hole before the target
        p += ramp(gap - S3, p[-1][1], [1] * 40, 0.05)
        return 'HYPE', 'HYPE_case_20250924_0400', [t], p
    raise KeyError(name)


TEMPLATES = ('HYPE', 'SOL', 'TWO', 'MIDNIGHT', 'HOLE')


def decision_row(i, coin, case, t, unit=0.5, side='long', known=None, unit_known=None, sel=None, score='', source='plant'):
    return {'decision_id': 'D%03d' % i, 'case_id': case, 'coin': coin, 'decision_us': str(t),
            'known_at_us': str(t if known is None else known), 'unit_pct': repr(unit),
            'unit_known_at_us': str(t if unit_known is None else unit_known), 'selection_end_us': str(t if sel is None else sel),
            'side': side, 'score': score, 'source': source}


def write_decisions(path, rows):
    """the decision file through the tool's one writer (Parquet, pt_l1_decisions_v2.write_decisions; REPLAY2 22 Nov: was a TSV)"""
    import pt_l1_decisions_v2 as DEC
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return DEC.write_decisions(path, rows)


def oracle(path, t_d, side, unit_pct, target_u, stop_u, window_us, cost_pct, lat=LAT, hole_us=30 * US):
    """the hand rule of SCOPE 5, written apart from the code (independent): -> (reason, fill_te, exit_te, net_units or None)"""
    bins = sorted(b[:4] for b in path); tl = {b[0]: (b[4] if len(b) > 4 else b[0]) for b in path}   # 5th field: the last trade time
    fi = next((i for i, b in enumerate(bins) if tl[b[0]] > t_d + lat), None)       # fill_v2's rule by hand: last trade after t_d + lat
    if fi is None:
        return 'NO_FILL', None, None, None
    fte, fpx = bins[fi][0], bins[fi][1]
    u = fpx * unit_pct / 100.0
    stop, tgt = fpx - side * stop_u * u, fpx + side * target_u * u
    prev = fte
    for te, px, hi, lo in bins[fi + 1:]:
        if te > fte + window_us:
            break
        if te - prev > hole_us:
            return 'PATH_HOLE', fte, te, None
        prev = te
        hit_stop = lo <= stop if side > 0 else hi >= stop
        hit_tgt = hi >= tgt if side > 0 else lo <= tgt
        if hit_stop:
            return 'STOP', fte, te, side * (stop / fpx - 1) * 100 / unit_pct - cost_pct / unit_pct
        if hit_tgt:
            return 'TARGET', fte, te, side * (tgt / fpx - 1) * 100 / unit_pct - cost_pct / unit_pct
    last = [b for b in bins[fi:] if b[0] <= fte + window_us]
    if not last or bins[-1][0] < fte + window_us:
        return 'PATH_END', fte, None, None
    te, px = last[-1][0], last[-1][1]
    return 'TIME', fte, te, side * (px / fpx - 1) * 100 / unit_pct - cost_pct / unit_pct
