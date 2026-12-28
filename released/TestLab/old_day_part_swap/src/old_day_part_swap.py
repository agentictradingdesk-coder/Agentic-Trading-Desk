"""old_day_part_swap: swap named parts of one old, already built lab day for the same parts made in a test root.

One call is one day. The checks run in the order of decisions.toml D2 (compare, new_root, built, readers, lock,
read back); a refusal changes nothing in --lab-days or --built and writes one REFUSED row per named part. A swap sets
each old part aside as <part>.aside_<stamp> (never deleted) and renames the byte-for-byte copy in. The receipt parquet
is written last, either way. Every path comes in as an argument (R7, R13).
"""
import argparse
import fcntl
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

import pyarrow as pa
import pyarrow.parquet as pq

SWAPPED = 'SWAPPED'
REFUSED = 'REFUSED'
NO_RC = -1
NOT_FOUND_RC = 127
TEXT_COLUMNS = ('day', 'part', 'verdict', 'reason', 'aside')
COLUMNS = (('day', pa.string()), ('part', pa.string()), ('verdict', pa.string()), ('reason', pa.string()),
           ('aside', pa.string()), ('other_parts_same', pa.int64()), ('other_parts_total', pa.int64()),
           ('index_json', pa.string()), ('new_index_sha16', pa.string()), ('old_index_sha16', pa.string()),
           ('dependents', pa.string()), ('compare_line', pa.string()), ('marker_rc', pa.int64()),
           ('stamp', pa.string()))
CODEC = 'lz4'


class Refusal(Exception):
    """a failed check: its text is the receipt's reason"""


def parse_args(argv):
    """the command line of the card (answers.toml command)"""
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--day', required=True)
    ap.add_argument('--part', required=True, action='append')
    ap.add_argument('--new-root', required=True)
    ap.add_argument('--compare', required=True)
    ap.add_argument('--lab-days', required=True)
    ap.add_argument('--built', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--marker', default='built_marker_v2.py',
                    help='the built marker program: a file, or a command name found on the runner PATH')
    return ap.parse_args(argv)


def sha16(path):
    """sha16 as lab3 writes it: the first 16 hex of the sha256 of the file's bytes"""
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def read_index(folder):
    """the index.json of a part folder, as stored"""
    with open(os.path.join(folder, 'index.json'), 'rb') as f:
        return json.load(f)


def has_index(folder):
    """a folder holds its index.json"""
    return os.path.isfile(os.path.join(folder, 'index.json'))


def line_fields(words):
    """the field names of a compare line: each word followed two words later by an a->b change"""
    return [words[i] for i in range(len(words) - 2) if '->' in words[i + 2] and '->' not in words[i]]


def read_compare(path, day):
    """(the lines whose first word is the day, every field the file names), the file read once"""
    with open(path, encoding='utf-8', errors='replace') as f:
        text = f.read()
    lines, fields = [], []
    for line in text.splitlines():
        words = line.split()
        if not words:
            continue
        fields.extend(f for f in line_fields(words) if f not in fields)
        if words[0] == day:
            lines.append(line)
    return lines, fields


def emptied_zero(words):
    """the compare line says emptied 0"""
    return any(words[i] == 'emptied' and words[i + 1] == '0' for i in range(len(words) - 1))


def find_new_parts(new_root, day, parts):
    """{part: [folders day=<D>/<part> holding index.json under new_root]}"""
    found = {p: [] for p in parts}
    folder = 'day=%s' % day
    for here, dirs, _files in os.walk(new_root):
        dirs.sort()
        if os.path.basename(here) != folder:
            continue
        for part in parts:
            cand = os.path.join(here, part)
            if has_index(cand):
                found[part].append(cand)
    return found


def known_codes(parts, new_index, lab_indexes, deps):
    """the reading codes of the named parts (D3: the new index.json, or the lab's when the new one is not found), and
    of their readers in the day, whose absence from the call is its own refusal (D5)"""
    codes = set()
    for part in parts:
        codes.update(new_index.get(part, lab_indexes.get(part, {})).get('readings', {}))
    for reader in deps[parts[0]]:
        codes.update(lab_indexes[reader].get('readings', {}))
    return codes


