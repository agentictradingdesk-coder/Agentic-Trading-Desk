#!/usr/bin/env python3
"""test_u2_lab3day_v2.py (UI, 21 Oct 2026; kanban 6.2 step 3; ADR_DAYTAB_LAB3_V1 f30625f0 section 8; v2 after the SLIP of 13:27:40Z:
the landed server died in pyarrow.compute inside a request thread. v2 = v1 + a PCT row of another window FIRST in the table (T7 must
skip it), T18 no pyarrow.compute in the module, T19 answers asked in threads (512 KB and default stacks, 4 at once) equal the
main thread's, T20 Arrow's memory pool is the system one, said on the page (J36373 D: the landed files with it answered 50 of 50)).
TESTS FIRST for the Day tab's new
payload module u2_lab3day (UI2 code/): written before the module; every test FAILS with no module and PASSES on the built one.
Planted lab_days only (a temp root in the scratch dir given), written by lab3's OWN writers (lab3.write.write_part, lab3.tb, lab3.bins);
planted METRICS and old-to-new names (lab3.catalog.Catalog on them). No real day, no real catalog is read (T14 guards it).

USE: python3 -B test_u2_lab3day_v1.py <dir holding u2_lab3day.py> <dir holding lab3/> <scratch dir>     exit 0 = every test PASS

THE CONTRACT (the module's builder may rename only inside ADAPTER, and says so):
  u2_lab3day.day_page(params, root=<lab_days root>, catalog=<lab3.catalog.Catalog>) -> the Day tab payload (dict), today's L0B keys kept;
  params as the server gives them (day, coin, m, part, fid, candles). Nothing written anywhere."""
import sys, os, json, math, struct, datetime, traceback, builtins
import numpy as np

UI_DIR, LAB_CODE, SCRATCH = sys.argv[1], sys.argv[2], sys.argv[3]
os.environ['U2_LAB3_CODE'] = LAB_CODE
sys.path.insert(0, LAB_CODE)
sys.path.insert(0, UI_DIR)


# ---- ADAPTER ----
def adapter():
    import u2_lab3day as L
    return dict(day_page=L.day_page, forget=L.forget)
# -----------------


US = 1_000_000
D = 20250925            # the full day: BASE, X1.RETX, LAB, PCT, BAND.BASE, PRICE
D_BAD = 20250926        # a day whose block is changed after writing (T3)
D_PRICE = 20260710      # PRICE only, inside JUL_UNSEEN (research refuses it; 'check' offers it): T9, T11
D_TMP = 20250927        # a folder with only a .tmp_ part: never offered (T13)
COINS = ['BTC', 'ETH', 'MARKET']

COLS = ['code', 'card_name', 'short', 'layer', 'kind', 'search', 'unit', 'unit_text', 'scope', 'scope_text', 'step', 'step_s',
        'meaning', 'empty_when', 'use_may', 'use_never', 'read_as', 'old_names', 'card', 'card_sha16', 'base_code', 'name_status',
        'store', 'clock', 'exact_k']
#        code                 short              layer          kind      unit      scope     store  clock   meaning
CODES = [('A1.S01',            'ef_liq_long_5s',  'raw',         'VALUE',  'usd',    'coin',   'CLOCK', '5',    'long liquidations in the last 5 s'),
         ('C1.S01',            'm1_ret',          'basic',       'VALUE',  'bps',    'coin',   'CLOCK', '60',   'the minute return'),
         ('C1.S01.quotes_off', 'm1_ret_quotes',   'basic',       'TWIN',   'bps',    'coin',   'CLOCK', '60',   'as C1.S01 on quotes (switched off)'),
         ('C13.S01',           'm1_px',           'raw',         'VALUE',  'price',  'coin',   'CLOCK', '60',   'the last trade price of the minute'),
         ('C13.S02',           'm1_hi',           'raw',         'VALUE',  'price',  'coin',   'CLOCK', '60',   'the highest trade price of the minute'),
         ('C13.S03',           'm1_lo',           'raw',         'VALUE',  'price',  'coin',   'CLOCK', '60',   'the lowest trade price of the minute'),
         ('C13.S05',           'mid',             'raw',         'VALUE',  'price',  'coin',   'CLOCK', '60',   'the mid of the best bid and ask'),
         ('E1.S02',            'funding_side',    'basic',       'VALUE',  'word',   'coin',   'CLOCK', '60',   'which side pays funding'),
         ('E1.S03',            'funding_rate',    'basic',       'VALUE',  'ratio',  'coin',   'CLOCK', '60',   'the funding rate at each settle'),
         ('A2.S01',            'mkt_liq_count',   'basic',       'VALUE',  'count',  'market', 'CLOCK', '30',   'liquidations over the market'),
         ('C4.S11',            'btc_dvol',        'raw',         'VALUE',  'pct',    'BTC',    'CLOCK', '60',   'BTC implied volatility'),
         ('Y3.S01',            'fire_flag',       'our_rule',    'VALUE',  'flag',   'fire',   'ROWS',  'event', 'a CUSUM fire of the coin'),
         ('Y3.S02',            'fire_side',       'our_rule',    'VALUE',  'count',  'coin',   'ROWS',  'event', 'a ROWS code of scope coin (LAB4 item 2)'),
         ('X1.RETX.S01',       'retx_tail_up',    'add-on',      'ADDON',  'ratio',  'coin',   'CLOCK', '60',   'the add-on return tail'),
         ('X1.VOLX.S01',       'volx_rate',       'add-on',      'ADDON',  'ratio',  'coin+market', 'CLOCK', '60', 'the add-on volume rate'),
         ('LAB.CHOP_LONG',     'chop_long_word',  'lab derived', 'LAB_READING_WORD', 'word', 'coin', 'CLOCK', '60', 'the lab reading chop long'),
         ('PCT24.c_50',        'pct24_cut_50pct', 'lab derived', 'TABLE_PCT', 'metric_unit', 'table', 'TABLE', '86400', 'the 50 percent edge')]
