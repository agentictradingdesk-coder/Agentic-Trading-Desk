#!/usr/bin/env python3
"""equality_scenario_v1.py (Live/feed V1.4, LIVE4 V71 31 Oct 2026; ARCHITECTURE.md 12.4, the change gate for the HEALTH service): ONE
run of the health found in CODE over planted and real inputs, every output written under OUT. Run it with the old edition's code and
with this home's code/, then equality_gate_v1.py compares the two folders byte for byte. CODE is V1.3's release_v17_1_1 (the entry
feed_v17_1_health_main.py, which swaps HP.H for the V1.7.1 table at import) or a V1.4 code/ (the same entry name, one table). The
scenario imports only the entry and reaches the rest through it: HP = M.HP (the process module), H = HP.H (the table it judges with),
RP = HP.RP, PU = HP.PU; numbers are read from whichever of HP, hc_l0_base, H or M holds them.
  rules     the table's levels on grids around every limit (liveness of every stream, lag, clock, write lag), 4,000 seeded Tracker
            steps per dwell, the reducer; the process, disk, memory and seal levels; the numbers themselves
  readers   last_health_row on planted files: garbage lines, a torn last line, JSON that is not an object, rows without utc, a tail cut
            by TAIL_BYTES, yesterday's file after midnight, no file
  planted   2 h 50 min of 5 s cycles across midnight (26 -> 27 Oct, three hour ends): FEED-A health rows a minute (lag spikes, stalled
            rows, memory up, a 3 min gap, garbage), its 5 s pulse (counters stopping, the pulse gone for 4 min), FEED-HL rows (stopped
            for 4 min), seal markers on time, late and missing, RECV epochs and parts (two processes, one part missing, one late), disks
            (dropping under the floors, unreadable, missing), the clock offsets of a seeded clock_fn (None, over 50, over 250 ms):
            every cycle's answer, HEALTH_NOW.json, the alert files and the RECV_P99 files
  entries   main([]) (argparse's refusal), the import without FEED_DISKS (the start refusal), FEED_DISKS=NONE and a list, build() on a
            planted settings file (its Health's fields; the clock function by name), run() for 3 cycles on a planted clock
  real      (HEALTH_DIR given) the recorders' health_<D>.jsonl and hl_health_<D>.jsonl of 27-30 Oct (sealed days, fixed), replayed one
            cycle a minute (5 s after each FEED-A row; the rows written as they arrive, only the fields health reads kept); with RECV_DIR,
            the real RECV_EPOCH/RECV_HIST files of 30 Oct hours 10-12 placed when the recorder wrote them: every cycle's sha16 and status,
            the full answer each hour, the alert files, HEALTH_NOW.json and RECV_P99 at the end of each day
No network, no wall clock: time.time_ns (RECV_P99's written_at and committed_at), time.time and time.sleep (run) and shutil.disk_usage
are replaced in this process by planted ones; clock_fn is planted. FEED_DISKS is set before the entry is imported.
identity.json holds the code identity the entry gives (V1.3: sha16 of RELEASE_V1_7_1_1.tsv beside it; V1.4: code_sha16 of code/): the
gate checks it and every RECV_P99 .ok's code_sha16 line against it, and compares all other bytes.
USE: python3 -B equality_scenario_v1.py CODE OUT [HEALTH_DIR [RECV_DIR]]"""
import calendar
import collections
import contextlib
import hashlib
import io
import json
import os
import random
import shutil
import subprocess
import sys
import time

CODE, OUT = (os.path.abspath(x) for x in sys.argv[1:3])
HEALTH = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else None
RECV = os.path.abspath(sys.argv[4]) if len(sys.argv) > 4 else None
os.makedirs(OUT); os.chdir(OUT)                       # relative paths from here on: the outputs name no run folder
os.environ['FEED_DISKS'] = 'wdblack=disk/wd,seagate8=disk/missing'
sys.path.insert(0, CODE)
import feed_v17_1_health_main as M                    # noqa: E402  (V1.3: swaps HP.H = H1 at import; V1.4: one table)
HP = M.HP; H = HP.H; RP = HP.RP; PU = HP.PU

