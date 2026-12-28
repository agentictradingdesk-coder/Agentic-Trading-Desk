#!/usr/bin/env python3
"""u2_faces/dashboard.py -- THE DASHBOARD (UI, 23 Oct 2026
08:29 Berlin: the cleanup plan approved). One screen: is the recorder running, is the live layer running and saving, today's alarms, the
day builds, the machine. Every number names the file it was read from. READ ONLY, cheap: the recorder's last health line (its own file,
the last 64 KB), the Live tab's snapshot (cache_live/latest.json, made by u2_livesnap), the day folders' names, os counters and one ps.
NOTHING IS COMPUTED but ages (now minus a stored time) and counts. PAPER F258.

THE INTELLIGENCE DASHBOARD (UI, 27 Oct 2026; QUANT 11:49:16Z, 11:51:25Z): intel() reads the ONE file a day that QUANT's intel_day writes
<INTEL_DAYS>/day=<D>/INTEL_<D>.json, the newest day whose RECEIPT_INTEL_<D>.json says COMPLETE or PARTIAL and whose intel_sha16
matches the file; the content is passed to the page UNCHANGED (contract team/RESEARCH/tools/intel_dashboard/INTEL_FOR_UI_V1.md). The
page prints it (static/dashboard.js INTEL_FMT) and computes nothing. The run-health cards above stay, one click away.

THE LAST HOUR (UI2 V2.71, Scribe, 8 Dec 2026): lasthour = u2_readers/last_hour.answer()
the live layer's newest closed hour (market, coins, P1/P2 news); the tab opens on it."""
import calendar
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEED = os.environ.get('U2_FEED_ROOT', '')               # settings (28 Oct 2026; UI2 TOOL V2: no machine path in code)
LAB_DAYS = os.environ.get('U2_LAB_DAYS', '')
LAB_DAYS_LIVE = os.environ.get('U2_LAB_DAYS_LIVE', '')
SEAL_LOGS = os.path.join(os.environ.get('U2_LIVE_STATE', ''), 'seal')
DISKS = tuple(tuple(x.split('=', 1)) for x in (os.environ.get('U2_DISKS') or 'the Mac=/').split(',') if '=' in x)   # settings U2_DISKS
PROCS = (('the recorder', 'feed_v2_main.py'), ('the live layer', 'livelayer_v1_shadow'), ('the UI', 'u2_server.py'))
INTEL_DAYS = os.environ.get('U2_INTEL_DAYS', '')   # the setting (contract: on the Mac mini)
INTEL_GOOD = ('COMPLETE', 'PARTIAL')
INTEL_VERSION = os.environ.get('U2_INTEL_VERSION') or 'intel_day_v3'      # INTEL_UI_DATA_INTERFACE_V1 s1: a good day's RECEIPT.version (28 Oct 2026)
INTEL_DAY_RE = re.compile(r'^day=(\d{8})$')
_INTEL_CACHE = {}                                                     # (path, mtime_ns, size, receipt mtime_ns) -> the answer, one a day file
INTEL_HISTORY_DAYS = 14                                               # the owner: the first version covers the last 24 h and the past 14 days
SUB = ('Is everything running? The recorder, the live layer, today\'s alarms, the day builds and the machine, on one screen. '
       'It checks again every 30 s.')


def tail_line(path, chunk=65536):
    try:
        with open(path, 'rb') as f:
            f.seek(0, 2); n = f.tell(); f.seek(max(0, n - chunk)); b = f.read()
    except OSError:
        return None
    ls = [l for l in b.split(b'\n') if l.strip()]
    for l in reversed(ls):
        try:
            return json.loads(l)
        except ValueError:
            continue
    return None


def recorder():
    fs = sorted(glob.glob(os.path.join(FEED, 'health', 'health_*.jsonl')))
    if not fs:
        return {'word': 'NO-FILE', 'why': 'no health file in %s' % os.path.join(FEED, 'health')}
    d = tail_line(fs[-1])
    if d is None:
        return {'word': 'NO-ROW', 'why': 'no readable line in %s' % fs[-1], 'read_from': fs[-1]}
    t = calendar.timegm(time.strptime(d.get('utc', '1970-01-01T00:00:00Z'), '%Y-%m-%dT%H:%M:%SZ'))
    streams = []
    for k, v in sorted((d.get('streams') or {}).items()):
        lag = v.get('lag_ms') or {}
        wl = v.get('write_lag_ms') or {}
        streams.append({'stream': k, 'per_s': v.get('frames_s'), 'lag_p50_ms': lag.get('p50'), 'lag_p99_ms': lag.get('p99'), 'write_p99_ms': wl.get('p99'),
                        'shed': v.get('shed'), 'spooled': v.get('spooled'), 'queued': v.get('queued')})
    return {'read_from': fs[-1], 'utc': d.get('utc'), 'age_s': round(time.time() - t, 1), 'symbols': d.get('symbols'),
            'cpu_pct': d.get('cpu_pct'), 'rss_mb': d.get('rss_mb'), 'disk_free_gib': round((d.get('disk_free_bytes') or 0) / 2 ** 30, 1),
            'disk_stopped': d.get('disk_stopped'), 'exits_today': d.get('exits_today'), 'marks': d.get('marks'),
            'seal_failed': d.get('seal_failed'), 'seal_queue': d.get('seal_queue'), 'streams': streams}


