"""pt_fixtures_v1.py (Live/paper_trading V1.0, a LIVE4 helper, 1 Nov 2026): the planted data every test shares, built by hand.
The code under test is code/ of this home, or the folder named by PT_CODE (the mutant runner points it at a mutated copy).
Nothing here computes a result of the tool: fixtures only (prices, metric rows, strategies, the planted index readings)."""
import os
import sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = os.environ.get('PT_CODE') or os.path.join(HOME, 'code')
if CODE not in sys.path:
    sys.path.insert(0, CODE)

US = 1_000_000
DAY = 20261025
D0 = 1792886400 * US                       # 2026-10-25 00:00 UTC in us (hand: 20,751 days x 86,400 s)
CODE_M = 'PLANT.M'                          # the planted metric code (a METRICS_LIVE ROWS code)
LAG_US = 2 * US                             # the planted KNOWN_LAG_US: a bin ending at te is known at te + 2 s (non-zero on purpose)


def px_of(te_s):
    """the planted close of the bin that ends at te_s seconds after D0: 100 + te_s / 10"""
    return 100.0 + te_s / 10.0


def planted_bins(coin='AAA', last_s=300):
    """bins every 3 s, te = 3 .. last_s s, px = px_of(te), hi = px + 0.05, lo = px - 0.05"""
    return {coin: [(D0 + t * US, px_of(t), px_of(t) + 0.05, px_of(t) - 0.05) for t in range(3, last_s + 1, 3)]}


# the metric path (as_of s, known_at s, value): known_at order is 10, 20, 30, 40, 45, 50, 200, 210;
# the late row (as_of 22, known 45) makes as_of order and known_at order cross differently (threshold 10)
PATH = [(10, 10, 5.0), (20, 20, 12.0), (30, 30, float('nan')), (40, 40, 8.0), (22, 45, 20.0), (50, 50, 15.0), (200, 200, 9.0),
        (210, 210, 11.0)]


def planted_obs(coin='AAA', code=CODE_M, path=PATH):
    return {code: {coin: [(D0 + a * US, D0 + k * US, v) for a, k, v in path]}}


def rows_reading(code=CODE_M, step='event'):
    kind = 'ROWS' if step == 'event' else 'CLOCK'
    fields = ['off', 'u', 'k', 'v', 'w', 'e', 'x'] if kind == 'ROWS' else ['v', 'a', 'e', 'o']
    return {code: {'kind': kind, 'step': step, 'fields': fields, 'value_kind': 'NUMBER', 'exact_k': False}}


def planted_indexes(codes=(CODE_M,), part='METRICS_LIVE', coins=('AAA',)):
    readings = {}
    for c in codes:
        readings.update(rows_reading(c))
    return {part: {'day': DAY, 'part': part, 'coins': list(coins), 'readings': readings},
            'PRICE': {'day': DAY, 'part': 'PRICE', 'kind': 'BIN', 'coins': list(coins), 'readings': {},
                      'bins': {f: {'dtype': '<f8'} for f in ('px', 'hi', 'lo')}}}


METRICS_TSV = ('code\tpart\tfield\tunit\tstep\tnotes\n'
               'PLANT.M\tMETRICS_LIVE\tv\tunits\tevent\tthe planted metric of the tests\n')

STRATEGIES_TSV = ('strategy_id\tstrategy_type\tmetric\tcoins\tcross\tthreshold\tside\texits\tsize_usd\tfee_bps\tslippage_bps\n'
                  'S_L\tPLANT.threshold_cross\tPLANT.M\tAAA\tup\t10\tlong\topposite_cross;time_limit:hold_s=60\t1000\t5\t10\n'
                  'S_S\tPLANT.threshold_cross\tPLANT.M\tALL\tdown\t10\tshort\topposite_cross;time_limit:hold_s=30\t2000\t4\t0\n'
                  'S_F\tPLANT.threshold_cross\tPLANT.M\tAAA\tup\t10\tlong\ttime_limit:hold_s=1\t500\t2\t5\n')


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    return path


def planted_world(work, metrics_tsv=METRICS_TSV, strategies_tsv=STRATEGIES_TSV, obs=None, bins=None, indexes=None, lag_us=LAG_US):
    """(strategies, registry, source) of the planted path, through the tool's own loaders"""
    import pt_l0_metrics as M
    import pt_l1_settings as S
    import pt_l2_inputs as I
    reg = M.load_registry(write(os.path.join(work, 'METRICS.tsv'), metrics_tsv))
    strats = S.load_strategies(write(os.path.join(work, 'STRATEGIES.tsv'), strategies_tsv))
    src = I.PlantedSource(DAY, ['AAA'], bins or planted_bins(), obs or planted_obs(), indexes or planted_indexes(), lag_us)
    return strats, reg, src
