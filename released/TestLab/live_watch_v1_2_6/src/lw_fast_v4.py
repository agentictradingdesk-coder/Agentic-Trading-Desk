"""lw_fast_v4.py (Live/live_watch V1_2_6) = lw_fast_v3.py of LIVE_LIVE_WATCH_V1_2_5 + a fill judgement.

V1_2_5 judged each live export by lag and age only, so the outage of 15 Dec 02:15-02:20Z (0 of 170 cells) showed GREEN.
V1_2_6 also judges the "cells N of M" the check already writes (ARCHITECTURE 6.3, rulings 1 and 3):
  share       = N / M of the first "cells N of M" of a line (M > 0); a line without it has no share.
  window      = the file's own FAST lines with now - FILL_WINDOW_H h <= t < now (the judged line left out).
  usual       = median share of the window; 1.0 (fixed) with fewer than FILL_MIN_LINES shares or a median of 0.
  normal low  = the window's non-zero shares sorted, element floor(n * FILL_LOW_PCT / 100); 1.0 with fewer than
                FILL_MIN_LINES of them or a usual of 0.
  AMBER       = share / usual < FILL_AMBER and share < normal low.
  RED         = share / usual < FILL_RED and the line before's share / usual < FILL_RED (the line before: the file's
                newest earlier line in the window, whatever it holds; without a share it breaks the run).
The written level is the worst of the V1_2_5 level and the fill level; the why text gains
"; fill N of M = x of usual y" (with " (fixed: ...)" when the usual is fixed).
Everything else (lag, age, binary sidecars, STATE_FAST.json, alerts, notification, restart request) is V1_2_5's.

USE: python3 -B lw_fast_v4.py <settings env>                                  (live, once a minute)
     python3 -B lw_fast_v4.py --replay <settings env> <day YYYYMMDD> <out tsv>   (re-judge a stored day; writes only <out tsv>)
Exit 0 done, 2 refused (bad FILL_* setting, bad replay arguments), before any line is written.
"""
import glob
import json
import os
import re
import subprocess
import sys
import time

import numpy as np

COLS = ('code', 'coin', 'as_of_us', 'known_at_us', 'value', 'stale', 'side', 'setting')
CELLS = re.compile(r'cells (\d+) of (\d+)')
STAMP = re.compile(r'(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)Z')
DAY_TEXT = re.compile(r'(\d{4})(\d\d)(\d\d)')
RANK = {'GREEN': 0, 'AMBER': 1, 'RED': 2}
WORDS = ('GREEN', 'AMBER', 'RED')
DAY_S = 86400
INF = float('inf')
FILL_DEFAULTS = {'FILL_AMBER': 0.90, 'FILL_RED': 0.50, 'FILL_WINDOW_H': 24.0, 'FILL_MIN_LINES': 30.0, 'FILL_LOW_PCT': 1.0}


class Refused(Exception):
    """A refusal before any line is written (exit 2)."""


# ---------------------------------------------------------------- L1 settings

def settings(p):
    """key=value lines of the settings file (V1_2_5): read as text, nothing executed."""
    s = {}
    with open(p) as fh:
        for raw in fh:
            ln = raw.strip()
            if ln and not ln.startswith('#') and '=' in ln:
                k, v = ln.split('=', 1)
                s[k] = v
    return s


def setting_number(s, key):
    """The FILL_* key as a finite number; absent or empty takes the ask's value (D7); not a number is refused."""
    text = s.get(key, '').strip()
    if not text:
        return FILL_DEFAULTS[key]
    try:
        x = float(text)
    except ValueError:
        raise Refused('%s=%s is not a number' % (key, text)) from None
    if x != x or abs(x) == INF:
        raise Refused('%s=%s is not a finite number' % (key, text))
    return x