# ---------------------------------------------------------------- the planted clocks and disks (this process only)
NOW = [0]; TICK = [0]


def fake_time_ns():
    TICK[0] += 1
    return NOW[0] * 10**9 + TICK[0] * 1000


Usage = collections.namedtuple('Usage', 'total used free')
DISK_FREE = {}                                       # path -> free GB, or an exception to raise


def fake_disk_usage(path):
    v = DISK_FREE.get(path, OSError('planted: no such disk %s' % path))
    if isinstance(v, Exception):
        raise v
    return Usage(4e12, 4e12 - v * 1e9, v * 1e9)


time.time_ns = fake_time_ns
shutil.disk_usage = fake_disk_usage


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


def const(name):
    for mod in (HP, sys.modules.get('hc_l0_base'), H, M):
        if mod is not None and hasattr(mod, name):
            return getattr(mod, name)
    return 'MISSING'


def sha16(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=repr).encode()).hexdigest()[:16]


# ---------------------------------------------------------------- rules
rnd = random.Random(20261031)
rules = {}
rules['numbers'] = {n: const(n) for n in ('GREEN', 'AMBER', 'RED', 'NAMES', 'RECOVERY_S', 'CYCLE_S', 'PROC_AMBER_S', 'PROC_RED_S',
                                           'PROC_LIMITS_S', 'DISK_FLOORS_GB', 'MEM_AMBER', 'MEM_RED', 'TAIL_BYTES', 'HL_CEILING_MB',
                                           'FORCE_FRAME_WINDOW_S', 'STREAMS')}
rules['numbers']['LAG_JUDGED'] = sorted(H.LAG_JUDGED)
grid = sorted({x / 10.0 for x in range(0, 15001, 7)} | {w * k + d for w in (3, 5, 10, 30, 60, 120, 300) for k in (1, 2, 3, 4)
                                                       for d in (-0.001, 0, 0.001)})
rules['liveness'] = {s: [H.liveness_level(s, x) for x in grid] for s in sorted(H.STREAMS)}
lag_grid = [None] + [x / 100.0 for x in range(0, 801, 3)] + [2, 2.0001, 5, 5.0001]
rules['lag'] = {s: [H.lag_level(s, x) for x in lag_grid] for s in sorted(H.STREAMS) + ['not_a_stream']}
rules['clock'] = [[o, a, H.clock_level(o, a)] for o in (None, 0, 49.999, 50, 50.001, -50.001, 249.9, 250, 250.001, -300, 1e6)
                  for a in (None, 0, 299, 300, 301, 1799, 1800, 1801)]
rules['write_lag'] = [[x, H.write_lag_level(x)] for x in (0, 249, 250, 250.5, 251, 999, 1000, 1001, 5000)]
rules['reduce'] = [[ls, H.reduce(ls)] for ls in ([], [0], [1], [2], [0, 1], [2, 0, 1], [1, 1])]
for dwell in (0, 60):
    t = H.Tracker(dwell); now = 0; seq = []
    for i in range(4000):
        now += rnd.choice((1, 5, 5, 5, 10, 30, 61))
        raw = rnd.choice((0, 0, 0, 1, 1, 2)) if i % 400 < 300 else 0
        seq.append([now, raw, t.update(now, raw)])
    rules['tracker_%d' % dwell] = seq
rules['process'] = [[a, n, call(HP.process_level, a, n)] for a in (None, 0, 30, 31, 89, 90, 91, 179, 180, 181, 1000)
                    for n in (None, 'FEED-A', 'FEED-HL', 'OTHER')]
rules['disk'] = [[k, g, call(HP.disk_level, k, g)] for k in ('mac', 'wdblack', 'seagate8', 'nope')
                 for g in (None, 0, 99.9, 100, 149.9, 150, 199.9, 200, 499.9, 500, 1e4)]
rules['mem'] = [[r, c, call(HP.mem_level, r, c)] for r in (None, 0, 600, 601, 800, 801, 2000) for c in (None, 0, 1000)]
os.makedirs('rules_root/sealed/day=20261026')
open('rules_root/sealed/day=20261026/SEALED_2026102609.ok', 'w').write('x\n')
base = calendar.timegm((2026, 10, 26, 10, 0, 0))
rules['seal'] = [[utc(base + k), call(HP.seal_level, 'rules_root', base + k)] for k in range(0, 7201, 59)]
dump('rules.json', rules)

