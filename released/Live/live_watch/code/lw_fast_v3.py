"""lw_fast_v3.py (Live/live_watch V1.2.4, LIVE4 27 Nov 2026; the owner: no text storage) = v2 + an export with no text file this hour is
judged from the typed binary's sidecars (live_inputs V0_14_2 ll_store_v2: export_HH.r<run>.last.json beside each Arrow part: per code its newest
minute, rows, non-empty values, lag p50 and max): the same age, lag and cells, from one small file per part. v2 text: lw_fast_v2.py (Live/live_watch V1.2.1, LIVE4 27 Nov 2026) = v1 + (1) every ALERT / RECOVERED also as a macOS notification (osascript, the
logged-in user's session; settings NOTIFY=macos, empty = off) so an alert reaches a person without an agent session; (2) a RESTART REQUEST file
OUT/RESTART_REQUEST_<name>.json when an export is RED for RESTART_AFTER (settings, minutes; 0 = never) minutes in a row: the monitor stays
read-only, the owning service's guard acts on the file. v1 text: lw_fast_v1.py (Live/live_watch V1.2, LIVE4 27 Nov 2026; the owner via coordinator ). The once-a-minute check, beside the hourly report. Why V1.1.3 missed 26-27 Nov: it ran hourly
judged an export by its newest KNOWN_AT (live_inputs main kept publishing late rows, so known_at looked fresh while as_of was 2 h behind), and its
21-22 chronic independence REDs hid a new one.
Per export (the FAST list in the settings: name|path|codes|lag_amber_s|lag_red_s): from the newest complete rows of the current hour file (read
backwards, at most 4 MB): lag = known_at - as_of (p50 and max over the rows of the newest as_of), age = now - newest as_of, cells = the number of
(code, coin) of the newest as_of whose value is not NaN (the codes listed, or all). Level: RED when lag max > red or age > red + 60 s (a
minute-end code is up to 60 s old by design), AMBER the same with amber.
Two RED minutes in a row = an ALERT: one line to the alert file and to the board (hb/LIVE4.txt), again every 15 minutes while RED, and RECOVERED
when it clears. State in STATE_FAST.json (OWN). Prints one line per export. No restart here: an action belongs to the owner's tool (the plan's 2d).
USE: python3 -B lw_fast_v3.py <settings env>"""
import json, os, sys, time
import numpy as np

COLS = ('code', 'coin', 'as_of_us', 'known_at_us', 'value', 'stale', 'side', 'setting')


def settings(p):
    s = {}
    for ln in open(p):
        ln = ln.strip()
        if ln and not ln.startswith('#') and '=' in ln:
            k, v = ln.split('=', 1); s[k] = v
    return s


def tail_rows(path, max_bytes=4 << 20):
    sz = os.path.getsize(path)
    with open(path, 'rb') as f:
        f.seek(max(0, sz - max_bytes)); b = f.read()
    lines = b.split(b'\n')[1:-1] if sz > max_bytes else b.split(b'\n')[:-1]
    out = []
    for ln in lines:
        x = ln.split(b'\t')
        if len(x) < 5 or x[0].startswith(b'#') or x[0] == b'code': continue
        try: out.append((x[0].decode(), x[1].decode(), int(x[2]), int(x[3]), x[4].decode()))
        except ValueError: continue
    return out


def newest_file(root, now_s):
    for k in (0, 1):
        g = time.gmtime(now_s - k * 3600)
        p = os.path.join(root, 'day=%s' % time.strftime('%Y%m%d', g), 'export_%s.tsv' % time.strftime('%H', g))
        if os.path.exists(p): return p
    return None


def sidecars(root, now_s):
    import glob
    out = []
    for k in (0, 1):
        g = time.gmtime(now_s - k * 3600)
        out += glob.glob(os.path.join(root, 'day=%s' % time.strftime('%Y%m%d', g), 'export_%s.r*.last.json' % time.strftime('%H', g)))
        if out: return out
    return out


def judge_bin(name, files, codes, amber, red, now_s):
    """v3: the same judgement from the sidecars (newest minute per code)"""
    cs = {}
    for f in files:
        try: j = json.load(open(f))
        except Exception: continue
        for c, x in j.get('codes', {}).items():
            if (not codes or c in codes) and (c not in cs or x['as_of_us'] > cs[c]['as_of_us']): cs[c] = x
    if not cs: return dict(name=name, level='RED', why='no row of %s in the newest binary part' % (codes or 'any code'), path=files[0] if files else '')
    top = max(x['as_of_us'] for x in cs.values()); N = [x for x in cs.values() if x['as_of_us'] == top]
    age = now_s - top / 1e6; lmax = max(x['lag_max_s'] for x in N); lp50 = float(np.median([x['lag_p50_s'] for x in N]))
    cells = sum(x['nonempty'] for x in N); rows = sum(x['rows'] for x in N)
    lev = 'RED' if (lmax > red or age > red + 60) else 'AMBER' if (lmax > amber or age > amber + 60) else 'GREEN'
    return dict(name=name, level=lev, top=top, why='newest as_of %s: age %.0f s, lag p50 %.1f s max %.1f s, cells %d of %d (lag AMBER over %d s, RED over %d s; age + 60 s; binary)'
                % (time.strftime('%H:%M:%SZ', time.gmtime(top / 1e6)), age, lp50, lmax, cells, rows, amber, red), path=files[0])