def fill_settings(s):
    """The five FILL_* settings checked (6.5); a dict amber, red, window_s, min_lines, low_pct."""
    amber, red = setting_number(s, 'FILL_AMBER'), setting_number(s, 'FILL_RED')
    hours, min_lines = setting_number(s, 'FILL_WINDOW_H'), setting_number(s, 'FILL_MIN_LINES')
    low_pct = setting_number(s, 'FILL_LOW_PCT')
    if not 0 < amber <= 1:
        raise Refused('FILL_AMBER=%s must be a share in (0, 1]' % amber)
    if not 0 < red <= 1:
        raise Refused('FILL_RED=%s must be a share in (0, 1]' % red)
    if red > amber:
        raise Refused('FILL_RED=%s is over FILL_AMBER=%s' % (red, amber))
    if hours < 1:
        raise Refused('FILL_WINDOW_H=%s is under 1 hour' % hours)
    if min_lines < 1 or min_lines != int(min_lines):
        raise Refused('FILL_MIN_LINES=%s must be a whole number of at least 1' % min_lines)
    if not 0 <= low_pct < 100:
        raise Refused('FILL_LOW_PCT=%s must be at least 0 and under 100' % low_pct)
    return {'amber': amber, 'red': red, 'window_s': hours * 3600, 'min_lines': int(min_lines), 'low_pct': low_pct}


# ---------------------------------------------------------------- L2 readers (V1_2_5)

def tail_rows(path, max_bytes=4 << 20):
    """The complete rows of the last max_bytes of a text export (V1_2_5)."""
    sz = os.path.getsize(path)
    with open(path, 'rb') as f:
        f.seek(max(0, sz - max_bytes))
        b = f.read()
    lines = b.split(b'\n')[1:-1] if sz > max_bytes else b.split(b'\n')[:-1]
    out = []
    for ln in lines:
        x = ln.split(b'\t')
        if len(x) < 5 or x[0].startswith(b'#') or x[0] == b'code':
            continue
        try:
            out.append((x[0].decode(), x[1].decode(), int(x[2]), int(x[3]), x[4].decode()))
        except ValueError:
            continue
    return out


def newest_file(root, now_s):
    """The text export of this hour or the last (V1_2_5)."""
    for k in (0, 1):
        g = time.gmtime(now_s - k * 3600)
        p = os.path.join(root, 'day=%s' % time.strftime('%Y%m%d', g), 'export_%s.tsv' % time.strftime('%H', g))
        if os.path.exists(p):
            return p
    return None


def sidecars(root, now_s):
    """The binary parts' sidecars of this hour or the last (V1_2_5)."""
    out = []
    for k in (0, 1):
        g = time.gmtime(now_s - k * 3600)
        out += glob.glob(os.path.join(root, 'day=%s' % time.strftime('%Y%m%d', g), 'export_%s.r*.last.json' % time.strftime('%H', g)))
        if out:
            return out
    return out


def level_of(lmax, age, amber, red):
    """V1_2_5's lag/age level."""
    if lmax > red or age > red + 60:
        return 'RED'
    if lmax > amber or age > amber + 60:
        return 'AMBER'
    return 'GREEN'


def judge_bin(name, files, codes, amber, red, now_s):
    """V1_2_5: the judgement from the sidecars (newest minute per code)."""
    cs = {}
    for f in files:
        if not f.endswith('.last.json'):
            continue
        try:
            with open(f) as fh:
                j = json.load(fh)
        except (OSError, ValueError):
            continue
        for c, x in j.get('codes', {}).items():
            if (not codes or c in codes) and (c not in cs or x['as_of_us'] > cs[c]['as_of_us']):
                cs[c] = x
    if not cs:
        return {'name': name, 'level': 'RED', 'why': 'no row of %s in the newest binary part' % (codes or 'any code'),
                'path': files[0] if files else ''}
    top = max(x['as_of_us'] for x in cs.values())
    newest = [x for x in cs.values() if x['as_of_us'] == top]
    age = now_s - top / 1e6
    lmax = max(x['lag_max_s'] for x in newest)
    lp50 = float(np.median([x['lag_p50_s'] for x in newest]))
    cells = sum(x['nonempty'] for x in newest)
    rows = sum(x['rows'] for x in newest)
    why = ('newest as_of %s: age %.0f s, lag p50 %.1f s max %.1f s, cells %d of %d (lag AMBER over %d s, RED over %d s;'
           ' age + 60 s; binary)' % (time.strftime('%H:%M:%SZ', time.gmtime(top / 1e6)), age, lp50, lmax, cells, rows, amber, red))
    return {'name': name, 'level': level_of(lmax, age, amber, red), 'top': top, 'why': why, 'path': files[0]}


