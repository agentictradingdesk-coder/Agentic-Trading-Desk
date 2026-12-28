#!/usr/bin/env python3
"""tests of intel_day V3 (QUANT 2026-10-28). Small, planted, seconds; expected answers worked by hand. A fake source with the frozen
interface of the real one (coins, read, band), day aware, 24 steps a day (one per hour). Run: python3 -B tests/test_intel_day_v3.py"""
import copy, datetime, json, os, sys, tempfile, types
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE)
sys.path.insert(0, HOME)
try:
    import pct_rule_v2  # noqa: F401  the real band words (Mac)
except ImportError:      # cloud dry run only: a stub with the two words these tests use; the Mac run uses the real module
    st = types.ModuleType('pct_rule_v2'); st.__file__ = '<stub>'
    st.label = lambda p: {23: '99 to 99.9%', 12: '50 to 55%', 2: '0.1 to 1%'}[abs(int(p))] + (', minus' if p < 0 else '')
    sys.modules['pct_rule_v2'] = st
import intel_day_v3 as T  # noqa: E402

RES = []


def check(name, ok, detail=''):
    RES.append(bool(ok)); print('%s %s %s' % ('PASS' if ok else 'FAIL', name, '' if ok else detail))


NAN = float('nan')
S = json.load(open(os.path.join(HOME, 'settings', 'intel_day_v3.json')))
S['readings'] = {k: v for k, v in S['readings'].items()}
CODES = {n: r['code'] for n, r in S['readings'].items()}
# R24: the A6 ladder left the real settings (the owner's ruling); its code still exists, so its tests run on S_LAD = S plus R23's ladder rows
LAD = json.load(open(os.path.join(HERE, 'ladder_r23_settings.json')))
S_LAD = copy.deepcopy(S); S_LAD['readings'].update(LAD['readings']); S_LAD['v3']['hour_readings'].update(LAD['hour_readings'])
S_LAD['v3']['ladder'] = LAD['ladder']; S_LAD['v3']['dropped_families'] = []
DAY = 20261026


def flat(x):
    return [float(x)] * 24


def ramp(a, b):
    return list(np.linspace(a, b, 24))


class Fake:
    def __init__(self):
        self.data = {}; self.bands = {}; self._coins = ['BTC', 'ETH', 'SOL']; self.missing = set(); self.reads = []

    def coins(self, day):
        return list(self._coins)

    def read(self, code, day, coins):
        self.reads.append((code, int(day)))
        if (code, int(day)) in self.missing or code in self.missing or int(day) not in self.data:
            raise T.MISSING('%s %s not built' % (code, day))
        d = self.data[int(day)].get(code, {})
        return np.array([d.get(c, [NAN] * 24) for c in coins], float)

    def band(self, code, day, coins):
        b = self.bands.get(code)
        if b is None:
            raise T.MISSING('no band')
        return np.array([b.get(c, [127] * 24) for c in coins], np.int8)


def fake():
    f = Fake()
    today = {
        'C13.S01': {'BTC': ramp(100, 102), 'ETH': ramp(50, 45), 'SOL': ramp(10, 10.02)},   # +2%, -10%, +0.2% (flat)
        'C4.S03': {'BTC': flat(3), 'ETH': flat(5), 'SOL': flat(2)},
        'X1.POSX.S01': {'BTC': flat(1.25e-5), 'ETH': flat(5e-5), 'SOL': flat(-1e-5)},
        'X1.POSX.S02': {'BTC': flat(1e-5), 'ETH': flat(4e-5)},
        'X1.POSX.S03': {'BTC': flat(0.5)},
        'E2.S01': {'BTC': ramp(1000, 1050), 'ETH': ramp(2000, 1800), 'SOL': ramp(300, 303)},  # +5%, -10%, +1%
        'X1.COST.S04': {'BTC': flat(0.01), 'ETH': flat(1), 'SOL': flat(8)},
        'B3.S01': {'BTC': flat(10), 'ETH': flat(30), 'SOL': flat(1)},                       # sums 240, 720, 24
        'C11.S01': {'BTC': flat(1.0), 'ETH': flat(-3.0), 'SOL': flat(0)},
        'C11.S02': {'BTC': flat(3.0), 'ETH': flat(1.0), 'SOL': flat(0)},
        'A1.S03': {'BTC': [0] * 23 + [5e6], 'ETH': [1e6] + [0] * 23, 'SOL': [0] * 24},
        'A1.S04': {'BTC': [0] * 24, 'ETH': [2e6] + [0] * 23, 'SOL': [0] * 24},
    }
    f.data[DAY] = today
    # 14 previous days: B3.S01 day sums BTC 240 (ratio 1), ETH 360 (ratio 2), SOL only 3 days (< 5 -> no ratio)
    for k, dd in enumerate(range(20261012, 20261026)):
        f.data[dd] = {'B3.S01': {'BTC': flat(10), 'ETH': flat(15), 'SOL': flat(1) if k >= 11 else [NAN] * 24}}
    f.bands = {'C4.S03': {'BTC': [12] * 24, 'ETH': [23] * 24, 'SOL': [2] * 24},
               'X1.POSX.S01': {'BTC': [12] * 24, 'ETH': [12] * 24, 'SOL': [12] * 24},
               'X1.COST.S04': {'BTC': [23] * 24, 'ETH': [12] * 24, 'SOL': [23] * 24}}
    return f


NEWS = [
    {'coin': 'BTC', 'level': 'P3', 'source': 'a', 'trust': 'A', 'title': 'b3', 'url': 'u1', 'known_at_utc': 5, 'n_sources': 1},
    {'coin': 'BTC', 'level': 'P2', 'source': 'a', 'trust': 'B', 'title': 'b2 old', 'url': 'u2', 'known_at_utc': 1, 'n_sources': 1},
    {'coin': 'BTC', 'level': 'P2', 'source': 'a', 'trust': 'B', 'title': 'b2 new', 'url': 'u3', 'known_at_utc': 9, 'n_sources': 1},
    {'coin': 'BTC', 'level': 'P2', 'source': 'a', 'trust': 'A', 'title': 'b2 trusted', 'url': 'u4', 'known_at_utc': 2, 'n_sources': 1},
    {'coin': 'BTC', 'level': 'P2', 'source': 'a', 'trust': 'B', 'title': 'b2 many', 'url': 'u5', 'known_at_utc': 1, 'n_sources': 3},
    {'coin': 'BTC', 'level': 'P2', 'source': 'b', 'trust': 'B', 'title': 'dup', 'url': 'u3', 'known_at_utc': 8, 'n_sources': 1},
    {'coin': 'BTC', 'level': 'P1', 'source': 'a', 'trust': 'B', 'title': 'Fed &#8211; cut', 'url': 'u6', 'known_at_utc': 3, 'n_sources': 1},
    {'coin': 'BTC', 'level': 'P1', 'source': 'kraken_status', 'trust': 'A', 'title': 'BTC funding delays', 'url': 'u11', 'known_at_utc': 7, 'n_sources': 1},
    {'coin': 'ETH', 'level': 'P3', 'source': 'fedreg', 'trust': 'A', 'title': 'airspace', 'url': 'u7', 'known_at_utc': 3, 'n_sources': 1},
    {'coin': 'ETH', 'level': 'P4', 'source': 'a', 'trust': 'A', 'title': 'below levels', 'url': 'u8', 'known_at_utc': 3, 'n_sources': 1},
    {'coin': 'MARKET', 'level': 'P3', 'source': 'binance_futures', 'trust': 'A', 'title': 'XUSDT listed', 'url': 'u9',
     'known_at_utc': 3, 'n_sources': 1},
    {'coin': 'MARKET', 'level': 'P3', 'source': 'reuters_proxy', 'trust': 'B', 'title': 'Oil falls', 'url': 'u10',
     'known_at_utc': 3, 'n_sources': 1},
]
NEWS_P = [r for r in NEWS if r['source'] != 'kraken_status']   # pick_news alone (no notice split)
END = T.day_end_us(DAY)
H = 3600 * 10 ** 6
CAL = {'macro': [{'name': 'FOMC', 'time_utc': END + 42 * H, 'impact': 'P1'}, {'name': 'past', 'time_utc': END - H, 'impact': 'P1'}],
       'crypto': [{'name': 'Expiry', 'time_utc': END + 2 * H, 'impact': 'P2'}, {'name': 'far', 'time_utc': END + 8 * 24 * H, 'impact': 'P2'}]}


