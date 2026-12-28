"""Proof for ruling 8 (context_place_fix V1): the judge's key (minute_t, column="coin", window="1h") is not unique.

judge/recount_real.py tool_values() keeps, per minute, the LAST line with column == "coin" and window == "1h", with no
filter on dim. V0_1's own lines (context_v0_1.py lines(), l.214 and l.228) write TWO such lines per minute: dim
"price picture" (holds "now at X% of the range") and then dim "volatility" ("1h size of moves ..."). V0_2 keeps that
order (price picture rows first, the other groups after), so the judge's dict ends on the volatility line, and its text
never holds "now at": 150 of 150 and 450 of 450, every minute, as V1 found. The tool's price picture lines are right.
Fix belongs in the judge: also require dim == "price picture".
Prints the rows of one real day (BTC, the day of Example 1) for the V0_1 lines and, if present, the V0_2 lines.
"""
import json
import sys
from pathlib import Path

import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent.parent
ONE = json.loads((HERE / 'src' / 'settings.json').read_text())['one_place']
MINUTE = 1767355500  # 2026-01-02T12:05Z, minute END (Example 1)
COLS = ['minute_t', 'dim', 'column', 'window', 'text']


def show(edition: str) -> int:
    f = '%s/%s/coin=BTC/day=20260102/CONTEXT.parquet' % (ONE, edition)
    if not Path(f).exists():
        print('%s: no file %s' % (edition, f))
        return 0
    d = pq.ParquetFile(f).read(columns=COLS).to_pydict()
    hits = [(i, d['dim'][i], d['text'][i]) for i in range(len(d['minute_t']))
            if d['minute_t'][i] == MINUTE and d['column'][i] == 'coin' and d['window'][i] == '1h']
    print('%s: %d lines with minute_t=%d, column=coin, window=1h (row order as stored):' % (edition, len(hits), MINUTE))
    for i, dim, txt in hits:
        print('  row %d dim=%r text=%r' % (i, dim, txt))
    if hits:
        last = hits[-1]
        print('  the judge keeps the last one: dim=%r, holds "now at": %s' % (last[1], 'now at' in last[2]))
    return len(hits)


def main() -> int:
    n1 = show('CONTEXT_V0_1')
    n2 = show('CONTEXT_V0_2')
    print('WHY: the key (minute_t, column, window) the judge uses matches %d V0_1 lines and %d V0_2 lines per minute; '
          'the judge must also require dim == "price picture".' % (n1, n2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