def judge_text(name, root, codes, amber, red, now_s):
    """V1_2_5: the judgement from the newest text export."""
    p = newest_file(root, now_s)
    if p is None:
        return {'name': name, 'level': 'RED', 'why': 'no export file this hour or the last', 'path': root}
    rows = tail_rows(p)
    if codes:
        rows = [r for r in rows if r[0] in codes]
    if not rows:
        return {'name': name, 'level': 'RED', 'why': 'no row of %s in the newest file' % (codes or 'any code'), 'path': p}
    top = max(r[2] for r in rows)
    newest = [r for r in rows if r[2] == top]
    lags = np.array([(r[3] - r[2]) / 1e6 for r in newest])
    age = now_s - top / 1e6
    cells = sum(1 for r in newest if r[4] not in ('NaN', 'nan', ''))
    lmax = float(lags.max())
    why = ('newest as_of %s: age %.0f s, lag p50 %.1f s max %.1f s, cells %d of %d (lag AMBER over %d s, RED over %d s;'
           ' age + 60 s)' % (time.strftime('%H:%M:%SZ', time.gmtime(top / 1e6)), age, float(np.median(lags)), lmax, cells,
                             len(newest), amber, red))
    return {'name': name, 'level': level_of(lmax, age, amber, red), 'top': top, 'why': why, 'path': p}


def judge(name, root, codes, amber, red, now_s):
    """V1_2_5: text and binary both judged when both exist; the one with the newer minute wins."""
    sc = sidecars(root, now_s)
    b = judge_bin(name, sc, codes, amber, red, now_s) if sc else None
    t = judge_text(name, root, codes, amber, red, now_s)
    if b is None:
        return t
    if t.get('top') is None or (b.get('top') or 0) >= t['top']:
        return b
    return t


def days_from_civil(y, m, d):
    """Days since 1970-01-01 of a proleptic Gregorian date (integer arithmetic)."""
    y -= m <= 2
    era = (y if y >= 0 else y - 399) // 400
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def to_epoch(text):
    """Epoch seconds of a YYYY-MM-DDTHH:MM:SSZ text, or None when it is not one."""
    hit = STAMP.fullmatch(text)
    if hit is None:
        return None
    y, mo, d, h, mi, s = (int(g) for g in hit.groups())
    if not (1 <= mo <= 12 and 1 <= d <= 31 and h < 24 and mi < 60 and s < 61):
        return None
    return days_from_civil(y, mo, d) * DAY_S + h * 3600 + mi * 60 + s


def parse_fast_line(line):
    """(t, stamp, level, rest, name, n, m) of a stored FAST line, or None when it does not parse; n, m None without cells."""
    if '\t' not in line:
        return None
    stamp, field = line.rstrip('\n').split('\t', 1)
    t = to_epoch(stamp)
    parts = field.split(None, 1)
    if t is None or len(parts) != 2 or parts[0] not in RANK:
        return None
    rest = parts[1]
    bits = rest.split(' ', 1)
    if len(bits) != 2 or ':' not in bits[1]:
        return None
    hit = CELLS.search(field)
    n, m = (int(hit.group(1)), int(hit.group(2))) if hit else (None, None)
    return t, stamp, parts[0], rest, bits[1].split(':', 1)[0], n, m


def read_fast_lines(out_dir, day):
    """Parsed lines of OUT/FAST_<day>.tsv in file order; a missing or unreadable file gives none, a bad line is skipped."""
    try:
        with open(os.path.join(out_dir, 'FAST_%s.tsv' % day), errors='replace') as fh:
            parsed = [parse_fast_line(ln) for ln in fh if ln.strip()]
    except OSError:
        return []
    return [p for p in parsed if p is not None]