def check_compare(day, parts, compare, lines, all_fields, codes, lab_dd):
    """every compare fault in one text (D2, D8, ruling 1), or ''"""
    faults = []
    named = ', '.join(parts)
    if not lines:
        faults.append('the compare file has no line for %s' % day)
        alien = [f for f in all_fields if f not in codes]
        if alien:
            faults.append('it names %s, not %s' % (', '.join(alien), named))
    elif len(lines) > 1:
        faults.append('the compare file has %d lines for %s, not one' % (len(lines), day))
    else:
        words = lines[0].split()
        alien = [f for f in line_fields(words) if f not in codes]
        if alien:
            faults.append('the compare names %s, not %s' % (', '.join(alien), named))
        if not emptied_zero(words):
            faults.append('the compare line does not say emptied 0')
    cmp_time = os.path.getmtime(compare)
    for part in parts:
        ix = os.path.join(lab_dd, part, 'index.json')
        if os.path.isfile(ix) and os.path.getmtime(ix) > cmp_time:
            faults.append('the lab part %s changed after the compare' % part)
    return '; '.join(faults)


def check_new_root(new_root, day, found, new_index):
    """new_root is one folder per part, not set aside or unfinished, its index naming the day and part (D6)"""
    faults = []
    marks = ('aside', '.tmp_')
    if any(m in os.path.basename(os.path.normpath(new_root)) for m in marks):
        faults.append('new_root %s is a set-aside or unfinished folder' % new_root)
    for part, folders in found.items():
        if not folders:
            faults.append('%s not found under new_root' % part)
            continue
        if len(folders) > 1:
            faults.append('%s found %d times under new_root' % (part, len(folders)))
            continue
        rel = os.path.relpath(folders[0], new_root).split(os.sep)
        if any(m in c for c in rel for m in marks):
            faults.append('%s sits in a set-aside or unfinished folder under new_root' % part)
        index = new_index[part]
        if str(index.get('day')) != day or index.get('part') != part:
            faults.append('the new index.json of %s says day %s part %s' % (part, index.get('day'), index.get('part')))
    return '; '.join(faults)


def is_set_aside(name):
    """a name the build gives to set-aside or unfinished work"""
    return '.tmp_' in name or '.aside_' in name


def day_folders(lab_dd):
    """the part folders of the day (set-aside and unfinished left out), sorted"""
    return sorted(n for n in os.listdir(lab_dd)
                  if not n.startswith('.') and not is_set_aside(n) and os.path.isdir(os.path.join(lab_dd, n)))


def check_built(day, parts, lab_dd, built_dir):
    """the day is built: its folder, each named part with index.json, and the marker or every part folder whole (D4)"""
    if not os.path.isdir(lab_dd):
        return 'day %s is not built: no day folder in lab_days' % day
    missing = [p for p in parts if not has_index(os.path.join(lab_dd, p))]
    if missing:
        return 'day %s is not built: %s has no index.json in lab_days' % (day, ', '.join(missing))
    if os.path.isfile(os.path.join(built_dir, 'BUILT_%s.ok' % day)):
        return ''
    loose = [n for n in day_folders(lab_dd) if not has_index(os.path.join(lab_dd, n))]
    if loose:
        return 'day %s is not built: no marker and %s without index.json' % (day, ', '.join(loose))
    return ''


def readers(day, part, indexes):
    """the parts of the day whose index inputs name the part (key <part> or <D>/<part>), sorted"""
    keys = (part, '%s/%s' % (day, part))
    return sorted(n for n, ix in indexes.items() if n != part and any(k in keys for k in ix.get('inputs', {})))


def check_dependents(parts, deps):
    """every reader of the part to swap (the first --part; the others are its readers, ASK.md Input) is in the call
    (D5)"""
    left = [r for r in deps[parts[0]] if r not in parts]
    if left:
        return 'dependents not in the call: %s' % ', '.join(left)
    return ''