def test_pure():
    a = np.array([1, 2, NAN, NAN] + [5] * 44, float)
    hc = T.hour_closes(a)
    check('P1 hour close = last present of the hour (hour 0: 2), hour of NaN only -> None', hc[0] == 2 and hc[1] is None and hc[2] == 5, hc[:3])
    try:
        T.hour_closes(np.zeros(25)); ok = False
    except T.Refused:
        ok = True
    check('P1 steps not splitting into 24 hours refused', ok)
    Q = S['v3']['quadrant']; W = Q['words']
    check('P2 up + OI up = NEW_LONGS', T.quadrant(0.02, 0.05, Q) == W['UP_OI_UP'] == 'NEW_LONGS')
    check('P2 up + OI down = SHORT_COVERING', T.quadrant(0.02, -0.05, Q) == 'SHORT_COVERING')
    check('P2 down + OI up = NEW_SHORTS', T.quadrant(-0.02, 0.05, Q) == 'NEW_SHORTS')
    check('P2 down + OI down = LONG_UNWIND', T.quadrant(-0.02, -0.05, Q) == 'LONG_UNWIND')
    check('P2 price inside its dead band (0.4% < 0.5%) = NO_CLEAR_DRIVER', T.quadrant(0.004, 0.05, Q) == 'NO_CLEAR_DRIVER')
    check('P2 OI inside its dead band (0.9% < 1%) = NO_CLEAR_DRIVER', T.quadrant(0.05, -0.009, Q) == 'NO_CLEAR_DRIVER')
    check('P2 missing input -> None', T.quadrant(None, 0.05, Q) is None and T.quadrant(0.05, None, Q) is None)
    F = S['v3']['funding']
    check('P3 base 1.25e-5 = BASE, +-2.5e-6 edge still BASE', T.fund_state(1.25e-5, F) == 'BASE' and T.fund_state(1.49e-5, F) == 'BASE')
    check('P3 5e-5 = LONGS_PAY_MORE, -1e-5 = BELOW_BASE, None -> None', T.fund_state(5e-5, F) == 'LONGS_PAY_MORE'
          and T.fund_state(-1e-5, F) == 'BELOW_BASE' and T.fund_state(None, F) is None)
    check('P4 activity 30 / median(10,20,30,40,50)=30 -> 1.0', T.activity_ratio(30, [10, 20, 30, 40, 50], 5) == 1.0)
    check('P4 activity even median (10,20,30,40,50,60 -> 35)', abs(T.activity_ratio(70, [10, 20, 30, 40, 50, 60], 5) - 2.0) < 1e-12)
    check('P4 fewer than min days (zeros and None not counted) -> None', T.activity_ratio(5, [0, None, 10, 20, 30, 40], 5) is None)
    check('P4 a median, not a mean: 10 / median(1,1,1,1,100) = 10', T.activity_ratio(10, [1, 1, 1, 1, 100], 5) == 10.0)
    check('P4 today None -> None', T.activity_ratio(None, [1] * 9, 5) is None)
    check('P5 range: 1% under the high, 3% over the low -> 0.75', T.range_pos(1.0, 3.0) == 0.75)
    check('P5 range: sign of C11 ignored (-3, 1 -> 0.25)', T.range_pos(-3.0, 1.0) == 0.25)
    check('P5 range: zero width -> None; missing -> None', T.range_pos(0, 0) is None and T.range_pos(None, 1) is None)
    N = S['v3']['news']
    p = T.pick_news(NEWS_P, 'BTC', N)
    titles = [i['title'] for i in p['items']]
    check('P6 order: level, then trust A first, then more sources, then newest', titles[:5] == ['Fed – cut', 'b2 trusted', 'b2 many',
          'b2 new', 'b2 old'], titles)
    check('P6 the same url kept once (count 6 not 7)', p['count'] == 6, p['count'])
    check('P6 title unescaped (&#8211; -> en dash)', titles[0] == 'Fed – cut', titles[0])
    pe = T.pick_news(NEWS, 'ETH', N)
    check('P6 excluded source (fedreg) and levels outside the list (P4) left out', pe['count'] == 0, pe)
    N2 = dict(N, top=2)
    check('P6 top N cut, count keeps the full number', len(T.pick_news(NEWS_P, 'BTC', N2)['items']) == 2 and T.pick_news(NEWS_P, 'BTC', N2)['count'] == 6)
    MK = [dict(coin='MARKET', level='P3', source=src, trust=tr, title=t, url=t, known_at_utc=k, n_sources=n, stream=st)
          for src, tr, t, k, n, st in [('binance_futures', 'A', 'XUSDT listed', 9, 1, 'CRYPTO'), ('coindesk', 'B', 'BTC ETF flows', 3, 1, 'CRYPTO'),
                                       ('theblock', 'B', 'Fund buys', 2, 3, 'CRYPTO'), ('decrypt', 'A', 'Old A', 1, 1, 'CRYPTO'), ('bloomberg', 'B', 'Oil falls', 4, 1, 'TRADFI'),
                                       ('seekingalpha', 'B', 'ETF dividend', 8, 1, 'TRADFI'), ('reuters_proxy', 'B', 'Strikes', 5, 1, 'POLITICAL')]]
    pm = T.pick_news(NEWS + MK, None, N, panel=N['market_panel'])
    mt = [i['title'] for i in pm['items']]
    check('P6 crypto market panel: editorial CRYPTO items only, more sources first, trust not used, exchange notice left out', mt == ['Fund buys', 'BTC ETF flows', 'Old A'], mt)
    px = T.pick_news(NEWS + MK, None, N, panel=N['macro_panel'])
    xt = [i['title'] for i in px['items']]
    check('P6 macro panel: TRADFI + POLITICAL from the large sources, newest first, dividend notices left out', xt == ['Strikes', 'Oil falls'], xt)
    check('P7 band tails', T.band_tail('99 to 99.9%') == 'high' and T.band_tail('top 0.1%, minus') == 'high'
          and T.band_tail('1 to 5%') == 'low' and T.band_tail('50 to 55%') == 'normal' and T.band_tail(None) is None)
    check('P8 never "-0.0%"', T._pct(-0.00001) == '0.0%' and T._pct(0.0123) == '+1.2%')


def test_day():
    f = fake()
    b = T.build_day(f, DAY, S, NEWS, CAL)
    c = b['coins']; d = {k: c[k]['derived'] for k in c}
    check('D1 version and all V2 keys kept', b['version'] == 'intel_day_v3' and 'sentence' in b and c['BTC']['RET']['value'] is not None)
    check('D2 PRICE = last close 102', abs(c['BTC']['PRICE']['value'] - 102) < 1e-9, c['BTC']['PRICE'])
    check('D3 PRICE_H 24 hourly closes, last = 102', len(c['BTC']['PRICE_H']['value']) == 24 and abs(c['BTC']['PRICE_H']['value'][-1] - 102) < 1e-9)
    check('D4 VS_BTC: ETH -10% - BTC +2% = -12%; BTC None', abs(d['ETH']['VS_BTC'] + 0.12) < 1e-9 and d['BTC']['VS_BTC'] is None, d['ETH'])
    check('D5 OI_USD BTC = 1050 x 102', abs(d['BTC']['OI_USD'] - 1050 * 102) < 1e-6, d['BTC']['OI_USD'])
    check('D6 quadrants: BTC new longs, ETH long unwind, SOL no clear driver (price +0.2%)',
          (d['BTC']['QUADRANT'], d['ETH']['QUADRANT'], d['SOL']['QUADRANT']) == ('NEW_LONGS', 'LONG_UNWIND', 'NO_CLEAR_DRIVER'),
          [d[k]['QUADRANT'] for k in d])
    check('D7 funding a year = per hour x 8760 (ETH 5e-5 -> 0.438; HL 4e-5 -> 0.3504)', abs(d['ETH']['FUND_ANN_BN'] - 0.438) < 1e-12
          and abs(d['ETH']['FUND_ANN_HL'] - 0.3504) < 1e-12, d['ETH'])
    check('D7 SOL no HL funding -> None', d['SOL']['FUND_ANN_HL'] is None)
    check('D8 funding states BASE / LONGS_PAY_MORE / BELOW_BASE', (d['BTC']['FUND_STATE'], d['ETH']['FUND_STATE'], d['SOL']['FUND_STATE'])
          == ('BASE', 'LONGS_PAY_MORE', 'BELOW_BASE'))
    check('D9 activity BTC 240/240 = 1.0, ETH 720/360 = 2.0, SOL 3 days only -> None',
          d['BTC']['ACTIVITY'] == 1.0 and d['ETH']['ACTIVITY'] == 2.0 and d['SOL']['ACTIVITY'] is None, [d[k]['ACTIVITY'] for k in d])
    check('D9 the 14 previous days were read from the lab', b['activity_days_used'] == list(range(20261012, 20261026)), b['activity_days_used'])
    check('D10 cost flag by level: BTC 0.01 OK, SOL 8 HIGH (> 5 bp)', d['BTC']['COST_FLAG'] == 'OK' and d['SOL']['COST_FLAG'] == 'HIGH')
    ub = [u['reading'] for u in d['BTC']['UNUSUAL']]; us = [u['reading'] for u in d['SOL']['UNUSUAL']]
    check('D11 unusual: BTC cost in its top band but OK level -> not listed; SOL cost HIGH and top band -> listed; SOL VOL low',
          'COST' not in ub and 'COST' in us and 'VOL' in us, (ub, us))
    check('D12 range BTC 0.75, SOL zero width None', d['BTC']['RANGE_POS'] == 0.75 and d['SOL']['RANGE_POS'] is None)
    check('D13 PATH vs first close: BTC last = 102/100 - 1', abs(d['BTC']['PATH'][-1] - 0.02) < 1e-9 and d['BTC']['PATH'][0] == 0.0)
    m = b['market']
    check('D14 TOP_UP BTC first, TOP_DOWN ETH first', m['TOP_UP'][0] == 'BTC' and m['TOP_DOWN'][0] == 'ETH', (m['TOP_UP'], m['TOP_DOWN']))
    check('D15 LEVERAGE_BUILDING only new longs/new shorts (BTC)', m['LEVERAGE_BUILDING'] == ['BTC'], m['LEVERAGE_BUILDING'])
    check('D16 MOST_LIQUIDATED ETH (3M) then BTC (5M?) -> BTC 5M first', m['MOST_LIQUIDATED'] == ['BTC', 'ETH'], m['MOST_LIQUIDATED'])
    check('D17 QUADRANT_COUNTS', m['QUADRANT_COUNTS'] == {'LONG_UNWIND': 1, 'NEW_LONGS': 1, 'NO_CLEAR_DRIVER': 1}, m['QUADRANT_COUNTS'])
    check('D18 LIQ_TOP_H: hour 0 ETH 3M, hour 23 BTC 5M, hour 5 empty', m['LIQ_TOP_H'][0] == [{'coin': 'ETH', 'usd': 3e6}]
          and m['LIQ_TOP_H'][23] == [{'coin': 'BTC', 'usd': 5e6}] and m['LIQ_TOP_H'][5] == [], (m['LIQ_TOP_H'][0], m['LIQ_TOP_H'][23]))
    check('D19 PATH_MEDIAN last = median(+2%, -10%, +0.2%) = +0.2%', abs(m['PATH_MEDIAN'][-1] - 0.002) < 1e-9, m['PATH_MEDIAN'][-1])
    check('D20 VOL_HIGH 1 (ETH), VOL_LOW 1 (SOL)', m['VOL_HIGH_COINS'] == 1 and m['VOL_LOW_COINS'] == 1)
    cal = [e['name'] for e in b['calendar']]
    check('D21 calendar: after the day end, within 7 days, soonest first', cal == ['Expiry', 'FOMC'], cal)
    check('D22 market verdict in words with the next event', b['verdict'].startswith('Down day') or b['verdict'].startswith('Up day')
          or b['verdict'].startswith('Flat day'), b['verdict'])
    check('D22 market verdict: next event named with its UTC time', 'next: Expiry, 27 Oct 02:00 UTC' in b['verdict'], b['verdict'])
    check('D23 coin verdict ETH', c['ETH']['verdict'].startswith('ETH -10.0%, -12.0% vs BTC, long unwind, funding at the close longs pay more (+43.8% a year)'),
          c['ETH']['verdict'])
    check('D23 coin verdict ETH activity 2.0x and volatility high', 'trading 2.0x its usual' in c['ETH']['verdict']
          and 'volatility high' in c['ETH']['verdict'], c['ETH']['verdict'])
    check('D26 exchange notice kept apart: not in news, in notices', 'BTC funding delays' not in [i['title'] for i in c['BTC']['news']['items']]
          and c['BTC']['notices']['count'] == 1 and c['BTC']['notices']['items'][0]['title'] == 'BTC funding delays', c['BTC']['notices'])
    check('D27 volatility words: one side only says it once', 'volatility high on 1 coins, low on 1' in b['verdict'], b['verdict'])
    bb = copy.deepcopy(b); bb['market']['VOL_HIGH_COINS'] = 0
    check('D27 no "high on 0 coins"', 'high on 0' not in T.verdict_market(bb, S['v3']) and 'volatility low on 1 coins' in T.verdict_market(bb, S['v3']))
    bb['market']['VOL_LOW_COINS'] = 0
    check('D27 both zero -> normal', 'volatility normal on every coin' in T.verdict_market(bb, S['v3']))
    check('D24 coin news attached', c['BTC']['news']['count'] == 6 and c['SOL']['news']['count'] == 0)
    check('D25 the V2 base is not changed by enrich (deep copy)', 'derived' not in T.V2.build_day(fake(), DAY, copy.deepcopy(S))['coins']['BTC'])


