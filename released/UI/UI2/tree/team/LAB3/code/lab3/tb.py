"""lab3_tb.py (EDGE2, kanban 6.12c with 6.19; ARCH 14.3, 14.4 rev 21c SIGNED): the TABLE kind (part PCT, the day's % tables) and the
BAND kind (parts BAND.<PART>, the band p of that part's codes). Staged beside LAB2's lab3 (write.py b00937d1-line API, days.py); at
landing LAB2 folds these into lab3/write.py (writers) and lab3/days.py (readers), one writer and one reader as ARCH 14 says.
Tests first: ../tests/test_table_band_v1.py (TB1 to TB6, BD1 to BD6).
Index of both kinds: 'readings': {} (so Days.part_of never sees a value code twice, and never meets a part without the key), 'kind',
'inputs' {'<day>/<PART>': index sha16}, the format, code sha16s, built_utc. Commit as write.write_part: .lock_<PART> (flock), a
<PART>.tmp_<UTC> folder read back whole, the old part moved aside (.aside_<UTC>, named), one rename.
  PCT: 'tables' {name: {'files': {'t': sha16}, 'rows': n, 'columns': [...]}}; block = an Arrow IPC stream, lz4 (days.CODEC).
  BAND.<P>: 'coins' = part P's coins; 'bands' {code: {'files': {'p': sha16}, 'shape', 'window': 14 | 30 | None}}; p int8,
      127 ABSENT (coin not in the day, reader only: 127 NEVER LEAVES lab3; a reader handing p to detect maps it to -128, its
      unknown: TREE's DaysView 0ea17f60 does; LAB4 6.12c item 1), -128 no band (lab3/bands.py NO_BAND), 0 the none value, 1..24 and the minus kept (-24..-1); inputs = P and PCT of the day."""
import datetime, fcntl, json, os
import numpy as np
from lab3 import days as DY, write as W

NO_BAND = -128
ABSENT = 127          # the coin is not in that day's part (LAB2 6.12c item 2): told apart from no band; never written
PCT = 'PCT'
OK_P = set(range(-24, 25)) | {NO_BAND}


def _key(day, part):
    return '%d/%s' % (int(day), part)


def _ddir(root, day):
    return os.path.join(root, 'day=%d' % int(day))


def _inputs_of(root, pairs):
    ins = {}
    for day, part in sorted(set((int(d), p) for d, p in pairs)):
        if not DY.is_part(_ddir(root, day), part):
            raise DY.NotBuilt('input part %s of %d is not built: refused' % (part, day))
        ins[_key(day, part)] = DY.sha16_file(os.path.join(_ddir(root, day), part, 'index.json'))
    return ins


