#!/usr/bin/env python3
"""year_ready_v2.py (ARCH, 11 Oct 2026; PAPER F258; v1 ec2b0ecee4655d01 + LAYERS' review 14:17:08Z N1 to N3). THE YEAR'S READY ITEMS OF ONE DAY D: step (0b) of LAYERS' run_day_v7 --year (LAYERS
13:48:14Z (2): "THE READY ITEMS ARE YOURS ... an env and argument driven range_make ... nothing hardcoded"; READY_DAY_V1 df608d8a70441e48
items 3 and 4 and the trades fill). The makers are the lanes' own, called as range_make_v4 calls them, but every root an argument:
  1 THE READER-DAYS: every row of --reader-map (L0B_READER_MAP_V<n>: producer, reader, first_back, last_back, ..., kind, status) of kind
    'packs' and status IN whose producer --producers names (one a line, '#' comments): (reader, D+first_back .. D+last_back). A reader-day
    before --first-day is BEFORE_FIRST_DAY: named, never made (the archive has nothing before that day). A row not IN is named PENDING.
  2 THE PACKS into K (--k): for each reader-day, the day build's own pack command: <--day-build> pack <reader> <d> <workers> <P>
    --packs-root K, with VOLAT_FOR=--for, VOLAT_STORE=--tardis and PYTHONPATH=--pk (pk_build_v1 and v4); it builds only the coins its
    markers lack and writes its own marker K/DONE/<reader>_<d>. P, the producer day the packer takes the coins for: D when the packer's
    window of D holds d (pk_build_v1.coins_for(reader, d, --for, [D]) not empty), else d itself (every reader's window holds its own day:
    so a reader-day past the packer's window of D, as A6's D-15, is made on its own day's roster, never left to chance).
    The check: every coin of coins_for(reader, d, --for, [P]) in the reader-day's markers TOGETHER (the day build's own have_syms:
    K/DONE/<reader>_<d> and its _v<k> editions, rows IN_V1_MARKER not counted), and NO coin in them before its roster onboard_date
    (BEFORE_ONBOARD: a stale pack; a symbol can be another coin's before that day, as LITUSDT before 23 Dec 2025).
    THE PACKER is --pk: the year edition team/ARCH/tools/pk_year_v1 (work_PK's modules; its coins_for leaves out a coin before its
    onboard date). The day build imports pk_build_v1 from its own folder first, then the WORK_PK it names, then PYTHONPATH: make and
    check STOP (rc 2) when either of the first two holds a pk_build_v1.py or pk_build_v4.py (by exact path), so --pk is the one used.
    --k and --kf the same folder: a usage fault (rc 2).
  3 THE FIRE LISTS into K: for d = D + each of --fire-days (default -1,0), d not before --first-day, each kind of --fire-kinds (REQUIRED,
    no default: 'positions' only by the owner's word): <--fire-reader> <kind> <d> with VOLAT_PACKS=K and VOLAT_FOR=--for (K/fire_list_v1/<kind>/<d>_<key>.npz; the reader
    builds a pack once per sources). The check: the reader's own key of the sources there now (files(), sha16_cached, MODULE_SHA16).
  4 THE TRADES FILL into KF (--kf): the trades_v1 reader-days of step 1 without the fill marker KF/DONE/trades_v1_<d>_fill, in one call:
    <--fill> --days d1,d2.. --k K --kf KF --store --tardis --ext --ext --workers N (build_trades_packs_v2: Binance's candles and trades,
    the links of every other family, the markers). Its next day's trades file must be on --tardis (the tool's own rule).
  make  runs 2, 3, 4 in that order (a maker that fails STOPS the day: rc 3), then the check of every item.
  check makes nothing: every item OK or MISSING.
Writes --out/READY_<D>_<mode>.tsv (step, what, day, state, rc, seconds, detail) and each maker's log in --out; the makers write into K and
KF only (and the day build's board line). Exit 0 every item OK; 3 a maker failed or an item MISSING; 2 a usage fault.
  year_ready_v1.py make|check --day D --producers F --reader-map F --for DIR --k DIR --kf DIR --tardis DIR --ext DIR --first-day YYYYMMDD
                   --day-build F --pk DIR --fire-reader F --fill F --workers N --out DIR --fire-kinds engine[,positions] [--fire-days -1,0]
                   [--py PATH]"""
import argparse, csv, datetime as dt, glob, hashlib, importlib, json, os, re, subprocess, sys, time