def live_layer():
    import u2_faces.livelayer as LL
    s, ran = LL.fresh()
    if not s:
        return {'word': 'NO-SNAPSHOT', 'why': 'the Live tab has not read the live layer yet', 'read_from': LL.CACHE}
    m = s.get('meta') or {}; sh = s.get('shadow') or {}
    wall = m.get('wall_ns')
    fires = s.get('fires') or []
    per = {}
    for f in fires:
        per[f.get('alarm')] = per.get(f.get('alarm'), 0) + 1
    return {'read_from': os.path.join(LL.CACHE, 'latest.json'), 'version': m.get('version'), 'coins': len(m.get('coins') or []),
            'save_age_s': round(time.time() - wall / 1e9, 1) if wall else None, 'status': sh.get('status', ''),
            'alarm_lines': [l for l in (sh.get('other') or []) if 'ALARM' in l or 'FAIL' in l],
            'counts': m.get('counts') or {}, 'fires_n': len(fires), 'fires_by': per,
            'fires_last': sorted(fires, key=lambda f: f.get('as_of_us') or 0)[-6:]}


def day_builds():
    def days(root):
        return sorted(os.path.basename(p)[4:] for p in glob.glob(os.path.join(root, 'day=*')))
    lab, live = days(LAB_DAYS), days(LAB_DAYS_LIVE)
    seals = sorted(glob.glob(os.path.join(SEAL_LOGS, 'seal_*.log')))
    last_seal = ''
    if seals:
        try:
            with open(seals[-1]) as f:
                last_seal = [l for l in f.read().splitlines() if l.strip()][-1][:300]
        except (OSError, IndexError):
            last_seal = ''
    return {'lab_days': {'newest': lab[-1] if lab else None, 'n': len(lab), 'read_from': LAB_DAYS},
            'lab_days_live': {'newest': live[-1] if live else None, 'n': len(live), 'read_from': LAB_DAYS_LIVE},
            'last_seal': {'line': last_seal, 'read_from': seals[-1] if seals else SEAL_LOGS}}


