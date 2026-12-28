#!/usr/bin/env python3
"""day_complete_v24.py (HCK2 for the JUDGE, 7 Oct 2026; PAPER F258) = code/day_complete_v23.py (37ec97a0080f19cd), imported whole and checked
by its sha16 (another file stops the run), plus ONLY two changes (the JUDGE, FOR HCK2 03:47:50Z):
  (G) THE GRID FORM OF EACH NAME FROM ITS IN-FORCE EDITION. The catalogue is registers/L0B_METRIC_CATALOGUE_V3.tsv (made by --make-catalogue
      from V2 and the in-force rows of registers/PRODUCER_EDITIONS.tsv): each V2 row with its producer's in-force edition, settings file and
      card, and a column step_s: the step of the name's setting (a variant: its base's) in the in-force settings file's step_s column when
      the in-force card gives the own clock (it names step_s); else 60. A name of step s < 60 is laid out as STEP_<s>S when every row
      sits on its step (as_of = D 00:00 + k s, inside D); each coin it covers holds 86,400 / s steps (17,280 at 5 s, 2,880 at 30 s), a
      missing step a COVERAGE A3 FAULT; any other layout a COVERAGE F FAULT 'rows laid out as X; the card gives STEP_<s>S'. Every minute end
      is a step, so the minute-end rows are then checked as v17 checks a MINUTE name (A3 over the 1,440, midnight, holes, DAY TO DAY).
      A name of step 60 (and every name outside the catalogue) is v17's, line for line.
  (P) PRESENCE BY THE BUILD PLAN. A producer of the register with no part on the day is a COVERAGE A1 FAULT only when the day's
      BUILD_PLAN.tsv plans it (members or reused); outside the plan a NOTE (a window day holds the window's producers, FIFTHS option A);
      'STREAM_HEALTH not built on the day' likewise. No BUILD_PLAN.tsv: v23's rule. HEALTH reads the A1 verdict as before.
Every other rule and check is v23's (and so v22's, v21's, v20's, v19's, v17's), line for line.
USE: every mode of v23; --make-catalogue OUT (writes OUT 'x'); --selftest (v23's, then G and P on planted cases).
"""
import sys, os, re, csv, hashlib, collections, importlib.util, tempfile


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
CODE = HERE if os.path.isfile(os.path.join(HERE, 'day_complete_v23.py')) else _first(
    ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code',
     os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')))
REG = os.path.abspath(os.path.join(CODE, '..', 'registers'))
V23_FILE, V23_SHA16 = os.path.join(CODE, 'day_complete_v23.py'), '25a387da29684cc4'
CAT3 = os.path.join(REG, 'L0B_METRIC_CATALOGUE_V3.tsv')


def _load(name, path, want):
    s = _sha16(path)
    if s != want:
        raise SystemExit('STOP %s: sha16 %s, %s expected' % (path, s, want))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m


V23 = _load('day_complete_v23', V23_FILE, V23_SHA16)          # v23 loads v22 (and so v21, v20, v19, v17), each by sha16
V22, V21, V20, V17 = V23.V22, V23.V21, V23.V20, V23.V17


def opt(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


# ---------------------------------------------------------------- (G) the catalogue V3: V2 and the in-force editions' clocks
def _rows(path):
    with open(path, encoding='utf-8', errors='replace') as fh:
        return list(csv.DictReader((l for l in fh if not l.startswith('#')), delimiter='\t'))


def in_force(pe):
    """the newest (last) row of each producer of the register"""
    last = {}
    for r in _rows(pe):
        if r.get('producer'):
            last[r['producer']] = r
    return last


def clock_of(r, reg):
    """{setting: step_s} of a producer's in-force row when its card gives the own clock (names step_s), with the source words"""
    card = os.path.join(reg, r.get('card') or '-'); st = os.path.join(reg, r.get('settings') or '-')
    if not (os.path.isfile(card) and os.path.isfile(st)):
        return {}, 'no card or settings file: step 60'
    with open(card, encoding='utf-8', errors='replace') as fh:
        if 'step_s' not in fh.read():
            return {}, '%s %s does not give the own clock (no step_s): step 60' % (r['card'], _sha16(card))
    out = {}
    for s in _rows(st):
        v = (s.get('step_s') or '').strip()
        if s.get('setting') and v.isdigit():
            out[s['setting']] = int(v)
    return out, '%s %s (own clock), %s %s step_s' % (r['card'], _sha16(card), r['settings'], _sha16(st))


def make_catalogue(out, v2=None, pe=None, reg=REG):
    v2 = v2 or os.path.join(reg, 'L0B_METRIC_CATALOGUE_V2.tsv'); pe = pe or os.path.join(reg, 'PRODUCER_EDITIONS.tsv')
    rows = _rows(v2); last = in_force(pe); clocks = {}; n = collections.Counter()
    head = list(rows[0].keys()) + ['step_s', 'step_source']
    for r in rows:
        P = r['producer']; f = last.get(P)
        if f is not None:
            if P not in clocks:
                clocks[P] = clock_of(f, reg)
            for k, c in (('edition', 'edition'), ('edition_sha16', 'edition_sha16'), ('settings_file', 'settings'), ('settings_sha16', 'settings_sha16')):
                if f.get(c):
                    r[k] = f[c]
            ck, why = clocks[P]; base = r['name'].split('.')[0]
            r['step_s'] = str(ck.get(base, 60)); r['step_source'] = why if base in ck else (why if not ck else '%s: %s not in the settings step_s: 60' % (why, base))
        else:
            r['step_s'] = '60'; r['step_source'] = 'no row in the register: 60'
        n[(P, r['step_s'])] += 1
    with open(out, 'x', encoding='utf-8') as fh:
        fh.write('# L0B_METRIC_CATALOGUE_V3.tsv (HCK2 for the JUDGE, %s, PAPER F258): L0B_METRIC_CATALOGUE_V2.tsv %s row for row, each with its '
                 'producer\'s in-force edition, settings file and their sha16 (registers/PRODUCER_EDITIONS.tsv %s, the newest row), and step_s: '
                 'the step in seconds of the name\'s setting (a variant: its base\'s) from the in-force settings file when the in-force card gives '
                 'the own clock (names step_s), else 60 (the 1,440 minute ends); step_source says which. Made by code/day_complete_v24.py '
                 '--make-catalogue (the JUDGE, FOR HCK2 03:47:50Z).\n' % (V17.datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'), _sha16(v2), _sha16(pe)))
        fh.write('\t'.join(head) + '\n')
        for r in rows:
            fh.write('\t'.join((r.get(k) or '').replace('\t', ' ').replace('\n', ' ') for k in head) + '\n')
    print('CATALOGUE V3 %s %s: %d rows; steps below 60: %s' % (out, _sha16(out), len(rows), ' '.join('%s %ss %d' % (P, s, c) for (P, s), c in sorted(n.items()) if s != '60')))
    return 0


# ---------------------------------------------------------------- (G) the grid form, before v17's check_grid
_GRID17 = V17.check_grid


def step_of(cat, P, name):
    r = (cat.get(P) or {}).get(name) if P in cat else None
    s = (r or {}).get('step_s') or ''
    return (int(s), r) if s.isdigit() and 0 < int(s) < 60 and 86400 % int(s) == 0 else (60, r)


def check_grid(out, by, P, ctx, cat):
    if P not in cat or P in V17.ONE_NAME_BOTH:
        return _GRID17(out, by, P, ctx, cat)
    d0 = V17.d0_us(ctx['D']); find = out['find']; by2 = {}; nstep = 0

    def f(rule, name, coin, what, detail, fault=True):
        find.append(('COVERAGE', rule, P, name, coin, what, detail, 'FAULT' if fault else 'NOTE'))
        if fault:
            out['gaps'] += 1
    for name, gs in by.items():
        s, r = step_of(cat, P, name)
        if s == 60:
            by2[name] = gs
            continue
        su = s * 10 ** 6; form = 'STEP_%dS' % s; bad = 0; capped = False; noff = sum(g['noff'] for g in gs.values())
        for g in gs.values():
            capped = capped or g['n'] - g['ng'] > len(g['off'])
            for a in g['off']:
                q = a - d0
                if q < 0 or q >= V17.DAY_US or q % su:
                    bad += 1
        nrow = sum(g['n'] for g in gs.values())
        if capped or bad or not noff:
            lay = 'MINUTE' if not noff else 'EVENT'
            f('F', name, '', 'rows laid out as %s; the card gives %s' % (lay, form), '%d rows on %d coins; %d rows off the %d s steps%s; step from %s' % (
                nrow, len(gs), bad, s, ' (more rows off the minute ends than the scan keeps)' if capped else '', (r or {}).get('step_source', '')[:300]))
        else:
            exp, src = V17.minute_scope(P, name, set(gs), ctx, cat); want = 86400 // s
            for coin in sorted(set(gs) & exp):          # a coin of the scope with no row: v17's A3 on the minute ends below
                g = gs[coin]; offs = set(g['off']); have = V17.bm_count(g['p']) + len(offs)
                if have < want:
                    f('A3', name, coin, '%d of the %d steps of %d s without a row' % (want - have, want, s), 'minute ends %d of 1,440; scope from the %s' % (V17.bm_count(g['p']), src))
                if len(offs) != len(g['off']):
                    f('A3', name, coin, '%d rows repeat a step' % (len(g['off']) - len(offs)), '')
            f('F', name, '', 'rows laid out as %s, as the card gives' % form, '%d rows on %d coins; the 1,440 minute ends checked as MINUTE; step from %s' % (
                nrow, len(gs), (r or {}).get('step_source', '')[:300]), fault=False)
            out['forms'][form] += 1; nstep += 1
        by2[name] = {c: dict(g, noff=0, off=[], n=g['ng'], v=None) for c, g in gs.items()}     # the minute-end rows, as a MINUTE name
    out = _GRID17(out, by2, P, ctx, cat)
    if nstep:
        out['forms']['MINUTE'] -= nstep
    return out


V17.check_grid = check_grid


# ---------------------------------------------------------------- (P) presence by the day's BUILD_PLAN.tsv
_DV17 = V17.day_verdicts


def plan_of(folder):
    p = os.path.join(folder, 'BUILD_PLAN.tsv')
    if not os.path.isfile(p):
        return None, ''
    with open(p, encoding='utf-8', errors='replace') as fh:
        lines = fh.read().splitlines()
    words = lines[0].lstrip('# ')[:160] if lines else ''; plan = set()
    for r in csv.DictReader((l for l in lines if not l.startswith('#')), delimiter='\t'):
        for k in ('members', 'reused'):
            for m in (r.get(k) or '').split(','):
                m = m.split(':')[0].strip()
                if m and m != '-':
                    plan.add(m)
    return plan, words


def presence(find, plan, words):
    if plan is None:
        return find
    out = []
    for x in find:
        if x[7] == 'FAULT' and ((x[0] == 'COVERAGE' and x[1] == 'A1' and x[5].startswith('producer absent') and x[2] not in plan) or
                                (x[0] == 'STREAMS' and x[1] == 'E1' and x[5] == 'STREAM_HEALTH not built on the day' and 'STREAM_HEALTH' not in plan)):
            x = tuple(x[:5]) + ('%s: not in the day\'s build plan (%d producers planned)' % (x[5], len(plan)), 'BUILD_PLAN: ' + words, 'NOTE')
        out.append(x)
    return out


def day_verdicts(ctx, sh, res, cat, only):
    find, v = _DV17(ctx, sh, res, cat, only)
    plan, words = plan_of(ctx['dir'])
    if plan is None:
        return find, v
    find = presence(find, plan, words); v = dict(v)
    for c in ('COVERAGE', 'STAMPS', 'STREAMS'):
        nf = sum(1 for x in find if x[0] == c and x[7] == 'FAULT')
        v[c] = ('PASS' if not nf else 'FAIL', nf)
    return find, v


V17.day_verdicts = day_verdicts
V17.CATALOGUE = CAT3 if os.path.isfile(CAT3) else V17.CATALOGUE
V20.__file__ = os.path.abspath(__file__)      # the registers, report and board name the file that runs: this one


# ---------------------------------------------------------------- the self-test of (G) and (P)
def _g(d0, secs):
    g = V17.G(); seen = set()
    for t in secs:
        a = d0 + t * 10 ** 6; g.n += 1; q, rem = divmod(t, 60)
        if rem:
            g.off.append(a)
        else:
            g.ng += 1; V17.bm_set(g.p, q)
            if q in seen:
                g.dup += 1
            seen.add(q)
        g.vals.append(1.0)
    return g.done()


def grid_selftest():
    D = '20260707'; d0 = V17.d0_us(D); L = []; ok = True
    cat = {'A1': {'S01': {'scope': 'coin', 'step_s': '5', 'step_source': 't'}, 'S03': {'scope': 'coin', 'step_s': '30', 'step_source': 't'},
                  'S05': {'scope': 'coin', 'step_s': '60', 'step_source': 't'}}}
    ctx = {'D': D, 'roster': ['BTC', 'ETH'], 'fires': [], 'positions': [], 'editions': {}, 'holes': []}
    full5 = list(range(0, 86400, 5)); full30 = list(range(0, 86400, 30)); mins = list(range(0, 86400, 60))
    cases = [('5 s, every step on both coins', 'S01', {'BTC': full5, 'ETH': full5}, set()),
             ('30 s, every step', 'S03', {'BTC': full30, 'ETH': full30}, set()),
             ('60 s, every minute end (v17)', 'S05', {'BTC': mins, 'ETH': mins}, set()),
             ('5 s, one step missing on ETH', 'S01', {'BTC': full5, 'ETH': full5[:100] + full5[101:]}, {('A3', 'ETH')}),
             ('5 s, a row off the step (00:00:07)', 'S01', {'BTC': full5 + [7], 'ETH': full5}, {('F', '')}),
             ('5 s name laid out at the minute ends only', 'S01', {'BTC': mins, 'ETH': mins}, {('F', '')}),
             ('5 s, a minute end missing', 'S01', {'BTC': full5, 'ETH': [t for t in full5 if t != 600]}, {('A3', 'ETH')}),
             ('5 s, a coin of the scope without a row', 'S01', {'BTC': full5}, {('A3', 'ETH')})]
    for what, name, rows, want in cases:
        out = {'find': [], 'gaps': 0, 'stamp_faults': 0, 'forms': collections.Counter(), 'event_rows': 0, 'fid_rows': 0, 'fid_bad': 0,
               'stats': {}, 'mid': {}, 'marks': {}}
        by = {name: {c: _g(d0, secs) for c, secs in rows.items()}}
        check_grid(out, by, 'A1', ctx, cat)
        got = set((x[1], x[4]) for x in out['find'] if x[7] == 'FAULT')
        good = got == want; ok = ok and good
        L.append('G %s: %s (faults %s)' % ('PASS' if good else 'FAIL', what, sorted(got) or 'none'))
    plan = {'A1', 'D1'}
    find = [('COVERAGE', 'A1', 'WORDS', '', '', 'producer absent: no part on the day', '', 'FAULT'),
            ('COVERAGE', 'A1', 'D1', '', '', 'producer absent: no part on the day', '', 'FAULT'),
            ('STREAMS', 'E1', 'STREAM_HEALTH', '', '', 'STREAM_HEALTH not built on the day', '', 'FAULT')]
    got = [x[7] for x in presence(find, plan, 'test')]; good = got == ['NOTE', 'FAULT', 'NOTE']; ok = ok and good
    L.append('P %s: outside the plan NOTE, inside the plan FAULT, STREAM_HEALTH outside the plan NOTE (%s)' % ('PASS' if good else 'FAIL', got))
    good = presence(find, None, '') == find; ok = ok and good
    L.append('P %s: no BUILD_PLAN.tsv: v23\'s rule' % ('PASS' if good else 'FAIL'))
    tmp = tempfile.mkdtemp(prefix='v24p_')
    with open(os.path.join(tmp, 'BUILD_PLAN.tsv'), 'x') as fh:
        fh.write('# BUILD_PLAN 20260707 pool r6: day_build_v41.py\njob_id\tjob\tkind\tday\tmem_mb\tworkers\tmembers\treused\n'
                 '1\tj\tpool\t20260707\t1\t1\tA1:100,D1:200\t-\n2\tj\tpool\t20260707\t1\t1\tC1:5\tB1:0\n')
    p, w = plan_of(tmp); good = p == {'A1', 'D1', 'C1', 'B1'}; ok = ok and good
    L.append('P %s: the plan read from BUILD_PLAN.tsv members and reused (%s)' % ('PASS' if good else 'FAIL', sorted(p or [])))
    L.append('G+P SELFTEST %s: %d cases' % ('PASS' if ok else 'FAIL', len(cases) + 3)); print('\n'.join(L)); return ok


def main():
    if '--make-catalogue' in sys.argv:
        return make_catalogue(opt('--make-catalogue'), opt('--v2'), opt('--pe'))
    if '--selftest' in sys.argv:
        a = V20.selftest(); b = V20.health_selftest(); c = V21.edition_selftest(); d = V21.fold_selftest(); e = V22.clock_selftest()
        g = V23.pin_selftest(); h = grid_selftest()
        print('V24 SELFTEST %s (v20 FIFTHS %s, v20 HEALTH %s, v21 EDITION %s, v21 FOLD %s, v22 CLOCK %s, v23 E6 %s, v24 G+P %s)' % tuple(
            ('PASS' if x else 'FAIL') for x in (a and b and c and d and e and g and h, a, b, c, d, e, g, h)))
        return 0 if a and b and c and d and e and g and h else 1
    if '--grid-selftest' in sys.argv:
        return 0 if grid_selftest() else 1
    if '--cat' not in sys.argv and os.path.isfile(CAT3):
        sys.argv += ['--cat', CAT3]
    print('V24 catalogue %s' % (opt('--cat') or '-'))
    return V23.main()


if __name__ == '__main__':
    sys.exit(main())