# ---------------------------------------------------------------- readers
rd = {}
os.makedirs('readers/h')
t1 = calendar.timegm((2026, 10, 27, 0, 0, 20))
with open('readers/h/health_2026-10-26.jsonl', 'w') as f:
    f.write(json.dumps({'utc': utc(t1 - 50), 'n': 1}) + '\n' + 'garbage\n' + json.dumps({'utc': utc(t1 - 40), 'n': 2}) + '\n')
    f.write('[1, 2]\n' + json.dumps({'no_utc': 1}) + '\n' + json.dumps({'utc': 'not a time'}) + '\n' + '{"utc": "2026-10-2')
rd['yesterday_torn_tail'] = call(HP.last_health_row, 'readers/h', t1)
rd['two_days_on'] = call(HP.last_health_row, 'readers/h', t1 + 2 * 86400)
with open('readers/h/health_2026-10-27.jsonl', 'w') as f:
    for i in range(400):
        f.write(json.dumps({'utc': utc(t1 + i), 'pad': 'x' * 1500, 'i': i}) + '\n')
rd['tail_cut'] = call(HP.last_health_row, 'readers/h', t1 + 500)
with open('readers/h/hl_health_2026-10-27.jsonl', 'w') as f:
    f.write('\n\n' + json.dumps({'utc': utc(t1 + 3), 'hl': True}) + '\n\n')
rd['hl_prefix'] = call(HP.last_health_row, 'readers/h', t1 + 10, 'hl_health_')
rd['no_dir'] = call(HP.last_health_row, 'readers/none', t1)
rd['utc_s'] = [call(HP._utc_s, x) for x in ('2026-10-27T00:00:00Z', '2026-10-27 00:00:00', '', 'Z')]
dump('readers.json', rd)

# ---------------------------------------------------------------- planted: 2 h 50 min across midnight
P = 'planted'; root = P + '/feed'; hd = root + '/health'; out = P + '/out'
os.makedirs(hd); os.makedirs('disk/wd'); os.makedirs('disk/mac')
DISK_FREE.update({'disk/mac': 260.0, 'disk/wd': 900.0})
T0 = calendar.timegm((2026, 10, 26, 22, 50, 0)); T1 = T0 + 170 * 60
CLOCKS = [rnd.choice((3.0, -12.5, None, 61.0, 49.0, 300.0, -251.0, 0.0)) for _ in range(400)]
ci = [0]


def clock_fn():
    ci[0] += 1
    return CLOCKS[ci[0] % len(CLOCKS)]


# the entry's identity, as the service would write it (build() computes it; its clock_fn is replaced, never called)
os.makedirs('entry/feed/health')
dump('entry/settings.json', {'root': 'entry/feed', 'ram_ceiling_mb': 900})
b = M.build('entry/settings.json', 'entry/out')
ident = b.code_sha16
dump('identity.json', {'code_sha16': ident})
h = HP.Health(root, out, {'FEED-A': hd, 'FEED-HL': (hd, 'hl_health_')}, disks={'mac': 'disk/mac', 'wdblack': 'disk/wd',
              'seagate8': 'disk/missing'}, ceilings_mb={'FEED-A': 1024, 'FEED-HL': 400}, clock_fn=clock_fn, code_sha16=ident)
STREAMS_A = ('aggTrade', 'trade', 'forceOrder', 'bookTicker', 'depth', 'markPrice', 'ticker', 'kline1m', 'openInterest', 'topLongShort',
             'dvol', 'not_in_table')
rows_n = collections.Counter(); pulse_n = collections.Counter()


