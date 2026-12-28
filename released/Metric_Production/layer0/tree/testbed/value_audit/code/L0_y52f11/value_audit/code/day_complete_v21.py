#!/usr/bin/env python3
"""day_complete_v21.py (HCK2 for the JUDGE, 6 Oct 2026, board item ec; PAPER F258; draft 3) = code/day_complete_v20.py (cb6c7853d3476c69),
imported whole and checked by its sha16 (another file stops the run): every check of v20 runs as v20 runs it, and two things are new.
 (ec) EDITION, per day (the owner about 20:1xZ: 'whenever we build a day each producer should be the last version and that has to be
      done via the day build script'; FOR HCK2 20:14:17Z, FOR ALL 20:19:40Z): every part of the day was made by the newest passed edition
      of its producer = the newest row (the last in the file) of that producer in registers/PRODUCER_EDITIONS.tsv (one row per passed
      edition, rows only added, written only by the install step of the day build script; --editions-register FILE for a test). Read
      from the day folder alone: parts/<P>.manifest.tsv (producer, edition, edition_sha16) and, when the build wrote it, its record
      L0B_EDITIONS_BUILT_<D>_r<n>.tsv (in the day folder, else in registers/). The register's columns, by name: producer; the code
      sha16 (edition_sha16 or code_sha16); the code file (edition or code, optional); settings_sha16 and driver_sha16 (optional).
      E0  no register, or no producer or code sha16 column: one FAULT EDITION_NO_REGISTER; E1 to E5 NOT RUN.
      E1  a part whose manifest names no edition sha16: FAULT EDITION_NO_STAMP <P>.
      E2  a part whose producer has no row in the register: FAULT EDITION_NO_ROW <P>.
      E3  a part whose edition sha16 is not the code sha16 of its producer's newest row: FAULT EDITION_STALE <P> <built> <in force>
          (both file names beside); the same sha16 under another file name: a NOTE.
      E4  the build's record (day_build_v36, DB2: day, version, producer, role, file, sha16, of_producer, row, note; roles CODE, REUSED,
          SETTINGS, DRIVER, CARD, HELPER, LOADER; or one row a producer with edition_sha16, settings_sha16, driver_sha16, card_sha16):
          the manifest's edition sha16 is one of the record's CODE or REUSED rows of <P> (else FAULT EDITION_RECORD_DIFFERS <P>); its
          SETTINGS, DRIVER and CARD rows equal the newest row's settings, driver and card sha16 where both name one (else FAULT
          EDITION_STALE <P> settings|driver|card <built> <in force>); a part the record lacks: FAULT EDITION_RECORD_DIFFERS; no record:
          a day built by day_build_v36 or newer (the first line of its BUILD_PLAN.tsv names the builder) is a FAULT EDITION_NO_RECORD;
          a day built before (or with no BUILD_PLAN.tsv) a NOTE, settings and driver not compared, the code check above still run (the
          JUDGE 21:36:16Z (4)). The record is looked for in the
          day folder, then $DB2_BUILT_DIR, --built-dir and registers/, as L0B_EDITIONS_BUILT_<the folder's real name>.tsv.
      E6  a row of the record that loads another producer's code (of_producer X, not <P>, a producer of the register; not SETTINGS,
          DRIVER or CARD) names X's newest sha16 (else FAULT EDITION_STALE <P> loads <X> <built> <in force>); <P>'s own lower
          editions (of_producer <P>) are allowed (the JUDGE 21:01:05Z (3)).
      E5  a producer of the register with no part on the day: a NOTE (COVERAGE judges an absent producer).
      A part made by its newest edition: a NOTE CURRENT. The verdict: FAIL with any FAULT; EDITION blocks a seal (beside v20's eight).
 (b2) HEALTH on the register V2 and newer (MRG 'MRG REGISTER V2 DONE 1048 611ed8f21d683d3a', 20:50:56Z; FOR HCK2 19:07:09Z): a row of
      kind copy_at_fire (the 71 copies at the fire, TRUTH_COPIES) is checked as v20 checks a metric, then hangs under the metric its
      definition names ('copies <P>.<S> at the fire'): the copy's FAULT is a FAULT of that metric (its words name the copy) and the
      copy's own row becomes rule HC, a NOTE; a copy of no metric of the register (V2: TRUTH_COPIES S71, EF.ef_rs_coin_state) keeps its
      own verdict on its HC row. One rule-H row a metric of kind metric (1,048 on V2); a register without a kind column: as v20.
USE:
  python3 day_complete_v21.py <F> <F2> [every option of v20] [--editions-register FILE]   (a pair: every check of v20 and EDITION;
       exit 0 when the SEAL line is PASS, 5 FAIL, 6 WAIT; the day build script calls it after each seal, --for its roster root)
  python3 day_complete_v21.py --editions FOLDER [--editions-register FILE] [--reg DIR]   (EDITION alone on one day folder, in seconds;
       writes DIR/EDITION_CHECK_<D>_V1.tsv when --reg; prints 'EDITION <folder> PASS|FAIL <n> FAULT'; exit 0 PASS, 7 FAIL)
  python3 day_complete_v21.py --selftest   (v20's two selftests; EDITION on synthetic days: a clean day quiet, each plant caught by its
       rule alone; the HEALTH fold on a synthetic register with copies)
Every other mode is v20's, run by v20 (--fifths, --fifths-proof, --plant-health, --prove-health, --prove).
"""
import sys, os, re, glob, hashlib, collections, time, datetime, importlib.util, csv, tempfile, shutil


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
CODE = HERE if os.path.isfile(os.path.join(HERE, 'day_complete_v20.py')) else _first(
    ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code',
     os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')))
V20_FILE, V20_SHA16 = os.path.join(CODE, 'day_complete_v20.py'), '69a5c92af81d81fd'


def _load(name, path, want):
    """a module from its file, after its sha16 (another file stops the run)"""
    s = _sha16(path)
    if s != want:
        raise SystemExit('STOP %s: sha16 %s, %s expected' % (path, s, want))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m


V20 = _load('day_complete_v20', V20_FILE, V20_SHA16)          # v20 loads v19 (and v19 v17, lah_lookahead_v2, d2d_rows_v1), each by sha16
V19, V17 = V20.V19, V20.V17
CHECKS_DAY = V20.CHECKS_DAY + ('EDITION',)
SEAL_CHECKS = V20.SEAL_CHECKS + ('EDITION',)                    # EDITION blocks a seal at any FAULT (FOR HCK2 20:14:17Z (4))
PE_NAME = 'PRODUCER_EDITIONS.tsv'
OPTS = V20.OPTS + ('--editions', '--editions-register', '--built-dir')
SEAL = [None]
ROOT = [None]


def opt(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


# ---------------------------------------------------------------- (ec) EDITION: every part made by its producer's newest passed edition
def _tsv(path):
    """(header, rows as dicts) of a tab file: '#' lines and blank lines skipped, the first other line the header; '-' read as empty"""
    hdr = None; rows = []
    with open(path, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            if line.startswith('#') or not line.strip():
                continue
            f = line.rstrip('\n').split('\t')
            if hdr is None:
                hdr = [x.strip() for x in f]; continue
            rows.append(dict((k, ('' if v.strip() == '-' else v.strip())) for k, v in zip(hdr, f)))
    return hdr or [], rows


def _col(hdr, names):
    for n in names:
        if n in hdr:
            return n
    return None


def read_pe(path):
    """the register in force: ({producer: its newest row (the last in the file)}, words); (None, why) is E0"""
    if not path or not os.path.isfile(path):
        return None, 'no register %s' % path
    hdr, rows = _tsv(path)
    cp = _col(hdr, ('producer',)); cs = _col(hdr, ('edition_sha16', 'code_sha16')); cf = _col(hdr, ('edition', 'code', 'code_file'))
    if not cp or not cs:
        return None, 'the register %s %s has no %s column (its columns: %s)' % (path, _sha16(path), 'producer' if not cp else 'edition_sha16 or code_sha16', ', '.join(hdr[:14]))
    newest = {}; n = collections.Counter()
    for i, r in enumerate(rows, 1):
        P = r.get(cp, '')
        if not P:
            continue
        n[P] += 1
        newest[P] = {'code': os.path.basename(r.get(cf, '')) if cf else '', 'sha16': r.get(cs, ''), 'settings_sha16': r.get('settings_sha16', ''),
                     'driver_sha16': r.get('driver_sha16', ''), 'card_sha16': r.get('card_sha16', ''), 'row': i, 'editions': n[P]}
    return newest, 'the register %s %s: %d rows, %d producers' % (path, _sha16(path), len(rows), len(newest))


def read_manifests(folder):
    """{producer: its part's edition, edition sha16 and manifest file} from <folder>/parts/<P>.manifest.tsv"""
    out = {}
    for p in sorted(glob.glob(os.path.join(folder, 'parts', '*.manifest.tsv'))):
        hdr, rows = _tsv(p); r = rows[0] if rows else {}
        out[r.get('producer') or os.path.basename(p)[:-len('.manifest.tsv')]] = {'edition': os.path.basename(r.get('edition', '')), 'sha16': r.get('edition_sha16', ''), 'file': p}
    return out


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
            rec[r.get(cp, '')].append({'role': r.get('role', '').upper(), 'sha16': r.get('sha16', ''), 'of': '' if r.get('of_producer', '') in ('', '?') else r['of_producer'], 'file': r.get('file', '')})
    elif cp and cs:
        for r in rows:
            P = r.get(cp, ''); rec[P].append({'role': 'CODE', 'sha16': r.get(cs, ''), 'of': P, 'file': r.get('edition', '')})
            for k in ('settings', 'driver', 'card'):
                if r.get(k + '_sha16'):
                    rec[P].append({'role': k.upper(), 'sha16': r[k + '_sha16'], 'of': P, 'file': r.get(k, '')})
    else:
        return p, None, 'the record %s %s has no producer with role and sha16 columns, nor producer and edition_sha16 (its columns: %s)' % (p, _sha16(p), ', '.join(hdr[:14]))
    return p, dict(rec), ''


def builder_of(folder):
    """the builder the first line of <folder>/BUILD_PLAN.tsv names: (file, edition number), or (None, None)"""
    p = os.path.join(folder, 'BUILD_PLAN.tsv')
    if not os.path.isfile(p):
        return None, None
    with open(p, encoding='utf-8', errors='replace') as fh:
        m = re.search(r'(day_build_v(\d+)\.py)', fh.readline())
    return (m.group(1), int(m.group(2))) if m else (None, None)


def edition_check(folder, pe_path):
    """E0 to E5 on one day folder: (D, rows, faults, words)"""
    D = re.search(r'(\d{8})', os.path.basename(os.path.normpath(folder))).group(1); rows = []

    def f(rule, P, what, detail, verdict='FAULT'):
        rows.append(('EDITION', rule, P, '', '', what, detail, verdict))
    newest, words = read_pe(pe_path); man = read_manifests(folder); cur = 0; rp = None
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
                            ok = False; f('E6', P, 'EDITION_STALE %s loads %s %s %s' % (P, X, x['sha16'], newest[X]['sha16']), 'the record %s: %s %s; in force %s' % (rp, x['role'], x['file'], newest[X]['code'] or '-'))
            if ok:
                cur += 1; f('E3', P, 'CURRENT %s %s' % (m['edition'], m['sha16']), 'the register row %d' % n['row'], 'NOTE')
        for P in sorted(set(newest) - set(man)):
            f('E5', P, 'no part on the day (the register: %s %s)' % (newest[P]['code'] or '-', newest[P]['sha16']), 'COVERAGE judges an absent producer', 'NOTE')
    nf = sum(1 for x in rows if x[7] == 'FAULT')
    return D, rows, nf, '%s EDITION %s (%d FAULT; %d parts, %d CURRENT; %s; record %s)' % (
        os.path.basename(os.path.normpath(folder)), 'FAIL' if nf else 'PASS', nf, len(man), cur, words, (rp + ' ' + _sha16(rp)) if rp else 'none')


def pe_path():
    return opt('--editions-register') or os.path.join(V17.REG, PE_NAME)


def edition_days(days):
    """(ec) on each day of days [(F, ctx, sh, res, find, v)]: its rows into find, its verdict into v['EDITION']; the words"""
    info = []; pe = pe_path()
    for F, ctx, sh, res, find, v in days:
        t0 = time.time(); D, rows, nf, w = edition_check(os.path.join(ROOT[0], F), pe)
        find += rows; v['EDITION'] = ('FAIL' if nf else 'PASS', nf); info.append(w)
        print('DAY %s: EDITION %s (%d FAULT: %s) in %.1f s' % (F, v['EDITION'][0], nf, V17.why_of(rows, 'EDITION', 8), time.time() - t0)); sys.stdout.flush()
    return 'EDITION: ' + '; '.join(info)


def editions_main():
    """--editions FOLDER: EDITION alone; DIR/EDITION_CHECK_<D>_V1.tsv with --reg"""
    folder = opt('--editions'); D, rows, nf, w = edition_check(folder, pe_path())
    for x in rows:
        if x[7] != 'NOTE':
            print('  %s %s %s: %s | %s' % (x[1], x[2], x[7], x[5], x[6][:200]))
    if opt('--reg'):
        utc = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'); me = _sha16(os.path.abspath(__file__))
        p = V17.write_tsv(os.path.join(opt('--reg'), 'EDITION_CHECK_%s_V1.tsv' % D),
                          ['EDITION_CHECK_%s_V1 (HCK2 for the JUDGE, PAPER F258) written %s by %s %s on %s (real %s)' % (D, utc, os.path.basename(os.path.abspath(__file__)), me, folder, os.path.realpath(folder)), w],
                          [('SUMMARY', 'EDITION', '-', '', '', 'FAIL' if nf else 'PASS', '%d FAULT' % nf, 'FAIL' if nf else 'PASS')] + rows)
        print('WROTE %s %s' % (p, _sha16(p)))
    print(w)
    print('EDITION %s %s %d FAULT' % (folder, 'FAIL' if nf else 'PASS', nf))
    return 7 if nf else 0


# ---------------------------------------------------------------- (b2) HEALTH: the copies at the fire hang under the metric each copies
CP_RE = re.compile(r'^copies ([A-Za-z0-9_]+)\.(\S+?) at the fire')


def fold(rows, reg):
    """v20's HEALTH rows of one day -> one rule-H row a metric of kind metric; a copy_at_fire row becomes HC (a NOTE), its FAULT carried
    by the metric it copies; a copy of no metric of the register keeps its verdict on its HC row. Returns (rows, counts)"""
    kind = dict(((P, S), (r.get('kind') or 'metric')) for P, S, r in reg); tgt = {}
    for P, S, r in reg:
        if kind[(P, S)] == 'copy_at_fire':
            m = CP_RE.match(r.get('definition', '')); t = (m.group(1), m.group(2)) if m else None
            tgt[(P, S)] = t if t and kind.get(t) == 'metric' else None
    if not tgt:
        return rows, None
    hrow = dict(((x[2], x[3]), i) for i, x in enumerate(rows) if x[1] == 'H'); out = list(rows); add = collections.defaultdict(list)
    for (P, S), t in tgt.items():
        i = hrow.get((P, S))
        if i is None:
            continue
        x = rows[i]
        if t is not None and t in hrow:
            add[t].append((P, S, x)); out[i] = ('HEALTH', 'HC', P, S, '', 'copy at the fire of %s %s (hangs under it, not counted): %s' % (t[0], t[1], x[5]), x[6], 'NOTE')
        else:
            out[i] = ('HEALTH', 'HC', P, S, '', 'copy at the fire of no metric of the register (its own verdict): %s' % x[5], x[6], x[7])
    for t, cs in add.items():
        i = hrow[t]; x = out[i]; bad = [c for c in cs if c[2][7] == 'FAULT']
        w = x[5] + '; copies: ' + ', '.join('%s %s %s' % (P, S, c[7]) for P, S, c in cs)
        if bad:
            w = 'FAULT: COPY %d (%s); ' % (len(bad), '; '.join('%s %s: %s' % (P, S, c[5][:160]) for P, S, c in bad)) + w
        out[i] = (x[0], x[1], x[2], x[3], x[4], w, x[6], 'FAULT' if bad else x[7])
    cnt = collections.Counter()
    for x in out:
        if x[1] == 'H':
            cnt['not on the day' if (x[7] == 'NOTE' and x[5].startswith(('not on the day', 'producer absent'))) else x[7]] += 1
        elif x[1] == 'HC' and x[7] == 'FAULT':
            cnt['HC FAULT'] += 1
    h0 = [i for i, x in enumerate(out) if x[1] == 'H0']
    for i in h0:
        x = out[i]
        out[i] = (x[0], x[1], x[2], x[3], x[4], x[5] + ' | v21 (b2): %d rows of kind metric: OK %d, FAULT %d, ALARM %d, not on the day %d; %d copies at the fire (HC), %d under a metric, %d of none, %d HC FAULT' % (
            sum(1 for y in out if y[1] == 'H'), cnt['NOTE'], cnt['FAULT'], cnt['ALARM'], cnt['not on the day'], len(tgt), sum(1 for t in tgt.values() if t), sum(1 for t in tgt.values() if not t), cnt['HC FAULT']), x[6], x[7])
    return out, cnt


def health_days(days, workers, cache, regspec):
    """v20's health_days with the fold (b2), then (ec) EDITION on each day; v20's run calls it once, after FIFTHS"""
    t0 = time.time(); reg, rp, rs = V20.read_registry(regspec); units, up, us = V20.read_units(); info = []
    Ps = sorted(set(P for P, S, r in reg)); nmet = sum(1 for P, S, r in reg if (r.get('kind') or 'metric') == 'metric')
    jobs = [(d[0], P, cache, d[3][P]['meta']['file_sha16']) for d in days for P in Ps if P in d[3] and d[3][P].get('meta')]
    out = V20._pool(V20.health_task, jobs, workers); texts = {}
    for F, ctx, sh, res, find, v in days:
        for P in Ps:
            if P not in texts:
                c = (ctx.get('cards') or {}).get(P, {}).get('path') or V17.newest('CARD_%s_V*.md' % P)
                texts[P] = (open(c, encoding='utf-8', errors='replace').read() if c and os.path.isfile(c) else '', os.path.basename(c or '-'))
        parts = dict((r['P'], r['names']) for r in out if r['F'] == F and not r['err']); errs = [r['err'] for r in out if r['F'] == F and r['err']]
        rows, cnt = V20.health_rows(set(res), find, parts, reg, units, texts, (rp, rs, up, us), errs)
        rows, c2 = fold(rows, reg); cnt = c2 or cnt
        find += rows; nf = sum(1 for x in rows if x[7] == 'FAULT'); v['HEALTH'] = ('FAIL' if nf else 'PASS', nf)
        info.append('%s HEALTH %s (%d FAULT of %d metrics, %d ALARM)' % (F, v['HEALTH'][0], nf, nmet, cnt['ALARM']))
        print('DAY %s: HEALTH %s (%d FAULT, %d ALARM, %d OK, %d not on the day; %d metrics of kind metric, %d register rows)' % (
            F, v['HEALTH'][0], nf, cnt['ALARM'], cnt['NOTE'], cnt['not on the day'], nmet, len(reg))); sys.stdout.flush()
    print('HEALTH: %d scans in %.1f s' % (len(jobs), time.time() - t0)); sys.stdout.flush()
    h = 'HEALTH (the register %s %s; units %s %s): %s' % (os.path.basename(rp), rs, os.path.basename(up), us, '; '.join(info))
    return h + '; (ec) ' + edition_days(days)


def board(F2, only, days, pv, pfind, written):
    """v20's board lines with EDITION beside and in the seal; the seal word kept in SEAL[0] (the exit code)"""
    hb = opt('--board')
    if not F2 or only:
        return
    (Fa, ca, sa, ra, fa, va), (Fb, cb, sb, rb, fb, vb) = days
    lines = []; absent = {F: sorted(x[2] for x in fx if x[0] == 'COVERAGE' and x[1] == 'A1' and x[7] == 'FAULT') for F, fx in ((Fa, fa), (Fb, fb))}
    wait = '; '.join('%s lacks %d producers (%s)' % (F, len(v), ' '.join(v[:12])) for F, v in absent.items() if v); seal = []
    now = lambda: datetime.datetime.utcnow().strftime('%a %b %d %H:%M:%S UTC %Y')
    for c, name in (('COVERAGE', 'COVERAGE'), ('STAMPS', 'STAMPS'), ('MIDNIGHT', 'MIDNIGHT'), ('DAY_TO_DAY', 'DAY TO DAY'), ('STREAMS', 'STREAMS'),
                    ('LOOKAHEAD', 'LOOKAHEAD'), ('IDENTITY', 'IDENTITY'), ('FIFTHS', 'FIFTHS'), ('HEALTH', 'HEALTH'), ('EDITION', 'EDITION')):
        wt = ''
        if c in pv:
            ok, why = pv[c][0] == 'PASS', '%d FAULT on the pair (%s)' % (pv[c][1], V17.why_of(pfind, c)); st = [pv[c][0]]
        else:
            ok = va[c][0] == 'PASS' and vb[c][0] == 'PASS'; st = [va[c][0], vb[c][0]]
            wy = V20.fwhy if c == 'FIFTHS' else (lambda f: V17.why_of(f, c))
            if c == 'HEALTH':
                wy = lambda f: '%d metrics; by producer %s' % (sum(1 for x in f if x[0] == 'HEALTH' and x[7] == 'FAULT'), V17.why_of(f, 'HEALTH', 8))
            if c == 'EDITION':
                wy = lambda f: '; '.join(x[5] for x in f if x[0] == 'EDITION' and x[7] == 'FAULT')[:600] or '-'
            why = '%s %d FAULT (%s), %s %d FAULT (%s)' % (Fa, va[c][1], wy(fa), Fb, vb[c][1], wy(fb))
            if not ok and 'FAIL' not in (va[c][0], vb[c][0]):
                wt = 'WAIT: %s %s, %s %s (not run in full: the NOT RUN rows of the registers)' % (Fa, va[c][0], Fb, vb[c][0])
        if c in SEAL_CHECKS:
            seal.append((name, 'FAIL' if 'FAIL' in st else ('PASS' if all(s == 'PASS' for s in st) else 'WAIT')))
        bw = ('REVIEW: ' + why + ' (to the review, never blocks a seal: O2 A)') if c == 'DAY_TO_DAY' else ('FAIL: ' + why)
        word = ('WAIT: ' + wait) if wait else (wt or ('PASS' if ok else bw + '; rows in ' + ', '.join(os.path.basename(p) for p in written[:3])))
        if c == 'FIFTHS':
            al = [sum(1 for x in f if x[0] == 'FIFTHS' and x[7] == 'ALARM') for f in (fa, fb)]
            word += '; TYPE_CHANGED %d and %d ALARM (C4, to the review, never blocks)' % tuple(al)
        lines.append('%s XDAY FINAL %s %s' % (now(), name, word))
    sf = [n for n, s in seal if s == 'FAIL']; sw = [n for n, s in seal if s == 'WAIT']
    sword = ('WAIT: ' + wait) if wait else (('FAIL: ' + ' '.join(sf)) if sf else (('WAIT: ' + ' '.join(sw)) if sw else 'PASS'))
    SEAL[0] = sword.split(':')[0]
    lines.append('%s XDAY FINAL SEAL %s (the %d blocking checks on %s and %s: %s; DAY TO DAY %d FAULT to the review, never blocking: O2 A)' % (
        now(), sword, len(seal), Fa, Fb, ', '.join('%s %s' % ns for ns in seal), pv.get('DAY_TO_DAY', ('', 0))[1]))
    for l in lines:
        print(l)
    if hb:
        with open(hb, 'a') as fh:
            fh.write(''.join(l + '\n' for l in lines))
        print('BOARD %d lines appended to %s' % (len(lines), hb))


V20.CHECKS_DAY, V20.SEAL_CHECKS, V20.health_days, V20.board = CHECKS_DAY, SEAL_CHECKS, health_days, board
V20.__file__ = os.path.abspath(__file__)      # v20's registers, report and board name the file that runs: this one


# ---------------------------------------------------------------- the selftests of (ec) and (b2): synthetic days, a clean one quiet, each plant caught alone
MH = 'producer\tedition\tedition_sha16\trows\tnames\n'
RH = 'producer\tedition\tedition_sha16\tsettings\tsettings_sha16\tdriver\tdriver_sha16\n'
E_BASE = {'A': ('prod_A_v1.py', '1111aaaa1111aaaa'), 'B': ('prod_B_v2.py', '2222bbbb2222bbbb'), 'C': ('prod_C_v3.py', '3333cccc3333cccc')}
E_REG = [('A', 'prod_A_v1.py', '1111aaaa1111aaaa', 'sA1', 'dA1'), ('B', 'prod_B_v1.py', '2222bbbb00000000', 'sB1', 'dB1'), ('B', 'prod_B_v2.py', '2222bbbb2222bbbb', 'sB2', 'dB2'),
         ('C', 'prod_C_v3.py', '3333cccc3333cccc', 'sC3', 'dC3'), ('Z', 'prod_Z_v1.py', '9999zzzz9999zzzz', 'sZ1', 'dZ1')]
BUILT_COLS = ['day', 'version', 'producer', 'role', 'file', 'sha16', 'of_producer', 'row', 'note']
E_LONG = [('A', 'CODE', 'prod_A_v1.py', '1111aaaa1111aaaa'), ('A', 'SETTINGS', 'S', 'sA1'), ('A', 'DRIVER', 'D', 'dA1'), ('A', 'LOADER', 'prod_C_v3.py', '3333cccc3333cccc', 'C'),
                ('B', 'CODE', 'prod_B_v2.py', '2222bbbb2222bbbb'), ('B', 'CODE', 'prod_B_v1.py', '2222bbbb00000000'), ('B', 'SETTINGS', 'S', 'sB2'), ('B', 'HELPER', 'paths_v1.py', 'eeee', '-'),
                ('C', 'REUSED', 'C.tsv.gz', '3333cccc3333cccc'), ('C', 'DRIVER', 'D', 'dC3')]
E_PLANTS = [   # (plant, manifests changed {P: (edition, sha16) or None}, register (rows; None: no file; 'nocol': no sha16 column), record rows or None, the FAULTs wanted {(rule, P)})
    ('clean', {}, E_REG, None, set()),
    ('clean with its record', {}, E_REG, [(P, e, s, 'S', st, 'D', dr) for P, e, s, st, dr in E_REG if P in E_BASE and s != '2222bbbb00000000'], set()),
    ('the same sha16 under another name', {'C': ('prod_C_v3_copy.py', '3333cccc3333cccc')}, E_REG, None, set()),
    ('a stale part', {'B': ('prod_B_v1.py', '2222bbbb00000000')}, E_REG, None, {('E3', 'B')}),
    ('a newer row added after the build', {}, E_REG + [('A', 'prod_A_v2.py', '1111aaaa2222aaaa', 'sA2', 'dA1')], None, {('E3', 'A')}),
    ('a producer with no row', {'D': ('prod_D_v1.py', '4444dddd4444dddd')}, E_REG, None, {('E2', 'D')}),
    ('no register', {}, None, None, {('E0', '-')}),
    ('a register with no sha16 column', {}, 'nocol', None, {('E0', '-')}),
    ('a part with no stamp', {'C': ('prod_C_v3.py', '')}, E_REG, None, {('E1', 'C')}),
    ('a record naming another edition', {}, E_REG, [('A', 'prod_A_v1.py', '1111aaaa1111aaaa', 'S', 'sA1', 'D', 'dA1'), ('B', 'prod_B_v1.py', '2222bbbb00000000', 'S', 'sB2', 'D', 'dB2'),
                                                    ('C', 'prod_C_v3.py', '3333cccc3333cccc', 'S', 'sC3', 'D', 'dC3')], {('E4', 'B')}),
    ('a stale settings file', {}, E_REG, [('A', 'prod_A_v1.py', '1111aaaa1111aaaa', 'S', 'sA0', 'D', 'dA1'), ('B', 'prod_B_v2.py', '2222bbbb2222bbbb', 'S', 'sB2', 'D', 'dB2'),
                                          ('C', 'prod_C_v3.py', '3333cccc3333cccc', 'S', 'sC3', 'D', 'dC3')], {('E4', 'A')}),
    ('a record without a part', {}, E_REG, [('A', 'prod_A_v1.py', '1111aaaa1111aaaa', 'S', 'sA1', 'D', 'dA1'), ('B', 'prod_B_v2.py', '2222bbbb2222bbbb', 'S', 'sB2', 'D', 'dB2')], {('E4', 'C')}),
    ('a day built by day_build_v33 with no record', {'BUILD_PLAN': 'day_build_v33.py'}, E_REG, None, set()),
    ('a day built by day_build_v36 with no record', {'BUILD_PLAN': 'day_build_v36.py'}, E_REG, None, {('E4', '-')}),
    ('clean with a record of day_build_v36 (own lower edition, a helper, a load of C, a reused part)', {}, E_REG, ('LONG', E_LONG), set()),
    ('a load of another producer\'s old edition', {}, E_REG, ('LONG', [r if r[1] != 'LOADER' else ('A', 'LOADER', 'prod_C_v2.py', '3333cccc00000000', 'C') for r in E_LONG]), {('E6', 'A')}),
    ('a stale driver in the record of day_build_v36', {}, E_REG, ('LONG', [r if r[:2] != ('A', 'DRIVER') else ('A', 'DRIVER', 'D', 'dA0') for r in E_LONG]), {('E4', 'A')}),
    ('a record of day_build_v36 without the part\'s code', {}, E_REG, ('LONG', [r for r in E_LONG if r[:2] != ('C', 'REUSED')]), {('E4', 'C')}),
]


def _w_day(tmp, pid, man, regrows, rec):
    root = os.path.join(tmp, re.sub(r'\W+', '_', pid)); F = os.path.join(root, '20260720_r9'); os.makedirs(os.path.join(F, 'parts'))
    m = dict(E_BASE); m.update(man)
    for P, es in m.items():
        if P == 'BUILD_PLAN':
            with open(os.path.join(F, 'BUILD_PLAN.tsv'), 'x') as fh:
                fh.write('# BUILD_PLAN 20260720 pool r9: %s 0123456789abcdef; selftest\njob_id\tday\n1\t20260720\n' % es)
            continue
        if es is not None:
            with open(os.path.join(F, 'parts', '%s.manifest.tsv' % P), 'x') as fh:
                fh.write(MH + '%s\t%s\t%s\t10\t2\n' % (P, es[0], es[1]))
    pe = os.path.join(root, PE_NAME)
    if regrows is not None:
        with open(pe, 'x') as fh:
            if regrows == 'nocol':
                fh.write('# a register without a sha16 column\nproducer\tedition\n' + ''.join('%s\t%s\n' % r[:2] for r in E_REG))
            else:
                fh.write('# test register\nproducer\tedition\tedition_sha16\tsettings_sha16\tdriver_sha16\n' + ''.join('\t'.join(r) + '\n' for r in regrows))
    if rec is not None:
        with open(os.path.join(F, 'L0B_EDITIONS_BUILT_20260720_r9.tsv'), 'x') as fh:
            if rec and rec[0] == 'LONG':
                fh.write('# BUILT 20260720 r9 (selftest)\n' + '\t'.join(BUILT_COLS) + '\n' + ''.join('\t'.join(('20260720', 'r9') + r[:4] + (r[4] if len(r) > 4 else r[0], '1', '-')) + '\n' for r in rec[1]))
            else:
                fh.write(RH + ''.join('\t'.join(r) + '\n' for r in rec))
    return F, pe


def edition_selftest():
    ok = True; L = []; tmp = tempfile.mkdtemp(prefix='hck2_v21_st_')
    try:
        for pid, man, regrows, rec, want in E_PLANTS:
            F, pe = _w_day(tmp, pid, man, regrows, rec); D, rows, nf, w = edition_check(F, pe)
            got = set((x[1], x[2]) for x in rows if x[7] == 'FAULT'); good = got == want and nf == len(want); ok = ok and good
            cur = sum(1 for x in rows if x[5].startswith('CURRENT'))
            L.append('EDITION SELFTEST %s: %s; want %s; got %s; CURRENT %d%s' % (pid, ('QUIET' if not want else 'CAUGHT') if good else 'NOT AS WANTED', sorted(want), sorted(got), cur,
                     ''.join(' || %s %s %s' % (x[1], x[2], x[5][:120]) for x in rows if x[7] == 'FAULT')))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    L.append('EDITION SELFTEST %s: %d cases (%d plants)' % ('PASS' if ok else 'FAIL', len(E_PLANTS), sum(1 for p in E_PLANTS if p[4])))
    print('\n'.join(L)); return ok


def _hr(P, S, verdict='NOTE', words='OK: no fault'):
    return ('HEALTH', 'H', P, S, '', words if verdict != 'FAULT' else 'FAULT: EMPTY 1', 'purpose', verdict)


def fold_selftest():
    ok = True; L = []
    reg = [('M', 'S01', {'kind': 'metric'}), ('M', 'S02', {'kind': 'metric'}), ('TC', 'S70', {'kind': 'copy_at_fire', 'definition': 'copies M.S01 at the fire (hangs under it)'}),
           ('TC', 'S71', {'kind': 'copy_at_fire', 'definition': 'copies EF.x at the fire, which no producer makes'})]
    h0 = ('HEALTH', 'H0', '*', '*', '', 'the register', 'units', 'NOTE')
    for pid, bad, want in (('clean', set(), set()), ('a copy fault', {('TC', 'S70')}, {('H', 'M', 'S01')}), ('a copy of no metric', {('TC', 'S71')}, {('HC', 'TC', 'S71')}),
                           ('a metric fault', {('M', 'S02')}, {('H', 'M', 'S02')})):
        rows = [_hr(P, S, 'FAULT' if (P, S) in bad else 'NOTE') for P, S, r in reg] + [h0]
        out, cnt = fold(rows, reg); got = set((x[1], x[2], x[3]) for x in out if x[7] == 'FAULT')
        nh = sum(1 for x in out if x[1] == 'H'); nc = sum(1 for x in out if x[1] == 'HC'); good = got == want and nh == 2 and nc == 2; ok = ok and good
        L.append('FOLD SELFTEST %s: %s; want %s; got %s; H %d, HC %d' % (pid, 'AS WANTED' if good else 'NOT AS WANTED', sorted(want), sorted(got), nh, nc))
    reg, rp, rs = V20.read_registry(None)
    out, cnt = fold([_hr(P, S) for P, S, r in reg] + [h0], reg); nh = sum(1 for x in out if x[1] == 'H'); nc = sum(1 for x in out if x[1] == 'HC')
    nm = sum(1 for P, S, r in reg if (r.get('kind') or 'metric') == 'metric'); good = nh == nm and nh + nc == len(reg); ok = ok and good
    L.append('FOLD ON %s %s: %d rows, H %d (kind metric %d), HC %d: %s' % (os.path.basename(rp), rs, len(reg), nh, nm, nc, 'AS WANTED' if good else 'NOT AS WANTED'))
    L.append('FOLD SELFTEST %s' % ('PASS' if ok else 'FAIL')); print('\n'.join(L)); return ok


def main():
    if '--selftest' in sys.argv:
        a = V20.selftest(); b = V20.health_selftest(); c = edition_selftest(); d = fold_selftest()
        print('V21 SELFTEST %s (v20 FIFTHS %s, v20 HEALTH %s, EDITION %s, FOLD %s)' % tuple(('PASS' if x else 'FAIL') for x in (a and b and c and d, a, b, c, d)))
        return 0 if a and b and c and d else 1
    if '--editions' in sys.argv:
        return editions_main()
    if any(k in sys.argv for k in ('--fifths', '--prove', '--fifths-proof', '--plant-health', '--prove-health')):
        return V20.main()
    args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and sys.argv[i - 1] not in OPTS]
    F1 = args[0]; F2 = args[1] if len(args) > 1 else None
    root = opt('--root') or V17.first_dir(V17.ROOTS); fr = opt('--for') or V17.first_dir(V17.FORS); ssd = os.path.dirname(root); ROOT[0] = root
    code_dir = os.path.abspath(opt('--code') or CODE)
    if opt('--code'):
        V17.REG = os.path.abspath(os.path.join(code_dir, '..', 'registers')); V17.CATALOGUE = os.path.join(V17.REG, 'L0B_METRIC_CATALOGUE_V2.tsv')
        V17.MIDNIGHT_RULES = None; V17.REASONS = None
    V17.MIDNIGHT_RULES = opt('--midnight-cards') or V17.MIDNIGHT_RULES; V17.REASONS = opt('--reasons') or V17.REASONS
    days, pfind, pv, written = V20.run(F1, F2, root, fr, opt('--cache') or os.path.join(ssd, 'judge_scratch', 'work_XDAY', 'cache'), opt('--reg') or V17.REG,
        opt('--md') or os.path.join(fr, 'judge1_20260906', 'work', '_judge_scratch'), opt('--full') or os.path.join(ssd, 'judge_scratch', 'work_XDAY'),
        int(opt('--workers', '2')), opt('--cat') or V17.CATALOGUE, opt('--label', ''), [p for p in (opt('--parts') or '').split(',') if p], code_dir, None,
        [d for d in (opt('--history') or '').split(',') if d], opt('--fifths-types'))
    if SEAL[0] is None:
        st = [d[5][c][0] for d in days for c in SEAL_CHECKS if c in d[5]]; SEAL[0] = 'FAIL' if 'FAIL' in st else ('PASS' if all(s == 'PASS' for s in st) else 'WAIT')
    print('V21 SEAL %s' % SEAL[0])
    return {'PASS': 0, 'FAIL': 5}.get(SEAL[0], 6)


if __name__ == '__main__':
    sys.exit(main())
