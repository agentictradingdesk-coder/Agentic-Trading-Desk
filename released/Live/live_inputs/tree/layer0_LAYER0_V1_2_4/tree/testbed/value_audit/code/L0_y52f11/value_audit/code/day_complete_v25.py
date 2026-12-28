#!/usr/bin/env python3
"""day_complete_v25.py (HCK2 for the JUDGE, 7 Oct 2026; PAPER F258) = code/day_complete_v24.py (0d48c6868900e780), imported whole and checked
by its sha16 (another file stops the run), plus ONLY: HEALTH's RANGE reads the reasons register. A row of the reasons register (--reasons,
else the newest registers/DAY_COMPLETE_REASONS_V<n>.tsv) whose classes hold RANGE lifts the unit word's bound for its producer and each of
its settings (';' joined), finite only, exactly as v20's RANGE_CARD does for C8 S02 and S05; the HEALTH row then says 'bounds: none, its
card says so: <card> line <line>: "<quote>" (<register> <sha16>)'. The first row naming a (producer, setting) wins; v20's own two stay.
Asked: the JUDGE, FOR HCK2 03:59:57Z (A5 S01 RANGE: BY_CARD, CARD_A5_V5.md: a share over 1 by design, never clipped); the row is
registers/DAY_COMPLETE_REASONS_V11.tsv (A5 S01;S02 RANGE, line 119, rule 8). Every other rule and check is v24's, line for line.
USE: every mode of v24; --selftest (v24's, then the RANGE rows read from a planted register).
"""
import sys, os, glob, hashlib, importlib.util, tempfile


def _sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def _first(cands):
    for c in cands:
        if os.path.exists(c):
            return c
    return cands[0]


HERE = os.path.dirname(os.path.abspath(__file__))
CODE = HERE if os.path.isfile(os.path.join(HERE, 'day_complete_v24.py')) else _first(
    ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code',
     os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')))
V24_FILE, V24_SHA16 = os.path.join(CODE, 'day_complete_v24.py'), '8ac7be9ed3d2638f'


def _load(name, path, want):
    s = _sha16(path)
    if s != want:
        raise SystemExit('STOP %s: sha16 %s, %s expected' % (path, s, want))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m


V24 = _load('day_complete_v24', V24_FILE, V24_SHA16)          # v24 loads v23 (and so v22, v21, v20, v19, v17), each by sha16
V23, V22, V21, V20, V17 = V24.V23, V24.V22, V24.V21, V24.V20, V24.V17


def opt(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def reasons_path():
    p = opt('--reasons')
    if p:
        return p
    c = sorted(glob.glob(os.path.join(V24.REG, 'DAY_COMPLETE_REASONS_V*.tsv')), key=lambda x: int(x.rsplit('_V', 1)[1].split('.')[0]))
    return c[-1] if c else None


def range_rows(path):
    """{(producer, setting): words} of the RANGE rows of a reasons register"""
    out = {}
    if not path or not os.path.isfile(path):
        return out
    s = _sha16(path)
    for r in V17.read_rules(path):
        if 'RANGE' in (r.get('classes') or '').split(','):
            for S in (r.get('settings') or '').split(';'):
                if S and (r['producer'], S) not in out:
                    out[(r['producer'], S)] = '%s line %s: "%s" (%s %s)' % (r.get('card'), r.get('line'), r.get('quote'), os.path.basename(path), s)
    return out


RANGE_FROM = reasons_path()
for _k, _w in range_rows(RANGE_FROM).items():
    V20.RANGE_CARD.setdefault(_k, _w)          # v20's own rows stay first
V20.__file__ = os.path.abspath(__file__)      # the registers, report and board name the file that runs: this one


def range_selftest():
    L = []; tmp = tempfile.mkdtemp(prefix='v25r_'); p = os.path.join(tmp, 'R.tsv')
    with open(p, 'x') as fh:
        fh.write('# test\nproducer\tsettings\tclasses\tcard\tline\tquote\twhy\n'
                 'X5\tS01;S02\tRANGE\tCARD_X5.md\t9\tthe share can pass 1\tby design\n'
                 'X6\tS01\tCONSTANT_ALL_DAY\tCARD_X6.md\t3\tconstant\tnot RANGE\n'
                 'C8\tS02\tRANGE\tCARD_C8.md\t1\tother words\tv20 stays first\n')
    got = range_rows(p); before = dict(V20.RANGE_CARD)
    a = set(got) == {('X5', 'S01'), ('X5', 'S02'), ('C8', 'S02')} and 'the share can pass 1' in got[('X5', 'S01')]
    L.append('R %s: the RANGE rows read, settings split, other classes left (%s)' % ('PASS' if a else 'FAIL', sorted(got)))
    for k, w in got.items():
        V20.RANGE_CARD.setdefault(k, w)
    b = V20.RANGE_CARD[('C8', 'S02')] == before[('C8', 'S02')] and ('X5', 'S02') in V20.RANGE_CARD and ('X6', 'S01') not in V20.RANGE_CARD
    L.append('R %s: v20\'s own C8 S02 kept; X5 S02 lifted; X6 not' % ('PASS' if b else 'FAIL'))
    for k in set(V20.RANGE_CARD) - set(before):
        del V20.RANGE_CARD[k]
    c = V20.health_selftest()
    L.append('R %s: v20 HEALTH selftest with the lifted rows removed' % ('PASS' if c else 'FAIL'))
    print('\n'.join(L)); return a and b and c


def main():
    if '--selftest' in sys.argv:
        x = V24.grid_selftest(); y = range_selftest()
        a = V20.selftest(); c = V21.edition_selftest(); d = V21.fold_selftest(); e = V22.clock_selftest(); g = V23.pin_selftest()
        ok = x and y and a and c and d and e and g
        print('V25 SELFTEST %s (v20 FIFTHS %s, v21 EDITION %s, v21 FOLD %s, v22 CLOCK %s, v23 E6 %s, v24 G+P %s, v25 RANGE %s)' % tuple(
            ('PASS' if z else 'FAIL') for z in (ok, a, c, d, e, g, x, y)))
        return 0 if ok else 1
    print('V25 RANGE rows from %s: %s' % (RANGE_FROM or '-', ' '.join('%s %s' % k for k in sorted(range_rows(RANGE_FROM))) or 'none'))
    return V24.main()


if __name__ == '__main__':
    sys.exit(main())