def machine():
    disks = []
    for name, p in DISKS:
        if not os.path.ismount(p):                                    # LAB1 MUST 06:34:59Z: an empty /Volumes folder is not the disk
            disks.append({'disk': name, 'free_gib': None, 'used_pct': None, 'state': '✖ not mounted'}); continue
        try:
            u = shutil.disk_usage(p)
            disks.append({'disk': name, 'free_gib': round(u.free / 2 ** 30, 1), 'used_pct': round(100.0 * u.used / u.total, 1), 'state': '● mounted'})
        except OSError as ex:
            disks.append({'disk': name, 'free_gib': None, 'used_pct': None, 'state': '✖ %s' % ex})
    procs = []
    try:
        out = subprocess.run(['ps', '-axo', 'pid=,rss=,pcpu=,command='], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        out = ''
    for name, key in PROCS:
        rows = [l.split(None, 3) for l in out.splitlines() if key in l and 'grep' not in l]
        rows = [r for r in rows if len(r) == 4]
        if rows:
            procs.append({'what': name, 'running': True, 'n': len(rows), 'rss_mb': round(sum(int(r[1]) for r in rows) / 1024.0),
                          'cpu_pct': round(sum(float(r[2]) for r in rows), 1)})
        else:
            procs.append({'what': name, 'running': False})
    return {'disks': disks, 'load': [round(x, 2) for x in os.getloadavg()], 'cores': os.cpu_count(), 'procs': procs,
            'read_from': 'os.getloadavg, shutil.disk_usage, ps'}


def _intel_one(folder, d):
    """One day folder: (answer, None) when it is good, (None, why) when it is passed over."""
    rp = os.path.join(folder, 'RECEIPT_INTEL_%s.json' % d)
    fp = os.path.join(folder, 'INTEL_%s.json' % d)
    try:
        rs, fs = os.stat(rp), os.stat(fp)
    except OSError:
        return None, ('no receipt' if not os.path.isfile(rp) else 'no INTEL file')
    key = (fp, fs.st_mtime_ns, fs.st_size, rs.st_mtime_ns)
    if key in _INTEL_CACHE:
        return _INTEL_CACHE[key], None
    try:
        with open(rp) as h:
            rec = json.load(h)
    except (OSError, ValueError):
        return None, 'receipt not readable'
    st = rec.get('status') if isinstance(rec, dict) else None
    if st not in INTEL_GOOD:
        return None, 'receipt status %s' % st
    if INTEL_VERSION and rec.get('version') != INTEL_VERSION:
        return None, 'receipt version %s, not %s' % (rec.get('version'), INTEL_VERSION)
    try:
        with open(fp, 'rb') as h:
            raw = h.read()
    except OSError:
        return None, 'INTEL file not readable'
    sha = hashlib.sha256(raw).hexdigest()[:16]
    if sha != rec.get('intel_sha16'):
        return None, 'file sha16 %s is not the receipt intel_sha16 %s' % (sha, rec.get('intel_sha16'))
    try:
        data = json.loads(raw)
    except ValueError:
        return None, 'INTEL file is not JSON'
    if not isinstance(data, dict) or str(data.get('day')) != d:
        return None, 'the file names day %s, its folder %s' % (data.get('day') if isinstance(data, dict) else '?', d)
    ans = {'day': d, 'status': st, 'read_from': fp, 'sha16': sha,
           'file_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(fs.st_mtime)),
           'receipt': {k: rec.get(k) for k in ('status', 'intel_sha16', 'code_sha16s', 'settings_sha16', 'coins', 'reasons')},
           'data': data}
    for k in [k for k in _INTEL_CACHE if k[0] == fp]:                 # a rewritten file has a new key: its old answer goes
        del _INTEL_CACHE[k]
    _INTEL_CACHE[key] = ans
    return ans, None


def _history_row(ans):
    """One day of the trend lines: every single-number reading AS STORED in that day's file (market and per coin); lists (the hourly
    liquidations) are not repeated here, the newest day's file carries them."""
    D = ans['data']
    scalar = (int, float, str, bool)

    def cells(block, plain):                                          # reading cells -> their value; plain scalars (market) as they are
        out = {}
        for k, v in (block or {}).items():
            if isinstance(v, dict) and 'value' in v:
                if not isinstance(v.get('value'), (list, dict)):
                    out[k] = v.get('value')
            elif plain and (v is None or isinstance(v, scalar)):
                out[k] = v
        return out

    def coin(r):                                                      # INTEL_UI_DATA_INTERFACE_V1 s11: + every scalar of derived, unchanged
        out = cells(r, False)
        d = r.get('derived') if isinstance(r, dict) else None
        if isinstance(d, dict):
            out['derived'] = {k: v for k, v in d.items() if v is None or isinstance(v, scalar)}
        return out
    return {'day': ans['day'], 'status': ans['status'], 'sha16': ans['sha16'], 'market': cells(D.get('market'), True),
            'coins': {c: coin(r) for c, r in (D.get('coins') or {}).items() if isinstance(r, dict)}}


def intel(root=None):
    """The newest good day of the intelligence file, its content unchanged, and why each newer day was passed over."""
    root = root or INTEL_DAYS
    try:
        names = os.listdir(root)
    except OSError as ex:
        return {'word': 'NO-FOLDER', 'why': '%s: %s' % (type(ex).__name__, ex), 'read_from': root}
    days = sorted((m.group(1) for m in (INTEL_DAY_RE.match(n) for n in names) if m and os.path.isdir(os.path.join(root, m.group(0)))),
                  reverse=True)
    skipped, newest, hist = [], None, []
    for d in days:
        ans, why = _intel_one(os.path.join(root, 'day=' + d), d)
        if ans is None:
            if newest is None:
                skipped.append({'day': d, 'why': why})
            continue
        if newest is None:
            newest = ans
        hist.append(_history_row(ans))
        if len(hist) >= INTEL_HISTORY_DAYS:
            break
    if newest is not None:
        hist.reverse()                                                # oldest first, the newest day last
        return dict(newest, skipped=skipped, history=hist)
    return {'word': 'NO-DAY', 'why': 'no day folder with a COMPLETE or PARTIAL receipt in %s' % root, 'read_from': root, 'skipped': skipped}


def last_hour():
    """V2.71 (Scribe, 8 Dec 2026): the Last hour view, u2_readers/last_hour.answer()"""
    import sys
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import u2_readers.last_hour as LASTH
    return LASTH.answer()


def dashboard(params):
    t0 = time.time()
    out = {'title': 'Dashboard', '_face_js': '/static/dashboard.js', '_sub': SUB}
    for k, fn in (('intel', intel), ('lasthour', last_hour), ('recorder', recorder), ('live', live_layer), ('days', day_builds), ('machine', machine)):
        try:
            out[k] = fn()
        except Exception as ex:                                        # noqa: BLE001  (said on the card, never silent)
            out[k] = {'word': 'BREAK', 'why': '%s: %s' % (type(ex).__name__, ex)}
    out['now_utc'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    out['read_ms'] = int((time.time() - t0) * 1000)
    return out


ROUTES = [('/dashboard/', dashboard)]