def days_between(start_s, end_s):
    """YYYYMMDD of every UTC day from the day of start_s to the day of end_s."""
    first, last = int(start_s // DAY_S), int(end_s // DAY_S)
    return [time.strftime('%Y%m%d', time.gmtime(k * DAY_S)) for k in range(first, last + 1)]


# ---------------------------------------------------------------- L3 compute

def share_of(n, m):
    """N / M, or None without a count or with M = 0."""
    if n is None or not m:
        return None
    return n / m


def history_index(lines):
    """name -> (times int64, shares float64 with NaN for no share), stable by time."""
    by = {}
    for p in sorted(lines, key=lambda r: r[0]):
        times, shares = by.setdefault(p[4], ([], []))
        times.append(p[0])
        s = share_of(p[5], p[6])
        shares.append(np.nan if s is None else s)
    return {k: (np.array(v[0], dtype=np.int64), np.array(v[1], dtype=np.float64)) for k, v in by.items()}


def window_of(index, name, t, window_s):
    """(shares of the window [t - window_s, t), the line before's share or NaN) of one file."""
    times, shares = index.get(name, (np.zeros(0, dtype=np.int64), np.zeros(0)))
    lo = int(np.searchsorted(times, t - window_s, side='left'))
    hi = int(np.searchsorted(times, t, side='left'))
    prev = float(shares[hi - 1]) if hi > lo else float('nan')
    return shares[lo:hi], prev


def usual_fill(win, min_lines):
    """(usual, fixed text, sorted shares): the median share, fixed 1.0 under min_lines shares or a median of 0."""
    valid = win[~np.isnan(win)]
    srt = np.sort(valid)
    k = len(srt)
    if k < min_lines:
        return 1.0, ' (fixed: %d lines of history, under FILL_MIN_LINES)' % k, srt
    h = k // 2
    usual = float(srt[h]) if k % 2 else (float(srt[h - 1]) + float(srt[h])) / 2
    if usual == 0:
        return 1.0, ' (fixed: usual 0)', srt
    return usual, '', srt


def normal_low(srt, usual_zero, low_pct, min_lines):
    """Element floor(n * low_pct / 100) of the n non-zero sorted shares; 1.0 under min_lines of them or a usual of 0."""
    nz = srt[srt > 0]
    if usual_zero or len(nz) < min_lines:
        return 1.0
    return float(nz[int(len(nz) * low_pct // 100)])


def fill_level(share, prev, usual, low, amber, red):
    """RED: this and the line before both under red of this usual; AMBER: ratio under amber and share under its low."""
    if prev == prev and share / usual < red and prev / usual < red:
        return 'RED'
    if share / usual < amber and share < low:
        return 'AMBER'
    return 'GREEN'


def worst(a, b):
    """The worse of two level words."""
    return WORDS[max(RANK[a], RANK[b])]


def judge_fill(index, name, t, n, m, cfg):
    """(fill word, fill text) of a line of name at time t with cells n of m; ('GREEN', '') without a share."""
    share = share_of(n, m)
    if share is None:
        return 'GREEN', ''
    win, prev = window_of(index, name, t, cfg['window_s'])
    usual, fixed, srt = usual_fill(win, cfg['min_lines'])
    low = normal_low(srt, fixed == ' (fixed: usual 0)', cfg['low_pct'], cfg['min_lines'])
    word = fill_level(share, prev, usual, low, cfg['amber'], cfg['red'])
    return word, '; fill %d of %d = %.2f of usual %.3f%s' % (n, m, share / usual, usual, fixed)


# ---------------------------------------------------------------- L4 writers / L5 entry

def notify(s, a):
    """A macOS notification of one alert when NOTIFY=macos (V1_2_5, 10 s time-out)."""
    if s.get('NOTIFY') == 'macos':
        msg = a.replace('"', "'")[:180]
        subprocess.run(['/usr/bin/osascript', '-e', 'display notification "%s" with title "LIVE ALERT"' % msg],
                       capture_output=True, timeout=10, check=False)


def load_state(out_dir):
    """STATE_FAST.json in out_dir, or {} when missing or unreadable (V1_2_5)."""
    sp = os.path.join(out_dir, 'STATE_FAST.json')
    try:
        with open(sp) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def write_json(path, obj):
    """obj to path through a .tmp file (V1_2_5)."""
    with open(path + '.tmp', 'w') as fh:
        json.dump(obj, fh)
    os.replace(path + '.tmp', path)


def live(argv):
    """One live check of every FAST item (V1_2_5 + fill); appends the FAST lines."""
    if len(argv) != 1:
        raise Refused('usage: lw_fast_v4.py <settings env> | --replay <settings env> <day YYYYMMDD> <out tsv>')
    s = settings(argv[0])
    cfg = fill_settings(s)
    now = time.time()
    out_dir = s['OUT']
    os.makedirs(out_dir, exist_ok=True)
    hist = [p for d in days_between(now - cfg['window_s'], now) for p in read_fast_lines(out_dir, d)]
    index = history_index(hist)
    sp = os.path.join(out_dir, 'STATE_FAST.json')
    st = load_state(out_dir)
    alerts, lines = [], []
    ra = int(s.get('RESTART_AFTER', '0') or 0)
    for item in s.get('FAST', '').split(';'):
        if not item.strip():
            continue
        name, root, codes, amber, red = item.split('|')
        r = judge(name, root, {c for c in codes.split(',') if c}, int(amber), int(red), now)
        level, why = r['level'], r['why']
        hit = CELLS.search(why)
        if hit:
            word, text = judge_fill(index, name, now, int(hit.group(1)), int(hit.group(2)), cfg)
            level, why = worst(level, word), why + text
        lines.append('%-5s fast %s: %s %s' % (level, r['name'], why, r['path']))
        k = st.get(name, {'reds': 0, 'alerted': 0})
        if level == 'RED':
            k['reds'] += 1
            if k['reds'] >= 2 and now - k.get('alerted', 0) >= 900:
                alerts.append('ALERT %s: %s' % (name, why))
                k['alerted'] = now
        else:
            if k.get('alerted'):
                alerts.append('RECOVERED %s: %s' % (name, why))
            k = {'reds': 0, 'alerted': 0}
        if ra and k.get('reds', 0) >= ra:
            rq = os.path.join(out_dir, 'RESTART_REQUEST_%s.json' % name)
            if not os.path.exists(rq):
                write_json(rq, {'name': name, 'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now)), 'reds': k['reds'], 'why': why})
                alerts.append('RESTART REQUESTED %s after %d RED minutes' % (name, k['reds']))
        st[name] = k
    write_json(sp, st)
    stamp = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now))
    with open(os.path.join(out_dir, 'FAST_%s.tsv' % time.strftime('%Y%m%d', time.gmtime(now))), 'a') as f:
        for ln in lines:
            f.write('%s\t%s\n' % (stamp, ln))
    for a in alerts:
        notify(s, a)
        for p in (os.path.join(out_dir, 'ALERTS.tsv'), s.get('BOARD', '')):
            if p:
                with open(p, 'a') as f:
                    f.write('%s LIVE_WATCH FAST %s\n' % (stamp, a))
    print('\n'.join(lines + alerts))
    return 0


def day_start(day):
    """Epoch seconds of 00:00Z of a YYYYMMDD text, or None when it is not a real date."""
    hit = DAY_TEXT.fullmatch(day)
    if hit is None:
        return None
    y, m, d = (int(g) for g in hit.groups())
    if not (1 <= m <= 12 and 1 <= d <= 31):
        return None
    t0 = days_from_civil(y, m, d) * DAY_S
    return t0 if time.strftime('%Y%m%d', time.gmtime(t0)) == day else None


def replay_line(p, index, cfg):
    """The re-judged output line of one stored parsed line: worst of stored and fill level, why + fill text."""
    t, stamp, stored, rest, name, n, m = p
    word, text = judge_fill(index, name, t, n, m, cfg)
    if not text:
        return '%s\t%-5s %s\n' % (stamp, stored, rest)
    why, path = rest.rsplit(' ', 1)
    return '%s\t%-5s %s%s %s\n' % (stamp, worst(stored, word), why, text, path)


def replay(argv):
    """--replay <settings env> <day> <out tsv>: re-judge every stored line of OUT/FAST_<day>.tsv; writes only <out tsv>."""
    if len(argv) != 3:
        raise Refused('usage: lw_fast_v4.py --replay <settings env> <day YYYYMMDD> <out tsv>')
    env, day, dest = argv
    if not os.path.isfile(env):
        raise Refused('settings file %s is missing' % env)
    s = settings(env)
    cfg = fill_settings(s)
    if not s.get('OUT'):
        raise Refused('settings %s has no OUT' % env)
    d0 = day_start(day)
    if d0 is None:
        raise Refused('day %s is not a YYYYMMDD date' % day)
    src = os.path.join(s['OUT'], 'FAST_%s.tsv' % day)
    if not os.path.isfile(src):
        raise Refused('day %s has no FAST file: %s' % (day, src))
    if os.path.exists(dest):
        raise Refused('out file %s is already there' % dest)
    judged = read_fast_lines(s['OUT'], day)
    hist = [p for d in days_between(d0 - cfg['window_s'], d0 - 1) for p in read_fast_lines(s['OUT'], d)] + judged
    index = history_index(hist)
    out = [replay_line(p, index, cfg) for p in judged]
    with open(dest, 'x') as fh:
        fh.writelines(out)
    return 0


def main(argv):
    """Live check, or --replay; exit 0 done, 2 refused before any line."""
    try:
        if argv[:1] == ['--replay']:
            return replay(argv[1:])
        return live(argv)
    except Refused as e:
        print('refused: %s' % e, file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
