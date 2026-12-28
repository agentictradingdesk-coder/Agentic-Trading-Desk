"""lyr_parts v1: the PART as the unit of build, seal and edition for layers 1 to 5 (ARCH_LAYERS_MODULAR_V1 3.1, 3.2).

A day folder <home>/<L>/<D>_<tag>/ holds:
  parts/<FAMILY>/        one part: its files (npy arrays, part.json), PART.tsv (identity and input seals), PART_SEAL.tsv (files' sha16)
  MANIFEST_<D>.tsv       one row per part family: family, part_seal16, key16, where (a path RELATIVE to the layer home: the part
                         folder, which may sit in an EARLIER version folder of the day = reuse by reference), rows
  HEALTH_<D>.tsv         the day's checks
  SEAL_<D>.tsv           sha16 of every file the day folder itself holds (parts it only references are sealed in their own folder)
and the pointer <home>/<L>/<D> -> <D>_<tag>.
A part's KEY = sha16 of (layer, family, edition16, settings16, sorted inputs (kind, name, sha16)). A planned part whose key equals an
already sealed part's key is reused by reference, never rebuilt.
Laws: every file is written new ('x'), nothing is written over, nothing removed; a part is read only through its PART_SEAL.
"""
import hashlib, io, json, os, time
import numpy as np

ME = 'lyr_parts.py'


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''):
            h.update(blk)
    return h.hexdigest()[:16]


class Refused(Exception):
    pass


def _xwrite(path, data):
    with open(path, 'xb') as f:
        f.write(data)


def npy_bytes(a):
    bio = io.BytesIO()
    np.save(bio, np.ascontiguousarray(a), allow_pickle=False)
    return bio.getvalue()


def part_key(layer, family, edition16, settings16, inputs):
    """inputs: iterable of (kind, name, sha16)."""
    txt = 'layer\t%s\nfamily\t%s\nedition\t%s\nsettings\t%s\n' % (layer, family, edition16, settings16)
    txt += ''.join('%s\t%s\t%s\n' % tuple(r) for r in sorted(tuple(map(str, r)) for r in inputs))
    return sha16_bytes(txt.encode())


def write_part(day_dir, layer, family, arrays, meta, edition, edition16, settings, settings16, inputs, seconds=None):
    """Write one part into <day_dir>/parts/<family>/ and seal it. Returns (part_seal16, key16).
    arrays: {name: ndarray} saved as <name>.npy; meta: json-able dict saved as part.json (sort_keys)."""
    pd = os.path.join(day_dir, 'parts', family)
    os.makedirs(pd)                                   # fails if present: a part is never written over
    key = part_key(layer, family, edition16, settings16, inputs)
    files = {}
    for n in sorted(arrays):
        b = npy_bytes(arrays[n])
        _xwrite(os.path.join(pd, n + '.npy'), b)
        files[n + '.npy'] = (len(b), sha16_bytes(b))
    mb = json.dumps(meta, sort_keys=True).encode()
    _xwrite(os.path.join(pd, 'part.json'), mb)
    files['part.json'] = (len(mb), sha16_bytes(mb))
    t = ['# part %s; layer %s; key %s\n' % (family, layer, key), 'kind\tname\tsha16\n',
         'layer\t%s\t-\n' % layer, 'family\t%s\t-\n' % family, 'edition\t%s\t%s\n' % (edition, edition16),
         'settings\t%s\t%s\n' % (settings, settings16)]
    t += ['input:%s\t%s\t%s\n' % tuple(map(str, r)) for r in sorted(tuple(map(str, r)) for r in inputs)]
    if seconds is not None:
        t.append('seconds\t%.2f\t-\n' % seconds)
    pb = ''.join(t).encode()
    _xwrite(os.path.join(pd, 'PART.tsv'), pb)
    files['PART.tsv'] = (len(pb), sha16_bytes(pb))
    s = '# part seal; %s %s; files %d\npath\tsize\tsha16\n' % (layer, family, len(files))
    s += ''.join('%s\t%d\t%s\n' % (n, files[n][0], files[n][1]) for n in sorted(files))
    sb = s.encode()
    _xwrite(os.path.join(pd, 'PART_SEAL.tsv'), sb)
    for n in os.listdir(pd):
        os.chmod(os.path.join(pd, n), 0o444)
    return sha16_bytes(sb), key


def part_identity(pd):
    """Read PART.tsv -> dict(key, edition16, settings16, inputs)."""
    out = {'inputs': []}
    with open(os.path.join(pd, 'PART.tsv')) as f:
        first = f.readline()
        out['key'] = first.strip().rsplit(' ', 1)[-1]
        for ln in f:
            c = ln.rstrip('\n').split('\t')
            if len(c) < 3 or c[0] == 'kind':
                continue
            if c[0].startswith('input:'):
                out['inputs'].append((c[0][6:], c[1], c[2]))
            else:
                out[c[0]] = (c[1], c[2])
    return out