UNIT_TEXT = {'usd': 'US dollars', 'bps': 'basis points', 'price': 'price', 'word': 'a word', 'ratio': 'a ratio', 'count': 'a count',
             'pct': 'percent', 'flag': 'a flag', 'metric_unit': 'the metric unit'}
OLD = [('liq_long_5s', 'A1.S01'), ('ret_1m', 'C1.S01')]        # old names: history, never shown as a name (T2)


def d0us(day):
    return int(datetime.datetime.strptime(str(day), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US


def bits(x):
    return struct.unpack('<Q', struct.pack('<d', x))[0]


def fmt(x):                                                   # the v text: lab3.asof.value_text kind 2 (WHOLE), imported (LAB1 item 1)
    from lab3 import asof as AS
    return AS.value_text(2, bits(float(x)), None)


def rows_of(day, pts):
    """pts: [(as_of_us, known_at_us, value (float|str|None), reason, stale)] -> lab3.rows columns"""
    r = {k: [] for k in ('day', 'as_of_us', 'known_at_us', 'value_kind', 'value_bits', 'value_txt', 'empty_reason', 'stale')}
    for a, k, v, why, st in pts:
        r['day'].append(int(day)); r['as_of_us'].append(a); r['known_at_us'].append(k)
        if v is None:
            r['value_kind'].append(0); r['value_bits'].append(None); r['value_txt'].append(None)
        elif isinstance(v, str):
            r['value_kind'].append(3); r['value_bits'].append(None); r['value_txt'].append(v)
        else:
            r['value_kind'].append(1); r['value_bits'].append(bits(float(v))); r['value_txt'].append(None)
        r['empty_reason'].append(why); r['stale'].append(st)
    return r


def grid(day, step, f):
    d0 = d0us(day)
    return [(d0 + k * step * US, d0 + k * step * US, f(k), '', 0) for k in range(86400 // step)]


A1_BTC = lambda k: (k % 7) * 1.5
C13_BTC = lambda k: 100.0 + k * 0.25
FIRE_AT = None


def plant(root, metrics, old):
    global FIRE_AT
    from lab3 import write as W, tb as TB, bins as BN
    import pyarrow as pa
    with open(metrics, 'w') as f:
        f.write('# planted METRICS for test_u2_lab3day_v1\n' + '\t'.join(COLS) + '\n')
        for code, short, layer, kind, unit, scope, store, clock, meaning in CODES:
            row = {'code': code, 'card_name': 'CARD.' + short, 'short': short, 'layer': layer, 'kind': kind, 'search': '', 'unit': unit,
                   'unit_text': UNIT_TEXT[unit], 'scope': scope, 'scope_text': scope, 'step': clock, 'step_s': clock, 'meaning': meaning,
                   'empty_when': '', 'use_may': 'may ' + short, 'use_never': 'never ' + short, 'read_as': 'read ' + short,
                   'old_names': ' '.join(o for o, c in OLD if c == code), 'card': 'CARD_%s_V1.md' % code.split('.')[0],
                   'card_sha16': '0123456789abcdef', 'base_code': 'C1.S01' if code == 'C1.S01.quotes_off' else '',
                   'name_status': 'NEW', 'store': store, 'clock': clock, 'exact_k': '0'}
            f.write('\t'.join(row[c] for c in COLS) + '\n')
    with open(old, 'w') as f:
        f.write('old\tkind\tcode\tshort\tunit\tnote\n')
        for o, c in OLD:
            f.write('%s\told name\t%s\t%s\t-\t-\n' % (o, c, dict((x[0], x[1]) for x in CODES)[c]))
    cat = W.load_catalog(metrics)
    d0 = d0us(D)
    FIRE_AT = d0 + 3600 * US + 250_000
    c1_btc = grid(D, 60, lambda k: k * 0.5)
    c1_btc[100] = (c1_btc[100][0], c1_btc[100][1], None, 'NO_TRADE', 0)          # an empty with its reason
    c1_btc[200] = (c1_btc[200][0], c1_btc[200][1], 5.5, '', 1)                   # a stale value
    c1_btc[300] = (c1_btc[300][0], c1_btc[300][1], None, 'NO_TRADE', 1)          # an empty, stale: reason and stale both back
    settles = [(d0 + 5 * US, d0 + 6 * US, 0.0001, '', 0), (d0 + 8 * 3600 * US + 17 * US, d0 + 8 * 3600 * US + 18 * US, 0.0002, '', 0),
               (d0 + 16 * 3600 * US + 17 * US, d0 + 16 * 3600 * US + 18 * US, -0.0003, '', 0)]
    words = lambda k: 'LONGS_PAY' if (k // 60) % 2 == 0 else 'SHORTS_PAY'
    base = {
        'A1.S01': {'step': 5, 'kind': 'NUMBER', 'rows': {'BTC': rows_of(D, grid(D, 5, A1_BTC)), 'ETH': rows_of(D, grid(D, 5, lambda k: 2.0))}},
        'C1.S01': {'step': 60, 'kind': 'NUMBER', 'rows': {'BTC': rows_of(D, c1_btc)}},
        'C1.S01.quotes_off': {'step': 60, 'kind': 'NUMBER', 'rows': {'BTC': rows_of(D, grid(D, 60, lambda k: k * 0.5))}},
        'C13.S01': {'step': 60, 'kind': 'NUMBER', 'rows': {'BTC': rows_of(D, grid(D, 60, C13_BTC)), 'ETH': rows_of(D, grid(D, 60, lambda k: 10.0))}},
        'C13.S02': {'step': 60, 'kind': 'NUMBER', 'rows': {'BTC': rows_of(D, grid(D, 60, lambda k: C13_BTC(k) + 1))}},
        'C13.S03': {'step': 60, 'kind': 'NUMBER', 'rows': {'BTC': rows_of(D, grid(D, 60, lambda k: C13_BTC(k) - 1))}},
        'C13.S05': {'step': 60, 'kind': 'NUMBER', 'rows': {'BTC': rows_of(D, grid(D, 60, lambda k: C13_BTC(k) + 0.125))}},
        'E1.S02': {'step': 60, 'kind': 'WORD', 'rows': {'BTC': rows_of(D, grid(D, 60, words))}},
        'E1.S03': {'step': 60, 'kind': 'NUMBER', 'rows': {'BTC': rows_of(D, settles)}},
        'A2.S01': {'step': 30, 'kind': 'NUMBER', 'rows': {'MARKET': rows_of(D, grid(D, 30, lambda k: float(k % 4)))}},
        'C4.S11': {'step': 60, 'kind': 'NUMBER', 'rows': {'BTC': rows_of(D, grid(D, 60, lambda k: 50.0))}},
        'Y3.S01': {'step': 'event', 'kind': 'NUMBER', 'rows': {'BTC': rows_of(D, [(FIRE_AT, FIRE_AT, 1.0, '', 0)])}},
        'Y3.S02': {'step': 'event', 'kind': 'NUMBER', 'rows': {'BTC': rows_of(D, [(FIRE_AT, FIRE_AT, 2.0, '', 0)])}},
    }
    W.write_part(root, D, 'BASE', base, COINS, catalog=cat)
    W.write_part(root, D, 'X1.RETX', {'X1.RETX.S01': {'step': 60, 'kind': 'NUMBER', 'rows': {'BTC': rows_of(D, grid(D, 60, lambda k: 0.25))}}},
                 ['BTC'], catalog=cat)
    W.write_part(root, D, 'X1.VOLX', {'X1.VOLX.S01': {'step': 60, 'kind': 'NUMBER', 'rows': {'BTC': rows_of(D, grid(D, 60, lambda k: 1.0)),
                                                                                      'MARKET': rows_of(D, grid(D, 60, lambda k: 9.0))}}},
                 ['BTC', 'MARKET'], catalog=cat)
    W.write_part(root, D, 'LAB', {'LAB.CHOP_LONG': {'step': 60, 'kind': 'WORD', 'rows': {'BTC': rows_of(D, grid(D, 60, lambda k: 'CHOP')),
                                                                                          'ETH': rows_of(D, grid(D, 60, lambda k: 'QUIET'))}}},
                 ['BTC', 'ETH'], catalog=cat)
    cuts = ['c_0_1', 'c_1', 'c_10', 'c_15', 'c_20', 'c_25', 'c_30', 'c_35', 'c_40', 'c_45', 'c_5', 'c_50', 'c_55', 'c_60', 'c_65', 'c_70',
            'c_75', 'c_80', 'c_85', 'c_90', 'c_95', 'c_99', 'c_99_9']
    t = {c: [100.0 + i, float(i + 1), float(i + 2)] for i, c in enumerate(cuts)}      # v2: row 0 is BTC's window 30: never the band's 14
    t.update({'code': ['A1.S01'] * 3, 'empty': [0, 0, 0], 'metric': ['A1.S01'] * 3, 'n': [100, 100, 100], 'owner': ['BTC', 'BTC', 'ETH'],
              'side': ['', '', ''], 'window': [30, 14, 14]})
    TB.write_table_part(root, D, {'PCT24': pa.table(t)}, [(D, 'BASE')])
    p = np.full((3, 17280), -128, np.int8)
    p[0] = (np.arange(17280) % 25).astype(np.int8)                                   # BTC: 0..24
    TB.write_band_part(root, D, 'BASE', {'A1.S01': (p, 14)})
    for day in (D, D_PRICE):
        dd = d0us(day); n = 10
        te = np.array([dd + (i + 1) * 3 * US for i in range(n)], np.int64)
        b = {'te': te, 'tl': te - 1000, 'px': np.full(n, 200.0) + np.arange(n), 'hi': np.full(n, 201.0) + np.arange(n),
             'lo': np.full(n, 199.0) + np.arange(n), 'n': np.ones(n, np.int32), 'buy': np.ones(n), 'sell': np.ones(n)}
        BN.write_bins(root, day, ['BTC'], {'BTC': b})
    W.write_part(root, D_BAD, 'BASE', {'C13.S01': {'step': 60, 'kind': 'NUMBER', 'rows': {'BTC': rows_of(D_BAD, grid(D_BAD, 60, C13_BTC))}}},
                 COINS, catalog=cat)
    vf = os.path.join(root, 'day=%d' % D_BAD, 'BASE', 'C13.S01.v.lz4')
    data = bytearray(open(vf, 'rb').read()); data[-1] ^= 0xFF
    os.chmod(vf, 0o644)
    with open(vf, 'wb') as f:
        f.write(bytes(data))
    os.makedirs(os.path.join(root, 'day=%d' % D_TMP, 'BASE.tmp_20251001T000000Z'))
    with open(os.path.join(root, 'day=%d' % D_TMP, 'BASE.tmp_20251001T000000Z', 'index.json'), 'w') as f:
        f.write('{}')


AUDIT = {'on': False, 'seen': []}


def _audit(event, args):                                       # every file open while AUDIT['on']: (path, mode, flags)
    if AUDIT['on'] and event == 'open' and args and isinstance(args[0], (str, bytes, os.PathLike)):
        AUDIT['seen'].append((os.fsdecode(args[0]), args[1] if len(args) > 1 else None, args[2] if len(args) > 2 else 0))


sys.addaudithook(_audit)


# today's L0B payload keys (q_36329 text_picks_20260718_ETH.json, the server's own '_' keys left out) and the series keys dayone.js reads
OLD_KEYS = ['mode', 'heading', 'rider2', 'rider3', 'contract', 'days', 'days_building', 'day', 'ledger', 'coins', 'coin', 'catalogue',
            'not_metrics', 'role_words', 'view', 'names', 'groups', 'health_day', 'producers', 'pwords', 'name_regs', 'name_groups', 'strip',
            'fires', 'producers_where', 'price_spec', 'price', 'default_spec', 'defaults', 'pick_from', 'unknown', 'selected', 'not_sent',
            'series', 'candles', 'memory']
SERIES_KEYS = ['id', 'p', 'name', 'coin', 'v', 'as_of_us', 'known_at_us', 'stale', 'empty_reason', 'flags', 'read_from', 'file', 'sha16',
               'draw', 'draw_why', 'clock', 'n_grid', 'n_event', 'health', 'fifths', 'rows']
ITEM_KEYS = ['p', 'name', 'id', 'sw', 'role', 'group', 'group_label', 'kind', 'unit', 'scope', 'label', 'setting', 'variant_of', 'cat',
             'read_from', 'clk', 'cells', 'plain', 'nmean', 'ngroup', 'nsyn', 'nnamed', 'nwhy']


def ser(pay, sid):
    hit = [s for s in pay.get('series') or [] if s.get('id') == sid]
    assert len(hit) == 1, 'series %s: %d in the answer (ids %s)' % (sid, len(hit), [s.get('id') for s in pay.get('series') or []])
    return hit[0]


def word_of(x):
    return x.get('word') if isinstance(x, dict) else None


def tests(A, root, cat):
    dp = lambda **kw: A['day_page'](dict((k, str(v)) for k, v in kw.items()), root=root, catalog=cat)
    T = []

    def t1():                                                  # names from METRICS, ids <P>:<rest>
        p = dp(day=D, coin='BTC')
        it = {x['id']: x for x in p['names']}
        a = it['A1:S01']
        assert a['plain'] == 'ef liq long 5s' and a['nmean'] == 'long liquidations in the last 5 s' and a['nnamed'] is True, a
        assert a['unit'] == 'usd' and a['group'] == 'usd' and a['group_label'] == 'US dollars', a
        assert a['note'] == 'read ef_liq_long_5s' and a['use_may'] == 'may ef_liq_long_5s' and a['use_never'] == 'never ef_liq_long_5s', a
        assert 'X1.RETX:S01' in it and it['X1.RETX:S01']['plain'] == 'retx tail up', sorted(it)
        assert 'LAB:CHOP_LONG' in it and it['LAB:CHOP_LONG']['plain'] == 'chop long word'
        codes = {c[0] for c in CODES}
        for x in p['names']:
            code = x['p'] + '.' + x['name']
            assert code in codes, 'item %s: %s is not a METRICS code' % (x['id'], code)
            for k in ITEM_KEYS:
                assert k in x, 'item %s lacks %s' % (x['id'], k)
        assert not any(x['p'].startswith('TAIL') or x['p'] == 'PCT24' for x in p['names'])
        assert it['C1:S01.quotes_off']['sw'] is True and it['C1:S01.quotes_off']['variant_of'] == 'C1.S01'
    T.append(('T1 names from METRICS, ids <P>:<rest>', t1))

    def t2():                                                  # an old name is never shown as a name
        p = dp(day=D, coin='BTC', m='liq_long_5s,A1:liq_long_5s')
        shown = set()
        for x in p['names']:
            shown |= {x['plain'], x['label'], x['name'], x['nmean']}
        olds = {o for o, _ in OLD} | {o.replace('_', ' ') for o, _ in OLD}     # as stored, and as the display rule would show it
        assert not (olds & shown), shown & olds
        assert 'liq_long_5s' in p['names'][[x['id'] for x in p['names']].index('A1:S01')]['nsyn']
        assert p['series'] == [] and set(p['unknown']) == {'A1:liq_long_5s'}, (p['series'], p['unknown'])
    T.append(('T2 an old name is never shown as a name', t2))

    def t3():                                                  # refusals are named words, never blank
        p = dp(day=D_BAD, coin='BTC', m='C13:S01')
        s = ser(p, 'C13:S01')
        assert word_of(s.get('card')) == 'BLOCK_CHANGED' and 'refused' in s['card']['why'], s.get('card')
        assert 'v' not in s and 'as_of_us' not in s, 'a refused block carries no value lists (dayone.js draws its card only then)'
        p = dp(day=D, coin='ETH', m='C1:S01')                    # BASE lists ETH, the code has no ETH row: not offered, named
        assert 'C1:S01' not in {x['id'] for x in p['names']} and p['unknown'] == ['C1:S01'], p['unknown']
        pc = dp(day=D_BAD, coin='BTC')
        assert word_of(pc['price'].get('card')) == 'BLOCK_CHANGED', pc['price']
    T.append(('T3 NotBuilt and BlockChanged shown as named words', t3))

    def t4():                                                  # a coin the part does not list
        p = dp(day=D, coin='ETH')
        ids = {x['id'] for x in p['names']}
        assert 'X1.RETX:S01' not in ids and 'A1:S01' in ids and 'LAB:CHOP_LONG' in ids, sorted(ids)
        p = dp(day=D, coin='ETH', m='X1.RETX:S01')
        assert p['series'] == [] and p['unknown'] == ['X1.RETX:S01']
        assert p['coins']['v'][0] == 'MARKET' and set(p['coins']['v']) == {'MARKET', 'BTC', 'ETH'}, p['coins']
    T.append(('T4 a coin the part does not list is ABSENT', t4))

    def t5():                                                  # MARKET row
        p = dp(day=D, coin='BTC', m='A2:S01@MARKET')
        it = {x['id']: x for x in p['names']}
        assert it['A2:S01@MARKET']['market'] is True
        s = ser(p, 'A2:S01@MARKET')
        assert s['market'] is True and len(s['v']) == 2880 and s['v'][:5] == ['0', '1', '2', '3', '0'], s['v'][:5]
        assert 'MARKET' in s['read_from']
        q = dp(day=D, coin='BTC', m='X1.VOLX:S01,X1.VOLX:S01@MARKET')   # coin+market: the coin's row and the MARKET row, apart
        assert ser(q, 'X1.VOLX:S01')['v'][:2] == ['1', '1'] and ser(q, 'X1.VOLX:S01@MARKET')['v'][:2] == ['9', '9']
        e = dp(day=D, coin='ETH', m='C4:S11')                    # a BTC-scope code on another coin's page: the BTC heading
        ie = {x['id']: x for x in e['names']}
        assert ie['C4:S11']['group'] == 'BTC:pct', ie['C4:S11']
        assert ser(e, 'C4:S11')['v'][:2] == ['50', '50']
    T.append(('T5 MARKET row and the BTC heading', t5))

    def t6():                                                  # a ROWS code: the fires
        p = dp(day=D, coin='BTC')
        fl = p['fires']['v']
        fid = 'BTC_%d' % (FIRE_AT // US)
        assert [f['fid'] for f in fl] == [fid] and fl[0]['coin'] == 'BTC' and fl[0]['files'] == ['Y3'] and fl[0]['rows'] == 2, fl
        assert fl[0]['t_us'] == str(FIRE_AT), fl[0]
        q = dp(day=D, coin='BTC', part='fire', fid=fid)
        assert q['mode'] == 'L0B_FIRE' and q['fid'] == fid
        rows = q['rows']['v']                                   # dayone.js reads [producer, name, as_of, value, known_at, stale, reason, flags]
        assert rows == [['Y3', 'fire_flag', str(FIRE_AT), '1', str(FIRE_AT), '0', '', ''],
                        ['Y3', 'fire_side', str(FIRE_AT), '2', str(FIRE_AT), '0', '', '']], rows
        ids = {x['id'] for x in p['names']}
        assert 'Y3:S01' not in ids and 'Y3:S02' not in ids, sorted(ids)   # a ROWS code is a fire row, never a chart line, whatever its scope
    T.append(('T6 a ROWS code (fire)', t6))

    def t7():                                                  # PCT table and BAND (new values)
        p = dp(day=D, coin='BTC', m='A1:S01')
        F = ser(p, 'A1:S01')['fifths']
        assert F.get('band') is True and len(F['grades']) == 17280, (F.get('band'), len(F.get('grades') or []))
        assert F['grades'][:30] == list(range(25)) + [0, 1, 2, 3, 4], F['grades'][:30]
        assert F['window'] == 14 and F['pct']['c_50'] == 12.0 and F['pct']['c_0_1'] == 1.0, F.get('pct')
        assert '1 rows matched' in F['pct_from'], F['pct_from']                         # v2: the window-30 row is not counted
        E = ser(dp(day=D, coin='ETH', m='A1:S01'), 'A1:S01')['fifths']      # ETH: no band (-128) and its own PCT row
        assert set(E['grades']) == {None} and set(E['grade_why']) == {'NO_BAND'}, (set(E['grades']), set(E['grade_why']))
        assert E['pct']['c_50'] == 13.0, E.get('pct')
        q = dp(day=D, coin='BTC', m='C1:S01')
        G = ser(q, 'C1:S01')['fifths']
        assert word_of(G) == 'NOT_BUILT', G
    T.append(('T7 a PCT table and a BAND', t7))

    def t8():                                                  # the clock decode: rows written = rows shown
        p = dp(day=D, coin='BTC', m='A1:S01,C1:S01,E1:S02,E1:S03')
        d0 = d0us(D)
        a = ser(p, 'A1:S01')
        assert len(a['v']) == 17280 and a['as_of_us'][:3] == [str(d0), str(d0 + 5 * US), str(d0 + 10 * US)]
        assert a['v'] == [fmt(A1_BTC(k)) for k in range(17280)]
        assert a['draw'] == 'line' and a['clock']['ruled'] == 'STEP_5S' and a['n_grid'] == 1440 and a['n_event'] == 17280 - 1440
        c = ser(p, 'C1:S01')
        assert c['v'][100] == '' and c['empty_reason'][100] == 'NO_TRADE' and c['stale'][100] == '0', (c['v'][100], c['empty_reason'][100])
        assert c['v'][200] == '5.5' and c['stale'][200] == '1' and c['empty_reason'][200] == '', (c['v'][200], c['stale'][200], c['empty_reason'][200])
        assert c['v'][300] == '' and c['empty_reason'][300] == 'NO_TRADE' and c['stale'][300] == '1', (c['empty_reason'][300], c['stale'][300])
        assert c['v'][3] == '1.5' and len(c['v']) == 1440
        w = ser(p, 'E1:S02')
        assert w['draw'] == 'tags' and w['v'][0] == 'LONGS_PAY' and w['v'][60] == 'SHORTS_PAY'
        e = ser(p, 'E1:S03')
        assert e['as_of_us'] == [str(d0 + 5 * US), str(d0 + 8 * 3600 * US + 17 * US), str(d0 + 16 * 3600 * US + 17 * US)], e['as_of_us']
        assert e['v'] == ['0.0001', '0.0002', '-0.0003'] and e['n_grid'] == 0 and e['n_event'] == 3
        from lab3 import asof as AS
        assert e['unknown'] == {AS.NO_ROW: 1}, e.get('unknown')     # 00:00:00 knows no row yet (lab3's own word)
        for s in (a, c, w, e):
            for k in SERIES_KEYS:
                assert k in s, '%s lacks %s' % (s['id'], k)
            n = len(s['v'])
            assert all(len(s[k]) == n for k in ('as_of_us', 'known_at_us', 'stale', 'empty_reason', 'flags'))
    T.append(('T8 the clock decode: rows written = rows shown', t8))

    def t9():                                                  # a PRICE-only day is offered and drawn from PRICE
        p = dp(day=D, coin='BTC')
        assert str(D_PRICE) in [d['day'] for d in p['days']['v']]
        q = dp(day=D_PRICE, coin='BTC')
        assert q.get('card') is None, q.get('card')
        pr = q['price']
        assert pr['roles']['close'] == 'PRICE:px', pr['roles']
        close = [s for s in pr['series'] if s['id'] == 'PRICE:px'][0]
        assert close['v'][:3] == ['200', '201', '202'] and close['as_of_us'][0] == str(d0us(D_PRICE) + 3 * US), close['v'][:3]
        assert q['names'] == [] and q['coins']['v'] == ['BTC'], (q['names'][:2], q['coins'])
    T.append(('T9 a day with only PRICE is offered', t9))

    def t10():                                                 # today's keys kept
        p = dp(day=D, coin='BTC', m='A1:S01')
        miss = [k for k in OLD_KEYS if k not in p]
        assert not miss, 'payload lacks %s' % miss
        assert p['mode'] == 'L0B' and p['source'] == 'lab_days'
        q = dp(day=D, coin='BTC', part='series', m='C1:S01')
        assert q['mode'] == 'L0B_SERIES' and [s['id'] for s in q['series']] == ['C1:S01']
        json.dumps(p)                                          # the server sends it as JSON
    T.append(('T10 today\'s payload keys kept, plus source', t10))

    def t11():                                                 # purpose check: a day research refuses is offered
        from lab3 import days as DY
        assert DY.research_refusal(D_PRICE), 'the planted day must be one research refuses'
        days = [d['day'] for d in dp(day=D, coin='BTC')['days']['v']]
        assert str(D_PRICE) in days and days == sorted(days)
    T.append(('T11 every produced day up to today (purpose check)', t11))

    def t12():                                                 # THE PRICE from C13
        p = dp(day=D, coin='BTC')
        pr = p['price']
        assert pr['roles'] == {'close': 'C13:S01', 'high': 'C13:S02', 'low': 'C13:S03', 'mid': 'C13:S05'}, pr.get('roles')
        cl = [s for s in pr['series'] if s['id'] == 'C13:S01'][0]
        assert cl['v'][:3] == [fmt(C13_BTC(k)) for k in range(3)] and p['price_spec']['v']['producer'] == 'C13'
        e = dp(day=D, coin='ETH')['price']
        hi = [s for s in e['series'] if s['id'] == 'C13:S02'][0]
        assert word_of(hi.get('card')) == 'NO_ROWS' and 'v' not in hi, hi      # the part holds the code, ETH has no row of it that day
    T.append(('T12 THE PRICE from C13', t12))

    def t13():                                                 # a folder with no part is never offered; asking it is named
        p = dp(day=D_TMP, coin='BTC')
        assert str(D_TMP) not in [d['day'] for d in p['days']['v']]
        assert word_of(p.get('card')) == 'NOT_YET' and str(D_TMP) in p['card']['why'], p.get('card')
    T.append(('T13 a day without a part is never offered', t13))

    def t14():                                                 # nothing opened outside the planted root and catalog, nothing written
        # LAB4 13:00:12Z item 1: the audit hook's 'open' event sees builtins.open, io.open AND os.open (the spy alone missed os.open).
        # Not seen: pyarrow's own C++ file reads (lab3 reads every block through python's open, so those reads are seen).
        seen = AUDIT['seen']; del seen[:]
        A['forget']()                                          # nothing kept from the tests before: this answer reads lab_days afresh
        AUDIT['on'] = True
        try:
            dp(day=D, coin='ETH', m='A1:S01,LAB:CHOP_LONG,A2:S01@MARKET')
        finally:
            AUDIT['on'] = False
        import site
        ok = tuple(os.path.realpath(x) for x in [root, SCRATCH, LAB_CODE, UI_DIR, sys.prefix, sys.base_prefix, sys.exec_prefix]
                   + site.getsitepackages() + [site.getusersitepackages()])
        assert seen, 'the audit hook saw no open at all: the check is blind'
        bad = [f for f, m, fl in seen if not os.path.realpath(f).startswith(ok)]
        wr = [f for f, m, fl in seen if (isinstance(m, str) and any(c in m for c in 'wax+'))
              or (fl or 0) & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC)]
        assert not bad and not wr, (bad[:5], wr[:5])
    T.append(('T14 reads only lab_days and the catalog, writes nothing', t14))

    def t15():                                                 # the opening picks: the old picks by their new codes, a unit's first n where none
        p = dp(day=D, coin='BTC')
        assert p['defaults'] == ['A1:S01', 'C1:S01'], p['defaults']
        assert p['pick_from'].startswith('RIDER 2') and [s['id'] for s in p['series']] == ['A1:S01', 'C1:S01']
        assert p['default_spec']['v'] == {'groups': ['LIQ_USD', 'BPS'], 'n': 2}, p['default_spec']
        q = dp(day=D, coin='BTC', m='')                          # '-' or nothing on the address: nothing picked, as asked
        assert q['selected'] == [] and q['pick_from'] == 'the address (m=)'
    T.append(('T15 the opening picks (LAB1 12:12:14Z Q3)', t15))

    def t16():                                                 # a block changed after a first read is read again, and refused
        p = dp(day=D, coin='BTC', m='C1:S01.quotes_off')
        assert ser(p, 'C1:S01.quotes_off')['v'][:2] == ['0', '0.5']
        vf = os.path.join(root, 'day=%d' % D, 'BASE', 'C1.S01.quotes_off.v.lz4')
        data = bytearray(open(vf, 'rb').read()); data[-1] ^= 0xFF
        os.chmod(vf, 0o644)
        with open(vf, 'wb') as f:
            f.write(bytes(data))
        st = os.stat(vf); os.utime(vf, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000_000))
        q = dp(day=D, coin='BTC', m='C1:S01.quotes_off')
        assert word_of(ser(q, 'C1:S01.quotes_off').get('card')) == 'BLOCK_CHANGED', ser(q, 'C1:S01.quotes_off').get('card')
    T.append(('T16 a kept series is never served over a changed block', t16))

    def t17():                                                 # ONE display rule for a name (LAB1 12:56:01Z minor; the owner 7 Oct 16:10)
        p = dp(day=D, coin='BTC', m='A1:S01')
        shorts = {c[0]: c[1] for c in CODES}
        for x in p['names']:
            sh = shorts[x['p'] + '.' + x['name']]
            assert x['plain'] == sh.replace('_', ' ') and '_' not in x['plain'], (x['id'], x['plain'])
            assert sh in x['nsyn'].split(), (x['id'], x['nsyn'])          # the short itself stays searchable
    T.append(('T17 one display rule for a name: spaces, never _', t17))

    def t18():                                                 # v2: no pyarrow.compute anywhere in the module (the SLIP 13:27:40Z)
        import ast, u2_lab3day as L
        tree = ast.parse(open(L.__file__, encoding='utf-8').read())
        used = []
        for nd in ast.walk(tree):
            if isinstance(nd, ast.Import):
                used += [a.name for a in nd.names if a.name.startswith('pyarrow.compute')]
            elif isinstance(nd, ast.ImportFrom):
                used += ['from %s import %s' % (nd.module, a.name) for a in nd.names
                         if (nd.module or '').startswith('pyarrow.compute') or (nd.module == 'pyarrow' and a.name == 'compute')]
            elif isinstance(nd, ast.Attribute) and nd.attr == 'compute' and isinstance(nd.value, ast.Name) and nd.value.id in ('pa', 'pyarrow'):
                used.append('%s.compute (line %d)' % (nd.value.id, nd.lineno))
        calls = [nd for nd in ast.walk(tree) if isinstance(nd, ast.Call) and isinstance(nd.func, ast.Attribute)
                 and nd.func.attr == 'import_module' and nd.args and isinstance(nd.args[0], ast.Constant) and 'compute' in str(nd.args[0].value)]
        assert not used and not calls, 'pyarrow.compute is used: %s' % (used + ['import_module line %d' % c.lineno for c in calls])
    T.append(('T18 no pyarrow.compute in the module (it killed the server in a request thread)', t18))

    def t19():                                                 # v2: the answers asked in threads equal the main thread's
        import threading, json as J
        asks = [dict(day=D, coin='BTC', m='A1:S01,C13:S01'), dict(day=D, coin='ETH', m='A1:S01'), dict(day=D_PRICE, coin='BTC'),
                dict(day=D, coin='BTC', m='A1:S01,C13:S01')]
        A['forget'](); want = [J.dumps(dp(**q), sort_keys=True, default=str) for q in asks]
        strip = lambda x: J.dumps({k: v for k, v in J.loads(x).items() if k not in ('_ms', 'memory')}, sort_keys=True)   # timings
        want = [strip(x) for x in want]
        for size in (512 * 1024, 0):
            A['forget'](); got, errs = [None] * len(asks), []
            def run(i, q):
                try:
                    got[i] = strip(J.dumps(dp(**q), sort_keys=True, default=str))
                except BaseException as ex:                          # noqa: BLE001
                    errs.append('%s %s: %s' % (q, type(ex).__name__, ex))
            old = threading.stack_size(size)
            try:
                for i, q in enumerate(asks):                         # one by one, each in a new thread (the server's way)
                    t = threading.Thread(target=run, args=(i, q)); t.start(); t.join()
                assert not errs and got == want, ('one by one, stack %d' % size, errs, [g == w for g, w in zip(got, want)])
                A['forget'](); got[:] = [None] * len(asks)
                ts = [threading.Thread(target=run, args=(i, q)) for i, q in enumerate(asks)]
                [t.start() for t in ts]; [t.join() for t in ts]          # all at once
                assert not errs and got == want, ('at once, stack %d' % size, errs, [g == w for g, w in zip(got, want)])
            finally:
                threading.stack_size(old)
    T.append(('T19 answers asked in threads (512 KB and default stacks, one by one and at once) equal the main thread\'s', t19))

    def t20():                                                 # v2: Arrow's memory from the system allocator (J36373 D: the fix proven)
        import pyarrow as pa
        p = dp(day=D, coin='BTC', m='A1:S01')
        assert pa.default_memory_pool().backend_name == 'system', pa.default_memory_pool().backend_name
        assert p['memory']['v']['arrow_pool'] == 'system', p['memory']
    T.append(('T20 Arrow memory from the system allocator, said on the page', t20))
    return T


def main():
    import tempfile
    os.makedirs(SCRATCH, exist_ok=True)
    work = tempfile.mkdtemp(prefix='t_u2_lab3day_', dir=SCRATCH)
    root = os.path.join(work, 'lab_days'); metrics = os.path.join(work, 'METRICS_PLANT.tsv'); old = os.path.join(work, 'OLD_PLANT.tsv')
    os.environ['LAB3_METRICS'] = metrics; os.environ['LAB3_OLD_TO_NEW'] = old
    picks = os.path.join(work, 'PICKS_PLANT.tsv')               # LIQ_USD: A1.S01 held, A1.S02 not; BPS: no candidate held -> unit bps
    with open(picks, 'w') as f:
        f.write('# planted opening picks\nkind\tgroup\trank\told_id\tcode\tunit\tshort\n'
                'PICK\tLIQ_USD\t1\tA1:S02\tA1.S02\tusd\tef_liq_short_5s\nPICK\tLIQ_USD\t2\tA1:S01\tA1.S01\tusd\tef_liq_long_5s\n'
                'FALLBACK\tLIQ_USD\t-\t-\t-\tusd\t-\nPICK\tBPS\t1\tC9:S99\tC9.S99\tbps\t-\nFALLBACK\tBPS\t-\t-\t-\tbps\t-\n'
                'N\t-\t-\t-\t-\t-\t2\n')
    os.environ['U2_DAYTAB_PICKS'] = picks
    plant(root, metrics, old)
    from lab3 import catalog as C
    cat = C.Catalog(metrics, old)
    try:
        A = adapter()
    except Exception:
        traceback.print_exc()
        print('TESTS 0 of %d PASS: no module u2_lab3day (tests first)' % len(tests(None, root, cat)))
        return 1
    res = []
    for name, fn in tests(A, root, cat):
        try:
            fn(); res.append((name, 'PASS', ''))
        except Exception as ex:
            res.append((name, 'FAIL', '%s: %s' % (type(ex).__name__, str(ex)[:300])))
        print('%s %s %s' % (res[-1][1], name, res[-1][2]), flush=True)
    n = sum(1 for r in res if r[1] == 'PASS')
    print('TESTS %d of %d PASS (planted root %s)' % (n, len(res), root), flush=True)
    return 0 if n == len(res) else 1


if __name__ == '__main__':
    sys.exit(main())
