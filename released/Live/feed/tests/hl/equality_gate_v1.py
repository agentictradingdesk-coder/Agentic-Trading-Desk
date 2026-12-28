#!/usr/bin/env python3
"""equality_gate_v1.py (Live/feed V1.6, LIVE4 31 Oct 2026; ARCHITECTURE.md 12.4, the change gate of FEED-HL): two OUT folders of
equality_scenario_v1.py (the old edition's code and this home's code/, or this code twice) are EQUAL when they hold the same folders
and files and every file is the same bytes, but for the by-design differences below, each CHECKED before it is masked:
  PID     the process id: health/hl_health_<D>.jsonl 'pid' and the 'up:' line of RUN.txt (', pid <n>' at its end). Checked: an integer,
          one value in the whole OUT (one scenario process), the up lines' value = the health rows' value.
  MEMORY  the process memory measured at each health row: 'rss_mb' (a number, or null when ps cannot measure) and 'arrow'.'allocated_mb'
          and 'arrow'.'peak_mb' (numbers >= 0). The pool's 'backend' and every other key and value of the row must be equal.
Nothing else is masked: the live parts (.arrow) and their fsync logs, the marks, the state files, the lock, the client frames (the
subscriptions), the info requests, the signed library's sha16s, the keep-list, the rest of RUN.txt are compared byte for byte, and a
health line's JSON must be the same text once PID and MEMORY are put back as placeholders (key order, spacing, every other value).
USE: python3 -B equality_gate_v1.py <OLD_OUT> <NEW_OUT>   (exit 0 = EQUAL)
     python3 -B equality_gate_v1.py --teeth             (the gate's own planted differences: each must be caught; exit 0)"""
import json
import os
import re
import shutil
import sys
import tempfile

UP = re.compile(r'^(  up: .*, pid )(\S+)$')


def listing(top):
    files, dirs = {}, set()
    for d, ds, fs in os.walk(top):
        for x in ds:
            dirs.add(os.path.relpath(os.path.join(d, x), top))
        for x in fs:
            p = os.path.join(d, x)
            with open(p, 'rb') as f:
                files[os.path.relpath(p, top)] = f.read()
    return files, dirs


def is_health(rel):
    return os.path.basename(rel).startswith('hl_health_') and rel.endswith('.jsonl')


def num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def mask_health(data, pids, why, rel):
    out = []
    for k, line in enumerate(data.decode('utf-8').splitlines()):
        try:
            h = json.loads(line)
        except ValueError:
            why.append('%s line %d is not JSON' % (rel, k + 1)); return None
        if not isinstance(h, dict) or not isinstance(h.get('arrow'), dict):
            why.append('%s line %d: no arrow object' % (rel, k + 1)); return None
        p, r, a = h.get('pid'), h.get('rss_mb'), h['arrow']
        if not (isinstance(p, int) and not isinstance(p, bool) and p > 0):
            why.append('%s line %d: pid %r is not a process id' % (rel, k + 1, p)); return None
        if not (r is None or (num(r) and r >= 0)):
            why.append('%s line %d: rss_mb %r is not a memory size' % (rel, k + 1, r)); return None
        for key in ('allocated_mb', 'peak_mb'):
            if key not in a or not (num(a[key]) and a[key] >= 0):
                why.append('%s line %d: arrow.%s %r is not a memory size' % (rel, k + 1, key, a.get(key))); return None
        if json.dumps(h, sort_keys=True) != line:
            why.append('%s line %d: not the recorder\'s own JSON text (sorted keys, its spacing)' % (rel, k + 1)); return None
        pids.add(p)
        h['pid'] = '<pid>'; h['rss_mb'] = '<mb>'; a['allocated_mb'] = '<mb>'; a['peak_mb'] = '<mb>'
        out.append(json.dumps(h, sort_keys=True))
    return out


def mask_run(data, pids, why):
    out = []
    for line in data.decode('utf-8').splitlines():
        m = UP.match(line)
        if m:
            if not m.group(2).isdigit():
                why.append('RUN.txt up line pid %r is not a process id' % m.group(2)); return None
            pids.add(int(m.group(2))); line = m.group(1) + '<pid>'
        out.append(line)
    return out


def compare(old, new):
    fo, do = listing(old); fn, dn = listing(new); why = []
    for x in sorted(do ^ dn):
        why.append('folder only in %s: %s' % ('old' if x in do else 'new', x))
    for x in sorted(set(fo) ^ set(fn)):
        why.append('file only in %s: %s' % ('old' if x in fo else 'new', x))
    same = masked = 0; pid_o, pid_n = set(), set()
    for x in sorted(set(fo) & set(fn)):
        if is_health(x):
            a, b = mask_health(fo[x], pid_o, why, 'old ' + x), mask_health(fn[x], pid_n, why, 'new ' + x)
        elif x == 'RUN.txt':
            a, b = mask_run(fo[x], pid_o, why), mask_run(fn[x], pid_n, why)
        else:
            if fo[x] == fn[x]: same += 1
            else: why.append('differs: %s' % x)
            continue
        if a is None or b is None: continue
        if fo[x] == fn[x]: same += 1
        elif a == b: masked += 1
        else:
            k = next((i for i, (u, v) in enumerate(zip(a, b)) if u != v), min(len(a), len(b)))
            why.append('differs: %s (line %d, beyond PID and MEMORY)' % (x, k + 1))
    for side, p in (('old', pid_o), ('new', pid_n)):
        if len(p) > 1: why.append('%s: %d process ids in one OUT (one scenario process wants one): %s' % (side, len(p), sorted(p)))
    return why, same, masked, len(fo)


