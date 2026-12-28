#!/usr/bin/env python3
"""day_complete_v23.py (HCK2 for the JUDGE, 7 Oct 2026; PAPER F258) = code/day_complete_v22.py (662e1a084d6995ff), imported whole and checked
by its sha16 (another file stops the run): every check of v22 (and so of v21, v20, v19, v17) runs as v22 runs it, but EDITION's rule E6 reads
the two kinds of record row the builder now allows (code/day_build_v38.py (b), code/day_build_v39.py (P); the JUDGE 21:01:05Z (3), 23:06:02Z):
  E6  a row of the build's record that loads another producer X's code (of_producer X, not <P>, a producer of the register; not SETTINGS,
      DRIVER or CARD) whose sha16 is not X's newest row:
      E6a role OWN_CHAIN: X's lower edition imported under X's in-force edition (allowed in the whole closure since v38 (b)): a NOTE;
      E6b role PINNED_RULED: a NOTE when its pinned file (basename) and sha16, with its importer (the row's note 'from <file>'), are a row of
          the newest registers/GUARD_PINS_RULED_V<n>.tsv (V1 da19d97825450f33; ARC writes it; --pins FILE or DB2_PINS for a test), the
          importer's sha16 that row's when the record names the importer's file; else FAULT EDITION_PIN_UNRULED <P> loads <X> <file> <sha16>;
      any other role (an import, a loader target, PINNED_OLD of a test guard): FAULT EDITION_STALE <P> loads <X> <built> <in force> (v21).
Every other rule of EDITION (E0 to E5) and every other check is v22's, line for line. The record's note column is now read (the importer).
USE: every mode of v22 (python3 day_complete_v23.py <D> --root <l0b root> --for <roster root> [--workers 2] ...; --editions FOLDER;
--selftest: v22's selftests, then E6a and E6b on synthetic records: a row of each kind quiet, an unruled pin caught, a stale import caught).
"""
import sys, os, re, glob, hashlib, collections, importlib.util, tempfile, shutil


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
CODE = HERE if os.path.isfile(os.path.join(HERE, 'day_complete_v22.py')) else _first(
    ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code',
     os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')))
V22_FILE, V22_SHA16 = os.path.join(CODE, 'day_complete_v22.py'), 'b775eec3de74ecf5'


def _load(name, path, want):
    s = _sha16(path)
    if s != want:
        raise SystemExit('STOP %s: sha16 %s, %s expected' % (path, s, want))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m


V22 = _load('day_complete_v22', V22_FILE, V22_SHA16)          # v22 loads v21 (and so v20, v19, v17), each by sha16
V21, V20, V17 = V22.V21, V22.V20, V22.V17
_tsv, _col, read_pe, read_manifests, builder_of = V21._tsv, V21._col, V21.read_pe, V21.read_manifests, V21.builder_of
OPTS = V22.OPTS + ('--pins',)


def opt(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def read_pins():
    """the ruled pins: ({(importer file, importer sha16, pinned file, pinned sha16)}, words); none when no register"""
    p = opt('--pins') or os.environ.get('DB2_PINS')
    if not p:
        fs = glob.glob(os.path.join(V17.REG, 'GUARD_PINS_RULED_V*.tsv'))
        ver = lambda f: int(re.search(r'_V(\d+)\.tsv$', f).group(1)) if re.search(r'_V(\d+)\.tsv$', f) else -1
        p = max(fs, key=ver) if fs else ''
    if not p or not os.path.isfile(p):
        return set(), 'no pins register (%s)' % (p or 'registers/GUARD_PINS_RULED_V*.tsv')
    hdr, rows = _tsv(p)
    return set((r.get('importer_file', ''), r.get('importer_sha16', ''), r.get('pinned_file', ''), r.get('pinned_sha16', '')) for r in rows), \
        'the pins register %s %s (%d rows)' % (os.path.basename(p), _sha16(p), len(rows))


def pin_ok(x, pins, rr_all=None):
    """E6b: the row's pinned file and sha16 with its importer (the note's 'from <file>') a row of the pins register: the row's words, else None"""
    b = os.path.basename(x.get('file', '')); s = x.get('sha16', ''); m = re.search(r'from (\S+)\s*$', x.get('note', '') or ''); imp = m.group(1) if m else None
    hits = [r for r in pins if r[2] == b and r[3] == s and (imp is None or r[0] == imp)]
    if imp is not None and rr_all is not None:
        shas = set(y['sha16'] for y in rr_all if os.path.basename(y.get('file', '')) == imp)
        if shas:
            hits = [r for r in hits if r[1] in shas]
    return ('%s %s -> %s %s' % hits[0]) if hits else None


def read_record(folder, D):
    """the build's record (the day folder first, then $DB2_BUILT_DIR, --built-dir, registers/, under the folder's real name):
    (path, {producer: [{role, sha16, of, file}]}, why); (None, {}, '') when there is none; (path, None, why) when it cannot be read"""
    cands = sorted(glob.glob(os.path.join(folder, 'L0B_EDITIONS_BUILT_%s*.tsv' % D)))
    if not cands:
        for d in (os.environ.get('DB2_BUILT_DIR'), opt('--built-dir'), V17.REG):
            p = os.path.join(d or '', 'L0B_EDITIONS_BUILT_%s.tsv' % os.path.basename(os.path.realpath(folder)))
            if d and os.path.isfile(p):
                cands = [p]; break
    if not cands:
        return None, {}, ''
    p = cands[-1]; hdr, rows = _tsv(p); cp = _col(hdr, ('producer',)); cs = _col(hdr, ('edition_sha16', 'code_sha16')); rec = collections.defaultdict(list)
    if cp and 'role' in hdr and 'sha16' in hdr:
        for r in rows:
            rec[r.get(cp, '')].append({'role': r.get('role', '').upper(), 'sha16': r.get('sha16', ''), 'of': '' if r.get('of_producer', '') in ('', '?') else r['of_producer'], 'file': r.get('file', ''), 'note': r.get('note', '')})
    elif cp and cs:
        for r in rows:
            P = r.get(cp, ''); rec[P].append({'role': 'CODE', 'sha16': r.get(cs, ''), 'of': P, 'file': r.get('edition', '')})
            for k in ('settings', 'driver', 'card'):
                if r.get(k + '_sha16'):
                    rec[P].append({'role': k.upper(), 'sha16': r[k + '_sha16'], 'of': P, 'file': r.get(k, '')})
    else:
        return p, None, 'the record %s %s has no producer with role and sha16 columns, nor producer and edition_sha16 (its columns: %s)' % (p, _sha16(p), ', '.join(hdr[:14]))
    return p, dict(rec), ''


def edition_check(folder, pe_path):
    """E0 to E5 on one day folder: (D, rows, faults, words)"""
    D = re.search(r'(\d{8})', os.path.basename(os.path.normpath(folder))).group(1); rows = []

    def f(rule, P, what, detail, verdict='FAULT'):
        rows.append(('EDITION', rule, P, '', '', what, detail, verdict))
    newest, words = read_pe(pe_path); man = read_manifests(folder); cur = 0; rp = None
    pins, pins_words = read_pins()
    if newest is None:
        f('E0', '-', 'EDITION_NO_REGISTER: ' + words, 'E1 to E5 NOT RUN; parts %d' % len(man))
    else:
        rp, rec, rwhy = read_record(folder, D)
        bf, bv = builder_of(folder)
        if rp is None and bv is not None and bv >= 36:
            f('E4', '-', 'EDITION_NO_RECORD: built by %s, no record L0B_EDITIONS_BUILT_%s.tsv' % (bf, os.path.basename(os.path.realpath(folder))), folder)
        elif rp is None:
            f('E4', '-', 'no build record L0B_EDITIONS_BUILT_%s_r<n>.tsv (built by %s): settings and driver not compared' % (D, bf or 'no BUILD_PLAN.tsv'), folder, 'NOTE')
        elif rec is None:
            f('E4', '-', 'EDITION_RECORD_DIFFERS: ' + rwhy, 'E4 NOT RUN')
        for P in sorted(man):
            m = man[P]; n = newest.get(P); ok = True
            if not m['sha16']:
                f('E1', P, 'EDITION_NO_STAMP %s' % P, 'the manifest %s names edition %r and no edition_sha16' % (m['file'], m['edition'])); continue
            if n is None:
                f('E2', P, 'EDITION_NO_ROW %s' % P, 'built %s %s; the register has no row of %s' % (m['edition'], m['sha16'], P)); continue
            if m['sha16'] != n['sha16']:
                ok = False; f('E3', P, 'EDITION_STALE %s %s %s' % (P, m['sha16'], n['sha16']), 'built %s %s; in force %s %s (the register row %d, its edition row %d of %s)' % (
                    m['edition'], m['sha16'], n['code'] or '-', n['sha16'], n['row'], n['editions'], P))
            elif n['code'] and m['edition'] and m['edition'] != n['code']:
                f('E3', P, 'the same sha16 %s under another file name: built %s, the register %s' % (m['sha16'], m['edition'], n['code']), 'the register row %d' % n['row'], 'NOTE')
            if rp is not None and rec is not None:
                rr = rec.get(P)
                if not rr:
                    ok = False; f('E4', P, 'EDITION_RECORD_DIFFERS %s' % P, 'the record %s has no row of %s' % (rp, P))
                else:
                    code = [x['sha16'] for x in rr if x['role'] in ('CODE', 'REUSED') and x['of'] in (P, '')]
                    if m['sha16'] not in code:
                        ok = False; f('E4', P, 'EDITION_RECORD_DIFFERS %s' % P, 'the manifest %s, the record\'s CODE and REUSED rows of %s: %s' % (m['sha16'], P, ','.join(code) or 'none'))
                    for k in ('settings', 'driver', 'card'):
                        want = n[k + '_sha16']; got = sorted(set(x['sha16'] for x in rr if x['role'] == k.upper() and x['sha16']))
                        if want and got and got != [want]:
                            ok = False; f('E4', P, 'EDITION_STALE %s %s %s %s' % (P, k, ','.join(got), want), 'the record %s; the register row %d' % (rp, n['row']))
                    for x in rr:
                        X = x['of']
                        if X and X != P and X in newest and x['role'] not in ('SETTINGS', 'DRIVER', 'CARD') and x['sha16'] and x['sha16'] != newest[X]['sha16']:
                            if x['role'] == 'OWN_CHAIN':                                                     # v23 E6a: X's lower edition under X's in-force edition
                                f('E6', P, 'OWN_CHAIN %s under its in-force edition: %s %s' % (X, os.path.basename(x['file']), x['sha16']), 'the record %s (JUDGE 21:01:05Z (3); day_build_v38 (b))' % rp, 'NOTE'); continue
                            if x['role'] == 'PINNED_RULED':                                                  # v23 E6b: a ruled pin, checked against the pins register
                                hit = pin_ok(x, pins, [y for v in rec.values() for y in v])
                                if hit:
                                    f('E6', P, 'PINNED_RULED %s loads %s %s %s (%s)' % (P, X, os.path.basename(x['file']), x['sha16'], hit), 'the record %s; %s' % (rp, pins_words), 'NOTE'); continue
                                ok = False; f('E6', P, 'EDITION_PIN_UNRULED %s loads %s %s %s' % (P, X, os.path.basename(x['file']), x['sha16']), 'the record %s: %s; not a row of %s' % (rp, x.get('note', '-'), pins_words)); continue
                            ok = False; f('E6', P, 'EDITION_STALE %s loads %s %s %s' % (P, X, x['sha16'], newest[X]['sha16']), 'the record %s: %s %s; in force %s' % (rp, x['role'], x['file'], newest[X]['code'] or '-'))
            if ok:
                cur += 1; f('E3', P, 'CURRENT %s %s' % (m['edition'], m['sha16']), 'the register row %d' % n['row'], 'NOTE')
        for P in sorted(set(newest) - set(man)):
            f('E5', P, 'no part on the day (the register: %s %s)' % (newest[P]['code'] or '-', newest[P]['sha16']), 'COVERAGE judges an absent producer', 'NOTE')
    nf = sum(1 for x in rows if x[7] == 'FAULT')
    return D, rows, nf, '%s EDITION %s (%d FAULT; %d parts, %d CURRENT; %s; record %s)' % (
        os.path.basename(os.path.normpath(folder)), 'FAIL' if nf else 'PASS', nf, len(man), cur, words, (rp + ' ' + _sha16(rp)) if rp else 'none')


V21.read_record, V21.edition_check = read_record, edition_check     # v21's edition_days and editions_main call these (v22 runs them)
V20.__file__ = os.path.abspath(__file__)      # the registers, report and board name the file that runs: this one


# ---------------------------------------------------------------- the selftest of E6a and E6b: synthetic records in day_build_v39's form
BC = ['day', 'version', 'producer', 'role', 'file', 'sha16', 'of_producer', 'row', 'note']
PIN_ROWS = [('prod_A_v1.py', '1111aaaa1111aaaa', 'prod_B_v1.py', '2222bbbb00000000')]
P_BASE = [('A', 'CODE', 'prod_A_v1.py', '1111aaaa1111aaaa', 'A', 'the row\'s code file'), ('B', 'CODE', 'prod_B_v2.py', '2222bbbb2222bbbb', 'B', 'the row\'s code file'),
          ('C', 'CODE', 'prod_C_v3.py', '3333cccc3333cccc', 'C', 'the row\'s code file')]
P_CASES = [   # (case, rows added to the record, the pins register rows, the FAULTs wanted, the E6 NOTE wanted)
    ('a record of v39 with no pin', [], PIN_ROWS, set(), None),
    ('OWN_CHAIN of another producer (C v2 under C v3, loaded by A)', [('A', 'OWN_CHAIN', 'prod_C_v2.py', '3333cccc00000000', 'C', 'import from prod_C_v3.py')], PIN_ROWS, set(), 'OWN_CHAIN'),
    ('a ruled pin (A v1 -> B v1)', [('A', 'PINNED_RULED', 'prod_B_v1.py', '2222bbbb00000000', 'B', 'import from prod_A_v1.py')], PIN_ROWS, set(), 'PINNED_RULED'),
    ('a pin not ruled (no row)', [('A', 'PINNED_RULED', 'prod_B_v1.py', '2222bbbb00000000', 'B', 'import from prod_A_v1.py')], [], {('E6', 'A')}, None),
    ('a pin of another sha16', [('A', 'PINNED_RULED', 'prod_B_v1.py', '2222bbbb11111111', 'B', 'import from prod_A_v1.py')], PIN_ROWS, {('E6', 'A')}, None),
    ('a pin from another importer', [('C', 'PINNED_RULED', 'prod_B_v1.py', '2222bbbb00000000', 'B', 'import from prod_C_v3.py')], PIN_ROWS, {('E6', 'C')}, None),
    ('a stale import (not a pin)', [('A', 'IMPORT', 'prod_B_v1.py', '2222bbbb00000000', 'B', 'import from prod_A_v1.py')], PIN_ROWS, {('E6', 'A')}, None),
]


def pin_selftest():
    ok = True; L = []; tmp = tempfile.mkdtemp(prefix='hck2_v23_st_')
    try:
        for i, (pid, add, pins, want, note) in enumerate(P_CASES):
            root = os.path.join(tmp, 'c%d' % i); F = os.path.join(root, '20260720_r9'); os.makedirs(os.path.join(F, 'parts'))
            for P, role, fl, s, X, nt in P_BASE:
                with open(os.path.join(F, 'parts', '%s.manifest.tsv' % P), 'x') as fh:
                    fh.write('producer\tedition\tedition_sha16\trows\tnames\n%s\t%s\t%s\t10\t2\n' % (P, fl, s))
            pe = os.path.join(root, 'PE.tsv')
            with open(pe, 'x') as fh:
                fh.write('producer\tedition\tedition_sha16\n' + ''.join('%s\t%s\t%s\n' % (P, fl, s) for P, role, fl, s, X, nt in P_BASE))
            pp = os.path.join(root, 'PINS.tsv')
            with open(pp, 'x') as fh:
                fh.write('# test pins\nimporter_file\timporter_sha16\tpinned_file\tpinned_sha16\twhy\truling\n' + ''.join('\t'.join(r) + '\tw\tr\n' for r in pins))
            with open(os.path.join(F, 'L0B_EDITIONS_BUILT_20260720_r9.tsv'), 'x') as fh:
                fh.write('# BUILT 20260720 r9 (selftest)\n' + '\t'.join(BC) + '\n' + ''.join('\t'.join(('20260720', 'r9', P, role, '/x/' + fl, s, X, '1', nt)) + '\n' for P, role, fl, s, X, nt in P_BASE + add))
            os.environ['DB2_PINS'] = pp
            try:
                D, rows, nf, w = edition_check(F, pe)
            finally:
                os.environ.pop('DB2_PINS', None)
            got = set((x[1], x[2]) for x in rows if x[7] == 'FAULT'); notes = [x[5] for x in rows if x[1] == 'E6' and x[7] == 'NOTE']
            good = got == want and (note is None and not notes or note is not None and any(n.startswith(note) for n in notes)); ok = ok and good
            L.append('E6 SELFTEST %s: %s; want %s %s; got %s %s' % (pid, ('QUIET' if not want else 'CAUGHT') if good else 'NOT AS WANTED', sorted(want), note or '', sorted(got),
                     ' | '.join(x[5][:100] for x in rows if x[1] == 'E6')))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    L.append('E6 SELFTEST %s: %d cases' % ('PASS' if ok else 'FAIL', len(P_CASES))); print('\n'.join(L)); return ok


def main():
    if '--selftest' in sys.argv:
        a = V20.selftest(); b = V20.health_selftest(); c = V21.edition_selftest(); d = V21.fold_selftest(); e = V22.clock_selftest(); g = pin_selftest()
        print('V23 SELFTEST %s (v20 FIFTHS %s, v20 HEALTH %s, v21 EDITION %s, v21 FOLD %s, v22 CLOCK %s, E6 %s)' % tuple(('PASS' if x else 'FAIL') for x in (a and b and c and d and e and g, a, b, c, d, e, g)))
        return 0 if a and b and c and d and e and g else 1
    return V22.main()


if __name__ == '__main__':
    sys.exit(main())
