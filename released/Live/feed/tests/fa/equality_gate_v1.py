#!/usr/bin/env python3
"""equality_gate_v1.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026; ARCHITECTURE.md 12.4, the change gate of FEED-A): two OUT folders of
equality_scenario_v1.py (the old edition's release_v17_2 entry and this home's code/, or this code twice) are EQUAL when they hold the
same folders and files and every file is the same bytes, but for the by-design differences below, each CHECKED before it is masked:
  PID     the process id: health/health_<D>.jsonl 'pid'; the 'up:' line of RUN.txt (', pid <n>, ids seeded'); the pid column of
          health/exits_<D>.tsv; the lock file feed_v2.lock ('<pid>\\n'); PULSE_FEED-A.json 'pid'. Checked: an integer > 0, ONE value
          in the whole OUT (one scenario process), the same in every place.
  MEMORY  the process memory at each health row: 'rss_mb' (a number >= 0, or null when ps cannot measure).
Nothing else is masked: the live parts (.arrow) and their fsync logs, the sealed files, MANIFEST.tsv and SEALED_<H>.ok, the RECV epochs
and parts, the marks, the alarms, the state files, the seal log, the sessions the server saw, the REST requests, the signed library's
and the formats' sha16s, the rest of RUN.txt are compared byte for byte; a health line or the pulse file must be the same JSON text
once PID and MEMORY are put back as placeholders (key order, spacing, every other value).
USE: python3 -B equality_gate_v1.py <OLD_OUT> <NEW_OUT>   (exit 0 = EQUAL)
     python3 -B equality_gate_v1.py --teeth             (the gate's own planted differences: each must be caught; exit 0)"""
import json
import os
import re
import shutil
import sys
import tempfile

UP = re.compile(r'^(  up: .*, pid )(\S+)(, ids seeded .*)$')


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


def kind(rel):
    b = os.path.basename(rel)
    if b.startswith('health_') and b.endswith('.jsonl'): return 'health'
    if b.startswith('exits_') and b.endswith('.tsv'): return 'exits'
    if b == 'feed_v2.lock': return 'lock'
    if b.startswith('PULSE_') and b.endswith('.json'): return 'pulse'
    if rel == 'RUN.txt': return 'run'
    return None


def num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def pid_ok(p):
    return isinstance(p, int) and not isinstance(p, bool) and p > 0


def mask(k, data, pids, why, rel):
    """-> the masked lines, or None (a reason appended)"""
    out = []
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        why.append('%s is not text' % rel); return None
    if k == 'lock':
        if not re.fullmatch(r'\d+\n', text):
            why.append('%s: %r is not a process id line' % (rel, text[:40])); return None
        pids.add(int(text)); return ['<pid>']
    for n, line in enumerate(text.splitlines()):
        if k in ('health', 'pulse'):
            try:
                h = json.loads(line)
            except ValueError:
                why.append('%s line %d is not JSON' % (rel, n + 1)); return None
            if not isinstance(h, dict) or not pid_ok(h.get('pid')):
                why.append('%s line %d: pid %r is not a process id' % (rel, n + 1, h.get('pid') if isinstance(h, dict) else None)); return None
            ok_text = json.dumps(h, sort_keys=True) == line if k == 'health' else True
            if not ok_text:
                why.append('%s line %d: not the recorder\'s own JSON text (sorted keys, its spacing)' % (rel, n + 1)); return None
            pids.add(h['pid']); h['pid'] = '<pid>'
            if k == 'health':
                r = h.get('rss_mb')
                if 'rss_mb' not in h or not (r is None or (num(r) and r >= 0)):
                    why.append('%s line %d: rss_mb %r is not a memory size' % (rel, n + 1, r)); return None
                h['rss_mb'] = '<mb>'
            out.append(json.dumps(h, sort_keys=True))
        elif k == 'exits':
            c = line.split('\t')
            if n == 0:
                if line != 'utc_ns\tpid\treason':
                    why.append('%s: header %r' % (rel, line)); return None
                out.append(line); continue
            if len(c) != 3 or not c[1].isdigit():
                why.append('%s line %d: no process id in column 2' % (rel, n + 1)); return None
            pids.add(int(c[1])); out.append('\t'.join([c[0], '<pid>', c[2]]))
        else:
            m = UP.match(line)
            if m:
                if not m.group(2).isdigit():
                    why.append('RUN.txt up line pid %r is not a process id' % m.group(2)); return None
                pids.add(int(m.group(2))); line = m.group(1) + '<pid>' + m.group(3)
            out.append(line)
    if k == 'pulse' and text.count('\n') != 0:
        why.append('%s: the pulse file is one JSON object, no newline' % rel); return None
    return out


def compare(old, new):
    fo, do = listing(old); fn, dn = listing(new); why = []
    for x in sorted(do ^ dn):
        why.append('folder only in %s: %s' % ('old' if x in do else 'new', x))
    for x in sorted(set(fo) ^ set(fn)):
        why.append('file only in %s: %s' % ('old' if x in fo else 'new', x))
    same = masked = 0; pid_o, pid_n = set(), set()
    for x in sorted(set(fo) & set(fn)):
        k = kind(x)
        if k is None:
            if fo[x] == fn[x]: same += 1
            else: why.append('differs: %s' % x)
            continue
        a, b = mask(k, fo[x], pid_o, why, 'old ' + x), mask(k, fn[x], pid_n, why, 'new ' + x)
        if a is None or b is None: continue
        if fo[x] == fn[x]: same += 1
        elif a == b: masked += 1
        else:
            i = next((i for i, (u, v) in enumerate(zip(a, b)) if u != v), min(len(a), len(b)))
            why.append('differs: %s (line %d, beyond PID and MEMORY)' % (x, i + 1))
    for side, p in (('old', pid_o), ('new', pid_n)):
        if len(p) > 1: why.append('%s: %d process ids in one OUT (one scenario process wants one): %s' % (side, len(p), sorted(p)))
    return why, same, masked, len(fo)