def test_missing_and_locked():
    f = fake(); f.missing = {'X1.POSX.S02', ('B3.S01', 20261020)}
    b = T.build_day(f, DAY, S, NEWS, CAL)
    check('M1 HL funding part missing -> FUND_ANN_HL None everywhere, status PARTIAL',
          all(b['coins'][c]['derived']['FUND_ANN_HL'] is None for c in b['coins']) and b['status'] == 'PARTIAL')
    check('M2 a previous day not built is skipped (13 days used)', len(b['activity_days_used']) == 13 and 20261020 not in b['activity_days_used'])
    f = fake()
    try:
        T.build_day(f, 20260415, S, NEWS, CAL); ok = False
    except T.Refused as e:
        ok = 'LOCKED' in str(e)
    check('M3 a day in Mar-May 2026 refused whole', ok)
    f = fake(); f.data[20260601] = f.data.pop(DAY)
    for dd in range(20260518, 20260601):
        f.data[dd] = {'B3.S01': {'BTC': flat(1)}}
    T.build_day(f, 20260601, S, NEWS, CAL)
    locked_reads = [r for r in f.reads if 20260301 <= r[1] <= 20260531]
    check('M4 history never reads a locked day (May 18-31 not read)', locked_reads == [], locked_reads[:3])
    f = fake(); f.data[DAY]['C13.S01']['SOL'] = [NAN] * 24
    b = T.build_day(f, DAY, S, NEWS, CAL)
    s = b['coins']['SOL']
    check('M5 a coin with no price: PRICE_H reason NO_VALUE, PATH None, verdict says so', s['PRICE_H']['reason'] == 'NO_VALUE'
          and s['derived']['PATH'] is None and 'no price reading' in s['verdict'], s['verdict'])


def test_run():
    with tempfile.TemporaryDirectory() as t:
        r = T.run_day(fake(), DAY, S, t, NEWS, CAL, settings_sha16='x')
        p = os.path.join(t, 'day=%d' % DAY, 'INTEL_%d.json' % DAY)
        txt = open(p).read()
        check('R1 file written, receipt version v3, no NaN in the JSON', r['version'] == 'intel_day_v3' and 'NaN' not in txt
              and json.loads(txt)['version'] == 'intel_day_v3')
        try:
            T.run_day(fake(), DAY, S, t, NEWS, CAL); ok = False
        except T.Refused:
            ok = True
        check('R2 a committed day is not rewritten without --rebuild', ok)
        T.run_day(fake(), DAY, S, t, NEWS, CAL, rebuild=True)
        check('R3 --rebuild moves the old day aside, never deletes', any('.aside_' in x for x in os.listdir(t)))
    with tempfile.TemporaryDirectory() as t:
        prev_day = int((datetime.date(2026, 10, 26) - datetime.timedelta(days=1)).strftime('%Y%m%d'))
        r0 = T.run_day(fake(), prev_day, S, t, NEWS, CAL)
        b0 = json.load(open(os.path.join(t, 'day=%d' % prev_day, 'INTEL_%d.json' % prev_day)))
        check('R4 first day: no previous file -> CHANGES null with its reason', b0['market']['CHANGES'] is None and b0['market']['CHANGES_REASON'] == 'NO_PREVIOUS_DAY'
              and r0['extra_inputs']['prev_intel_sha16'] is None)
        r1 = T.run_day(fake(), DAY, S, t, NEWS, CAL)
        b1 = json.load(open(os.path.join(t, 'day=%d' % DAY, 'INTEL_%d.json' % DAY)))
        raw0 = open(os.path.join(t, 'day=%d' % prev_day, 'INTEL_%d.json' % prev_day), 'rb').read()
        check('R5 next day reads it: CHANGES a list, the receipt names the previous file sha16', isinstance(b1['market']['CHANGES'], list)
              and r1['extra_inputs']['prev_intel_sha16'] == T._sha16(raw0), (b1['market'].get('CHANGES'), r1['extra_inputs']))
        check('R6 WATCH is a list on the market', isinstance(b1['market'].get('WATCH'), list))


def hl_fake():
    """24-step fake days are too short for 5 s / 60 s windows: HL window readings get 17280-step rows, plain HL readings 24 steps"""
    f = fake()
    n = 17280
    def rows(fill):
        return {c: fill(c) for c in ('BTC', 'ETH', 'SOL')}
    liq = np.zeros(n); liq[0] = 1e9; liq[1] = 100.0; liq[17279] = 50.0          # k = 0 is the window before midnight: left out
    op = np.full(n, 7.0)                                                         # 60 s windows every 5 s: 1439 whole minutes counted
    wh = np.full(n, np.nan); wh[12] = 5e6; wh[13] = 5e6                          # only k = 12 counts (k = 13 overlaps it)
    d = f.data[DAY]
    d['X1.HLLIQX.S01'] = rows(lambda c: liq); d['X1.HLLIQX.S02'] = rows(lambda c: np.zeros(n))
    d['X1.HLFLOWX.S01'] = rows(lambda c: np.zeros(n)); d['X1.HLFLOWX.S02'] = rows(lambda c: np.zeros(n))
    for k in ('S03', 'S04', 'S05'):
        d['X1.HLFLOWX.' + k] = rows(lambda c: np.zeros(n))
    d['X1.HLFLOWX.S06'] = {'BTC': wh, 'ETH': -wh, 'SOL': np.full(n, np.nan)}
    d['X1.HLFLOWX.S07'] = rows(lambda c: op); d['X1.HLFLOWX.S08'] = rows(lambda c: op * 3)
    d['X1.HLFLOWX.S09'] = rows(lambda c: np.zeros(n)); d['X1.HLFLOWX.S10'] = rows(lambda c: np.zeros(n))
    d['X1.HLPOSX.S03'] = {'BTC': flat(600), 'ETH': flat(100), 'SOL': flat(1)}
    d['X1.HLPOSX.S05'] = {'BTC': flat(70), 'ETH': flat(20), 'SOL': flat(50)}
    d['X1.HLPOSX.S06'] = {'BTC': flat(30), 'ETH': flat(80), 'SOL': flat(50)}
    d['X1.HLPOSX.S07'] = {'BTC': flat(0.4), 'ETH': flat(0.9), 'SOL': flat(0.5)}
    class F2(Fake):
        def read(self, code, day, coins):
            self.reads.append((code, int(day)))
            if code in self.missing:
                raise T.MISSING(code)
            if int(day) not in self.data:
                raise T.MISSING(code)
            dd = self.data[int(day)].get(code, {})
            w = 17280 if code.startswith(('X1.HLLIQX', 'X1.HLFLOWX')) else 24
            return np.array([dd.get(c, [NAN] * w) for c in coins], float)
    g = F2(); g.data, g.bands, g._coins = f.data, f.bands, f._coins
    return g


def test_hl():
    a = np.zeros(17280); a[0] = 1e9; a[1] = 100.0; a[17279] = 50.0
    check('H1 5 s windows: every point but k = 0 (the window before midnight)', T.window_sum(a, 5, 5) == 150.0, T.window_sum(a, 5, 5))
    check('H2 60 s windows every 5 s: 1439 whole minutes x 7, never 12 x', T.window_sum(np.full(17280, 7.0), 5, 60) == 7.0 * 1439)
    check('H3 all empty -> None, never 0', T.window_sum(np.full(17280, np.nan), 5, 60) is None)
    try:
        T.window_sum(np.zeros(10), 5, 7); ok = False
    except T.Refused:
        ok = True
    check('H4 a window not a whole number of steps is refused', ok)
    b = T.build_day(hl_fake(), DAY, S, NEWS, CAL)
    c = b['coins']; m = b['market']
    check('H5 coin cells: liquidations 150, opened long 7 x 1439, opened short 21 x 1439', c['BTC']['HL_LIQ_LONG']['value'] == 150.0
          and c['BTC']['HL_OPEN_LONG']['value'] == 7.0 * 1439 and c['BTC']['HL_OPEN_SHORT']['value'] == 21.0 * 1439, c['BTC']['HL_OPEN_LONG'])
    check('H6 whale net: only the k = 12 window counts (5M, not 10M)', c['BTC']['HL_WHALE_NET']['value'] == 5e6 and c['ETH']['HL_WHALE_NET']['value'] == -5e6
          and c['SOL']['HL_WHALE_NET']['reason'] == 'NO_VALUE', (c['BTC']['HL_WHALE_NET'], c['SOL']['HL_WHALE_NET']))
    d = c['BTC']['derived']
    check('H7 accounts long share 70/(70+30) = 0.7; no OI long share (long = short on a perp)', abs(d['HL_ACCTS_LONG_SHARE'] - 0.7) < 1e-12
          and 'HL_OI_LONG_SHARE' not in d and c['BTC']['HL_OI_USD']['value'] == 600 and b['market']['HL_OI_USD']['value'] == 701, d)
    check('H8 net opened = long - short = -14 x 1439; whales vs crowd 0.4 - 0.7 = -0.3', abs(d['HL_NET_OPENED'] + 14.0 * 1439) < 1e-6
          and abs(d['HL_WHALES_VS_CROWD'] + 0.3) < 1e-12, d)
    check('H9 market sums: liquidations 450 (3 coins), whale net 0 (5M - 5M)', m['HL_LIQ_LONG']['value'] == 450.0 and m['HL_WHALE_NET']['value'] == 0.0)
    check('H10 market median accounts long share (0.7, 0.2, 0.5) = 0.5', abs(m['HL_ACCTS_LONG_SHARE']['value'] - 0.5) < 1e-12)
    check('H11 crowd long BTC first, crowd short ETH first; whales long ETH first', m['HL_CROWD_LONG'][0] == 'BTC'
          and m['HL_CROWD_SHORT'][0] == 'ETH' and m['HL_WHALES_LONG'][0] == 'ETH', (m['HL_CROWD_LONG'], m['HL_WHALES_LONG']))
    check('H12 whales buying only net > 0 (BTC), selling only net < 0 (ETH)', m['HL_WHALES_BUYING'] == ['BTC'] and m['HL_WHALES_SELLING'] == ['ETH'],
          (m['HL_WHALES_BUYING'], m['HL_WHALES_SELLING']))
    check('H13 coin verdict names Hyperliquid positioning', 'on Hyperliquid 70% of accounts long, the 100 largest 40% long' in c['BTC']['verdict'], c['BTC']['verdict'])
    g = hl_fake(); g.missing = {'X1.HLFLOWX.S06'}
    b2 = T.build_day(g, DAY, S, NEWS, CAL)
    check('H14 an HL part not built: its cells Unavailable, listed in optional_missing, day stays COMPLETE, the rest kept',
          b2['coins']['BTC']['HL_WHALE_NET']['reason'] == 'UNAVAILABLE_PART_MISSING' and b2['status'] == 'COMPLETE'
          and b2['optional_missing'] == ['HL_WHALE_NET'] and b2['coins']['BTC']['HL_LIQ_LONG']['value'] == 150.0, (b2['status'], b2['optional_missing']))
    g = hl_fake(); g.missing = {'X1.HLPOSX.S05'}
    b3 = T.build_day(g, DAY, S, NEWS, CAL)
    check('H15 HL accounts part not built: accounts cells Unavailable, share None, day COMPLETE', b3['coins']['BTC']['HL_LONG_ACCTS']['reason'] == 'UNAVAILABLE_PART_MISSING'
          and b3['coins']['BTC']['derived']['HL_ACCTS_LONG_SHARE'] is None and b3['status'] == 'COMPLETE')
    g = hl_fake(); g.missing = {'C4.S03'}
    check('H16 a non-optional part missing still makes the day PARTIAL', T.build_day(g, DAY, S, NEWS, CAL)['status'] == 'PARTIAL')
    S2 = copy.deepcopy(S); S2['v3']['window_sums']['HL_WHALE_NET']['optional'] = False
    g = hl_fake(); g.missing = {'X1.HLFLOWX.S06'}
    b4 = T.build_day(g, DAY, S2, NEWS, CAL)
    check('H16b a NON-optional extra part missing makes the day PARTIAL and counts its cells', b4['status'] == 'PARTIAL'
          and b4['reasons'].get('UNAVAILABLE_PART_MISSING') == 3 and b4['optional_missing'] == [], (b4['status'], b4['reasons']))
    g = hl_fake(); g.data[DAY]['X1.HLPOSX.S07'] = {'BTC': [0.4] + [NAN] * 23}
    check('H17 an HL snapshot older than 60 min is STALE, never shown', T.build_day(g, DAY, S, NEWS, CAL)['coins']['BTC']['HL_TOP100_LONG']['reason'] == 'STALE')