def _commit(root, day, part, kind, body, write_files, inputs):
    """the one commit (as write.write_part): lock, tmp, files, index last, read back by the caller's check, aside, rename"""
    day = int(day)
    os.makedirs(root, exist_ok=True); W._format(root)
    ddir = _ddir(root, day); os.makedirs(ddir, exist_ok=True)
    lockf = open(os.path.join(ddir, '.lock_%s' % part), 'a')
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        lockf.close()
        raise RuntimeError('%s %d %s: another writer holds this (day, part): one writer at a time' % (root, day, part))
    try:
        ins = _inputs_of(root, inputs)
        stamp = datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%S%fZ')
        tmp = os.path.join(ddir, '%s.tmp_%s' % (part, stamp)); os.mkdir(tmp)
        body = dict(body); write_files(tmp, body)
        final = os.path.join(ddir, part); aside = None
        if os.path.exists(final):
            aside = '%s.aside_%s' % (part, stamp)
            if os.path.exists(os.path.join(ddir, aside)):
                raise FileExistsError(aside)
        ix = dict(body, day=day, part=part, kind=kind, readings={}, inputs=ins, aside=aside, format=W.FORMAT,
                  code_sha16=dict(W._code_shas(), **{'lab3_tb.py': DY.sha16_file(os.path.abspath(__file__))}),
                  built_utc=datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'))
        with open(os.path.join(tmp, 'index.json'), 'x') as f:
            json.dump(ix, f, sort_keys=True)
        _read_back(tmp, ix)
        if aside:
            os.rename(final, os.path.join(ddir, aside))
        os.rename(tmp, final)
        return ix
    finally:
        fcntl.flock(lockf, fcntl.LOCK_UN); lockf.close()


def _read_back(folder, ix):
    for name, r in list(ix.get('tables', {}).items()) + list(ix.get('bands', {}).items()):
        for fld, sha in r['files'].items():
            with open(os.path.join(folder, '%s.%s.lz4' % (name, fld)), 'rb') as f:
                if DY.sha16_bytes(f.read()) != sha:
                    raise DY.BlockChanged('%s %s: read back differs' % (name, fld))


def _put(path, data):
    if os.path.exists(path):
        raise FileExistsError('%s exists: a block is never written over' % path)
    b = DY.CODEC.compress(data, asbytes=True)
    with open(path, 'xb') as f:
        f.write(b)
    return DY.sha16_bytes(b), len(data)


# ---------------------------------------------------------------- TABLE (part PCT)
def write_table_part(root, day, tables, inputs):
    import pyarrow as pa
    if not tables:
        raise ValueError('no table handed: a PCT part holds at least one')

    def files(tmp, body):
        meta = {}
        for name in sorted(tables):
            t = tables[name]
            if '/' in name or name.startswith('.'):
                raise ValueError('table name %r refused' % name)
            sink = pa.BufferOutputStream()
            with pa.ipc.new_stream(sink, t.schema) as wr:
                wr.write_table(t)
            sha, size = _put(os.path.join(tmp, '%s.t.lz4' % name), sink.getvalue().to_pybytes())
            meta[name] = {'files': {'t': sha}, 'size': size, 'rows': t.num_rows, 'columns': t.column_names}
        body['tables'] = meta
    return _commit(root, day, PCT, 'TABLE', {}, files, inputs)


def _check_inputs(rd, day, part):
    for src, sha in sorted(rd.index(day, part).get('inputs', {}).items()):
        d, p = src.split('/', 1)
        ip = os.path.join(rd.root, 'day=%s' % d, p, 'index.json')
        now = DY.sha16_file(ip) if os.path.isfile(ip) else None
        if now != sha:
            raise DY.StaleInput('%s %s was made from %s %s, now %s: STALE_INPUT, refused' % (part, day, src, sha, now))


def _guard(rd, what, day):
    if rd.purpose == 'research':
        why = DY.research_refusal(day)
        if why:
            raise DY.Refused('%s %s: refused for research: %s (the guard; build, check and live read it)' % (what, day, why))


def _block(rd, day, part, name, fld, r):
    p = os.path.join(rd.root, 'day=%s' % day, part, '%s.%s.lz4' % (name, fld))
    with open(p, 'rb') as f:
        data = f.read()
    if DY.sha16_bytes(data) != r['files'][fld]:
        raise DY.BlockChanged('%s is %s, its index names %s: refused' % (p, DY.sha16_bytes(data), r['files'][fld]))
    return data


def read_table(rd, name, day):
    import pyarrow as pa
    day = str(int(day)); _guard(rd, name, day)
    if not DY.is_part(os.path.join(rd.root, 'day=%s' % day), PCT):
        raise DY.NotBuilt('%s %s: no PCT part that day: refused, never served as no table' % (name, day))
    ix = rd.index(day, PCT)
    if name not in ix.get('tables', {}):
        raise DY.NotBuilt('%s %s: the PCT part holds %s, not this table' % (name, day, sorted(ix.get('tables', {}))))
    _check_inputs(rd, day, PCT)
    r = ix['tables'][name]
    raw = DY.CODEC.decompress(_block(rd, day, PCT, name, 't', r), decompressed_size=r['size'], asbytes=True)
    return pa.ipc.open_stream(raw).read_all()


# ---------------------------------------------------------------- BAND (parts BAND.<PART>)
def band_part(part):
    return 'BAND.' + part


def write_band_part(root, day, part, bands):
    day = int(day); rd = DY.Days(root, 'build')
    if not DY.is_part(_ddir(root, day), part):
        raise DY.NotBuilt('%s %d: the value part is not built: no band' % (part, day))
    if not DY.is_part(_ddir(root, day), PCT):
        raise DY.NotBuilt('%s %d: no PCT part that day: no band is made (ARCH 14.4)' % (part, day))
    vix = rd.index(day, part)
    for code, (a, w) in bands.items():
        if code not in vix['readings']:
            raise DY.NotBuilt('%s: not a code of part %s on %d: no band' % (code, part, day))
        if vix['readings'][code].get('kind') != 'CLOCK':
            raise ValueError('%s: reading kind %r: a band is made for CLOCK codes only (LAB2 item 1)' % (code, vix['readings'][code].get('kind')))
        a = np.asarray(a)
        if a.dtype != np.int8 or list(a.shape) != list(vix['readings'][code]['shape']):
            raise ValueError('%s: band %s %s, the value is int8 %s' % (code, a.dtype, a.shape, vix['readings'][code]['shape']))
        bad = sorted(set(np.unique(a).tolist()) - OK_P)
        if bad:
            raise ValueError('%s: band values %s outside -24..24 and -128' % (code, bad[:5]))
        if w not in (14, 30, None):
            raise ValueError('%s: window %r' % (code, w))

    def files(tmp, body):
        meta = {}
        for code in sorted(bands):
            a, w = bands[code]
            sha, size = _put(os.path.join(tmp, '%s.p.lz4' % code), np.ascontiguousarray(a, np.int8).tobytes())
            meta[code] = {'files': {'p': sha}, 'shape': list(np.shape(a)), 'window': w}
        body['bands'] = meta; body['coins'] = list(vix['coins']); body['of_part'] = part
    return _commit(root, day, band_part(part), 'BAND', {}, files, [(day, part), (day, PCT)])


def read_band(rd, code, days, coins):
    """p of code on each day for coins (days, coins, steps); ABSENT (127) where a coin is not in the day (never another coin's)"""
    coins = list(coins); out = None
    for di, day in enumerate(str(int(d)) for d in days):
        _guard(rd, code, day)
        part = rd.part_of(code, day)                 # the value's ONE part (Duplicate, StaleInput of the value part raised there)
        bp = band_part(part)
        if not DY.is_part(os.path.join(rd.root, 'day=%s' % day), bp) or code not in rd.index(day, bp).get('bands', {}):
            raise DY.NotBuilt('%s %s: no band of it (part %s): refused, never served as no band' % (code, day, bp))
        _check_inputs(rd, day, bp)
        ix = rd.index(day, bp); r = ix['bands'][code]; shape = tuple(r['shape'])
        raw = DY.CODEC.decompress(_block(rd, day, bp, code, 'p', r), decompressed_size=int(np.prod(shape)), asbytes=True)
        b = np.frombuffer(raw, np.int8).reshape(shape)
        if out is None:
            out = np.full((len(days), len(coins), shape[1]), ABSENT, np.int8)
        elif shape[1] != out.shape[2]:
            raise ValueError('%s: %d steps on %s, %d before: one call reads one clock' % (code, shape[1], day, out.shape[2]))
        pos = {c: i for i, c in enumerate(ix['coins'])}
        ci = [i for i, c in enumerate(coins) if c in pos]
        if ci:
            out[di, ci] = b[[pos[coins[i]] for i in ci]]
    return out if out is not None else np.zeros((0, len(coins), 0), np.int8)   # no days asked (LAB4 item)