def teeth():
    """each planted difference must make the gate say NOT EQUAL; a PID- or MEMORY-only difference is EQUAL"""
    t = tempfile.mkdtemp(prefix='fa_teeth_', dir=os.environ.get('TMPDIR')); bad = []
    row = {'utc': '2026-10-31T00:00:00Z', 'pid': 111, 'rss_mb': 78.9, 'cpu_pct': 0.0, 'symbols': 2, 'sealing': None,
           'streams': {'trade': {'rows_written': 10, 'queued': 0, 'frames_s': 0.5, 'lag_ms': {'n': 3, 'p50': 40.0, 'p99': 40.0}}},
           'conns': {'TRD1A': {'frames': 9, 'connects': 3, 'drops': 2, 'drop_why': {'WsClosed:silent 100 s': 1}}}}
    try:
        def tree(name, pid=111, **edit):
            d = os.path.join(t, name); A = os.path.join(d, 'roots', 'A')
            for x in ('health', 'live/hour=2026103023', 'sealed/day=20261030'):
                os.makedirs(os.path.join(A, x))
            r = json.loads(json.dumps(row)); r['pid'] = pid
            for k, v in edit.items():
                obj, key = (r['streams']['trade'], k[7:]) if k.startswith('stream_') else (r, k)
                obj[key] = v
            with open(os.path.join(A, 'health', 'health_2026-10-31.jsonl'), 'w') as f: f.write(json.dumps(r, sort_keys=True) + '\n')
            with open(os.path.join(A, 'health', 'exits_2026-10-31.tsv'), 'w') as f: f.write('utc_ns\tpid\treason\n1793404800000000000\t%s\trun_s 400 reached\n' % pid)
            with open(os.path.join(A, 'health', 'PULSE_FEED-A.json'), 'w') as f: json.dump({'epoch': '1', 'pid': pid, 'streams': {}, 'utc_ns': 1}, f, sort_keys=True)
            with open(os.path.join(A, 'feed_v2.lock'), 'w') as f: f.write('%s\n' % pid)
            with open(os.path.join(A, 'live', 'hour=2026103023', 'trade.r1.arrow'), 'wb') as f: f.write(b'ARROW1' + bytes(range(64)))
            with open(os.path.join(A, 'sealed', 'day=20261030', 'SEALED_2026103023.ok'), 'w') as f: f.write('2026-10-31T00:06:05Z\tabc\tall 15 streams\n')
            with open(os.path.join(d, 'RUN.txt'), 'w') as f:
                f.write('RUN record rc 0\n  up: 2 symbols, 9 connections, root <TMP>/A, pid %s, ids seeded {"aggTrade": 2}\n' % pid)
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
            p = os.path.join(d, 'roots', 'A', 'live', 'hour=2026103023', 'trade.r1.arrow'); b = bytearray(open(p, 'rb').read()); b[9] ^= 1
            open(p, 'wb').write(bytes(b))
        Hf = os.path.join('roots', 'A', 'health', 'health_2026-10-31.jsonl')
        case('same', True)
        case('pid_everywhere', True, pid=222)
        case('memory_only', True, rss_mb=150.25)
        case('rss_unmeasured', True, rss_mb=None)
        case('part_byte', False, flip)
        case('rows_written', False, stream_rows_written=9)
        case('cpu', False, cpu_pct=0.1)
        case('pid_not_int', False, sub(Hf, '"pid": 111', '"pid": "111"'))
        case('rss_text', False, rss_mb='78.9')
        case('pid_split_up_line', False, sub('RUN.txt', 'pid 111,', 'pid 333,'))
        case('pid_split_lock', False, sub(os.path.join('roots', 'A', 'feed_v2.lock'), '111', '444'))
        case('pid_split_exits', False, sub(os.path.join('roots', 'A', 'health', 'exits_2026-10-31.tsv'), '\t111\t', '\t555\t'))
        case('pid_split_pulse', False, sub(os.path.join('roots', 'A', 'health', 'PULSE_FEED-A.json'), '"pid": 111', '"pid": 666'))
        case('pulse_counter', False, sub(os.path.join('roots', 'A', 'health', 'PULSE_FEED-A.json'), '"utc_ns": 1', '"utc_ns": 2'))
        case('exit_reason', False, sub(os.path.join('roots', 'A', 'health', 'exits_2026-10-31.tsv'), 'run_s 400', 'run_s 401'))
        case('seal_marker_time', False, sub(os.path.join('roots', 'A', 'sealed', 'day=20261030', 'SEALED_2026103023.ok'), '00:06:05', '00:06:06'))
        case('up_text', False, sub('RUN.txt', '9 connections', '8 connections'))
        case('health_spacing', False, sub(Hf, '"symbols": 2', '"symbols":2'))
        case('lock_not_pid', False, sub(os.path.join('roots', 'A', 'feed_v2.lock'), '111', 'x'))
        case('extra_file', False, lambda d: open(os.path.join(d, 'roots', 'A', 'x.tsv'), 'w').write('x'))
        case('missing_folder', False, lambda d: shutil.rmtree(os.path.join(d, 'roots', 'A', 'sealed')))
        case('extra_key', False, extra=1)
        case('drop_why', False, sub(Hf, 'silent 100 s', 'silent 120 s'))
    finally:
        shutil.rmtree(t, ignore_errors=True)
    for b in bad:
        print('TOOTH MISSING ' + b)
    print('TEETH %s: 23 planted cases' % ('PASS' if not bad else 'FAIL'))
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