def flow_fake():
    f = fake(); d = f.data[DAY]
    d['B1.S01'] = {'BTC': flat(10), 'ETH': flat(5), 'SOL': [NAN] * 24}
    d['B1.S02'] = {'BTC': flat(12), 'ETH': flat(1), 'SOL': [NAN] * 24}
    lad = {'A6.S01': 1, 'A6.S03': 2, 'A6.S05': 3, 'A6.S07': 525, 'A6.S09': 4, 'A6.S11': 5, 'A6.S13': 6, 'A6.S15': 7}
    for code, v in lad.items():
        d[code] = {'BTC': flat(v), 'ETH': flat(v * 10)}
    d['E3.S01'] = {'BTC': flat(-7), 'ETH': flat(3), 'SOL': flat(1)}
    d['X1.POSX.S05'] = {'BTC': flat(1e-6)}
    d['D3.S05'] = {'BTC': flat(0.5)}
    return f


def test_more():
    b = T.build_day(flow_fake(), DAY, S_LAD, NEWS, CAL)
    c = b['coins']; m = b['market']; d = c['BTC']['derived']
    check('M10 net taker BTC 240 - 288 = -48, share -48/528', d['NET_TAKER'] == -48 and abs(d['NET_TAKER_SHARE'] + 48 / 528) < 1e-12, d['NET_TAKER'])
    check('M11 hourly net -2 each hour, running total -2, -4 ... -48', d['NET_TAKER_H'][0] == -2 and d['CVD_H'][1] == -4 and d['CVD_H'][-1] == -48, d['CVD_H'][:3])
    check('M12 SOL no trades: net None, hourly None (never 0)', c['SOL']['derived']['NET_TAKER'] is None and c['SOL']['derived']['CVD_H'] is None)
    check('M13 market net = -48 + 96 = 48; market running total ends at 48', m['NET_TAKER']['value'] == 48 and m['CVD_H'][-1] == 48, m['NET_TAKER'])
    check('M14 takers buying ETH, selling BTC', m['TAKERS_BUYING'] == ['ETH'] and m['TAKERS_SELLING'] == ['BTC'], (m['TAKERS_BUYING'], m['TAKERS_SELLING']))
    L = d['LADDER']
    check('M15 ladder BTC down 1,2,3,525 up 4,5,6,7 at 1/2/3/5 %', L['down_usd'] == [1, 2, 3, 525] and L['up_usd'] == [4, 5, 6, 7] and L['pct'] == [1, 2, 3, 5], L)
    check('M16 ladder share of OI: 525 / OI_USD (1050 x 102)', abs(L['down_share_oi'][3] - 525 / (1050 * 102)) < 1e-15, L['down_share_oi'])
    check('M17 market ladder sums BTC + ETH (525 + 5250)', m['LADDER']['down_usd'][3] == 5775 and m['LADDER']['up_usd'][0] == 44, m['LADDER'])
    check('M18 most at risk down: ETH (52500 / OI_USD of ETH) before BTC', m['MOST_AT_RISK_DOWN'][0] == 'ETH', m['MOST_AT_RISK_DOWN'])
    check('M19 hourly ladder present (24 values per bucket)', d['LADDER_H'] and len(d['LADDER_H']['down'][3]) == 24 and d['LADDER_H']['down'][3][-1] == 525)
    check('M20 premium median of -7, 3, 1 = 1; high ETH first, low BTC first', m['PREMIUM']['value'] == 1 and m['PREMIUM_HIGH'][0] == 'ETH'
          and m['PREMIUM_LOW'][0] == 'BTC', m['PREMIUM'])
    check('M21 funding gap a year = 1e-6 x 8760', abs(d['FUND_GAP_ANN'] - 0.00876) < 1e-12, d['FUND_GAP_ANN'])
    check('M22 verdicts name the takers', 'takers net sellers $0k' in c['BTC']['verdict'] and 'takers bought' in b['verdict'], (c['BTC']['verdict'], b['verdict']))
    check('M23 money above 1B in B', T._usd(2.68e9) == '$2.68B' and T._usd(5e6) == '$5.0M')


def ctx_fake():
    f = flow_fake(); d = f.data[DAY]
    d['C13.S02'] = {'BTC': [x + 1 for x in ramp(100, 102)], 'ETH': [x + 1 for x in ramp(50, 45)]}
    d['C13.S03'] = {'BTC': [x - 2 for x in ramp(100, 102)], 'ETH': [x - 1 for x in ramp(50, 45)]}
    d['A1.S08'] = {'BTC': [0] * 5 + [7] + [0] * 18, 'ETH': [0] * 24}
    d['A1.S09'] = {'BTC': [0] * 5 + [3] + [0] * 18, 'ETH': [0] * 9 + [20] + [0] * 14}
    d['C11.S06'] = {'BTC': flat(-0.5), 'ETH': flat(4.0)}
    d['C11.S07'] = {'BTC': flat(3.0), 'ETH': flat(-1.0)}
    d['X1.POSX.S01'] = {'BTC': flat(1e-5), 'ETH': flat(5e-5), 'SOL': flat(-1e-5)}
    # 30 days back: BTC closes 90 seven days ago, 80 thirty days ago; daily change 1% (|ret| median 0.01), range high/low 101/99
    for k in range(1, 31):
        dd = int((datetime.date(2026, 10, 26) - datetime.timedelta(days=k)).strftime('%Y%m%d'))
        f.data.setdefault(dd, {})
        cl = 90.0 if k == 7 else 80.0 if k == 30 else 95.0
        f.data[dd]['C13.S01'] = {'BTC': [cl / (1.2 if k == 3 else 1.01)] + [NAN] * 22 + [cl]}   # one 20% day: the median stays 1%
        if k <= 5:
            f.data[dd]['C13.S01']['SOL'] = [10.0] + [NAN] * 22 + [10.1]                               # SOL: 5 days only (< 10)
        f.data[dd]['C13.S02'] = {'BTC': flat(101)}
        f.data[dd]['C13.S03'] = {'BTC': flat(99)}
        if k <= 14:
            f.data[dd]['A1.S03'] = {'BTC': flat(1)}; f.data[dd]['A1.S04'] = {'BTC': flat(0)}            # 24 a day, 14 days
    return f


