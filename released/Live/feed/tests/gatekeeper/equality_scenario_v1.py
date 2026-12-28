#!/usr/bin/env python3
"""equality_scenario_v1.py (Live/feed V1.3, LIVE4 31 Oct 2026; ARCHITECTURE.md 12.4, the change gate for the gatekeeper): ONE run of
the gatekeeper found in CODE over planted and real inputs, every output written under OUT. Run it with the old edition's code and with
this home's code/, then equality_gate_v1.py compares the two folders byte for byte. CODE is a V1.2 folder (tree/team/FEED/code: the two
gatekeeper files) or a V1.3 code/; the scenario calls only the names both have (V3: decide, gate_lag, tail_rows, feed2_rows, read_gate,
write_gate, tick, main; V4: decide_v4, write_max, recv_max, feed_rows, read_machine, add_machine, tick, main).
  rules     seeded random rows through gate_lag (3,000), decide (3,000), decide_v4 (3,000), write_max and recv_max: every answer, or the
            exception's type and text
  readers   planted health files (garbage lines, a torn last line, JSON that is not an object, a cut by max_bytes) through tail_rows,
            feed2_rows and feed_rows; planted gates through read_gate; planted machine files through read_machine and add_machine
  ticks     3 hours of minutes across midnight: V4's tick each minute (flags RESEARCH_ALWAYS_RUN and IGNORE_RECV_LAG set, aged and
            removed; a load spike; write lag, receive lag rising, drop bursts, a dead stream, a stopped disk, a stale gap) and V3's tick
            on the same health with the old recorder's journal as its fallback: each answer, and the gate folders as they end
  entries   main without arguments (argparse's refusal) and each entry imported without FEED_V2_HEALTH (the start refusal)
  real      (HEALTH_DIR given) the recorder's health files of 27-30 Oct (sealed days, fixed): decide_v4 at every minute (the last 10 rows,
            planted calm samples, the gate's state carried), and every 5th minute V3's and V4's ticks on the last 61 rows (only the fields
            the gate reads are kept, so a point writes about 60 KB)
No network, no wall clock (the clock is passed in), no iostat (samples are passed in). FEED_V2_HEALTH is set to a folder inside OUT.
USE: python3 -B equality_scenario_v1.py CODE OUT [HEALTH_DIR]"""
import calendar
import contextlib
import hashlib
import io
import json
import os
import random
import subprocess
import sys
import time

CODE, OUT = (os.path.abspath(x) for x in sys.argv[1:3])
HEALTH = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else None
os.makedirs(OUT); os.chdir(OUT)                       # relative paths from here on: the outputs name no run folder
os.makedirs('f2_default'); os.environ['FEED_V2_HEALTH'] = 'f2_default'
sys.path.insert(0, CODE)
import feed_gatekeeper as G3                          # noqa: E402
import feed_gatekeeper_v4 as G4                       # noqa: E402

HEAVY = ('trade', 'aggTrade', 'depth')


def dump(name, obj):
    d = os.path.dirname(name)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(name, 'w') as f:
        json.dump(obj, f, sort_keys=True, default=repr); f.write('\n')


def call(fn, *a, **k):
    try:
        r = fn(*a, **k)
        return list(r) if isinstance(r, tuple) else r
    except Exception as e:                            # the same exception, type and text, in both editions
        return 'EXC %s: %s' % (type(e).__name__, e)


def utc(t):
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))


def t_of(u):
    return calendar.timegm(time.strptime(u, '%Y-%m-%dT%H:%M:%SZ'))


def write_rows(path, rows, mtime, tail=''):
    with open(path, 'w') as f:
        for r in rows:
            f.write((r if isinstance(r, str) else json.dumps(r)) + '\n')
        f.write(tail)
    os.utime(path, (mtime, mtime))


# ---------------------------------------------------------------- rules: seeded random inputs
rnd = random.Random(20261031)
WHY = ['bookTicker lag p99 1392 ms', 'trades lag p99 1501 ms', 'depthdiff lag p99 1030 ms', 'aggTrade lag p99 2000 ms', 'kline x', '',
       'bookTicker', 7, None]