def usage(msg):
    print('USAGE: %s' % msg, flush=True)
    raise SystemExit(2)


def sh(d, k):
    return (dt.date(int(d[:4]), int(d[4:6]), int(d[6:])) + dt.timedelta(days=k)).strftime('%Y%m%d')


def plan(D, producers, reader_map, first_day):
    """[(reader, d)] to make, [(reader, d)] before the first day, [(producer, reader, status)] not IN"""
    rows = [l.rstrip('\n').split('\t') for l in open(reader_map) if l.strip() and not l.startswith('#')]
    h = rows[0]; ix = {c: i for i, c in enumerate(h)}
    for c in ('producer', 'reader', 'first_back', 'last_back', 'kind', 'status'):
        if c not in ix:
            usage('the reader map has no column %s' % c)
    want, before, pending = set(), set(), []
    for r in rows[1:]:
        r = r + [''] * (len(h) - len(r))
        if r[ix['kind']] != 'packs' or r[ix['producer']] not in producers:
            continue
        if not r[ix['status']].startswith('IN'):
            pending.append((r[ix['producer']], r[ix['reader']], r[ix['status']])); continue
        a, b = int(r[ix['first_back']]), int(r[ix['last_back']])
        for k in range(a, b + 1):
            d = sh(D, k)
            (before if d < first_day else want).add((r[ix['reader']], d))
    return sorted(want), sorted(before), pending


def run(cmd, env_add, cwd, log):
    env = dict(os.environ); env.update(env_add)
    t0 = time.time()
    with open(log, 'a') as f:
        f.write('# %s\n# env %s\n' % (' '.join(cmd), ' '.join('%s=%s' % kv for kv in sorted(env_add.items()))))
        f.flush()
        rc = subprocess.call(cmd, env=env, cwd=cwd, stdout=f, stderr=subprocess.STDOUT)
    return rc, round(time.time() - t0, 1)


def packer(a):
    if a.pk not in sys.path:
        sys.path.insert(0, a.pk)
    return importlib.import_module('pk_build_v1'), importlib.import_module('pk_build_v4')


def markers(k, r, d):
    """the reader-day's markers as the day build reads them (day_build_v58 marker_paths): the base and its _v<k> editions"""
    base = os.path.join(k, 'DONE', '%s_%s' % (r, d))
    return [p for p in [base] + sorted(glob.glob(base + '_v[0-9]*'), key=lambda x: int(x.rsplit('_v', 1)[1])) if os.path.exists(p)]


def msyms(paths):
    """the symbols the markers hold together, rows IN_V1_MARKER not counted (day_build_v58 marker_syms)"""
    out = set()
    for p in paths:
        for l in open(p):
            x = l.rstrip('\n').split('\t')
            if len(x) >= 3 and not l.startswith('#') and x[0] != 'coin' and x[2] != 'IN_V1_MARKER':
                out.add(x[1])
    return out


def onboards(for_):
    """{symbol: YYYYMMDD} from the onboard_date of every roster of --for (a symbol with two dates, or none, is a usage fault)"""
    rd = os.path.join(for_, 'knowledge', 'roster'); out = {}
    for f in sorted(glob.glob(os.path.join(rd, 'ROSTER_*.csv'))):
        for r in csv.DictReader(l for l in open(f) if not l.startswith('#')):
            s, ob = r.get('binance_symbol') or r['coin'] + 'USDT', (r.get('onboard_date') or '').strip().replace('-', '')
            if not (len(ob) == 8 and ob.isdigit()) or out.get(s, ob) != ob:
                usage('%s: %s has no onboard_date, or another one than in an earlier roster' % (f, s))
            out[s] = ob
    if not out:
        usage('no ROSTER_*.csv in %s' % rd)
    return out


def pk_guard(a):
    """the day build imports the packer from its own folder, then its WORK_PK, then PYTHONPATH: --pk must be the one it takes"""
    m = re.search(r"^WORK_PK = '([^']+)'", open(a.day_build).read(), re.M)
    if not m:
        usage('%s names no WORK_PK: the packer guard can not see where the day build imports from' % a.day_build)
    for n in ('pk_build_v1.py', 'pk_build_v4.py'):
        if not os.path.isfile(os.path.join(a.pk, n)):
            usage('--pk %s holds no %s' % (a.pk, n))
        for d in (os.path.dirname(os.path.abspath(a.day_build)), m.group(1)):
            if os.path.lexists(os.path.join(d, n)):
                usage('%s is there: the day build would import it before --pk %s' % (os.path.join(d, n), a.pk))