def test_context():
    check('C1 first present', T.first_present(np.array([NAN, 3, 4]))[0] == 3 and T.first_present(np.array([NAN, NAN]))[0] is None)
    check('C2 extreme max with its (first) minute, min, empty', T.extreme(np.array([1, 5, 5, 2.0]), 'max') == (5.0, 1)
          and T.extreme(np.array([3, 1, 2.0]), 'min') == (1.0, 1) and T.extreme(np.array([NAN, NAN]), 'max') == (None, None))
    check('C3 VWAP = sum(p x $) / sum($): (10 x 1 + 20 x 3) / 4 = 17.5, zero-$ minutes left out',
          T.vwap_minutes(np.array([10, 20, 99.0]), np.array([1, 3, 0.0])) == 17.5 and T.vwap_minutes(np.array([NAN]), np.array([1.0])) is None)
    cl = [float(x) for x in range(101, 125)]
    sr = T.session_returns(100.0, cl, [('Asia', 0, 8), ('Europe', 8, 14)])
    check('C4 sessions: Asia 100 -> close of hour 7 (108), Europe 108 -> close of hour 13 (114)', abs(sr['Asia'] - 0.08) < 1e-12
          and abs(sr['Europe'] - (114 / 108 - 1)) < 1e-12, sr)
    check('C5 a missing session end -> None', T.session_returns(100.0, [None] * 24, [('Asia', 0, 8)])['Asia'] is None)
    check('C6 funding paid = sum of rate x OI x price over the hours with all three', T.funding_paid([1e-5, None, 2e-5], [10, 10, 10], [100, 100, 100])
          == 1e-5 * 1000 + 2e-5 * 1000 and T.funding_paid(None, [1], [1]) is None)
    b = T.build_day(ctx_fake(), DAY, S, NEWS, CAL)
    c = b['coins']; m = b['market']; d = c['BTC']['derived']
    po = d.get('PATH_OPEN') or []
    check('C7b R21 day line from the open: 25 points, 0 at 00:00, last = close / open - 1 (the day move)', len(po) == 25 and po[0] == 0.0
          and po[-1] is not None and abs(po[-1] - (c['BTC']['PRICE_H']['value'][-1] / d['DAY_OPEN'] - 1)) < 1e-12, po[:3] + po[-2:])
    pm = m.get('PATH_OPEN_MEDIAN') or []
    check('C7c R21 market line from the open: 25 points, each the median of the coins at that point', len(pm) == 25 and pm[0] == 0.0
          and abs(pm[-1] - T._median(c[k]['derived']['PATH_OPEN'][-1] for k in c if c[k]['derived']['PATH_OPEN'])) < 1e-12, pm[-1])
    check('C7 BTC open 100, high 103, low 98 at their steps', d['DAY_OPEN'] == 100 and d['DAY_HIGH'] == 103 and d['DAY_LOW'] == 98
          and d['DAY_HIGH_MIN'] == 23 and d['DAY_LOW_MIN'] == 0, (d['DAY_OPEN'], d['DAY_HIGH'], d['DAY_LOW']))
    check('C8 VWAP between low and high, close vs VWAP signed', d['VWAP'] is not None and 98 < d['VWAP'] < 103
          and abs(d['VS_VWAP'] - (102 / d['VWAP'] - 1)) < 1e-12, d['VWAP'])
    check('C9 BTC broke above yesterday high (C11 S06 < 0); ETH below yesterday low (S07 < 0)', d['PRIOR_DAY'] == 'ABOVE_YESTERDAYS_HIGH'
          and c['ETH']['derived']['PRIOR_DAY'] == 'BELOW_YESTERDAYS_LOW', (d['PRIOR_DAY'], c['ETH']['derived']['PRIOR_DAY']))
    check('C10 7-day 102/90 - 1, 30-day 102/80 - 1', abs(d['RET_7D'] - (102 / 90 - 1)) < 1e-12 and abs(d['RET_30D'] - (102 / 80 - 1)) < 1e-12, (d['RET_7D'], d['RET_30D']))
    check('C11 usual move 1% (median of 30), today 2% -> 2.0x', abs(d['USUAL_MOVE'] - 0.01) < 1e-9 and abs(d['MOVE_VS_USUAL'] - 2.0) < 1e-6, d['MOVE_VS_USUAL'])
    check('C12 range today 103/98 - 1 vs usual 101/99 - 1', abs(d['RANGE_VS_USUAL'] - ((103 / 98 - 1) / (101 / 99 - 1))) < 1e-9, d['RANGE_VS_USUAL'])
    check('C11b fewer than 10 days of history -> no usual move (SOL 5 days)', c['SOL']['derived']['USUAL_MOVE'] is None)
    check('C13 ETH has no history -> usual None (never 0), 7d None', c['ETH']['derived']['USUAL_MOVE'] is None and c['ETH']['derived']['RET_7D'] is None)
    check('C14 funding paid BTC = 24 hours x 1e-5 x OI x price (hour closes)', d['FUNDING_PAID'] is not None and d['FUNDING_PAID'] > 0
          and c['SOL']['derived']['FUNDING_PAID'] < 0, (d['FUNDING_PAID'], c['SOL']['derived']['FUNDING_PAID']))
    check('C15 worst liquidation minute BTC 10 at step 5 (7 long, 3 short); market worst = ETH 20 at step 9', d['WORST_LIQ_MINUTE'] ==
          {'usd': 10.0, 'minute': 5, 'long': 7.0, 'short': 3.0} and m['WORST_LIQ_MINUTE']['usd'] == 20 and m['WORST_LIQ_MINUTE']['top'][0] == 'ETH',
          (d['WORST_LIQ_MINUTE'], m['WORST_LIQ_MINUTE']))
    ck = d.get('CANDLES_H')
    check('C15c every coin carries 24 hourly candles (o, h, l, c), high >= open/close >= low', ck is not None and len(ck) == 24 and all(
          x is None or (x[1] >= max(x[0], x[3]) and x[2] <= min(x[0], x[3])) for x in ck), ck[:2] if ck else ck)
    tu = m['WORST_LIQ_MINUTE'].get('top_usd') or []
    check('C15b worst minute carries $ per coin (long and short), biggest first', tu and tu[0]['coin'] == 'ETH' and tu[0]['usd'] == 20.0
          and tu[0]['usd'] == tu[0]['long'] + tu[0]['short'] and all(tu[i]['usd'] >= tu[i + 1]['usd'] for i in range(len(tu) - 1)), tu)
    check('C16 sectors: Majors holds BTC and ETH, its median of +2% and -10% = -4%', any(r['sector'] == 'Majors' and r['n'] == 2
          and abs(r['ret_median'] + 0.04) < 1e-9 and r['best'] == 'BTC' for r in m['SECTORS']), m['SECTORS'])
    check('C17 sectors sorted best first; SOL in Layer 1', m['SECTORS'][0]['ret_median'] >= m['SECTORS'][-1]['ret_median'] and d['SECTOR'] == 'Majors'
          and c['SOL']['derived']['SECTOR'] == 'Layer 1')
    check('C18 market sessions are medians; days back listed', set(m['SESSIONS']) == {'Asia', 'Europe', 'US', 'Late US'} and len(m['DAYS_BACK_USED']) == 30)
    check('C20 liquidations vs usual: today 5e6 / median 24 (14 days); ETH no history -> None', abs(d['LIQ_VS_USUAL'] - 5e6 / 24) < 1e-6
          and c['ETH']['derived']['LIQ_VS_USUAL'] is None, d['LIQ_VS_USUAL'])
    check('C21 unusual strips exist for the market and every coin', isinstance(m['UNUSUAL_TODAY'], list) and all(isinstance(c[k]['derived']['UNUSUAL_TODAY'], list) for k in c))
    check('C19 verdicts carry the new clauses', "above yesterday's high" in c['BTC']['verdict'] and '2.0x its usual daily move' in c['BTC']['verdict']
          and 'best sector' in b['verdict'], (c['BTC']['verdict'], b['verdict']))


def test_unusual():
    X = S['v3']
    def coin(**k):
        d = {'MOVE_VS_USUAL': None, 'RANGE_VS_USUAL': None, 'LIQ_VS_USUAL': None, 'ACTIVITY': None, 'FUND_ANN_BN': None, 'LADDER': None,
             'PRIOR_DAY': None, 'COST_FLAG': 'OK'}
        d.update(k.pop('d', {}))
        r = {'derived': d, 'RET': {'value': k.pop('ret', 0.0)}, 'news': {'items': k.pop('news', [])}}
        r.update(k)
        return r
    coins = {
        'AAA': coin(ret=0.08, d={'MOVE_VS_USUAL': 3.2, 'ACTIVITY': 0.4, 'FUND_ANN_BN': -0.6, 'PRIOR_DAY': 'ABOVE_YESTERDAYS_HIGH',
                                 'LADDER': {'pct': [1, 2, 3, 5], 'down_share_oi': [0, 0, 0, 0.45], 'up_share_oi': [0, 0, 0, 0.1]}},
                    VOL={'band_word': '99 to 99.9%'}, COST={'band_word': 'top 0.1%'}, news=[{'level': 'P1'}]),
        'BBB': coin(ret=0.001, d={'MOVE_VS_USUAL': 1.9, 'ACTIVITY': 1.2, 'FUND_ANN_BN': 0.11, 'PRIOR_DAY': 'INSIDE_YESTERDAYS_RANGE'},
                    VOL={'band_word': '50 to 55%'}),
    }
    for i in range(5):
        coins['C%d' % i] = coin(ret=0.05, d={'MOVE_VS_USUAL': 2.5})
    body = {'coins': coins, 'market': {'UP': {'value': 0.15}, 'LIQ_VS_USUAL': {'value': 2.4},
                                         'SECTORS': [{'sector': 'AI', 'ret_median': 0.04}, {'sector': 'DeFi', 'ret_median': -0.02}]},
            'calendar': [{'name': 'FOMC', 'impact': 'P1', 'time_utc': 10 * 3600 * 10 ** 6}], 'day_end_utc_us': 0,
            'news_market': {'items': []}, 'news_macro': {'items': []}}
    T.unusual_flags(body, X)
    fa = coins['AAA']['derived']['UNUSUAL_TODAY']; keys = [x['key'] for x in fa]
    check('U1 at most 5 flags, highest score first', len(fa) == 5 and all(fa[i]['score'] >= fa[i + 1]['score'] for i in range(4)), fa)
    check('U2 AAA: move 3.2x first (score 3.2), funding -60%% a year (score 4.0) ranks above it', keys[0] == 'FUNDING' and keys[1] == 'MOVE', keys)
    check('U3 AAA: cost in its top band but level OK -> no COST flag', 'COST' not in keys, keys)
    check('U4 every flag names its section anchor and has text', all(x['section'] in ('move', 'positioning', 'flows', 'risk', 'why', 'next', 'coins')
          and x['text'] for x in fa), fa)
    fb = coins['BBB']['derived']['UNUSUAL_TODAY']
    check('U5 BBB: nothing beyond the thresholds (1.9x, 1.2x, 11%%, inside range, normal band) -> empty list', fb == [], fb)
    mk = body['market']['UNUSUAL_TODAY']; mkeys = [x['key'] for x in mk]
    check('U6 market: breadth 85%% down, liquidations 2.4x, 6 big movers, sector split 6 pts; the FOMC is not a flag (it is next, not what happened)',
          set(mkeys) == {'BREADTH', 'LIQ', 'BIG_MOVERS', 'SECTORS'}, mk)
    check('U7 market breadth text says down', any(x['key'] == 'BREADTH' and '85% of coins down' in x['text'] for x in mk), mk)
    body['calendar'][0]['time_utc'] = 30 * 3600 * 10 ** 6
    T.unusual_flags(body, X)
    body['calendar'][0]['time_utc'] = 10 * 3600 * 10 ** 6; body['news_market'] = {'items': [{'level': 'P1'}]}
    body['market']['HL_WHALE_NET'] = {'value': 60e6}
    T.unusual_flags(body, X)
    mk2 = [x['key'] for x in body['market']['UNUSUAL_TODAY']]
    check('U9 six market candidates -> top 5 kept, the lowest (Hyperliquid whales 1.8) dropped', len(mk2) == 5 and 'HL_WHALES' not in mk2 and 'NEWS_P1' in mk2, mk2)
    body['market'].pop('HL_WHALE_NET')
    body['calendar'][0]['time_utc'] = 30 * 3600 * 10 ** 6; body['news_market'] = {'items': []}
    T.unusual_flags(body, X)
    check('U8 a scheduled event is never an unusual flag', 'EVENT' not in [x['key'] for x in body['market']['UNUSUAL_TODAY']])