def lag_row():
    core = {}
    if rnd.random() < 0.9:
        core['lag_red'] = rnd.choice([True, False, None, 1, 0, 'yes'])
    c = rnd.random()
    if c < 0.7:
        core['lag_why'] = [rnd.choice(WHY) for _ in range(rnd.randint(0, 3))]
    elif c < 0.8:
        core['lag_why'] = None
    if rnd.random() < 0.5:
        core['stall_red'] = rnd.choice([True, False])
    shape = rnd.randint(0, 2)
    return core if shape == 0 else {'utc': 'x', 'feed': core} if shape == 1 else {'a': {'b': core, 'c': [1]}, 'utc': None}


rules = {'gate_lag': [], 'decide': [], 'decide_v4': [], 'write_recv': []}
for _ in range(3000):
    r = lag_row()
    rules['gate_lag'].append([call(G3.gate_lag, r), call(G3.gate_lag, r, ignore=()), call(G3.gate_lag, r, ignore=('bookTicker', 'trades'))])
for _ in range(3000):
    n = rnd.choice([0, 1, 2, 3, 10, 29, 30, 31, 59, 60, 61, 75, 90])
    p_l, p_s = rnd.random() * 0.7, rnd.random() * 0.06
    rows = [{'utc': str(i), 'lag': rnd.random() < p_l, 'stall': rnd.random() < p_s} for i in range(n)]
    cur = rnd.choice(['RUN', 'PAUSE', 'garbage'])
    kw = {} if rnd.random() < 0.6 else dict(window=rnd.randint(5, 40), lag_max=rnd.randint(0, 20), stall_rows=rnd.randint(1, 5), calm_rows=rnd.randint(10, 70))
    rules['decide'].append(call(G3.decide, rows, cur, **kw))

NOW = 1_761_177_600 + 12 * 3600


def v2_row(t, wl=None, rl=None, fs=50.0, drops=0, disk=False, missing=()):
    st = {}
    for s in HEAVY:
        if s in missing:
            continue
        st[s] = {'lag_ms': {'p99': rl if rl is not None else 200.0}, 'write_lag_ms': {'p99': wl if wl is not None else 100.0}, 'frames_s': fs}
    st['bookTicker'] = {'lag_ms': {'p99': 9000.0}, 'write_lag_ms': {'p99': 900.0}, 'frames_s': 9.0}
    r = {'utc': utc(t), 'streams': st, 'conns': {'A': {'drops': drops}, 'B': {'drops': 0}}}
    if disk is not None:
        r['disk_stopped'] = disk
    return r


for _ in range(3000):
    n = rnd.choice([0, 1, 2, 3, 5, 10, 12])
    now = NOW + rnd.randint(-30, 30)
    rows = []
    for k in range(n - 1, -1, -1):
        t = now - 60 * k - rnd.choice([0, 5, 30, 200, 400])
        wl = rnd.choice([50.0, 120.0, 299.0, 300.0, 450.0, 500.0, 501.0, 900.0, None])
        rl = rnd.choice([100.0, 400.0, 501.0, 700.0, 1200.0, None])
        r = v2_row(t, wl=wl, rl=rl, missing=rnd.choice([(), (), ('depth',), HEAVY]))
        if wl is None and rnd.random() < 0.5:
            for s in r['streams']:
                r['streams'][s]['write_lag_ms'] = {}
        if rnd.random() < 0.02:
            r.pop('utc')
        rows.append(r)
    if rnd.random() < 0.3 and n >= 3:                                   # receive lag rising over the last 3 rows
        base = rnd.choice([300.0, 450.0, 600.0])
        for j, r in enumerate(rows[-3:]):
            for s in HEAVY:
                if s in r['streams']:
                    r['streams'][s]['lag_ms'] = {'p99': base + 100.0 * j}
    loads = [dict(t=now - 60 * k + rnd.choice([0, 0, 20]), load1=rnd.choice([1.0, 8.0, 11.9, 12.0, 15.0, 20.0, 20.5, 35.0]),
                  idle_pct=rnd.choice([None, 10.0, 29.9, 30.0, 55.0, 90.0])) for k in range(rnd.choice([0, 1, 4, 5, 6, 8]) - 1, -1, -1)]
    cur = rnd.choice(['RUN', 'PAUSE'])
    rules['decide_v4'].append(call(G4.decide_v4, rows, loads, cur, now, ignore_recv=rnd.random() < 0.3))
    if rows:
        rules['write_recv'].append([call(G4.write_max, rows[-1]), call(G4.recv_max, rows[-1])])