def under_locks(lab_dd, parts, body):
    """run body() holding flock LOCK_EX|LOCK_NB on .lock_<part> of every part, as lab3 write.py does; a held lock
    (the build is writing it) refuses; every lock is released when body ends or a later lock refuses"""
    if not parts:
        return body()
    with open(os.path.join(lab_dd, '.lock_%s' % parts[0]), 'a') as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Refusal('the build is writing %s' % parts[0]) from None
        try:
            return under_locks(lab_dd, parts[1:], body)
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def item_size(dtype):
    """bytes per value of a numpy dtype text such as <f8 or <i4"""
    digits = ''.join(ch for ch in str(dtype) if ch.isdigit())
    return int(digits) if digits else 0


def read_back(folder):
    """every block of a copied part reads back: its sha16 is the index's and it decodes to its shape; '' or a fault"""
    index = read_index(folder)
    for code, reading in index.get('readings', {}).items():
        rows, cols = reading['shape']
        for field, want in reading['files'].items():
            path = os.path.join(folder, '%s.%s.lz4' % (code, field))
            if not os.path.isfile(path) or sha16(path) != want:
                return 'block %s.%s does not read back: sha16 differs from index.json' % (code, field)
            size = rows * cols * item_size(reading.get('dtypes', {}).get(field, ''))
            try:
                # the stream gives the bytes the block really holds; Codec.decompress pads to the size asked
                with pa.CompressedInputStream(pa.OSFile(path, 'rb'), CODEC) as stream:
                    raw = stream.read()
            except (pa.ArrowException, ValueError, OSError):
                raw = b''
            if not size or len(raw) != size:
                return 'block %s.%s does not read back: not %d bytes of shape %dx%d' % (code, field, size, rows, cols)
    return ''


def remove_tmps(tmps):
    """remove the unfinished copies this call made (never anything else)"""
    for tmp in tmps:
        shutil.rmtree(tmp, ignore_errors=True)


def copy_parts(lab_dd, found, parts, stamp):
    """each new part copied byte for byte to <part>.tmp_<stamp> and read back; on a fault every tmp is removed"""
    tmps = []
    for part in parts:
        tmp = os.path.join(lab_dd, '%s.tmp_%s' % (part, stamp))
        tmps.append(tmp)
        try:
            shutil.copytree(found[part][0], tmp)
            fault = read_back(tmp)
        except OSError as exc:
            fault = 'copy of %s failed: %s' % (part, exc)
        if fault:
            remove_tmps(tmps)
            raise Refusal('%s: %s' % (part, fault))
    return tmps


def swap_parts(lab_dd, parts, stamp):
    """per part: <part> to <part>.aside_<stamp>, then <part>.tmp_<stamp> to <part>; {part: aside path}"""
    asides = {}
    for part in parts:
        aside = os.path.join(lab_dd, '%s.aside_%s' % (part, stamp))
        os.rename(os.path.join(lab_dd, part), aside)
        os.rename(os.path.join(lab_dd, '%s.tmp_%s' % (part, stamp)), os.path.join(lab_dd, part))
        asides[part] = aside
    return asides


def run_marker(marker, day, lab_days, built_dir):
    """built_marker_v2 run(D) on the lab days and the built folder given; its return code (127 when not found)"""
    if os.path.isfile(marker):
        cmd = [sys.executable, '-B', marker]
    elif shutil.which(marker):
        cmd = [marker]
    else:
        return NOT_FOUND_RC
    args = [day, '--lab-days', lab_days, '--marks', built_dir]
    return subprocess.run(cmd + args, capture_output=True, check=False).returncode


def stamp_now():
    """the call's UTC stamp %Y%m%dT%H%M%S%fZ"""
    now = time.time()
    return time.strftime('%Y%m%dT%H%M%S', time.gmtime(now)) + '%06dZ' % int(now % 1 * 1e6)


def write_receipt(out, rows):
    """the receipt parquet, written once at the end"""
    schema = pa.schema(list(COLUMNS))
    table = pa.table({name: [r[name] for r in rows] for name, _t in COLUMNS}, schema=schema)
    pq.write_table(table, out)


def part_shas(lab_dd, names):
    """{part: sha16 of its index.json} for the part folders that hold one"""
    return {n: sha16(os.path.join(lab_dd, n, 'index.json')) for n in names if has_index(os.path.join(lab_dd, n))}