def teeth():
    """each planted difference must make the gate say NOT EQUAL; a PID- or MEMORY-only difference is EQUAL"""
    t = tempfile.mkdtemp(prefix='hl_teeth_', dir=os.environ.get('TMPDIR')); bad = []
    row = {'utc': '2026-10-31T00:00:31Z', 'pid': 111, 'rss_mb': 78.9, 'coins': 5, 'fatal': None,
           'conn': {'frames': 29, 'connects': 4, 'drops': 3, 'silent': 1, 'drop_why': {'WsClosed:silent 60 s': 1}, 'last_error': None, 'sessions': 4},
           'streams': {'hl_trade': {'rows_written': 10, 'queued': 0, 'last_T': 1793404740100}}, 'router': {'rows_hl_trade': 10},
           'unlisted': {}, 'arrow': {'backend': 'mimalloc', 'allocated_mb': 0.0, 'peak_mb': 0.0}}
    try:
        def tree(name, **edit):
            d = os.path.join(t, name); os.makedirs(os.path.join(d, 'roots', 'A', 'health')); os.makedirs(os.path.join(d, 'roots', 'A', 'live', 'hour=2026103023'))
            r = json.loads(json.dumps(row))
            for k, v in edit.items():
                obj, key = (r['arrow'], k[6:]) if k.startswith('arrow_') else (r['streams']['hl_trade'], k[7:]) if k.startswith('stream_') else (r, k)
                obj[key] = v
            with open(os.path.join(d, 'roots', 'A', 'health', 'hl_health_2026-10-31.jsonl'), 'w') as f:
                f.write(json.dumps(r, sort_keys=True) + '\n')
            with open(os.path.join(d, 'roots', 'A', 'live', 'hour=2026103023', 'hl_trade.r1.arrow'), 'wb') as f:
                f.write(b'ARROW1' + bytes(range(64)))
            with open(os.path.join(d, 'RUN.txt'), 'w') as f:
                f.write('RUN record rc 0\n  up: 5 coins, <WS>, root <TMP>/A, pid %s\n' % edit.get('pid', 111))
            return d
        base = tree('base')

        def case(name, want_equal, edit=None, **kw):
            d = tree(name, **kw)
            if edit: edit(d)
            why = compare(base, d)[0]
            if (not why) != want_equal:
                bad.append('%s: gate said %s' % (name, 'EQUAL' if not why else 'NOT EQUAL (%s)' % why[0]))

        def sub(rel, a, b):
            def ed(d):
                p = os.path.join(d, rel); s = open(p).read(); assert a in s, (rel, a); open(p, 'w').write(s.replace(a, b, 1))
            return ed

        def flip(d):
            p = os.path.join(d, 'roots', 'A', 'live', 'hour=2026103023', 'hl_trade.r1.arrow'); b = bytearray(open(p, 'rb').read()); b[9] ^= 1
            open(p, 'wb').write(bytes(b))
        H = os.path.join('roots', 'A', 'health', 'hl_health_2026-10-31.jsonl')
        case('same', True)
        case('pid_only', True, pid=222)
        case('memory_only', True, rss_mb=150.25, arrow_allocated_mb=3.5, arrow_peak_mb=9.0)
        case('rss_unmeasured', True, rss_mb=None)
        case('part_byte', False, flip)
        case('rows_written', False, stream_rows_written=9)
        case('backend', False, arrow_backend='jemalloc')
        case('pid_not_int', False, pid='111')
        case('rss_text', False, rss_mb='78.9')
        case('peak_negative', False, arrow_peak_mb=-1.0)
        case('pid_split', False, sub('RUN.txt', 'pid 111', 'pid 333'))
        case('up_text', False, sub('RUN.txt', '5 coins', '6 coins'))
        case('health_spacing', False, sub(H, '"coins": 5', '"coins":5'))
        case('extra_file', False, lambda d: open(os.path.join(d, 'roots', 'A', 'x.tsv'), 'w').write('x'))
        case('missing_folder', False, lambda d: shutil.rmtree(os.path.join(d, 'roots', 'A', 'live')))
        case('extra_key', False, extra=1)
    finally:
        shutil.rmtree(t, ignore_errors=True)
    for b in bad:
        print('TOOTH MISSING ' + b)
    print('TEETH %s: 16 planted cases' % ('PASS' if not bad else 'FAIL'))
    return 1 if bad else 0


def main(a):
    if a == ['--teeth']:
        return teeth()
    if len(a) != 2:
        print(__doc__); return 2
    why, same, masked, n = compare(a[0], a[1])
    for w in why[:40]:
        print('  ' + w)
    print('EQUAL %s: %d files, %d byte-identical, %d equal but PID and MEMORY (checked), %d differences' % (
        'PASS' if not why else 'FAIL', n, same, masked, len(why)))
    return 0 if not why else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