dump('rules.json', rules)

# ---------------------------------------------------------------- readers: planted files
os.makedirs('readers')
rd = {}
old_rows = [json.dumps({'utc': 'r%d' % i, 'feed': {'lag_red': i % 3 == 0, 'lag_why': ['bookTicker lag p99 1 ms'] if i % 2 else [], 'stall_red': i % 17 == 0}})
            for i in range(80)]
write_rows('readers/old_a.jsonl', old_rows[:40] + ['garbage', ''] + old_rows[40:], NOW, tail='{"utc": "torn')
write_rows('readers/old_int.jsonl', old_rows[:70] + ['5'] + old_rows[70:], NOW)                        # JSON, not an object (one kind)
v2 = [json.dumps(v2_row(NOW - 60 * (90 - i), drops=(i // 7) * (3 if i % 11 == 0 else 1), fs=0.0 if i == 85 else 50.0,
                        rl=1500.0 if 60 <= i < 70 else None)) for i in range(91)]
write_rows('readers/v2_a.jsonl', v2[:50] + ['{bad json', '[1, 2]'] + v2[50:], NOW, tail='{"utc": "to')
write_rows('readers/v2_list.jsonl', v2[:20] + ['[1, 2]'] + v2[20:30], NOW)                             # a list row inside the window
for name in ('old_a', 'old_int'):
    p = 'readers/%s.jsonl' % name
    for n in (1, 3, 60, 200):
        rd['tail_rows %s %d' % (name, n)] = call(G3.tail_rows, p, n)
    rd['tail_rows %s cut' % name] = call(G3.tail_rows, p, 60, max_bytes=1500)
    rd['tail_rows %s ignore none' % name] = call(G3.tail_rows, p, 60, ignore=())
for name in ('v2_a', 'v2_list'):
    p = 'readers/%s.jsonl' % name
    for n in (1, 2, 10, 60, 120):
        rd['feed2_rows %s %d' % (name, n)] = call(G3.feed2_rows, p, n)
        rd['feed_rows %s %d' % (name, n)] = [hashlib.sha256(json.dumps(x, sort_keys=True).encode()).hexdigest()[:16] if isinstance(x, dict) else x
                                            for x in call(G4.feed_rows, p, n)]
    rd['feed2_rows %s cut' % name] = call(G3.feed2_rows, p, 60, max_bytes=40_000)
rd['feed2_rows missing'] = call(G3.feed2_rows, 'readers/none.jsonl', 5)
for name, body in (('run', 'RUN\n'), ('lower', 'pause\nx'), ('spaces', '  run  \n'), ('garbage', 'go\n'), ('empty', ''), ('bytes', b'\xff\xfe\n')):
    p = 'readers/gate_%s.txt' % name
    with open(p, 'wb') as f:
        f.write(body if isinstance(body, bytes) else body.encode())
    rd['read_gate %s' % name] = call(G3.read_gate, p)
rd['read_gate missing'] = call(G3.read_gate, 'readers/gate_none.txt')
with open('readers/machine.tsv', 'w') as f:
    f.write('t\tload1\tidle_pct\n' + ''.join('%d\t%.2f\t%s\n' % (NOW - 60 * k, k / 3.0, '' if k % 4 == 0 else '%.1f' % (k * 1.5)) for k in range(70, 0, -1)))
    f.write('x\t1\t2\n1\t2\n')
rd['read_machine 5'] = call(G4.read_machine, 'readers/machine.tsv', 5)
rd['read_machine 100'] = call(G4.read_machine, 'readers/machine.tsv', 100)
rd['read_machine none'] = call(G4.read_machine, 'readers/none.tsv', 5)
rd['add_machine'] = call(G4.add_machine, 'readers/machine.tsv', dict(t=NOW, load1=3.25, idle_pct=None))
rd['add_machine keep 3'] = call(G4.add_machine, 'readers/machine.tsv', dict(t=NOW + 60, load1=30.0, idle_pct=12.34), keep=3)
dump('readers.json', rd)

# ---------------------------------------------------------------- ticks: 3 hours of minutes across midnight
T0 = 1_761_436_800 - 90 * 60                          # 2025-10-25T22:30:00Z: the day turns at minute 90
for d in ('ticks/f2', 'ticks/journal', 'ticks/stops4', 'ticks/stops3'):
    os.makedirs(d)
for st in ('ticks/stops4', 'ticks/stops3'):
    with open(st + '/BACKFILL_GATE.txt', 'w') as f:
        f.write('RUN\n# planted\n')
log = []
drops = 0
for i in range(180):
    t = T0 + 60 * i
    day = time.strftime('%Y-%m-%d', time.gmtime(t))
    if not (120 <= i < 128):                          # minutes 120-127: the recorder writes no row (stale at 125)
        wl = 650.0 if i in (20, 21, 140) else 280.0 if 100 <= i < 110 else 100.0
        rl = 400.0 + 150.0 * (i - 40) if 40 <= i < 44 else 1600.0 if 60 <= i < 78 else 200.0
        drops += 4 if i in (50, 51) else 0
        r = v2_row(t, wl=wl, rl=rl, drops=drops, fs=0.0 if i == 160 else 50.0, disk=True if i == 170 else False)
        p = 'ticks/f2/health_%s.jsonl' % day
        with open(p, 'a') as f:
            f.write(json.dumps(r) + '\n')
        os.utime(p, (t, t))
    if i % 2 == 0 and i < 150:                        # the old recorder's journal, every 2nd minute until 150 (V3's fallback)
        p = 'ticks/journal/feed_%s.jsonl' % day
        with open(p, 'a') as f:
            f.write(json.dumps({'utc': utc(t), 'feed': {'lag_red': i % 5 == 0, 'lag_why': ['trades lag p99 1100 ms'], 'stall_red': i == 140}}) + '\n')
        os.utime(p, (t, t))
    for fl, on, off, age in (('RESEARCH_ALWAYS_RUN', 60, 100, 0), ('IGNORE_RECV_LAG', 70, 175, 0)):
        p = 'ticks/stops4/' + fl
        if i == on:
            with open(p, 'w') as f:
                f.write('planted\n')
            os.utime(p, (t, t))
        if i == off and os.path.exists(p):
            os.rename(p, p + '.off_%d' % i)
    if i == 150 and os.path.exists('ticks/stops4/IGNORE_RECV_LAG'):
        os.utime('ticks/stops4/IGNORE_RECV_LAG', (t - 13 * 3600, t - 13 * 3600))       # aged past 12 h
    load1, idle = (26.0, 18.0) if 30 <= i < 36 else (14.0, 60.0) if 36 <= i < 39 else (3.0, 75.0)
    now = t + 5
    a4 = call(G4.tick, 'ticks/journal', 'ticks/stops4/BACKFILL_GATE.txt', now=now, feed2_dir='ticks/f2', sample=dict(t=now, load1=load1, idle_pct=idle))
    a3 = call(G3.tick, 'ticks/journal', 'ticks/stops3/BACKFILL_GATE.txt', now, feed2_dir='ticks/f2')
    a3s = call(G3.tick, 'ticks/journal', 'ticks/stops3/BACKFILL_GATE.txt', now, stale_s=90, feed2_dir='ticks/f2') if i % 30 == 0 else None
    log.append([i, utc(now), a4, a3, a3s])
dump('ticks.json', log)

# ---------------------------------------------------------------- entries: the refusals
ent = {}
for name, m in (('V3', G3), ('V4', G4)):
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        try:
            m.main([]); ent[name + ' main []'] = 'no exit'
        except SystemExit as e:
            ent[name + ' main []'] = 'SystemExit %s' % e.code
    ent[name + ' main [] stderr'] = err.getvalue()
for mod in ('feed_gatekeeper', 'feed_gatekeeper_v4'):
    env = {k: v for k, v in os.environ.items() if k != 'FEED_V2_HEALTH'}; env['PYTHONDONTWRITEBYTECODE'] = '1'
    p = subprocess.run([sys.executable, '-B', '-c', 'import sys; sys.path.insert(0, sys.argv[1]); import %s' % mod, CODE],
                       capture_output=True, text=True, env=env)
    ent['import %s without FEED_V2_HEALTH' % mod] = [p.returncode, p.stdout, p.stderr.strip().splitlines()[-1:]]
dump('entries.json', ent)

# ---------------------------------------------------------------- real: the recorder's health of 27-30 Oct
real = {}
if HEALTH:
    for d in ('real/f2', 'real/journal', 'real/stops3', 'real/stops4'):
        os.makedirs(d)
    for st in ('real/stops3', 'real/stops4'):
        with open(st + '/BACKFILL_GATE.txt', 'w') as f:
            f.write('RUN\n# planted\n')

    def slim(r):
        o = {k: r[k] for k in ('utc', 'disk_stopped') if k in r}
        if 'conns' in r:
            o['conns'] = {c: ({'drops': v['drops']} if isinstance(v, dict) and 'drops' in v else {}) for c, v in (r['conns'] or {}).items()} \
                if isinstance(r['conns'], dict) else r['conns']
        if 'streams' in r:
            o['streams'] = {s: {k: v[k] for k in ('lag_ms', 'write_lag_ms', 'frames_s') if k in v} if isinstance(v, dict) else v
                            for s, v in (r['streams'] or {}).items()} if isinstance(r['streams'], dict) else r['streams']
        return o
    for day in ('2026-10-27', '2026-10-28', '2026-10-29', '2026-10-30'):
        src = os.path.join(HEALTH, 'health_%s.jsonl' % day)
        if not os.path.exists(src):
            real[day] = 'missing'; continue
        rows = []
        with open(src, 'rb') as f:
            for line in f:
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    pass
        dec, cur, ticks = [], 'RUN', []
        for i, r in enumerate(rows):
            if not isinstance(r, dict) or 'utc' not in r:
                dec.append([i, 'no utc']); continue
            now = t_of(r['utc']) + 5
            loads = [dict(t=now - 60 * k, load1=3.0, idle_pct=70.0) for k in range(5, -1, -1)]
            s = call(G4.decide_v4, rows[max(0, i - 9):i + 1], loads, cur, now)
            dec.append([i, s]); cur = s[0] if isinstance(s, list) else cur
            if i % 5 == 0:
                p = 'real/f2/health_%s.jsonl' % day
                write_rows(p, [slim(x) for x in rows[max(0, i - 60):i + 1] if isinstance(x, dict)], now)
                a3 = call(G3.tick, 'real/journal', 'real/stops3/BACKFILL_GATE.txt', now, feed2_dir='real/f2')
                a4 = call(G4.tick, 'real/journal', 'real/stops4/BACKFILL_GATE.txt', now=now, feed2_dir='real/f2', sample=dict(t=now, load1=3.0, idle_pct=70.0))
                ticks.append([i, r['utc'], a3, a4])
        dump('real/decide_v4_%s.json' % day, dec); dump('real/ticks_%s.json' % day, ticks)
        states = [x[1][0] for x in dec if isinstance(x[1], list)]
        real[day] = dict(rows=len(rows), decisions=len(dec), pause=states.count('PAUSE'), run=states.count('RUN'), ticks=len(ticks),
                         tick_pause=sum(1 for x in ticks if isinstance(x[3], list) and x[3][0] == 'PAUSE'))
dump('real.json', real)
print('SCENARIO %s rules %d readers %d ticks %d entries %d real %s' % (CODE, sum(map(len, rules.values())), len(rd), len(log), len(ent),
                                                                      ' '.join('%s:%s' % (k, v if isinstance(v, str) else '%d/%dP' % (v['decisions'], v['pause'])) for k, v in sorted(real.items())) or '-'))