def judge(name, root, codes, amber, red, now_s):
    """v3: the text file and the binary sidecars both judged when both exist (the hour of the switch to binary only has both); the one
    with the newer minute wins"""
    sc = sidecars(root, now_s); b = judge_bin(name, sc, codes, amber, red, now_s) if sc else None
    t = judge_text(name, root, codes, amber, red, now_s)
    if b is None: return t
    if t.get('top') is None or (b.get('top') or 0) >= t['top']: return b
    return t


def judge_text(name, root, codes, amber, red, now_s):
    p = newest_file(root, now_s)
    if p is None:
        return dict(name=name, level='RED', why='no export file this hour or the last', path=root)
    R = tail_rows(p)
    if codes: R = [r for r in R if r[0] in codes]
    if not R: return dict(name=name, level='RED', why='no row of %s in the newest file' % (codes or 'any code'), path=p)
    top = max(r[2] for r in R); N = [r for r in R if r[2] == top]
    lags = np.array([(r[3] - r[2]) / 1e6 for r in N]); age = now_s - top / 1e6
    cells = sum(1 for r in N if r[4] not in ('NaN', 'nan', ''))
    lmax = float(lags.max())                                             # lag: known_at - as_of; age: a minute-end code is up to 60 s old by design
    lev = 'RED' if (lmax > red or age > red + 60) else 'AMBER' if (lmax > amber or age > amber + 60) else 'GREEN'
    return dict(name=name, level=lev, top=top, why='newest as_of %s: age %.0f s, lag p50 %.1f s max %.1f s, cells %d of %d (lag AMBER over %d s, RED over %d s; age + 60 s)'
                % (time.strftime('%H:%M:%SZ', time.gmtime(top / 1e6)), age, float(np.median(lags)), float(lags.max()), cells, len(N), amber, red), path=p)


def main(argv):
    s = settings(argv[0]); now = time.time(); out_dir = s['OUT']; os.makedirs(out_dir, exist_ok=True)
    sp = os.path.join(out_dir, 'STATE_FAST.json')
    try: st = json.load(open(sp))
    except Exception: st = {}
    alerts = []; lines = []
    for item in s.get('FAST', '').split(';'):
        if not item.strip(): continue
        name, root, codes, amber, red = item.split('|')
        r = judge(name, root, set(c for c in codes.split(',') if c), int(amber), int(red), now)
        lines.append('%-5s fast %s: %s %s' % (r['level'], r['name'], r['why'], r['path']))
        k = st.get(name, {'reds': 0, 'alerted': 0})
        if r['level'] == 'RED':
            k['reds'] += 1
            if k['reds'] >= 2 and now - k.get('alerted', 0) >= 900:
                alerts.append('ALERT %s: %s' % (name, r['why'])); k['alerted'] = now
        else:
            if k.get('alerted'): alerts.append('RECOVERED %s: %s' % (name, r['why']))
            k = {'reds': 0, 'alerted': 0}
        ra = int(s.get('RESTART_AFTER', '0') or 0)
        if ra and k.get('reds', 0) >= ra:
            rq = os.path.join(out_dir, 'RESTART_REQUEST_%s.json' % name)
            if not os.path.exists(rq):
                json.dump({'name': name, 'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now)), 'reds': k['reds'], 'why': r['why']}, open(rq + '.tmp', 'w')); os.replace(rq + '.tmp', rq)
                alerts.append('RESTART REQUESTED %s after %d RED minutes' % (name, k['reds']))
        st[name] = k
    json.dump(st, open(sp + '.tmp', 'w')); os.replace(sp + '.tmp', sp)
    stamp = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now))
    with open(os.path.join(out_dir, 'FAST_%s.tsv' % time.strftime('%Y%m%d', time.gmtime(now))), 'a') as f:
        for ln in lines: f.write('%s\t%s\n' % (stamp, ln))
    for a in alerts:
        if s.get('NOTIFY') == 'macos':
            import subprocess
            msg = a.replace('"', "'")[:180]
            subprocess.run(['/usr/bin/osascript', '-e', 'display notification "%s" with title "LIVE ALERT"' % msg], capture_output=True, timeout=10)
        for p in (os.path.join(out_dir, 'ALERTS.tsv'), s.get('BOARD', '')):
            if p:
                with open(p, 'a') as f: f.write('%s LIVE_WATCH FAST %s\n' % (stamp, a))
    print('\n'.join(lines + alerts))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