def plan(a, day, parts, lab_dd, state):
    """the checks in the order of D2; fills state as it goes; raises Refusal"""
    lines, all_fields = read_compare(a.compare, day)
    state['compare_line'] = lines[0] if len(lines) == 1 else ''
    found = find_new_parts(a.new_root, day, parts)
    new_index = {p: read_index(f[0]) for p, f in found.items() if len(f) == 1}
    state['new_sha'] = {p: sha16(os.path.join(f[0], 'index.json')) for p, f in found.items() if len(f) == 1}
    names = [n for n in day_folders(lab_dd) if has_index(os.path.join(lab_dd, n))] if os.path.isdir(lab_dd) else []
    indexes = {n: read_index(os.path.join(lab_dd, n)) for n in names}
    state['deps'] = {p: readers(day, p, indexes) for p in parts}
    codes = known_codes(parts, new_index, indexes, state['deps'])
    for check in (lambda: check_compare(day, parts, a.compare, lines, all_fields, codes, lab_dd),
                  lambda: check_new_root(a.new_root, day, found, new_index),
                  lambda: check_built(day, parts, lab_dd, a.built)):
        fault = check()
        if fault:
            raise Refusal(fault)
    state['old_sha'] = part_shas(lab_dd, parts)
    state['others'] = [n for n in names if n not in parts]
    state['before'] = part_shas(lab_dd, state['others'])
    fault = check_dependents(parts, state['deps'])
    if fault:
        raise Refusal(fault)
    return found


def build_rows(day, parts, state, verdict, reason):
    """one receipt row per named part"""
    others = state.get('others', [])
    after = state.get('after', state.get('before', {}))
    before = state.get('before', {})
    same = sum(1 for n in others if n in before and before.get(n) == after.get(n))
    rows = []
    for part in parts:
        rows.append({'day': day, 'part': part, 'verdict': verdict, 'reason': reason,
                     'aside': state.get('asides', {}).get(part, ''), 'other_parts_same': same,
                     'other_parts_total': len(others), 'index_json': state.get('index_json', {}).get(part, 'no'),
                     'new_index_sha16': state.get('new_sha', {}).get(part, ''),
                     'old_index_sha16': state.get('old_sha', {}).get(part, ''),
                     'dependents': ', '.join(state.get('deps', {}).get(part, [])),
                     'compare_line': state.get('compare_line', ''), 'marker_rc': state.get('marker_rc', NO_RC),
                     'stamp': state['stamp']})
    return rows


def swap_day(a, day, parts, lab_dd, state):
    """plan, lock, copy and read back, swap; the marker after; raises Refusal before anything is swapped"""
    found = plan(a, day, parts, lab_dd, state)

    def copy_and_swap():
        """inside the locks: copy and read back every part, then swap them all"""
        copy_parts(lab_dd, found, parts, state['stamp'])
        state['asides'] = swap_parts(lab_dd, parts, state['stamp'])

    under_locks(lab_dd, parts, copy_and_swap)
    state['after'] = part_shas(lab_dd, state['others'])
    state['index_json'] = {p: 'yes' if has_index(os.path.join(lab_dd, p)) else 'no' for p in parts}
    if os.path.isfile(os.path.join(a.built, 'BUILT_%s.ok' % day)):
        state['marker_rc'] = run_marker(a.marker, day, os.path.abspath(a.lab_days), os.path.abspath(a.built))


def main(argv=None):
    """one call: swap or refuse, then the receipt; exit 0 when every named part is SWAPPED, else 2"""
    a = parse_args(sys.argv[1:] if argv is None else argv)
    day = a.day
    parts = list(dict.fromkeys(a.part))
    lab_dd = os.path.join(os.path.abspath(a.lab_days), 'day=%s' % day)
    state = {'stamp': stamp_now()}
    try:
        swap_day(a, day, parts, lab_dd, state)
    except Refusal as exc:
        state.pop('after', None)
        write_receipt(a.out, build_rows(day, a.part, state, REFUSED, str(exc)))
        print('REFUSED %s: %s' % (day, exc), file=sys.stderr)
        return 2
    write_receipt(a.out, build_rows(day, a.part, state, SWAPPED, ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