def producer_day(K, a, r, d, D):
    """D when the packer's window of D holds the reader-day, else d itself"""
    if r == 'news_v1':
        return D
    return D if K.coins_for(r, d, a.for_, [D]) else d


def check_packs(a, D, rds):
    """{(reader, d): (state, P, detail)}: OK, MISSING (no marker, or a coin of the producer day P not in the markers) or BEFORE_ONBOARD"""
    K, K4 = packer(a); ob = onboards(a.for_); out = {}
    for r, d in rds:
        P = producer_day(K, a, r, d, D); ms = markers(a.k, r, d)
        if not ms:
            out[(r, d)] = ('MISSING', P, 'no marker'); continue
        if r == 'news_v1':
            out[(r, d)] = ('OK', P, '%d marker(s)' % len(ms)); continue
        have = msyms(ms); lack = sorted({s for c, s in K.coins_for(r, d, a.for_, [P])} - have)
        early = sorted(s for s in have if ob.get(s, '0') > d)
        if early:
            out[(r, d)] = ('BEFORE_ONBOARD', P, 'a coin in the markers before its onboard date: %s' % ' '.join(early))
        elif lack:
            out[(r, d)] = ('MISSING', P, '%d marker(s) lack %s' % (len(ms), ' '.join(lack[:20])))
        else:
            out[(r, d)] = ('OK', P, '%d marker(s) hold every coin of the producer day %s' % (len(ms), P))
    return out


