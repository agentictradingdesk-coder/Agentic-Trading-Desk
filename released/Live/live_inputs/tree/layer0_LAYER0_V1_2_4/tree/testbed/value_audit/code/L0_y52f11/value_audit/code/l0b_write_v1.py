#!/usr/bin/env python3
"""l0b_write_v1.py: the one writer of the new layer 0 of the basic numbers (l0b). Ruled by the JUDGE, 5 Oct 2026.

HOME: ${DATA_DRIVE}/volat_l0b/<D>/<P>.tsv.gz, one file per producer per day (VM: $HOME/mnt/WDBLACK/volat_l0b).
  Beside it: parts/<P>.manifest.tsv (one line per producer, written with its file) and, once every producer
  is in, MANIFEST_<D>.tsv (python3 l0b_write_v1.py assemble <D>).

FILE FORM: gzip (mtime 0: the same rows give the same bytes), UTF-8 text, tab separated, '\\n' line ends.
  line 1, the banner: '# era TARDIS; l0b builder <sha16 of this file>; producer <P> <edition file> <sha16 of the edition>; day <D>'
  line 2, the header: name coin as_of_us value known_at_us stale empty_reason flags
  then one line per value, sorted by name, coin, as_of_us:
    name          the setting name as the producer's day() returns it (S12, S12.strict_off, ...)
    coin          the exchange symbol, or MARKET
    as_of_us      integer microseconds since 1970-01-01 UTC ('' when None)
    value         a float as Python's repr (shortest exact form); an int or a word as written; '' when empty
    known_at_us   integer microseconds since 1970-01-01 UTC ('' when None)
    stale         1 or 0
    empty_reason  '' when the value is there; the producer's reason when the value is ''
    flags         the producer's flags, comma joined ('' when none)
  A field holding a tab or a line end is refused (ValueError), never changed. A row with an empty value and
  no reason, or a value and a reason, is refused (the stamper's rule S3).

USE (inside a runner job, under the __main__ guard):
  import sys; sys.path.insert(0, CODE); from l0b_write_v1 import write_day_file
  out = prod.day('20260917', ...)[0]     # {name: [(coin, as_of_us, value, known_at_us, stale, empty_reason, flags)]}
  info = write_day_file('20260917', 'A1', '${HOME_DIR}/.../code/prod_A1_v1.py', out,
                        seconds=s, t5_hash=h, t5_recorded=r)
  print(info)
  Rows given as dicts with those seven keys are taken too.
CLI:
  python3 l0b_write_v1.py check <D> <P>     reads a file back: banner, header, rows, names, coins, empties
  python3 l0b_write_v1.py assemble <D>      MANIFEST_<D>.tsv from parts/ (again: MANIFEST_<D>_r2.tsv, never over)
NEVER writes over a file: every file is opened with 'x'.
"""
import datetime, gzip, hashlib, numbers, os, sys, time

ROOTS = ('${DATA_DRIVE}/volat_l0b', os.path.expanduser('~/mnt/WDBLACK/volat_l0b'))
HEADER = ['name', 'coin', 'as_of_us', 'value', 'known_at_us', 'stale', 'empty_reason', 'flags']
MCOLS = ['producer', 'edition', 'edition_sha16', 'rows', 'names', 'coins', 'file', 'file_sha16', 'text_sha16',
         'seconds', 't5_hash', 't5_recorded', 'verdict', 'written_utc', 'name_list']


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def sha16(path):
    with open(path, 'rb') as f:
        return sha16_bytes(f.read())


BUILDER_SHA16 = sha16(os.path.abspath(__file__))


def root_dir(root=None):
    if root:
        return root
    for r in ROOTS:
        if os.path.isdir(os.path.dirname(r)):
            return r
    raise SystemExit('no l0b root: the SSD WDBLACK is not mounted')


def _f(x, what):
    s = '' if x is None else (x if isinstance(x, str) else str(x))
    if '\t' in s or '\n' in s or '\r' in s:
        raise ValueError('a tab or a line end in %s: %r' % (what, s))
    return s


def _value(v):
    if v is None:
        return ''
    if isinstance(v, float):
        return repr(v)
    return _f(v, 'value')


def _int(v, what):
    if v is None:
        return ''
    if isinstance(v, numbers.Integral) and not isinstance(v, bool):
        return str(int(v))
    raise ValueError('%s is not an integer: %r' % (what, v))


def _flags(fl):
    if fl is None:
        return ''
    if isinstance(fl, str):
        return _f(fl, 'flags')
    return _f(','.join(sorted(str(x) for x in fl)), 'flags')


def _row(name, r):
    if isinstance(r, dict):
        r = (r.get('coin'), r.get('as_of_us'), r.get('value'), r.get('known_at_us'), r.get('stale'),
             r.get('empty_reason'), r.get('flags'))
    if len(r) != 7:
        raise ValueError('a row of %s has %d fields, not 7: %r' % (name, len(r), r))
    coin, as_of, value, known, stale, reason, flags = r
    if (value is None) != bool(reason):
        raise ValueError('value and empty_reason disagree in %s: %r' % (name, r))
    return (_f(name, 'name'), _f(coin, 'coin'), _int(as_of, 'as_of_us'), _value(value), _int(known, 'known_at_us'),
            '1' if stale else '0', _f(reason, 'empty_reason'), _flags(flags))