def check_part(pd, want_seal16=None):
    """Verify every file of a part against its PART_SEAL; returns the part seal16. Refused on any difference."""
    sp = os.path.join(pd, 'PART_SEAL.tsv')
    if not os.path.exists(sp):
        raise Refused('NO PART_SEAL %s' % pd)
    s16 = sha16_file(sp)
    if want_seal16 and s16 != want_seal16:
        raise Refused('PART_SEAL %s is %s, manifest says %s' % (pd, s16, want_seal16))
    with open(sp) as f:
        for ln in f:
            c = ln.rstrip('\n').split('\t')
            if ln.startswith('#') or c[0] == 'path' or len(c) < 3:
                continue
            if sha16_file(os.path.join(pd, c[0])) != c[2]:
                raise Refused('PART FILE %s/%s differs from its seal' % (pd, c[0]))
    return s16


def load_part(pd, want_seal16=None, mmap=True, check=True):
    """-> (arrays dict (memory-mapped), meta dict). Checked against PART_SEAL first."""
    if check:
        check_part(pd, want_seal16)
    arrays = {}
    for n in os.listdir(pd):
        if n.endswith('.npy'):
            arrays[n[:-4]] = np.load(os.path.join(pd, n), mmap_mode='r' if mmap else None, allow_pickle=False)
    with open(os.path.join(pd, 'part.json')) as f:
        meta = json.load(f)
    return arrays, meta


# ---------------------------------------------------------------- day folders, manifests, pointers, reuse
def next_version(layer_home, D, prefix='r'):
    n = 0
    if os.path.isdir(layer_home):
        for e in os.listdir(layer_home):
            if e.startswith(D + '_' + prefix):
                tail = e[len(D) + 1 + len(prefix):].split('.')[0]
                if tail.isdigit():
                    n = max(n, int(tail))
    return '%s%d' % (prefix, n + 1)


def day_final(layer_home, D):
    """The day's sealed final through its pointer, or None."""
    p = os.path.join(layer_home, D)
    if not os.path.islink(p) and not os.path.isdir(p):
        return None
    fin = os.path.realpath(p)
    return fin if os.path.exists(os.path.join(fin, 'SEAL_%s.tsv' % D)) else None


def read_manifest(day_dir, D):
    """-> {family: dict(seal16, key16, where, rows)} in file order (dict keeps it)."""
    out = {}
    with open(os.path.join(day_dir, 'MANIFEST_%s.tsv' % D)) as f:
        for ln in f:
            c = ln.rstrip('\n').split('\t')
            if ln.startswith('#') or c[0] == 'family' or len(c) < 5:
                continue
            out[c[0]] = {'seal16': c[1], 'key16': c[2], 'where': c[3], 'rows': int(c[4])}
    return out


def find_reusable(layer_home, D, family, key16):
    """A sealed part of this family for day D with the same key, in any version folder of D (newest first) -> where (relative to
    layer_home) and its seal16, else None."""
    if not os.path.isdir(layer_home):
        return None
    vers = sorted((e for e in os.listdir(layer_home) if e.startswith(D + '_') and not e.endswith('.tmp')
                   and os.path.exists(os.path.join(layer_home, e, 'SEAL_%s.tsv' % D))), reverse=True)
    for v in vers:
        try:
            man = read_manifest(os.path.join(layer_home, v), D)
        except FileNotFoundError:
            continue
        r = man.get(family)
        if r and r['key16'] == key16:
            return r['where'], r['seal16']
    return None


def write_manifest(day_dir, layer, D, rows, note=''):
    """rows: list of (family, seal16, key16, where, nrows). Returns sha16 of the manifest (= the day's identity)."""
    t = '# layer %s; day %s; parts %d%s\nfamily\tpart_seal16\tkey16\twhere\trows\n' % (layer, D, len(rows), ('; ' + note) if note else '')
    t += ''.join('%s\t%s\t%s\t%s\t%d\n' % tuple(r) for r in rows)
    b = t.encode()
    _xwrite(os.path.join(day_dir, 'MANIFEST_%s.tsv' % D), b)
    return sha16_bytes(b)


def write_health(day_dir, layer, D, checks):
    """checks: list of (id, name, verdict NOTE|PASS|FAIL, faults int, counts str, first str). Returns overall PASS/FAIL."""
    ok = all(c[2] != 'FAIL' for c in checks)
    t = '# layer %s health; day %s; %s\ncheck\tverdict\tfaults\tcounts\tfirst_faults\n' % (layer, D, 'PASS' if ok else 'FAIL')
    t += ''.join('%s %s\t%s\t%d\t%s\t%s\n' % tuple(c) for c in checks)
    _xwrite(os.path.join(day_dir, 'HEALTH_%s.tsv' % D), t.encode())
    return 'PASS' if ok else 'FAIL'