def test_live_overlay():
    """the HL live edition: parts named by prefix come from the live store when it holds that day, else lab_days"""
    tmp = tempfile.mkdtemp(prefix='intel_overlay_', dir=os.environ.get('TMPDIR'))
    live = os.path.join(tmp, 'live'); os.makedirs(os.path.join(live, 'day=20261025', 'X1.HLLIQX'))
    open(os.path.join(live, 'day=20261025', 'X1.HLLIQX', 'index.json'), 'w').write('{"part": "X1.HLLIQX"}')
    os.makedirs(os.path.join(live, 'day=20261025', 'X1.FLOWX')); open(os.path.join(live, 'day=20261025', 'X1.FLOWX', 'index.json'), 'w').write('{}')

    class Base:
        rd = 'RD'
        def __init__(self): self.calls = []
        def coins(self, day): return ['BTC']
        def read(self, code, day, coins): self.calls.append((code, day)); return np.array([[1.0]])
        def band(self, code, day, coins): return 'BAND'
        def input_shas(self, day): return {'PRICE': 'p'}

    class LiveDays:
        calls = []
        def __init__(self, root, purpose): self.root = root; self.purpose = purpose
        def read(self, code, field, days, coins): LiveDays.calls.append((code, field, days[0])); return [np.array([[7.0]])]

    S2 = copy.deepcopy(S); S2['v3']['live_overlay'] = {'root': live, 'part_prefixes': ['X1.HL']}
    b = Base(); src = T.LiveOverlaySource(S2, base=b, Days=LiveDays)
    check('O1 live part on that day -> read from the live store (field v)',
          float(src.read('X1.HLLIQX.S01', 20261025, ['BTC'])[0][0]) == 7.0 and LiveDays.calls[-1] == ('X1.HLLIQX.S01', 'v', '20261025') and not b.calls)
    check('O2 live store without that day -> lab_days', float(src.read('X1.HLLIQX.S01', 20261024, ['BTC'])[0][0]) == 1.0 and b.calls[-1] == ('X1.HLLIQX.S01', 20261024))
    check('O3 live store without that part -> lab_days', float(src.read('X1.HLFLOWX.S01', 20261025, ['BTC'])[0][0]) == 1.0)
    check('O4 a code outside the prefixes -> lab_days even when live has the part',
          float(src.read('X1.FLOWX.S01', 20261025, ['BTC'])[0][0]) == 1.0 and b.calls[-1] == ('X1.FLOWX.S01', 20261025))
    sh = src.input_shas(20261025)
    check('O5 receipt names the live part with its index sha16', sh.get('PRICE') == 'p' and len(sh.get('live:X1.HLLIQX') or '') == 16, sh)
    check('O6 receipt of another day has no live part', 'live:X1.HLLIQX' not in src.input_shas(20261024))
    check('O7 coins, band and rd from lab_days', src.coins(1) == ['BTC'] and src.band('x', 1, []) == 'BAND' and src.rd == 'RD')
    S3 = copy.deepcopy(S); S3['v3'].pop('live_overlay', None)
    src3 = T.LiveOverlaySource(S3, base=Base(), Days=LiveDays)
    check('O8 no overlay setting -> lab_days only', src3.live is None and float(src3.read('X1.HLLIQX.S01', 20261025, ['BTC'])[0][0]) == 1.0)
    S4 = copy.deepcopy(S); S4['v3']['live_overlay'] = {'root': os.path.join(tmp, 'nope'), 'part_prefixes': ['X1.HL']}
    check('O9 overlay root missing -> lab_days only', T.LiveOverlaySource(S4, base=Base(), Days=LiveDays).live is None)
    check('O10 settings carry the live root', S['v3'].get('live_overlay', {}).get('root') == '@LIVE_HL@'
          and S['v3']['live_overlay'].get('part_prefixes') == ['X1.HL'])
    check('B1 band text, minus = among its negative values', T.band_text('premium', '99 to 99.9%, minus') == 'premium 99 to 99.9% of its negative values (14 days)')
    check('B2 band text plain', T.band_text('premium', '95 to 99%') == 'premium 95 to 99% of its 14 days')


def test_report():
    """daily-report additions: return buckets and the day in 5 headlines (worked by hand)"""
    E = S['v3']['report']['return_edges']
    rb = T.return_buckets({'A': -0.06, 'B': -0.05, 'C': -0.001, 'D': 0.0, 'E': 0.012, 'F': 0.012, 'G': 0.2, 'H': None, 'I': 0.06}, E)
    lab = [(b['label'], b['n'], b['coins']) for b in rb]
    check('R1 eight buckets, lowest first', len(rb) == 8 and rb[0]['lo'] is None and rb[-1]['hi'] is None, lab)
    check('R2 under -5%: A only (-5% itself goes up a bucket)', rb[0]['coins'] == ['A'] and rb[1]['coins'] == ['B'], lab)
    check('R3 zero counts in 0 to +1%', rb[4]['coins'] == ['D'] and rb[3]['coins'] == ['C'], lab)
    check('R4 ties sorted by name, None skipped', rb[5]['coins'] == ['E', 'F'] and sum(b['n'] for b in rb) == 8, lab)
    check('R6 inside a bucket best first', rb[-1]['coins'] == ['G', 'I'], lab)
    check('R5 labels', rb[0]['label'] == 'under -5.0%' and rb[-1]['label'] == '+5.0% or more' and rb[4]['label'] == '0.0% to +1.0%', lab)
    X = S['v3']
    m = {'RET': {'value': 0.0065}, 'UP': {'value': 0.6538}, 'RET_BTC': 0.0094, 'PRICE_BTC': 80868.5, 'OI_CHG': {'value': 0.0028},
         'QUADRANT_COUNTS': {'NO_CLEAR_DRIVER': 24, 'NEW_LONGS': 11, 'NEW_SHORTS': 7, 'SHORT_COVERING': 7},
         'LIQ_LONG': {'value': 9937579.0}, 'LIQ_SHORT': {'value': 33799291.0}, 'LIQ_VS_USUAL': {'value': 0.4317},
         'WORST_LIQ_MINUTE': {'minute': 922, 'usd': 11385397.0, 'top': ['ETH', 'BTC']}, 'NET_TAKER': {'value': -85513944.0},
         'BN_WHALE_NET': {'value': 44386594.0}, 'BN_RETAIL_NET': {'value': -123932356.0}, 'HL_WHALE_NET': {'value': 134682763.6},
         'SESSIONS': {'Asia': -0.0088, 'Europe': -0.003, 'US': 0.0129, 'Late US': 0.007},
         'SECTORS': [{'sector': 'Privacy', 'ret_median': 0.0279}, {'sector': 'DeFi', 'ret_median': -0.008}]}
    h = T.headlines({'market': m}, X)
    check('H1 five headlines', len(h) == 5, h)
    check('H2 move line (80,868.5 rounds half up, as the page)', h[0] == 'Median coin +0.7%, 65% of coins up; BTC +0.9% to $80,869.', h[0])
    check('H3 leverage skips no-clear-driver', h[1] == 'Open interest +0.3% (median coin); among coins with a clear driver, most: new longs (11).', h[1])
    check('H4 forced line names Binance sampled', h[2] == '$43.7M forced out on Binance (sampled), 23% of it longs, 0.4x a usual day; worst minute 15:22 UTC, $11.4M (ETH, BTC).', h[2])
    mh = dict(m); mh['HL_LIQ_LONG'] = {'value': 1437935.2}; mh['HL_LIQ_SHORT'] = {'value': 12337832.4}
    hh = T.headlines({'market': mh}, X)
    check('H10 Hyperliquid liquidations (all) added after Binance', hh[2].endswith('(ETH, BTC); Hyperliquid (all) $13.8M, 10% longs.'), hh[2])
    mz = dict(mh); mz['HL_LIQ_LONG'] = {'value': 0.0}; mz['HL_LIQ_SHORT'] = {'value': 0.0}
    check('H11 zero Hyperliquid liquidations: clause left out (no divide by 0)', 'Hyperliquid (all)' not in T.headlines({'market': mz}, X)[2])
    vm = T.verdict_market({'market': {'RET': {'value': 0.0065}, 'UP': {'value': 0.65}, 'QUADRANT_COUNTS': {'NO_CLEAR_DRIVER': 24, 'NEW_LONGS': 3, 'NEW_SHORTS': 3},
                           'LIQ_LONG': {'value': 9.9e6}, 'LIQ_SHORT': {'value': 33.8e6}}, 'calendar': []}, X)
    check('V1 verdict: most common driver with its share, not "most coins"', '24 of 30 coins had no clear driver; among the rest, most: new longs (3)' in vm and 'most coins' not in vm and 'most common driver' not in vm, vm)
    check('V2 verdict: liquidations say Binance, sampled', 'shorts were forced out most on Binance, sampled ($33.8M vs $9.9M)' in vm, vm)
    check('V3 limits: no "today"', not any('today' in l for l in S['limits']))
    check('E1 flow edge closes the sum', T.flow_edge(-85513944.0, 44386594.0, -123932356.0) == -5968182.0)
    check('E2 flow edge None when a part is missing', T.flow_edge(None, 1.0, 2.0) is None and T.flow_edge(1.0, None, 2.0) is None and T.flow_edge(1.0, 2.0, None) is None)
    me = dict(m); me['BN_FLOW_EDGE'] = {'value': -5968182.0}
    he = T.headlines({'market': me}, X)
    check('E3 headline names the unsplit last minutes', he[3] == 'Binance takers sold $85.5M net; large fills +$44.4M, small fills -$123.9M, last minutes not split -$6.0M; Hyperliquid whales +$134.7M.', he[3])
    me['BN_FLOW_EDGE'] = {'value': 4e5}
    check('E4 a small edge (under $0.5M) is not printed', 'not split' not in T.headlines({'market': me}, X)[3])
    check('H5 flow line', h[3] == 'Binance takers sold $85.5M net; large fills +$44.4M, small fills -$123.9M; Hyperliquid whales +$134.7M.', h[3])
    check('H6 when and where', h[4] == 'Best session US (+1.3%), worst Asia (-0.9%); best sector Privacy (+2.8%), worst DeFi (-0.8%).', h[4])
    m2 = dict(m); m2.pop('HL_WHALE_NET'); m2['LIQ_LONG'] = {'value': None}; m2['SESSIONS'] = {}
    h2 = T.headlines({'market': m2}, X)
    check('H7 missing numbers drop the line or the clause, never 0', len(h2) == 3 and 'forced' not in ' '.join(h2) and 'Hyperliquid' not in h2[2], h2)
    X3 = copy.deepcopy(X); X3['report']['headlines_max'] = 3
    check('H9 capped by settings', len(T.headlines({'market': m}, X3)) == 3)
    check('H8 no "now" or "today" in any headline', not any(w in ' '.join(h).lower() for w in (' now', 'today')))


