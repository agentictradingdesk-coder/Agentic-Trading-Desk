"""make_planted_day_v1.py (Live/paper_trading V1.0, a LIVE4 helper, 1 Nov 2026): a planted sealed day for the command's own end-to-end
check (`units`: replay twice, byte-identical). The planted path of tests/pt_fixtures_v1.py written by the live layer's own lab3 writers
(this home's exact copies in tree/team/LAB3/code/lab3): <out>/day=20261025/PRICE and METRICS_LIVE (code PLANT.M), plus
<out>/METRICS.tsv and <out>/STRATEGIES.tsv (the fixtures' three strategies).
  python3 -B tests/make_planted_day_v1.py <new folder>     prints the day folder"""
import os
import struct
import sys

TESTS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TESTS)
import pt_fixtures_v1 as F  # noqa: E402

sys.path.insert(0, os.path.join(F.HOME, 'tree', 'team', 'LAB3', 'code'))
from lab3 import bins as BN, write as W  # noqa: E402


def main(argv):
    out = os.path.abspath(argv[0])
    if os.path.exists(out):
        print('REFUSED: %s exists' % out); return 2
    (coin, rows), = F.planted_bins().items()
    b = {coin: dict(te=[r[0] for r in rows], tl=[r[0] - 1000 for r in rows], px=[r[1] for r in rows], hi=[r[2] for r in rows],
                    lo=[r[3] for r in rows], n=[1] * len(rows), buy=[1.0] * len(rows), sell=[0.0] * len(rows))}
    BN.write_bins(out, F.DAY, [coin], b)
    obs = F.planted_obs()[F.CODE_M][coin]
    lab = {'day': [F.DAY] * len(obs), 'as_of_us': [a for a, _, _ in obs], 'known_at_us': [k for _, k, _ in obs],
           'value_kind': [1] * len(obs), 'value_bits': [struct.unpack('<Q', struct.pack('<d', v))[0] for _, _, v in obs],
           'value_txt': [None] * len(obs), 'empty_reason': [None] * len(obs), 'stale': [0] * len(obs)}
    cat = {F.CODE_M: {'kind': 'ROWS', 'clock': 'event', 'exact_k': False, 'scope': 'coin'}}
    W.write_part(out, F.DAY, 'METRICS_LIVE', {F.CODE_M: {'step': 'event', 'kind': 'NUMBER', 'rows': {coin: lab}}}, [coin], catalog=cat)
    F.write(os.path.join(out, 'METRICS.tsv'), F.METRICS_TSV)
    F.write(os.path.join(out, 'STRATEGIES.tsv'), F.STRATEGIES_TSV)
    print(os.path.join(out, 'day=%d' % F.DAY))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
