"""labmaker_write_v1.py (LAB3, maker of kanban 6.18; reviewers TREE, LAB4; 20 Oct 2026). The WRITE half of the LAB values maker
(PLAN_618 V3 7cca1751): build_derived's answers {name: (vals, why)} for D's coins x 1,440 minute ends (coin-major, as build_day_v5
c7d44170 lays them) -> parts LAB and LABTOP of lab_days through the ONE writer lab3.write.write_part (LAB2 6.12a, frozen API).
Rows as lab3/lab_readings.cols_of made them for lab_v3 (4.38): one row a minute end, as_of = known_at = t (the lab's value at t, age 0);
an empty cell (why not '' or None): value_kind 0 with its reason; a NUMBER: kind 1, NaN or null -> the NaN bits (build_day_v5 stores
null); a WORD: kind 3, '' or None -> a null text. LABTOP (kanban 4.41, lab3/labgroups.py): the 4 codes split from the 2 text readings
'<COIN> <whole dollars>' by lab3/lab_readings.split_top (any other text: ValueError, never guessed).
USE: write_lab_parts(root, D, coins, der, kinds, catalog=None, inputs=None) -> (index of LAB, index of LABTOP)"""
import struct
import numpy as np

US = 1_000_000
MIN_US = 60 * US
NAN_BITS = struct.unpack('<Q', struct.pack('<d', float('nan')))[0]
TOP_SPLIT = ('other_coins_long_top', 'other_coins_short_top')


def _bits(x):
    return struct.unpack('<Q', struct.pack('<d', float(x)))[0]


def day_start_us(D):
    import datetime
    return int(datetime.datetime.strptime(str(D), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US


def _empty(why):
    return why not in (None, '')


def rows_of(D, ts, xs, whys, kind):
    """one coin's 1,440 cells -> the writer's ROWS columns (LAB4 contract v4)"""
    c = {k: [] for k in ('day', 'as_of_us', 'known_at_us', 'value_kind', 'value_bits', 'value_txt', 'empty_reason', 'stale')}
    for t, x, why in zip(ts, xs, whys):
        c['day'].append(int(D)); c['as_of_us'].append(int(t)); c['known_at_us'].append(int(t)); c['stale'].append(0)
        if _empty(why):
            c['value_kind'].append(0); c['value_bits'].append(NAN_BITS); c['value_txt'].append(None); c['empty_reason'].append(str(why))
        elif kind == 'NUMBER':
            nan = x is None or (isinstance(x, float) and np.isnan(x))
            c['value_kind'].append(1); c['value_bits'].append(NAN_BITS if nan else _bits(x)); c['value_txt'].append(None); c['empty_reason'].append('')
        else:
            c['value_kind'].append(3); c['value_bits'].append(NAN_BITS); c['value_txt'].append(None if x in (None, '') else str(x))
            c['empty_reason'].append('')
    return c


def codes_for(D, coins, der, kinds, split_top):
    """{group: {code: {'step', 'kind', 'rows'}}} for LAB and LABTOP"""
    ts = [day_start_us(D) + m * MIN_US for m in range(1440)]
    n = len(coins)
    out = {'LAB': {}, 'LABTOP': {}}
    for name, (vals, why) in der.items():
        vals = list(vals); why = list(why)
        if len(vals) != n * 1440 or len(why) != n * 1440:
            raise ValueError('%s: %d values, %d reasons for %d coins x 1440' % (name, len(vals), len(why), n))
        kind = kinds[name]
        out['LAB']['LAB.' + name] = {'step': 60, 'kind': kind,
                                     'rows': {c: rows_of(D, ts, vals[i * 1440:(i + 1) * 1440], why[i * 1440:(i + 1) * 1440], kind)
                                              for i, c in enumerate(coins)}}
        if name in TOP_SPLIT:
            for part, kd in (('coin', 'WORD'), ('usd', 'NUMBER')):
                rows = {}
                for i, c in enumerate(coins):
                    xs = []
                    for x, w in zip(vals[i * 1440:(i + 1) * 1440], why[i * 1440:(i + 1) * 1440]):
                        cc, usd = (None, None) if _empty(w) or x in (None, '') else split_top(x)
                        xs.append(cc if part == 'coin' else usd)
                    rows[c] = rows_of(D, ts, xs, why[i * 1440:(i + 1) * 1440], kd)
                out['LABTOP']['LAB.%s_%s' % (name, part)] = {'step': 60, 'kind': kd, 'rows': rows}
    return out


def write_lab_parts(root, D, coins, der, kinds, write_part, split_top, catalog=None, inputs=None):
    """write parts LAB then LABTOP of day D; -> (index LAB, index LABTOP or None when no top reading)"""
    g = codes_for(D, coins, der, kinds, split_top)
    ix = write_part(root, int(D), 'LAB', g['LAB'], coins, inputs=inputs, catalog=catalog)
    it = write_part(root, int(D), 'LABTOP', g['LABTOP'], coins, inputs=(list(inputs or []) + ['LAB']), catalog=catalog) if g['LABTOP'] else None
    return ix, it
