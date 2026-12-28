#!/usr/bin/env python3
"""prod_reader_binance_metrics_v1.py (PB2, edition 1, 18 Oct 2026; sandbox team/BED/seats/PB2/addon beside prod_POSX_v1, as PRODUCER_POSX's
code block names it; placed in layer 0 only by the lead and the JUDGE). THE BINANCE METRICS READER: every row of a coin's Binance USD-M
metrics daily file (data.binance.vision data/futures/um/daily/metrics, held on the Expansion as volat_archive/metrics_um/<SYMBOL>-metrics-
<YYYY-MM-DD>.zip, one csv member <SYMBOL>-metrics-<YYYY-MM-DD>.csv), read ONCE into a pack that producers load (P12, P13 of POSX).
WHAT A ROW IS: one 5 minute row with create_time (UTC 'YYYY-MM-DD HH:MM:SS'), symbol, sum_open_interest, sum_open_interest_value,
count_toptrader_long_short_ratio, sum_toptrader_long_short_ratio, count_long_short_ratio, sum_taker_long_short_vol_ratio
(header checked word for word). A file named for day X runs from the row created 00:05 of X to the row created 00:00 of X+1 (read on
BTCUSDT 2025-09-10 and 2026-03-08: 288 rows each); a row belongs to the day of its create_time, never of its file name
(HANDOVER_EDGE1_V103 901368a5 line 89). KNOWN AT create_time + 600 s (line 80, the D6 rule; ties: the latest known_at <= t, line 82).
VALUES: each value field as float64, the float nearest its text (Python's float of the string, correctly rounded), and has_<field>:
present and a finite decimal number (an empty field or a text that is not a number is not had; the row is NOT bad for it: P12, P13 read
such a row as NO_VALUE). Which of count_ and sum_toptrader is the POSITIONS ratio is undocumented (binance-public-data issue 211): this
reader names neither; P12's data check 2 decides.
A ROW IS BAD (kept and marked, never dropped) when it is not 8 fields (badk 1), its create_time is not 'YYYY-MM-DD HH:MM:SS' (2; create_time
and known_at -1), or its symbol is not the file's (4); badk is the sum of its kinds.
FILES: a missing file, or only a .part file (never read), is NO_FILE; a zip that cannot be read whole, a member missing or a header that is
not the eight columns is BROKEN; neither writes a pack; a header-only member, or a member with no line, is EMPTY (a file, no rows).
THE PACK of (symbol, day) in <packs>/<symbol>/<D>_<source sha16>_<module sha16>.npz: create_time, known_at (int64 us), each value field
and has_<field>, bad, badk, line (the member's line); meta: status, manifest [[file, bytes, sha16]], module, module_sha16, rows, counts,
arrays_sha16. A pack that cannot be read, or whose arrays differ from arrays_sha16, raises ChecksumError; so does a source whose sha16
differs from the caller's expected list. It never decides a value: the producers do."""
import datetime
import hashlib
import io
import json
import os
import re
import zipfile

import numpy as np


def _first(env, *cands):
    v = os.environ.get(env)
    if v:
        return v
    for c in cands:
        c = os.path.expanduser(c)
        if os.path.isdir(c):
            return c
    return os.path.expanduser(cands[-1])


STORE = _first('VOLAT_METRICS', '/Volumes/Expansion/volat_archive/metrics_um', '~/mnt/Expansion/volat_archive/metrics_um')
US = 1_000_000
KNOWN_AFTER_US = 600 * US
THIS = os.path.abspath(__file__)
PACKDIR = 'binance_metrics_v1'
COLS = ['create_time', 'symbol', 'sum_open_interest', 'sum_open_interest_value', 'count_toptrader_long_short_ratio',
        'sum_toptrader_long_short_ratio', 'count_long_short_ratio', 'sum_taker_long_short_vol_ratio']
VF = COLS[2:]
BAD_SHAPE, BAD_STAMP, BAD_IDENT = 1, 2, 4
STAMP = re.compile(r'(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2}):(\d{2})')
NUM = re.compile(r'-?[0-9]+(\.[0-9]+)?([eE][-+]?[0-9]+)?')


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


MODULE_SHA16 = sha16_file(THIS)


class ChecksumError(Exception):
    pass


class _Broken(Exception):
    pass


def ymd(D):
    return '%s-%s-%s' % (D[:4], D[4:6], D[6:])


def path_of(store, symbol, D):
    return '%s/%s-metrics-%s.zip' % (store, symbol, ymd(D))


def _stamp_us(s):
    m = STAMP.fullmatch(s)
    if not m:
        return -1
    try:
        d = datetime.datetime(*[int(x) for x in m.groups()], tzinfo=datetime.timezone.utc)
    except ValueError:
        return -1
    return int(d.timestamp()) * US


def _value(s):
    if s == '' or not NUM.fullmatch(s):
        return None
    v = float(s)
    return v if np.isfinite(v) else None


def _arrays_sha16(d):
    h = hashlib.sha256()
    for k in sorted(d):
        a = np.ascontiguousarray(d[k]) if np.asarray(d[k]).ndim else np.asarray(d[k])
        h.update(('%s|%s|%s|' % (k, a.dtype.str, a.shape)).encode())
        h.update(a.tobytes())
    return h.hexdigest()[:16]