def check_fires(a, items):
    os.environ['VOLAT_FOR'] = a.for_; os.environ['VOLAT_PACKS'] = a.k
    sys.path.insert(0, os.path.dirname(os.path.abspath(a.fire_reader)))
    FL = importlib.import_module(os.path.splitext(os.path.basename(a.fire_reader))[0])
    R = FL.FireListReader(for_root=a.for_, packs=os.path.join(a.k, 'fire_list_v1'))
    out = {}
    for kind, d in items:
        fl = R.files(kind, d)
        srcs = [[lab, os.path.getsize(p), FL.sha16_cached(p)] for p, lab in fl if p]
        key = hashlib.sha256(json.dumps([FL.MODULE_SHA16, kind, d, srcs]).encode()).hexdigest()[:16]
        p = os.path.join(a.k, 'fire_list_v1', kind, '%s_%s.npz' % (d, key))
        out[(kind, d)] = (os.path.exists(p) and os.path.exists(p[:-4] + '.manifest.json'), '%s sources %d' % (os.path.basename(p), len(srcs)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('make', 'check'))
    for k in ('day', 'producers', 'reader-map', 'k', 'kf', 'tardis', 'ext', 'first-day', 'day-build', 'pk', 'fire-reader', 'fill', 'workers', 'out'):
        ap.add_argument('--' + k, required=True)
    ap.add_argument('--for', dest='for_', required=True)
    ap.add_argument('--fire-days', default='-1,0'); ap.add_argument('--fire-kinds', required=True); ap.add_argument('--py', default=sys.executable)
    a = ap.parse_args(argv)
    D = a.day
    for p in (a.producers, a.reader_map, a.day_build, a.fire_reader, a.fill):
        if not os.path.isfile(p):
            print('USAGE: %s is not a file' % p); return 2
    for p in (a.for_, a.tardis, a.ext, a.pk):
        if not os.path.isdir(p):
            print('USAGE: %s is not a folder' % p); return 2
    if os.path.realpath(a.k) == os.path.realpath(a.kf):
        usage('--k and --kf are the same folder (%s): the fill links K\'s families into KF' % a.k)
    pk_guard(a)
    producers = [l.strip() for l in open(a.producers) if l.strip() and not l.lstrip().startswith('#')]
    want, before, pending = plan(D, set(producers), a.reader_map, a.first_day)
    fires = [(kind, sh(D, int(k))) for k in a.fire_days.split(',') if k.strip() for kind in a.fire_kinds.split(',') if kind.strip()]
    fires_before = [(kind, d) for kind, d in fires if d < a.first_day]; fires = [(kind, d) for kind, d in fires if d >= a.first_day]
    tdays = sorted({d for r, d in want if r == 'trades_v1'})
    os.makedirs(a.out, exist_ok=True); rep = []
    rec = lambda *x: rep.append([str(v) for v in x])
    for r, d in before:
        rec('packs', r, d, 'BEFORE_FIRST_DAY', '-', '-', 'the archive starts %s' % a.first_day)
    for kind, d in fires_before:
        rec('fire_list', kind, d, 'BEFORE_FIRST_DAY', '-', '-', 'the archive starts %s' % a.first_day)
    for p, r, st in pending:
        rec('packs', r, '-', 'PENDING', '-', '-', '%s: %s' % (p, st))
    bad = 0
    if a.mode == 'make':
        os.makedirs(a.k, exist_ok=True); os.makedirs(a.kf, exist_ok=True)
        penv = {'VOLAT_FOR': a.for_, 'VOLAT_STORE': a.tardis, 'PYTHONPATH': a.pk + (os.pathsep + os.environ['PYTHONPATH'] if os.environ.get('PYTHONPATH') else '')}
        K, K4 = packer(a)
        for r, d in want:
            P = producer_day(K, a, r, d, D)
            rc, s = run([a.py, '-B', a.day_build, 'pack', r, d, a.workers, P, '--packs-root', a.k], penv, os.path.dirname(os.path.abspath(a.day_build)),
                        os.path.join(a.out, 'pack_%s_%s.log' % (r, d)))
            rec('packs', r, d, 'MADE' if rc == 0 else 'FAILED', rc, s, 'day build pack, producer day %s' % P)
            if rc != 0:
                bad += 1
        if bad:
            return finish(a, D, rep, 'make', 3, 'a pack maker failed: nothing more made')
        fenv = {'VOLAT_FOR': a.for_, 'VOLAT_PACKS': a.k}
        for kind, d in fires:
            rc, s = run([a.py, '-B', a.fire_reader, kind, d], fenv, os.path.dirname(os.path.abspath(a.fire_reader)), os.path.join(a.out, 'fire_%s_%s.log' % (kind, d)))
            rec('fire_list', kind, d, 'MADE' if rc == 0 else 'FAILED', rc, s, 'the fire list reader')
            if rc != 0:
                bad += 1
        if bad:
            return finish(a, D, rep, 'make', 3, 'a fire list failed: the fill not run')
        todo = [d for d in tdays if not os.path.exists(os.path.join(a.kf, 'DONE', 'trades_v1_%s_fill' % d))]
        if todo:
            rc, s = run([a.py, '-B', a.fill, '--days', ','.join(todo), '--k', a.k, '--kf', a.kf, '--store', a.tardis, '--ext', a.ext, '--workers', a.workers],
                        {}, os.path.dirname(os.path.abspath(a.fill)), os.path.join(a.out, 'fill_%s.log' % D))
            rec('fill', 'trades_v1', ','.join(todo), 'MADE' if rc == 0 else 'FAILED', rc, s, 'build_trades_packs_v2')
            if rc != 0:
                return finish(a, D, rep, 'make', 3, 'the fill failed')
    # THE CHECK (both modes)
    miss = 0
    for (r, d), (st, P, why) in sorted(check_packs(a, D, want).items()):
        rec('check_packs', r, d, st, '-', '-', why); miss += st != 'OK'
    for (kind, d), (ok, why) in sorted(check_fires(a, fires).items()):
        rec('check_fire_list', kind, d, 'OK' if ok else 'MISSING', '-', '-', why); miss += not ok
    for d in tdays:
        ok = os.path.exists(os.path.join(a.kf, 'DONE', 'trades_v1_%s_fill' % d))
        rec('check_fill', 'trades_v1', d, 'OK' if ok else 'MISSING', '-', '-', 'KF/DONE/trades_v1_%s_fill' % d); miss += not ok
    return finish(a, D, rep, a.mode, 3 if miss else 0, '%d items MISSING' % miss if miss else 'every item OK')


def finish(a, D, rep, mode, rc, why):
    p = os.path.join(a.out, 'READY_%s_%s.tsv' % (D, mode)); k = 1
    while os.path.exists(p):
        k += 1; p = os.path.join(a.out, 'READY_%s_%s_%d.tsv' % (D, mode, k))
    with open(p, 'x') as f:
        f.write('# READY %s %s: rc %d, %s (year_ready_v2.py)\nstep\twhat\tday\tstate\trc\tseconds\tdetail\n' % (D, mode, rc, why))
        for r in rep:
            f.write('\t'.join(r) + '\n')
    st = {}
    for r in rep:
        st[r[3]] = st.get(r[3], 0) + 1
    print('READY %s %s rc %d: %s; %s; %s' % (D, mode, rc, why, ' '.join('%s=%d' % kv for kv in sorted(st.items())), p))
    return rc


if __name__ == '__main__':
    sys.exit(main())