def write_day_file(day, producer, edition_path, out, seconds=None, t5_hash=None, t5_recorded=None, root=None):
    """writes <root>/<day>/<producer>.tsv.gz and parts/<producer>.manifest.tsv (both new); returns their facts"""
    t0 = time.time()
    if not (isinstance(day, str) and len(day) == 8 and day.isdigit()):
        raise ValueError('day is YYYYMMDD: %r' % (day,))
    ed = os.path.abspath(edition_path)
    ed_sha = sha16(ed)
    rows = [_row(name, r) for name in out for r in out[name]]
    rows.sort(key=lambda t: (t[0], t[1], int(t[2]) if t[2] else -1))
    names = sorted(out)
    coins = sorted(set(t[1] for t in rows))
    dups = sum(1 for a, b in zip(rows, rows[1:]) if a[:3] == b[:3])
    banner = '# era TARDIS; l0b builder %s; producer %s %s %s; day %s' % (BUILDER_SHA16, producer, os.path.basename(ed), ed_sha, day)
    d = os.path.join(root_dir(root), day)
    os.makedirs(os.path.join(d, 'parts'), exist_ok=True)
    path = os.path.join(d, producer + '.tsv.gz')
    th = hashlib.sha256()
    with open(path, 'xb') as fh:
        with gzip.GzipFile(filename='', mode='wb', fileobj=fh, mtime=0, compresslevel=6) as gz:
            buf = []
            for line in [banner, '\t'.join(HEADER)] + ['\t'.join(t) for t in rows]:
                buf.append(line + '\n')
                if len(buf) >= 20000:
                    b = ''.join(buf).encode('utf-8'); th.update(b); gz.write(b); buf = []
            b = ''.join(buf).encode('utf-8'); th.update(b); gz.write(b)
    verdict = 'NO_T5' if not t5_recorded else ('EQUAL' if t5_hash == t5_recorded else 'DIFFERENT')
    info = dict(producer=producer, edition=os.path.basename(ed), edition_sha16=ed_sha, rows=len(rows), names=len(names),
                coins=len(coins), file=path, file_sha16=sha16(path), text_sha16=th.hexdigest()[:16],
                seconds='' if seconds is None else '%.1f' % seconds, t5_hash=t5_hash or '', t5_recorded=t5_recorded or '',
                verdict=verdict, written_utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                name_list=';'.join(names))
    with open(os.path.join(d, 'parts', producer + '.manifest.tsv'), 'x') as fh:
        fh.write('\t'.join(MCOLS) + '\n' + '\t'.join(str(info[k]) for k in MCOLS) + '\n')
    info['duplicates'] = dups
    info['write_seconds'] = round(time.time() - t0, 1)
    del info['name_list']
    return info


def check(day, producer, root=None):
    path = os.path.join(root_dir(root), day, producer + '.tsv.gz')
    n = empties = 0; names = set(); coins = set()
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        banner = f.readline().rstrip('\n'); header = f.readline().rstrip('\n').split('\t')
        if not banner.startswith('# era TARDIS; l0b builder ') or header != HEADER:
            raise SystemExit('BAD HEAD %s: %r %r' % (path, banner, header))
        for line in f:
            t = line.rstrip('\n').split('\t')
            if len(t) != 8:
                raise SystemExit('BAD LINE %d of %s: %r' % (n + 3, path, line[:200]))
            n += 1; names.add(t[0]); coins.add(t[1]); empties += (t[3] == '')
    print('CHECK %s %s rows %d names %d coins %d empty %d | %s' % (day, producer, n, len(names), len(coins), empties, banner))


def assemble(day, root=None):
    d = os.path.join(root_dir(root), day)
    lines = []
    for p in sorted(os.listdir(os.path.join(d, 'parts'))):
        if p.endswith('.manifest.tsv'):
            with open(os.path.join(d, 'parts', p)) as f:
                f.readline(); lines.append(f.readline().rstrip('\n'))
    name = 'MANIFEST_%s.tsv' % day; k = 1
    while os.path.exists(os.path.join(d, name)):
        k += 1; name = 'MANIFEST_%s_r%d.tsv' % (day, k)
    with open(os.path.join(d, name), 'x') as f:
        f.write('# era TARDIS; l0b builder %s; day %s; producers %d\n' % (BUILDER_SHA16, day, len(lines)))
        f.write('\t'.join(MCOLS) + '\n' + ''.join(l + '\n' for l in lines))
    v = [l.split('\t')[MCOLS.index('verdict')] for l in lines]
    print('ASSEMBLED %s: %d producers, EQUAL %d, DIFFERENT %d, NO_T5 %d' % (name, len(lines), v.count('EQUAL'), v.count('DIFFERENT'), v.count('NO_T5')))


if __name__ == '__main__':
    if len(sys.argv) >= 4 and sys.argv[1] == 'check':
        check(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 3 and sys.argv[1] == 'assemble':
        assemble(sys.argv[2])
    else:
        print(__doc__)