def test_script_order():
    """run as a script, main() runs where the guard stands: every function must be defined above it (the J20263346 NameError)"""
    src = open(os.path.join(HOME, 'intel_day_v3.py')).read().splitlines()
    guard = max(i for i, l in enumerate(src) if l.startswith("if __name__ == '__main__':"))
    last_def = max(i for i, l in enumerate(src) if l.startswith('def ') or l.startswith('class '))
    check('S1 the __main__ guard is after the last top-level def', guard > last_def, (guard, last_def))


def test_path_open():
    """R21: the day line starts at the day's open, so its end equals the day move printed next to it"""
    p = T.path_from_open(100.0, [101.0, None, 99.0])
    check('P1 path from the open: [0, +1%, None, -1%]', p[0] == 0.0 and abs(p[1] - 0.01) < 1e-12 and p[2] is None and abs(p[3] + 0.01) < 1e-12 and len(p) == 4, p)
    check('P2 no open, open 0 or no closes -> None (never a line of zeros)', T.path_from_open(None, [1.0]) is None and T.path_from_open(0.0, [1.0]) is None
          and T.path_from_open(100.0, None) is None and T.path_from_open(100.0, []) is None)
    check('P4 R23 no day move -> no day line, even with an open and a first close (BONK 28 Oct)', T.day_line(None, 0.003064, [0.003064] + [None] * 23) is None)
    check('P5 R23 with a day move the line is the path from the open', T.day_line(0.02, 100.0, [101.0, 102.0]) == T.path_from_open(100.0, [101.0, 102.0]))
    check('P3 the old PATH (vs the first hourly close) is kept for the heatmap', T.path_from_open(100.0, [102.0])[-1] != 0.0)


def test_reader_words():
    """R22 (QUANT browser check of V9.5): the limits printed on the page carry no internal words (team notes, store names, codes)"""
    import re
    bad = [l for l in S['limits'] for pat in (r'not reviewed', r'news_class', r'\(A\d+\)', r'\bQUANT\b', r'\blab_?days\b')
           if re.search(pat, l, re.I)]
    check('W1 limits: no "not reviewed", store names or codes', not bad, bad)
    check('W2 R24: the forced-orders limit is gone with the A6 ladder (the owner 30 Oct)', not any('not yet checked' in l or 'Forced orders' in l for l in S['limits']))


def test_candles():
    """hourly candles for the charts (the owner: 'better charts and graphs, closer to our competitors')"""
    a = np.array([np.nan, 2.0, 5.0, 1.0, 3.0, np.nan, np.nan, np.nan, 4.0, 4.0, 4.0, 4.0], dtype=float)
    c = T.hour_candles(a, hours=3)
    check('K1 open first present, high max, low min, close last present', c[0] == [2.0, 5.0, 1.0, 1.0] and c[1] == [3.0, 3.0, 3.0, 3.0] and c[2] == [4.0, 4.0, 4.0, 4.0], c)
    c2 = T.hour_candles(np.array([np.nan] * 4 + [1.0, 2.0, 0.5, 1.5]), hours=2)
    check('K2 an hour with no price -> None, never 0', c2[0] is None and c2[1] == [1.0, 2.0, 0.5, 1.5], c2)
    try:
        T.hour_candles(np.zeros(10), hours=3); ok = False
    except T.Refused:
        ok = True
    check('K3 steps that do not split into hours refused', ok)
    check('K4 the close of each candle = hour_closes', [x[3] for x in T.hour_candles(a, 3)] == T.hour_closes(a, 3))


