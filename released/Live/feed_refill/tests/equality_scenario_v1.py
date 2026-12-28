#!/usr/bin/env python3
"""equality_scenario_v1.py (Live/feed_refill V1.2, LIVE4 31 Oct 2026; ARCHITECTURE.md 12.4, the change gate): ONE run of the refill
runners found in CODE over planted and real inputs, every output written under OUT. Run it with the old edition's code and with this
home's code/, then equality_gate_v1.py compares the two folders. CODE is a V1.1 folder (vision_refill_v1: the two runners) or a V1.2
code/; the scenario calls only the names both have (run, main, agg_holes, day_start_ns, dec_plain, COLS).
  planted  marks of 4 symbols (trade and aggTrade GAP, FILLED, PARTIAL; holes seen in the first hour; overlapping holes), daily zips
           on a planted web (CHECKSUM files; E-notation prices; ids absent; a day not published; a bad checksum), the seen-time window,
           a rerun, refusals (the live tree, sealed/, a bad day)
  real     the recorder's marks files of 27-30 Oct: the aggTrade holes and the windows (no network; the trade holes come from the pinned
           library, the same file in both editions)
No network, no clock (an injected clock and gate).
USE: python3 -B equality_scenario_v1.py CODE OUT MARKS_DIR"""
import hashlib, io, json, os, random, sys, urllib.error, zipfile

CODE, OUT, MARKS_DIR = (os.path.abspath(x) for x in sys.argv[1:4])
sys.path.insert(0, CODE)
import run_vision_refill_v1 as V          # noqa: E402
import run_vision_aggrefill_v1 as A       # noqa: E402

os.makedirs(OUT); os.chdir(OUT)                 # relative paths: the reports name the marks file and the logs the report the same way in both runs
D = '20261026'; D0 = V.day_start_ns(D); H = 3600 * 10**9
TURL = 'https://data.binance.vision/data/futures/um/daily/trades/%s/%s-trades-%s.zip'


def dump(name, obj):
    p = os.path.join(OUT, name); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w') as f:
        json.dump(obj, f, sort_keys=True, default=str); f.write('\n')


class Web(object):
    def __init__(self): self.files = {}; self.calls = []
    def put(self, url, header, rows, bad=False):
        b = io.BytesIO()
        with zipfile.ZipFile(b, 'w') as z:                         # a fixed date: the same zip bytes in both runs
            z.writestr(zipfile.ZipInfo('x.csv', date_time=(2026, 10, 27, 0, 0, 0)), header + ''.join(','.join(map(str, r)) + '\n' for r in rows))
        z = b.getvalue(); self.files[url] = z
        self.files[url + '.CHECKSUM'] = (('0' * 64) if bad else hashlib.sha256(z).hexdigest()).encode() + b'  x.zip\n'
    def __call__(self, url):
        self.calls.append(url.rsplit('/', 1)[-1])
        if url not in self.files: raise urllib.error.HTTPError(url, 404, 'nf', None, None)
        return io.BytesIO(self.files[url])


def marks(path, rows):
    with open(path, 'w') as f:
        f.write('utc_ns\tkind\tstream\tsymbol\tfrom_id\tto_id\tcount\tdetail\n')
        for seen, kind, stream, sym, a, b in rows: f.write('%d\t%s\t%s\t%s\t%d\t%d\t%d\t\n' % (seen, kind, stream, sym, a, b, b - a + 1))


rnd = random.Random(20261031)
PRICES = ['1.5', '1.50', '0.0000043702', '4.37E-6', '1.5E-7', '2E+3', '1.174164E7', '65000.1', '0.001', '3']