def a_row(t, k):
    st = {}
    for s in STREAMS_A:
        stalled = (s == 'openInterest' and 40 <= k % 90 < 70) or (s == 'topLongShort' and 100 <= k < 125) or (s == 'depth' and 60 <= k < 64)
        if not stalled:
            rows_n[s] += rnd.randint(1, 50)
        p99 = rnd.choice((300.0, 900.0, 2100.0, 2600.0, 5200.0, None)) if 30 <= k < 50 else rnd.choice((150.0, 400.0, 1900.0))
        st[s] = {'frames_s': 0.0 if (s == 'trade' and 80 <= k < 84) else round(rnd.uniform(0.5, 300), 2), 'rows_written': rows_n[s],
                 'lag_ms': None if s in ('openInterest',) else {'n': 9, 'p50': 100.0, 'p99': p99},
                 'write_lag_ms': {'n': 9, 'p50': 20.0, 'p99': rnd.choice((90.0, 260.0, 1100.0))}, 'queued': rnd.randint(0, 3)}
    return {'utc': utc(t), 'pid': 17266, 'rss_mb': 500 + (k % 60) * 7, 'cpu_pct': 35.0, 'streams': st}


def hl_row(t, k):
    for s in ('hl_trade', 'hl_ctx', 'hl_book'):
        rows_n[s] += 0 if 70 <= k < 74 else rnd.randint(1, 900)
    return {'utc': utc(t), 'pid': 7429, 'rss_mb': 137.0 + k % 5, 'coins': 74,
            'streams': {s: {'rows_written': rows_n[s], 'queued': 0} for s in ('hl_trade', 'hl_ctx', 'hl_book')}}


def append(path, obj):
    with open(path, 'a') as f:
        f.write((obj if isinstance(obj, str) else json.dumps(obj)) + '\n')


def seal(hh):
    d = root + '/sealed/day=' + hh[:8]; os.makedirs(d, exist_ok=True)
    open(d + '/SEALED_%s.ok' % hh, 'w').write('planted\tok\n')


def part(hh, proc, ep, n):
    hs = {s: RP.RecvHist() for s in ('aggTrade', 'trade')}
    for _ in range(n):
        hs[rnd.choice(('aggTrade', 'trade'))].add(rnd.randint(1, 3000) * 10**6, 0)
    RP.write_part(hd, hh, proc, hs, epoch=ep)


cyc = []
for hh in ('2026102620', '2026102621'):
    seal(hh)
