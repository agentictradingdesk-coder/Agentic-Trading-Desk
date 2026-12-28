#!/usr/bin/env python3
"""l0b_write_v2.py: writer edition 2 of the new layer 0 (l0b). DAYB for the JUDGE, 5 Oct 2026. PAPER F258.

WHAT IS THE SAME AS EDITION 1 (l0b_write_v1.py 6f2f1dbd37ef68f7): the data file <root>/<D>/<P>.tsv.gz (gzip mtime 0, UTF-8, tab
separated: the banner line, the header line, one line per value sorted by name, coin, as_of_us; v1's own row rules _row, imported),
and parts/<P>.manifest.tsv (v1's 15 columns, so v1's assemble, the dispatcher's built() and the UI read it as before). The banner keeps
v1's form and names the writer that wrote it: '# era TARDIS; l0b builder <sha16 of THIS file>; producer <P> <edition> <sha16>; day <D>'.
WHAT IS NEW: parts/<P>.inputs.tsv, written after the data file and BEFORE the manifest (a manifest there means its inputs file is there):
  kind   name   path   size   mtime_utc   sha16   note
  job      the runner job id (from configure())
  driver   the driver the job ran (its path and sha16), and the command that wrote the job (day_build_v<n>.py)
  edition  the producer's edition file and sha16
  settings the producer's settings file and sha16 ('-' when it names none)
  marker   every pack marker of a reader-day the producer reads (path, size, mtime, sha16)
  links    the links folder: pack links in it and packs the readers built there themselves (0 when every pack was shared)
USE (inside a runner job, under the __main__ guard): import l0b_write_v2 as W2; W2.configure(job=..., driver=..., command=...,
  settings=..., markers=[...], links=[...]); then W2.write_day_file(day, producer, edition_path, out, seconds=, t5_hash=, t5_recorded=,
  root=) exactly as v1's. A driver written for v1 is given v2 by: import l0b_write_v1 as W1; W1.write_day_file = W2.write_day_file.
CLI: python3 l0b_write_v2.py inputs <D> <P> [root]   prints parts/<P>.inputs.tsv. NEVER writes over a file: every file is opened 'x'."""
import datetime, gzip, hashlib, os, sys, time
import l0b_write_v1 as V1

HEADER, MCOLS, sha16, sha16_bytes, root_dir, _row = V1.HEADER, V1.MCOLS, V1.sha16, V1.sha16_bytes, V1.root_dir, V1._row
BUILDER_SHA16 = sha16(os.path.abspath(__file__))
ICOLS = ['kind', 'name', 'path', 'size', 'mtime_utc', 'sha16', 'note']
CONF = {'job': '', 'driver': '', 'command': '', 'settings': '', 'markers': [], 'links': []}


def configure(**kw):
    for k, v in kw.items():
        if k not in CONF:
            raise KeyError(k)
        CONF[k] = v


def _utc(t):
    return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _file_row(kind, name, p, note=''):
    if p and p != '-' and os.path.isfile(p):
        st = os.stat(p)
        return [kind, name, p, str(st.st_size), _utc(st.st_mtime), sha16(p), note]
    return [kind, name, p or '-', '', '', '', note or ('missing' if p and p != '-' else '')]


def _links_rows():
    out = []
    for lk in CONF['links']:
        nl = nb = 0
        for dp, ds, fs in os.walk(lk):
            for f in fs:
                if f.endswith('.npz') or f.endswith('.json'):
                    if os.path.islink(os.path.join(dp, f)):
                        nl += 1
                    else:
                        nb += 1
        out.append(['links', os.path.basename(lk), lk, '', '', '', 'pack links %d; packs the readers built here %d' % (nl, nb)])
    return out


def write_day_file(day, producer, edition_path, out, seconds=None, t5_hash=None, t5_recorded=None, root=None):
    """writes <root>/<day>/<producer>.tsv.gz, then parts/<producer>.inputs.tsv, then parts/<producer>.manifest.tsv (all new)"""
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
    irows = [['job', str(CONF['job']), '', '', '', '', 'the runner job that ran the producer'],
             _file_row('driver', os.path.basename(CONF['driver'] or '-'), CONF['driver'], 'the driver the job ran'),
             _file_row('driver', os.path.basename(CONF['command'] or '-'), CONF['command'], 'the command that wrote the job'),
             _file_row('edition', os.path.basename(ed), ed),
             _file_row('settings', os.path.basename(CONF['settings'] or '-'), CONF['settings'])]
    irows += [_file_row('marker', os.path.basename(m), m) for m in CONF['markers']]
    irows += _links_rows()
    irows.append(['writer', os.path.basename(__file__), os.path.abspath(__file__), '', '', BUILDER_SHA16, 'l0b_write_v2.py'])
    with open(os.path.join(d, 'parts', producer + '.inputs.tsv'), 'x') as fh:
        fh.write('\t'.join(ICOLS) + '\n' + ''.join('\t'.join(str(x) for x in r) + '\n' for r in irows))
    with open(os.path.join(d, 'parts', producer + '.manifest.tsv'), 'x') as fh:
        fh.write('\t'.join(MCOLS) + '\n' + '\t'.join(str(info[k]) for k in MCOLS) + '\n')
    info['duplicates'] = dups
    info['write_seconds'] = round(time.time() - t0, 1)
    del info['name_list']
    return info


if __name__ == '__main__':
    if len(sys.argv) >= 4 and sys.argv[1] == 'inputs':
        print(open(os.path.join(root_dir(sys.argv[4] if len(sys.argv) > 4 else None), sys.argv[2], 'parts', sys.argv[3] + '.inputs.tsv')).read())
    else:
        print(__doc__)