def _parse(raw, symbol, D):
    try:
        z = zipfile.ZipFile(io.BytesIO(raw))
        member = '%s-metrics-%s.csv' % (symbol, ymd(D))
        if member not in z.namelist():
            raise _Broken('member %s missing (%s)' % (member, z.namelist()[:3]))
        text = z.read(member).decode('utf-8')
    except _Broken:
        raise
    except Exception as e:
        raise _Broken('%s: %s' % (type(e).__name__, e))
    lines = text.splitlines()
    if lines and lines[0].strip() != ','.join(COLS):
        raise _Broken('header: %r' % lines[0][:200])
    body = [l for l in lines[1:]]
    while body and body[-1] == '':
        body.pop()
    n = len(body)
    sp = [l.split(',') for l in body]
    shape = np.array([len(r) == 8 for r in sp], bool)
    sp = [r if len(r) == 8 else (r + [''] * 8)[:8] for r in sp]
    ct = np.array([_stamp_us(r[0]) for r in sp], np.int64)
    ident = np.array([r[1] != symbol for r in sp], bool)
    badk = (np.where(~shape, BAD_SHAPE, 0) + np.where(ct < 0, BAD_STAMP, 0) + np.where(ident, BAD_IDENT, 0)).astype(np.int8)
    bad = badk > 0
    out = dict(create_time=np.where(ct >= 0, ct, -1), known_at=np.where(ct >= 0, ct + KNOWN_AFTER_US, -1), bad=bad, badk=badk,
               line=np.arange(2, n + 2, dtype=np.int32))
    for k, f in enumerate(VF):
        vals = [_value(r[2 + k]) for r in sp]
        has = np.array([v is not None for v in vals], bool) & ~bad
        out[f] = np.array([v if v is not None else np.nan for v in vals], np.float64)
        out[f][~has] = np.nan
        out['has_' + f] = has
    counts = dict(rows=n, bad=int(bad.sum()), **{'bad_k%d' % b: int(((badk & b) > 0).sum()) for b in (1, 2, 4)},
                  **{'missing_' + f: int((~out['has_' + f] & ~bad).sum()) for f in VF})
    return out, counts


def _empty():
    d = dict(create_time=np.zeros(0, np.int64), known_at=np.zeros(0, np.int64), bad=np.zeros(0, bool), badk=np.zeros(0, np.int8),
             line=np.zeros(0, np.int32))
    for f in VF:
        d[f] = np.zeros(0, np.float64)
        d['has_' + f] = np.zeros(0, bool)
    return d


def build_pack(symbol, D, store=STORE, packs=None):
    """(the pack's path or None, its meta): NO_FILE and BROKEN write nothing; a pack already there for this source and module is reused"""
    packs = packs or os.path.join(os.path.dirname(THIS), 'packs', PACKDIR)
    p = path_of(store, symbol, D)
    meta = dict(symbol=symbol, day=D, file=os.path.basename(p), module=os.path.basename(THIS), module_sha16=MODULE_SHA16, manifest=[],
                status='NO_FILE', part=os.path.exists(p + '.part'), rows=0)
    if not os.path.exists(p):
        return None, meta
    with open(p, 'rb') as fh:
        raw = fh.read()
    src = sha16_bytes(raw)
    meta['manifest'] = [[os.path.basename(p), len(raw), src]]
    out = os.path.join(packs, symbol, '%s_%s_%s.npz' % (D, src, MODULE_SHA16))
    if os.path.exists(out):
        return out, meta
    try:
        arr, counts = _parse(raw, symbol, D)
    except _Broken as e:
        meta.update(status='BROKEN', reason=str(e)[:300])
        return None, meta
    meta.update(status='EMPTY' if counts['rows'] == 0 else 'OK', **counts)
    meta['arrays_sha16'] = _arrays_sha16(arr)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = '%s.tmp%d' % (out, os.getpid())
    with open(tmp, 'xb') as fh:
        np.savez(fh, meta=np.array(json.dumps(meta, sort_keys=True)), **arr)
    os.replace(tmp, out)
    return out, meta


def load_pack(path):
    try:
        with np.load(path, allow_pickle=False) as z:
            meta = json.loads(str(z['meta']))
            d = {k: z[k] for k in z.files if k != 'meta'}
    except Exception as e:
        raise ChecksumError('the pack %s cannot be read: %s' % (path, type(e).__name__))
    if _arrays_sha16(d) != meta.get('arrays_sha16'):
        raise ChecksumError('the pack %s differs from its manifest' % path)
    return d, meta


class BinanceMetricsReader:
    def __init__(self, coin, store=STORE, expected=None, symbol=None, packs=None):
        """coin as the roster names it; symbol = the roster's Binance symbol (1000PEPEUSDT stays 1000PEPEUSDT)"""
        self.coin, self.store, self.expected = coin, store, expected or {}
        self.packs = packs
        self.symbol = symbol or coin + 'USDT'
        self.sources = {}
        self._pk = {}

    def pack(self, D):
        if D in self._pk:
            return self._pk[D]
        out, meta = build_pack(self.symbol, D, self.store, self.packs)
        if out is None:
            d = _empty()
            d['meta'] = meta
        else:
            d, m = load_pack(out)
            d['meta'] = m
        for n, b, h in d['meta']['manifest']:
            if n in self.expected and self.expected[n] != h:
                raise ChecksumError('%s is %s, expected %s' % (n, h, self.expected[n]))
            self.sources[os.path.join(self.store, n)] = h
        self._pk[D] = d
        return d

    def status(self, D):
        return self.pack(D)['meta']['status']


if __name__ == '__main__':
    import sys
    r = BinanceMetricsReader(sys.argv[1][:-4], symbol=sys.argv[1], packs=os.environ.get('VOLAT_METRICS_PACKS'))
    d = r.pack(sys.argv[2])
    m = d['meta']
    print(sys.argv[1], sys.argv[2], m['status'], 'rows', m['rows'], 'bad', m.get('bad', 0),
          'first', d['create_time'][:1], 'last', d['create_time'][-1:], {f: m.get('missing_' + f) for f in VF})