def seal_day(day_dir, layer, D, code_line):
    """SEAL_<D>.tsv over the files the folder holds (not the parts it only references); files chmod 0444. Returns seal16."""
    rows = []
    for root, dirs, files in os.walk(day_dir):
        for n in files:
            p = os.path.join(root, n)
            rows.append((os.path.relpath(p, day_dir), os.path.getsize(p), sha16_file(p)))
    rows.sort()
    t = '# layer %s seal; day %s; files %d; bytes %d; %s; sealed %s\npath\tsize\tsha16\n' % (
        layer, D, len(rows), sum(r[1] for r in rows), code_line, time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    t += ''.join('%s\t%d\t%s\n' % r for r in rows)
    sp = os.path.join(day_dir, 'SEAL_%s.tsv' % D)
    _xwrite(sp, t.encode())
    for root, dirs, files in os.walk(day_dir):
        for n in files:
            os.chmod(os.path.join(root, n), 0o444)
    return sha16_file(sp)


def check_day(layer_home, D, day_dir=None):
    """Verify a sealed day: its own SEAL, then every part (own or referenced) against the manifest's seal16.
    Returns {family: absolute part dir}."""
    day_dir = day_dir or day_final(layer_home, D)
    if not day_dir:
        raise Refused('NO SEALED DAY %s in %s' % (D, layer_home))
    with open(os.path.join(day_dir, 'SEAL_%s.tsv' % D)) as f:
        for ln in f:
            c = ln.rstrip('\n').split('\t')
            if ln.startswith('#') or c[0] == 'path' or len(c) < 3:
                continue
            if sha16_file(os.path.join(day_dir, c[0])) != c[2]:
                raise Refused('DAY FILE %s/%s differs from its seal' % (day_dir, c[0]))
    out = {}
    for fam, r in read_manifest(day_dir, D).items():
        pd = os.path.normpath(os.path.join(layer_home, r['where']))
        check_part(pd, r['seal16'])
        out[fam] = pd
    return out


def set_pointer(layer_home, D, final_name):
    tmp = os.path.join(layer_home, '%s.ptr_%s' % (D, final_name.split('_', 1)[-1]))
    os.symlink(final_name, tmp)
    os.replace(tmp, os.path.join(layer_home, D))


# ---------------------------------------------------------------- DEPS and the planner (3.2)
def load_deps(path):
    """DEPS_LYR_V<n>.tsv: layer family reads code settings_rows what. reads = ';'-joined kind:target
    (kind l0 = a layer 0 producer, l05 = a layer 0.5 part, L1/L2/L4/L5 = a family of that layer, frame = a layer's shared frame)."""
    out = []
    with open(path) as f:
        for ln in f:
            c = ln.rstrip('\n').split('\t')
            if ln.startswith('#') or c[0] == 'layer' or len(c) < 6:
                continue
            reads = [tuple(x.split(':', 1)) for x in c[2].split(';') if x]
            out.append({'layer': c[0], 'family': c[1], 'reads': reads, 'code': c[3],
                        'settings_rows': [x for x in c[4].split(';') if x], 'what': c[5]})
    return out


def plan(deps, change):
    """change: list of (kind, target), e.g. [('l0','LEVELS')], [('settings','L5:G05')], [('code','L4:GM')], [('new','L1:NEWFAM')].
    -> ordered list of (layer, family) reached, closing over the table (a family that reads a reached family is reached).
    Days: a DAY family is rebuilt on every day of the range; a TOT family (carried) once per range in date order."""
    reached, order = set(), []

    def hit(r):
        k = (r['layer'], r['family'])
        if k not in reached:
            reached.add(k)
            order.append(k)
            return True
        return False

    for kind, target in change:
        for r in deps:
            if kind == 'code' and target == '%s:%s' % (r['layer'], r['family']):
                hit(r)
            elif kind == 'new' and target == '%s:%s' % (r['layer'], r['family']):
                hit(r)
            elif kind == 'settings' and target.split(':', 1)[0] == r['layer'] and target.split(':', 1)[1] in r['settings_rows']:
                hit(r)
            elif (kind, target) in r['reads'] or (kind, '*') in r['reads']:
                hit(r)
    grew = True
    while grew:
        grew = False
        for r in deps:
            for (lk, lt) in list(reached):
                if (lk, lt) in r['reads'] or (lk, '*') in r['reads']:
                    if hit(r):
                        grew = True
    rank = {'L1': 1, 'L2': 2, 'L4': 3, 'L5': 4}
    return sorted(order, key=lambda k: rank.get(k[0], 9))