def test_r17():
    """blind test V2 fixes + what changed since the day before + worth watching (worked by hand)"""
    X = copy.deepcopy(S['v3'])
    check('F1 round half up', T._round_half_up(80868.5) == 80869 and T._round_half_up(80868.49) == 80868 and T._round_half_up(2.5) == 3)
    # verdict and the 5 lines name the same driver
    m = {'RET': {'value': 0.0065}, 'UP': {'value': 0.65}, 'QUADRANT_COUNTS': {'NO_CLEAR_DRIVER': 24, 'NEW_LONGS': 11, 'NEW_SHORTS': 7, 'SHORT_COVERING': 7, 'LONG_UNWIND': 3},
         'OI_CHG': {'value': 0.003}, 'LIQ_LONG': {'value': 9.9e6}, 'LIQ_SHORT': {'value': 33.8e6}}
    vm = T.verdict_market({'market': m, 'calendar': []}, X); hl = T.headlines({'market': m}, X)
    check('F2 verdict and 5 lines agree on the driver', '24 of 52 coins had no clear driver; among the rest, most: new longs (11)' in vm and 'among coins with a clear driver, most: new longs (11)' in hl[1], (vm, hl[1]))
    mq = dict(m, QUADRANT_COUNTS={'NO_CLEAR_DRIVER': 52})
    check('F3 every coin flat -> no driver clause', 'most common driver' not in T.verdict_market({'market': mq, 'calendar': []}, X))
    # coin funding: close vs over the day
    def coin(fs, fa, fp):
        return {'RET': {'value': 0.062}, 'news': {'count': 0, 'items': []}, 'VOL': {},
                'derived': {'FUND_STATE': fs, 'FUND_ANN_BN': fa, 'FUNDING_PAID': fp}}
    v1 = T.verdict_coin('ZEC', coin('BELOW_BASE', -0.0022, 62784.0), X)
    check('F4 signs differ -> one plain clause', 'funding at the close below base (-0.2% a year), but over the day longs paid shorts $63k' in v1, v1)
    v2 = T.verdict_coin('ZEC', coin('BELOW_BASE', -0.0022, -5000.0), X)
    check('F5 same sign -> no extra clause', 'over the day' not in v2, v2)
    v3 = T.verdict_coin('ZEC', coin('LONGS_PAY_MORE', 0.4, -20000.0), X)
    check('F6 the other way round: shorts paid longs', 'but over the day shorts paid longs $20k' in v3, v3)
    v4 = T.verdict_coin('ZEC', coin('BELOW_BASE', -0.0022, 500.0), X)
    check('F7 under $1k paid -> no clause', 'over the day' not in v4, v4)
    # market unusual: quiet day facts
    def mbody(**mk):
        b = {'coins': {c: {'RET': {'value': 0.0}, 'derived': {}, 'news': {'items': []}} for c in ('A', 'B', 'C', 'D')}, 'calendar': [],
             'market': dict({'UP': {'value': 0.5}}, **mk), 'news_market': {'items': []}, 'news_macro': {'items': []}, 'day_end_utc_us': 0}
        return b
    b = mbody(LIQ_VS_USUAL={'value': 0.4}, VOL_LOW_COINS=3, VOL_HIGH_COINS=0, FUND_STATE_COUNTS={'BELOW_BASE': 3, 'BASE': 1}, HL_WHALE_NET={'value': 134.7e6})
    T.unusual_flags(b, X); keys = {f['key']: f for f in b['market']['UNUSUAL_TODAY']}
    check('F8 quiet liquidations flagged', 'LIQ_LOW' in keys and '0.4x' in keys['LIQ_LOW']['text'], keys)
    check('F9 broad low volatility flagged', 'VOL_LOW' in keys and '3 of 4 coins' in keys['VOL_LOW']['text'], keys)
    check('F10 broad funding below base flagged', 'FUNDING_BROAD' in keys and 'below base on 3 of 4' in keys['FUNDING_BROAD']['text'], keys)
    check('F11 big Hyperliquid whale flow flagged', 'HL_WHALES' in keys and 'bought $134.7M' in keys['HL_WHALES']['text'], keys)
    b = mbody(LIQ_VS_USUAL={'value': 0.8}, VOL_LOW_COINS=1, VOL_HIGH_COINS=1, FUND_STATE_COUNTS={'BELOW_BASE': 1, 'BASE': 3}, HL_WHALE_NET={'value': -10e6})
    T.unusual_flags(b, X)
    check('F12 nothing quiet or broad -> no such flags', not {'LIQ_LOW', 'VOL_LOW', 'VOL_HIGH', 'FUNDING_BROAD', 'HL_WHALES'} & {f['key'] for f in b['market']['UNUSUAL_TODAY']}, b['market']['UNUSUAL_TODAY'])
    # change items
    R = {r['key']: r for r in X['changes']['market_rules']}
    i = T.change_item(R['NET_TAKER'], -85.5e6, 40e6)
    check('C1 flip: takers turned sellers', i and i['text'] == 'Binance takers turned net sellers: -$85.5M (the day before +$40.0M)', i)
    check('C2 flip below the minimum size -> nothing', T.change_item(R['NET_TAKER'], -5e6, 40e6) is None)
    check('C3 no flip when the sign stays', T.change_item(R['NET_TAKER'], -85.5e6, -40e6) is None)
    i = T.change_item(R['LIQ_TOTAL'], 43.7e6, 130e6)
    check('C4 ratio down: liquidations fell', i and i['text'] == 'liquidations (Binance, sampled) $43.7M, down from $130.0M' and abs(i['score'] - (130 / 43.7) / 1.5 * 1.2) < 1e-9, i)
    i = T.change_item(R['LIQ_TOTAL'], 100e6, 40e6)
    check('C5 ratio up', i and i['text'] == 'liquidations (Binance, sampled) $100.0M, 2.5x the day before ($40.0M)', i)
    check('C6 ratio inside the band -> nothing', T.change_item(R['LIQ_TOTAL'], 50e6, 40e6) is None)
    i = T.change_item(R['FUND_STATE_COUNTS.BELOW_BASE'], 28, 12)
    check('C7 diff of a count', i and i['text'] == 'coins with funding below base 28, up from 12', i)
    check('C8 diff under the threshold -> nothing', T.change_item(R['FUND_STATE_COUNTS.BELOW_BASE'], 15, 12) is None)
    CR = {r['key']: r for r in X['changes']['coin_rules']}
    i = T.change_item(CR['QUADRANT'], 'NEW_LONGS', 'LONG_UNWIND')
    check('C9 word change', i and i['text'] == 'driver: new longs (the day before: long unwind)', i)
    check('C9b the same word -> nothing', T.change_item(CR['QUADRANT'], 'NEW_LONGS', 'NEW_LONGS') is None)
    check('C10 a missing side -> nothing', T.change_item(CR['QUADRANT'], 'NEW_LONGS', None) is None and T.change_item(R['RET'], None, 0.01) is None)
    check('C11 _get: derived, cell, dotted, LIQ_TOTAL', T._get({'derived': {'Q': 'X'}, 'RET': {'value': 0.1}, 'F': {'A': 3}, 'LIQ_LONG': {'value': 1.0}, 'LIQ_SHORT': {'value': 2.0}}, 'Q') == 'X'
          and T._get({'RET': {'value': 0.1}}, 'RET') == 0.1 and T._get({'F': {'A': 3}}, 'F.A') == 3
          and T._get({'LIQ_LONG': {'value': 1.0}, 'LIQ_SHORT': {'value': 2.0}}, 'LIQ_TOTAL') == 3.0 and T._get({'LIQ_LONG': {'value': 1.0}}, 'LIQ_TOTAL') is None)
    today = {'market': {'RET': {'value': 0.0065}, 'NET_TAKER': {'value': -85.5e6}, 'HL_WHALE_NET': {'value': 134.7e6}, 'LIQ_LONG': {'value': 9.9e6}, 'LIQ_SHORT': {'value': 33.8e6}},
             'coins': {'ZEC': {'RET': {'value': 0.062}, 'derived': {'QUADRANT': 'NEW_LONGS', 'HL_WHALE_NET': 9.2e6}}, 'NEW': {'RET': {'value': 0.0}, 'derived': {}}}}
    prev = {'market': {'RET': {'value': -0.01}, 'NET_TAKER': {'value': 30e6}, 'HL_WHALE_NET': {'value': -55.9e6}, 'LIQ_LONG': {'value': 100e6}, 'LIQ_SHORT': {'value': 20e6}},
            'coins': {'ZEC': {'RET': {'value': 0.01}, 'derived': {'QUADRANT': 'LONG_UNWIND', 'HL_WHALE_NET': -3e6}}}}
    T.report_changes(today, prev, X); mc = today['market']['CHANGES']
    check('C12 market changes sorted by score, capped', len(mc) <= X['changes']['max'] and [x['score'] for x in mc] == sorted([x['score'] for x in mc], reverse=True)
          and {'NET_TAKER', 'HL_WHALE_NET', 'LIQ_TOTAL', 'RET'} <= {x['key'] for x in mc}, mc)
    zc = {x['key'] for x in today['coins']['ZEC']['derived']['CHANGES']}
    check('C13 coin changes: move, driver, whales flip', {'RET', 'QUADRANT', 'HL_WHALE_NET'} <= zc, zc)
    check('C14 a coin not in the day before -> None', today['coins']['NEW']['derived']['CHANGES'] is None)
    T.report_changes(today, None, X)
    check('C15 no previous day -> None + reason', today['market']['CHANGES'] is None and today['market']['CHANGES_REASON'] == 'NO_PREVIOUS_DAY' and today['coins']['ZEC']['derived']['CHANGES'] is None)
    # worth watching
    def wc(**d):
        r = {'RET': {'value': d.pop('ret', 0.0)}, 'OI_CHG': {'value': d.pop('oi', None)}, 'HL_TOP100_LONG': {'value': d.pop('top', None)},
             'FUND_Z': {'value': d.pop('fz', None)}, 'news': {'items': d.pop('news', [])}, 'derived': d}
        return r
    zec = wc(ret=0.062, oi=0.075, top=0.45, fz=-3.0, MOVE_VS_USUAL=1.9, QUADRANT='NEW_LONGS', HL_ACCTS_LONG_SHARE=0.72,
             LADDER={'pct': [1, 2, 3, 5], 'up_share_oi': [0.0, 0.09, 0.2, 0.42], 'down_share_oi': [0.0, 0.0, 0.03, 0.05]}, NET_TAKER_SHARE=0.038,
             CHANGES=[{'key': 'HL_WHALE_NET', 'section': 'flows', 'text': 'Hyperliquid whales turned net buyers: +$9.2M (the day before -$3.0M)'}])
    sig = {s['key']: s for s in T.watch_signals('ZEC', zec, X)}
    check('W1 ZEC signals: leverage built, crowd vs whales, forced up, funding extreme, whales flipped', set(sig) == {'LEVERAGE_BUILT', 'CROWD_VS_WHALES', 'FORCED_UP', 'FUNDING_EXTREME', 'CHANGED_HL_WHALE_NET'}, sorted(sig))
    check('W2 texts carry the numbers', sig['LEVERAGE_BUILT']['text'] == 'open interest +7.5% with new longs' and sig['CROWD_VS_WHALES']['text'] == 'Hyperliquid: 72% of accounts long, the 100 largest 45% long'
          and sig['FORCED_UP']['text'] == '42% of open interest could be forced out within 5% above the close (est.)', sig)
    check('W3 1.9x usual is under 2x -> no big-move signal; flow with the move -> no flow signal', 'BIG_MOVE' not in sig and 'FLOW_AGAINST_MOVE' not in sig)
    dot = wc(ret=-0.03, NET_TAKER_SHARE=0.05, MOVE_VS_USUAL=2.5)
    sd = {s['key'] for s in T.watch_signals('DOT', dot, X)}
    check('W4 price down while takers bought + big move', sd == {'FLOW_AGAINST_MOVE', 'BIG_MOVE'}, sd)
    flat = wc(ret=0.001, oi=0.06, QUADRANT='NO_CLEAR_DRIVER')
    check('W4b open interest up without a driver word is not leverage built into a move', 'LEVERAGE_BUILT' not in {s_['key'] for s_ in T.watch_signals('X', flat, X)})
    one = wc(ret=0.01, MOVE_VS_USUAL=2.5)
    body = {'coins': {'DOT': dot, 'ONE': one, 'ZEC': zec}, 'market': {}}
    T.worth_watching(body, X); w = body['market']['WATCH']
    check('W5 one signal is not enough; best score first', [x['coin'] for x in w] == ['ZEC', 'DOT'], w)
    check('W6 ZEC why = its two strongest reasons', w[0]['why'] == X['watch']['why']['LEVERAGE_BUILT'] + ' ' + X['watch']['why']['CROWD_VS_WHALES'], w[0]['why'])
    check('W7 score = sum of weights', abs(w[0]['score'] - (2.0 + 1.5 + 1.5 + 1.5 + 1.2)) < 1e-9, w[0]['score'])
    check('W10 every signal carries its own why', all(sg.get('why') == X['watch']['why'][sg['key']] for x in w for sg in x['signals']), w[0]['signals'][:1])
    check('W11 funding extreme in plain words', any(sg['text'] == 'funding far below its own normal (3.0 standard deviations)' for sg in w[0]['signals']), w[0]['signals'])
    trx = wc(ret=0.007, MOVE_VS_USUAL=2.1, LADDER={'pct': [1, 2, 3, 5], 'up_share_oi': [0, 0, 0, 0.37], 'down_share_oi': [0, 0, 0, 0.30]})
    st = {s_['key'] for s_ in T.watch_signals('TRX', trx, X)}
    check('W12 a +0.7% move is not a big move even at 2.1x its usual', 'BIG_MOVE' not in st, st)
    bch = wc(ret=0.054, MOVE_VS_USUAL=3.9)
    b2 = {'coins': {'TRX': trx, 'BCH': bch}, 'market': {}}; T.worth_watching(b2, X); w2 = b2['market']['WATCH']
    check('W13 one very large move is enough (BCH 3.9x, +5.4%); two forced-order facts alone (3.0) are under the bar', [x['coin'] for x in w2] == ['BCH']
          and abs(w2[0]['score'] - 2.0 * 3.9 / 2.0) < 1e-9, w2)
    huge = wc(ret=0.3, MOVE_VS_USUAL=12.0)
    hs = [s_ for s_ in T.watch_signals('X', huge, X) if s_['key'] == 'BIG_MOVE']
    check('W14 the big-move weight is capped', hs and abs(hs[0]['weight'] - 2.0 * 4.0 / 2.0) < 1e-9, hs)
    check('W15 driver and funding-state changes are not watch reasons', not {'CHANGED_QUADRANT', 'CHANGED_FUND_STATE'} & {s_['key'] for s_ in T.watch_signals('ZEC', dict(zec, derived=dict(zec['derived'], CHANGES=[
          {'key': 'QUADRANT', 'section': 'positioning', 'text': 'driver: x'}, {'key': 'FUND_STATE', 'section': 'positioning', 'text': 'funding: y'}])), X)})
    X2 = copy.deepcopy(X); X2['watch']['max'] = 1; T.worth_watching(body, X2)
    check('W8 capped by settings', [x['coin'] for x in body['market']['WATCH']] == ['ZEC'])
    check('W9 every why sentence in settings, no forecast words', all(not any(w_ in t.lower() for w_ in (' will ', 'buy ', 'sell ', 'should'))
                                                                    for t in X['watch']['why'].values()))


def test_r24():
    """R24: the dropped families (A6, COIN_C1, COIN_C1B) are out of the real settings, refused if put back, and nothing derived from them
    is built on the real settings"""
    check('R24a real settings: no dropped code, no ladder block, no forced-orders limit line, A6 named as dropped',
          T.dropped_codes(S) == [] and 'ladder' not in S['v3'] and not any(x.startswith('Forced orders ahead') for x in S['limits'])
          and 'A6' in S['v3']['dropped_families'], T.dropped_codes(S))
    S3 = copy.deepcopy(S); S3['readings']['X_A6'] = {'code': 'A6.S01'}; S3['v3']['hour_readings']['X_C1_H'] = {'code': 'COIN_C1.S02'}
    check('R24b a planted A6 reading and a COIN_C1 hour reading are both named', T.dropped_codes(S3) == [('X_A6', 'A6.S01'), ('X_C1_H', 'COIN_C1.S02')],
          T.dropped_codes(S3))
    S4 = copy.deepcopy(S); S4['readings']['X_A6B'] = {'code': 'A6B.S01'}
    check('R24c a family that only starts with A6 (A6B) is not refused', T.dropped_codes(S4) == [], T.dropped_codes(S4))
    with tempfile.TemporaryDirectory() as td:
        sp = os.path.join(td, 's.json'); json.dump(S3, open(sp, 'w'))
        rc = T.main(['run', '--day', str(DAY), '--settings', sp, '--out-dir', os.path.join(td, 'out')])
        check('R24d main refuses settings with a dropped family: exit 2, nothing written', rc == 2 and not os.path.exists(os.path.join(td, 'out')), rc)
    b = T.build_day(flow_fake(), DAY, S, NEWS, CAL); m = b['market']; d = b['coins']['BTC']['derived']
    check('R24e real settings: no ladder anywhere (coin, market, most at risk)', 'LADDER' not in d and 'LADDER_H' not in d and 'LADDER' not in m
          and 'MOST_AT_RISK_DOWN' not in m and 'MOST_AT_RISK_UP' not in m, (sorted(k for k in m if 'LAD' in k or 'RISK' in k)))
    check('R24f real settings: no reading of an A6 code is made', not any(k.startswith('LAD_') for k in b['coins']['BTC']), [k for k in b['coins']['BTC'] if k.startswith('LAD')])


if __name__ == '__main__':
    for fn in (test_pure, test_day, test_missing_and_locked, test_run, test_hl, test_more, test_context, test_unusual, test_live_overlay, test_report, test_r17, test_candles, test_path_open, test_r24, test_reader_words, test_script_order):
        fn()
    print('%d/%d PASS' % (sum(RES), len(RES)))
    sys.exit(0 if all(RES) else 1)