def trade_rows(ids, t0):
    return [(i, rnd.choice(PRICES), rnd.choice(PRICES), 0, t0 // 10**6 + (i % 3600) * 1000, rnd.choice(['true', 'false', 'True'])) for i in ids]


def agg_rows(ids, t0):
    return [(i, rnd.choice(PRICES), rnd.choice(PRICES), i * 3, i * 3 + 2, t0 // 10**6 + (i % 3600) * 1000, rnd.choice(['true', 'false'])) for i in ids]


TH = 'id,price,qty,quote_qty,time,is_buyer_maker\n'
AH = 'agg_trade_id,price,quantity,first_trade_id,last_trade_id,transact_time,is_buyer_maker\n'
mk = 'marks_planted.tsv'
marks(mk, [(D0 + 30 * 10**9, 'GAP', 'trade', 'BTCUSDT', 100, 140), (D0 + 5 * H, 'GAP', 'trade', 'BTCUSDT', 130, 180),
           (D0 + 9 * H, 'GAP', 'trade', 'ETHUSDT', 1000, 1100), (D0 + 9 * H, 'GAP', 'trade', 'SOLUSDT', 5, 9),
           (D0 + 20 * H, 'GAP', 'trade', 'PEPEUSDT', 1, 50),
           (D0 + 40 * 10**9, 'GAP', 'aggTrade', 'BTCUSDT', 10, 90), (D0 + 2 * H, 'FILLED', 'aggTrade', 'BTCUSDT', 20, 30),
           (D0 + 2 * H, 'PARTIAL', 'aggTrade', 'BTCUSDT', 60, 70), (D0 + 7 * H, 'GAP', 'aggTrade', 'ETHUSDT', 500, 560),
           (D0 + 7 * H, 'GAP', 'aggTrade', 'SOLUSDT', 1, 3), (D0 + 8 * H, 'FILLED', 'aggTrade', 'SOLUSDT', 1, 3),
           (D0 + 21 * H, 'GAP', 'aggTrade', 'PEPEUSDT', 7, 40)])
web = Web()
for sym, day, t0, ids in (('BTCUSDT', '2026-10-25', D0 - H, range(95, 125)), ('BTCUSDT', '2026-10-26', D0, range(120, 185)),
                          ('ETHUSDT', '2026-10-26', D0 + 9 * H, [i for i in range(990, 1110) if i % 7]), ('PEPEUSDT', '2026-10-26', D0 + 20 * H, range(1, 51))):
    web.put(TURL % (sym, sym, day), TH, trade_rows(ids, t0))
for sym, day, t0, ids in (('BTCUSDT', '2026-10-25', D0 - H, range(5, 40)), ('BTCUSDT', '2026-10-26', D0, range(30, 95)),
                          ('ETHUSDT', '2026-10-26', D0 + 7 * H, [i for i in range(500, 561) if i % 5]), ('PEPEUSDT', '2026-10-26', D0 + 21 * H, range(1, 45))):
    web.put(A.VISION_AGG % (sym, sym, day), AH, agg_rows(ids, t0))
gates = []


def gate(log=None):
    gates.append(1); return 0


logs = []
kw = dict(opener=web, gate_wait=gate, clock_ns=lambda: 7, log=logs.append)
out1 = 'refill'; cache = 'cache'
dump('reports/trade_1.json', V.run(mk, D, cache, out1, **kw))
dump('reports/agg_1.json', A.run(mk, D, cache, out1, **kw))
dump('reports/trade_rerun.json', V.run(mk, D, cache, out1, **kw))
dump('reports/agg_rerun.json', A.run(mk, D, cache, out1, **kw))
out2 = 'refill_window'
dump('reports/trade_window.json', V.run(mk, D, cache, out2, seen_from=D0 + 8 * H, seen_to=D0 + 21 * H, **kw))
dump('reports/agg_window.json', A.run(mk, D, cache, out2, seen_from=D0 + 6 * H, seen_to=D0 + 22 * H, **kw))
bad = Web(); bad.put(TURL % ('SOLUSDT', 'SOLUSDT', '2026-10-26'), TH, trade_rows(range(5, 10), D0), bad=True)
bad.put(A.VISION_AGG % ('ETHUSDT', 'ETHUSDT', '2026-10-26'), AH, agg_rows(range(500, 561), D0), bad=True)
errs = {}
for name, fn in (('trade', V.run), ('agg', A.run)):
    try:
        fn(mk, D, 'cache_bad', 'refill_bad', opener=bad, gate_wait=gate, clock_ns=lambda: 7, log=logs.append)
        errs[name] = 'no error'
    except (IOError, OSError) as e:
        errs[name] = '%s: %s' % (type(e).__name__, str(e).replace(OUT, 'OUT'))
for name, fn in (('trade', V.run), ('agg', A.run)):
    for o in ('/x/_feed_ssd/feed_v2/refill', '/x/y/sealed/day=1'):
        try:
            fn(mk, D, cache, o, **kw); errs['%s %s' % (name, o)] = 'no error'
        except ValueError as e:
            errs['%s %s' % (name, o)] = 'ValueError: %s' % e
errs['main trade rc'] = V.main(['--marks', mk, '--day', D, '--cache', cache, '--out', '/q/_feed_ssd/o'])
errs['main agg rc'] = A.main(['--marks', mk, '--day', D, '--cache', cache, '--out', '/x/sealed/day=1'])
for d in ('2026-10-26', '2026102', 'x' * 8):
    try:
        V.day_start_ns(d); errs['day %s' % d] = 'no error'
    except ValueError as e:
        errs['day %s' % d] = 'ValueError: %s' % e
dump('errors.json', errs)
dec = {}
for t in PRICES + ['1E', 'Infe', '1e5x', '-2.5E-3', '+7', '1.', '.5', 'NaN', '1e400', '0E-12']:
    try:
        dec[t] = list(V.dec_plain(lambda s: (s,), t))
    except (ValueError, ArithmeticError) as e:
        dec[t] = '%s: %s' % (type(e).__name__, e)
dump('dec_plain.json', dec)
dump('columns.json', dict(trade=V.COLS, agg=A.COLS))
def log_line(x):                                                    # a report's own sha16 names the code that wrote it (D2): left out
    x = x.replace(OUT, 'OUT')
    return x.rsplit(' ', 1)[0] if x.startswith(('REFILL ', 'AGG REFILL ')) else x


dump('web_calls.json', dict(calls=web.calls, gates=len(gates), logs=[log_line(x) for x in logs]))

# real marks files: the aggTrade holes and the windows (no network)
real = {}
for f in sorted(os.listdir(MARKS_DIR)):
    if f in ('marks_2026-10-27.tsv', 'marks_2026-10-28.tsv', 'marks_2026-10-29.tsv', 'marks_2026-10-30.tsv'):   # sealed days: fixed files
        h = A.agg_holes(os.path.join(MARKS_DIR, f))
        day = f[6:16].replace('-', ''); s0 = V.day_start_ns(day)
        real[f] = dict(symbols=len(h), gaps=sum(map(len, h.values())), ids=sum(b - a + 1 for v in h.values() for a, b, _ in v),
                       sha=hashlib.sha256(json.dumps({k: v for k, v in sorted(h.items())}).encode()).hexdigest()[:16])
dump('real_agg_holes.json', real)
print('SCENARIO %s reports 6 errors %d real marks %d calls %d gates %d' % (CODE, len(errs), len(real), len(web.calls), len(gates)))