k = 0
for now in range(T0, T1 + 1, 5):
    NOW[0] = now
    m, s5 = (now - T0) // 60, (now - T0) % 60
    if s5 == 0:
        k = m
        if not (95 <= m < 98):
            append(hd + '/health_%s.jsonl' % time.strftime('%Y-%m-%d', time.gmtime(now - 2)), a_row(now - 2, m))
        if m % 17 == 0:
            append(hd + '/health_%s.jsonl' % time.strftime('%Y-%m-%d', time.gmtime(now)), 'garbage line %d' % m)
        if not (70 <= m < 74):
            append(hd + '/hl_health_%s.jsonl' % time.strftime('%Y-%m-%d', time.gmtime(now - 1)), hl_row(now - 1, m))
    if not (110 <= m < 114):
        for s in ('aggTrade', 'forceOrder', 'kline1m', 'markPrice', 'openInterest'):
            if not (s == 'aggTrade' and 120 <= m < 123):
                pulse_n[s] += 10
        PU.write_pulse(hd, 'FEED-A', 17266, 'e1', {s: {'frames': pulse_n[s], 'rows': pulse_n[s] // 2} for s in
                                                    ('aggTrade', 'forceOrder', 'kline1m', 'markPrice', 'openInterest')}, now_ns=(now - 1) * 10**9)
    hh_now = time.strftime('%Y%m%d%H', time.gmtime(now))
    if now % 3600 == 0:                                                       # an hour starts: its epochs
        RP.write_epoch_start(hd, hh_now, 'FEED-A', 'e1')
        if hh_now in ('2026102623', '2026102700'):
            RP.write_epoch_start(hd, hh_now, 'FEED-B', 'e7')
    if now % 3600 == 5:                                                       # the hour before ends: its parts
        prev = time.strftime('%Y%m%d%H', time.gmtime(now - 3600))
        if os.path.exists(hd + '/RECV_EPOCH_%s.FEED-A.e1.start' % prev) and prev != '2026102700':
            part(prev, 'FEED-A', 'e1', 300)
        if prev == '2026102700':
            part(prev, 'FEED-B', 'e7', 50)                                   # 23: FEED-B never writes its part
    if now % 3600 == 40 and time.strftime('%Y%m%d%H', time.gmtime(now - 3600)) == '2026102700':
        part('2026102700', 'FEED-A', 'e1', 300)                              # 00: FEED-A's part 40 s late (published incomplete at 30 s)
    if now == calendar.timegm((2026, 10, 26, 23, 5, 0)):
        seal('2026102622')
    if now == calendar.timegm((2026, 10, 27, 0, 40, 0)):
        seal('2026102623')                                                    # late: AMBER from 00:15, RED from 00:30
    if now == calendar.timegm((2026, 10, 27, 1, 10, 0)):
        seal('2026102700')
    if m == 50:
        DISK_FREE['disk/mac'] = 180.0
    if m == 60:
        DISK_FREE['disk/mac'] = 140.0
    if m == 75:
        DISK_FREE['disk/wd'] = OSError('planted: unplugged')
    if m == 80:
        DISK_FREE['disk/mac'] = 260.0; DISK_FREE['disk/wd'] = 99.0
    if m == 130:
        DISK_FREE['disk/wd'] = 900.0
    o = call(h.cycle, now)
    cyc.append(o)
with open(P + '/cycles.jsonl', 'w') as f:
    for o in cyc:
        f.write(json.dumps(o, sort_keys=True, default=repr) + '\n')

# ---------------------------------------------------------------- entries
ent = {}
err = io.StringIO()
with contextlib.redirect_stderr(err):
    try:
        M.main([]); ent['main []'] = 'no exit'
    except SystemExit as e:
        ent['main []'] = 'SystemExit %s' % e.code
ent['main [] stderr'] = err.getvalue()
ent['DISKS'] = M.DISKS
for fd in (None, 'NONE', 'wdblack=/x,seagate8=/y,bad', ''):
    env = {k: v for k, v in os.environ.items() if k != 'FEED_DISKS'}; env['PYTHONDONTWRITEBYTECODE'] = '1'
    if fd is not None:
        env['FEED_DISKS'] = fd
    p = subprocess.run([sys.executable, '-B', '-c', 'import sys; sys.path.insert(0, sys.argv[1]); import feed_v17_1_health_main as M; '
                        'print(sorted(M.DISKS.items()))', CODE], capture_output=True, text=True, env=env)
    ent['import FEED_DISKS=%r' % fd] = [p.returncode, p.stdout, p.stderr.strip().splitlines()[-1:]]


def no_run_folder(x):                                 # build() makes the root absolute: the run folder is named <OUT>
    if isinstance(x, str):
        return x.replace(OUT + os.sep, '<OUT>/')
    if isinstance(x, (list, tuple)):
        return [no_run_folder(v) for v in x]
    if isinstance(x, dict):
        return {k: no_run_folder(v) for k, v in x.items()}
    return x


ent['build'] = no_run_folder({'root': b.root, 'out': b.out, 'sources': b.sources, 'disks': b.disks, 'ceil': b.ceil,
                              'clock_fn': getattr(b.clock_fn, '__name__', repr(b.clock_fn)), 'code_sha16_is_identity': b.code_sha16 == ident})
b.clock_fn = lambda: 7.0
NOW[0] = calendar.timegm((2026, 10, 27, 3, 0, 0)); clock = [float(NOW[0])]; slept = []
real_time, real_sleep = time.time, time.sleep
time.time = lambda: clock[0]


def fake_sleep(x):
    slept.append(round(x, 6)); clock[0] += x


time.sleep = fake_sleep
try:
    ent['run 3'] = call(HP.run, b, cycles=3)
finally:
    time.time, time.sleep = real_time, real_sleep
ent['run 3 slept'] = slept
dump('entries.json', ent)

# ---------------------------------------------------------------- real: the recorders' health of 27-30 Oct
real = {}
KEEP = ('utc', 'pid', 'rss_mb', 'cpu_pct', 'streams')
SKEEP = ('frames_s', 'rows_written', 'lag_ms', 'write_lag_ms', 'queued')


def slim(r):
    o = {k: r[k] for k in KEEP if k in r}
    if isinstance(o.get('streams'), dict):
        o['streams'] = {s: ({k: v[k] for k in SKEEP if k in v} if isinstance(v, dict) else v) for s, v in o['streams'].items()}
    return o


def rows_of(path):
    out_ = []
    if not os.path.exists(path):
        return None
    with open(path, 'rb') as f:
        for line in f:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if isinstance(r, dict) and isinstance(r.get('utc'), str):
                try:
                    out_.append((t_of(r['utc']), slim(r)))
                except ValueError:
                    pass
    return out_


if HEALTH:
    recv_files = sorted(os.listdir(RECV)) if RECV else []
    for day in ('2026-10-27', '2026-10-28', '2026-10-29', '2026-10-30'):
        A = rows_of(os.path.join(HEALTH, 'health_%s.jsonl' % day)); HL = rows_of(os.path.join(HEALTH, 'hl_health_%s.jsonl' % day))
        if A is None:
            real[day] = 'missing'; continue
        HL = HL or []
        R = 'real/%s' % day; rroot = R + '/feed'; rhd = rroot + '/health'; rout = R + '/out'; os.makedirs(rhd)
        DISK_FREE['real_disk'] = 500.0
        rh = HP.Health(rroot, rout, {'FEED-A': rhd, 'FEED-HL': (rhd, 'hl_health_')}, disks={'mac': 'real_disk'},
                       ceilings_mb={'FEED-A': 1024, 'FEED-HL': 400}, clock_fn=lambda: 3.0, code_sha16=ident)
        ev = sorted([(t, 0, r) for t, r in A] + [(t, 1, r) for t, r in HL], key=lambda x: (x[0], x[1]))
        # the real RECV files of this day, placed when the recorder wrote them (start at the hour, part 5 s after its end)
        placed = []
        for n in recv_files:
            hh = n.split('_')[2].split('.')[0]
            if hh[:8] != day.replace('-', ''):
                continue
            hs = calendar.timegm(time.strptime(hh, '%Y%m%d%H'))
            placed.append((hs if n.startswith('RECV_EPOCH_') else hs + 3600 + 5, n))
        placed.sort()
        ei = pi = 0; per, statuses = [], collections.Counter()
        for t, r in A:
            now = t + 5; NOW[0] = now
            while ei < len(ev) and ev[ei][0] <= now:
                et, src, er = ev[ei]; ei += 1
                append(rhd + '/%s_%s.jsonl' % ('health' if src == 0 else 'hl_health', time.strftime('%Y-%m-%d', time.gmtime(et))), er)
            while pi < len(placed) and placed[pi][0] <= now:
                shutil.copyfile(os.path.join(RECV, placed[pi][1]), os.path.join(rhd, placed[pi][1])); pi += 1
            sh = time.strftime('%Y%m%d%H', time.gmtime(now - 3600 - 5 * 60))         # every hour sealed 5 min after its end
            d_ = rroot + '/sealed/day=' + sh[:8]
            if not os.path.exists(d_ + '/SEALED_%s.ok' % sh):
                os.makedirs(d_, exist_ok=True); open(d_ + '/SEALED_%s.ok' % sh, 'w').write('replay\tok\n')
            o = call(rh.cycle, now)
            st = o.get('status') if isinstance(o, dict) else o
            statuses[str(st)] += 1
            per.append([utc(now), st, sha16(o)])
            if now // 3600 != (now + 60) // 3600:
                dump('%s/hour_%s.json' % (R, time.strftime('%H', time.gmtime(now))), o)
        dump('%s/cycles.json' % R, per)
        real[day] = dict(rows_A=len(A), rows_HL=len(HL), cycles=len(per), statuses=dict(statuses), recv_files=pi)
dump('real.json', real)
print('SCENARIO %s rules %d readers %d planted cycles %d entries %d real %s identity %s' % (
    CODE, len(rules), len(rd), len(cyc), len(ent),
    ' '.join('%s:%s' % (k_, v if isinstance(v, str) else '%d' % v['cycles']) for k_, v in sorted(real.items())) or '-', ident))
