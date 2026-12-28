#!/usr/bin/env python3
"""edition_loader_v1.py (DB2 for the JUDGE, 6 Oct 2026, board ig; the JUDGE 21:01:05Z (4); PAPER F258): THE ONE LOADER of producer editions.
Every producer import goes through ONE resolution: registers/PRODUCER_EDITIONS.tsv (written only by code/day_build_v36.py --install and
--install-seed), the NEWEST row of the producer (its last row in the file), its code file in code/ checked by the row's sha16, imported
under its own file name. day_build_v36 resolves every member and every producer import by this same module.
  import edition_loader_v1 as EL
  X = EL.load('E1')        # the module of E1's newest passed edition (prod_E1_v<n>.py, sha16 checked)
  EL.resolve('E1')         # its row (a dict of the PRODUCER_EDITIONS columns)
  EL.path('E1')            # its code file, sha16 checked
  EL.newest()              # {producer: its newest row}
  python3 edition_loader_v1.py <P> [<P> ...]   prints each producer's resolution (row, file, sha16) or the STOP
A producer with no row, a row naming no code file, or a code file whose sha16 is not the row's STOPS (EditionError). A module of the same
name already loaded from another file STOPS. For tests only: DB2_PE names another PRODUCER_EDITIONS file and DB2_CODE_DIR another code
folder (unset: the real ones)."""
import hashlib, importlib.util, os, sys

MAC = os.path.isdir('${DATA_DRIVE}') and os.path.isdir('${HOME_DIR}')
HM = os.path.expanduser('~/mnt')
CODE = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(os.path.dirname(CODE), 'registers')


class EditionError(Exception):
    pass


def L(p):
    """a Mac path as this machine sees it"""
    if MAC:
        return p
    return p.replace('${DATA_DRIVE}', HM + '/WDBLACK').replace('/Volumes/Expansion', HM + '/Expansion').replace('${HOME_DIR}/dev', HM + '/dev')


def sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def pe_path():
    return L(os.environ.get('DB2_PE') or os.path.join(REG, 'PRODUCER_EDITIONS.tsv'))


def code_dir():
    return L(os.environ.get('DB2_CODE_DIR') or CODE)


def rows(path=None):
    """every row of PRODUCER_EDITIONS in file order (comment lines skipped)"""
    p = path or pe_path()
    if not os.path.exists(p):
        raise EditionError('NO FILE %s' % p)
    ls = [l.rstrip('\n').split('\t') for l in open(p) if l.strip() and not l.startswith('#')]
    return [dict(zip(ls[0], r)) for r in ls[1:]]


def newest(path=None):
    """{producer: its newest row}: the last row of each producer in the file (rows are only added)"""
    out = {}
    for r in rows(path):
        out[r['producer']] = r
    return out


def resolve(P, path=None):
    r = newest(path).get(P)
    if r is None:
        raise EditionError('NO ROW for %s in %s' % (P, path or pe_path()))
    return r


def path(P, path_=None):
    r = resolve(P, path_); e = (r.get('edition') or '-').strip()
    if e in ('-', ''):
        raise EditionError('the row of %s names no code file' % P)
    f = os.path.join(code_dir(), e)
    if not os.path.exists(f):
        raise EditionError('NO CODE FILE %s for %s' % (f, P))
    s = sha16(f)
    if s != r['edition_sha16']:
        raise EditionError('SHA16 %s of %s is not the row\'s %s (%s)' % (s, f, r['edition_sha16'], P))
    return f


def load(P):
    """the module of P's newest passed edition; its folder on sys.path for its own imports"""
    f = path(P); name = os.path.splitext(os.path.basename(f))[0]
    if os.path.dirname(f) not in sys.path:
        sys.path.insert(0, os.path.dirname(f))
    m = sys.modules.get(name)
    if m is not None:
        mf = os.path.realpath(getattr(m, '__file__', '') or '')
        if mf == os.path.realpath(f):
            return m
        raise EditionError('module %s already loaded from %s, not %s' % (name, mf, f))
    spec = importlib.util.spec_from_file_location(name, f); m = importlib.util.module_from_spec(spec); sys.modules[name] = m
    try:
        spec.loader.exec_module(m)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return m


def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    rc = 0; p = pe_path()
    print('PRODUCER_EDITIONS %s %s' % (p, sha16(p) if os.path.exists(p) else 'none'))
    for P in sys.argv[1:]:
        try:
            r = resolve(P); f = path(P)
            print('RESOLVE %s: row %s (%s), %s %s' % (P, r.get('install_no', '?'), r.get('install_kind', '?'), f, sha16(f)))
        except EditionError as e:
            print('STOP %s: %s' % (P, e)); rc = 3
    return rc


if __name__ == '__main__':
    sys.exit(main())
