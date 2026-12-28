#!/usr/bin/env python3
"""pack_roll_year_v1.py (LAYERS, 14 Oct 2026, PAPER F258): THE YEAR'S PACK ROLL. The owner, 20:30 to 20:44 Berlin: 'the year build is taking a lot
of space and never giving any space back'; 'the one command should deal with that too'; 'We can delete them'. ARCH 18:41:33Z ruled the ONE definition
(ARCH_DATAFLOW_V1 rule 4 read against the reader map): a pack of reader r and day d leaves the WDBLACK when d < F + first_back(r), F = the next day the
pass builds, first_back(r) = the least first_back of the reader map's rows of kind 'packs' and status 'IN' for r (L0B_READER_MAP_V4: book_snapshot_25_v1,
book_ticker_v2, quotes_v2 -2; liquidations_v6 -3; news_v1 -7; trades_v1, derivative_ticker_v2, liquidations_v7 -16; hl_derivative_ticker_v1 -23).
--keep-min N keeps at least N days before F for every reader (0: the map alone; layer 0.5 would need 31).
A reader-day (r, d) that leaves, in this order:
  1 its markers K/DONE/<r>_<d> and <r>_<d>_v<k>: copied into the receipt folder, then removed (the ready step sees MISSING and makes it again on a rebuild);
  2 its pack files: every entry <d>.npz, <d>_* of every folder one level under K/<the reader's folder> (pk_year_v1's READERS: trades_v1, reader_v6,
    reader_v7, derivative_ticker_v2, hl_derivative_ticker_v1, book_ticker_v2, quotes_v2, book_snapshot_25_v1, news_v1); a folder that is a link is never entered;
  3 for trades_v1 also the trades fill of d: KF/trades_v1/<any>/<d>.npz (filled packs and links), KF/DONE/trades_v1_<d>_fill and FILLED_MINUTES_<d>.tsv
    (both copied into the receipt folder first: the fill writes them anew, opened 'x', when a rebuild makes it again);
  4 every KF/DONE link whose target is a K/DONE marker of a reader-day that leaves (now, or earlier: the fill's frame may re-link one in a race).
DELETED, never moved (the owner's word 20:44 Berlin): year_ready makes any reader-day again byte for byte from the Tardis store. Fire lists (fire_list_v1),
folders not of a reader and the year's layer 0 days are never touched.
GUARDS: K a folder holding DONE/, KF inside K (the year's layout: K/fill); every path removed is under K by its real parent; a reader of the map that
pk_year_v1 does not know STOPS (rc 2) before anything; --dry removes nothing and lists what would go.
Receipt: <receipts>/<F>/PACKROLL_<F>.tsv (kind, reader, day, path, bytes) and the copied markers; the last line 'PACKROLL F <F>: ...' (rc 0).
  python3 pack_roll_year_v1.py roll --next F --k K --kf KF --reader-map MAP --pk PKDIR --receipts DIR [--keep-min N] [--dry]
  python3 pack_roll_year_v1.py --selftest"""
import datetime, importlib.util, os, re, shutil, stat, sys

DAYRE = re.compile(r'^(\d{8})(\.|_)')


class Stop(Exception):
    pass


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def readers(pk):
    """{reader: its folder under the packs root} from pk_year_v1's pk_build_v1.READERS (one definition of the folders)"""
    sys.dont_write_bytecode = True
    sp = importlib.util.spec_from_file_location('_pk_build_v1_for_roll', os.path.join(pk, 'pk_build_v1.py'))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return dict((r, v[2]) for r, v in m.READERS.items())


def first_backs(rmap):
    """{reader: the least first_back of its rows of kind packs, status IN}"""
    rows = [l.rstrip('\n').split('\t') for l in open(rmap) if l.strip() and not l.startswith('#')]
    h = rows[0]; out = {}
    for r in rows[1:]:
        d = dict(zip(h, r))
        if d.get('kind') == 'packs' and d.get('status') == 'IN':
            fb = int(d['first_back'])
            out[d['reader']] = min(fb, out.get(d['reader'], fb))
    if not out:
        raise Stop('%s: no row of kind packs and status IN' % rmap)
    return out


def plan(F, K, KF, fbs, folders, keep_min=0):
    """-> [(kind, reader, day, path)] of everything that leaves (nothing removed here)"""
    if not re.match(r'^\d{8}$', F):
        raise Stop('--next %s: a day YYYYMMDD' % F)
    if not os.path.isdir(os.path.join(K, 'DONE')):
        raise Stop('%s holds no DONE/ (not a packs root)' % K)
    if os.path.realpath(os.path.dirname(KF.rstrip('/'))) != os.path.realpath(K):
        raise Stop('KF %s is not inside K %s (the year\'s layout K/fill)' % (KF, K))
    bad = sorted(r for r in fbs if r not in folders)
    if bad:
        raise Stop('readers of the map pk_year_v1 does not know: %s' % ', '.join(bad))
    cut = dict((r, min(shift(F, fb), shift(F, -int(keep_min or 0)))) for r, fb in fbs.items())   # d < cut[r] leaves
    out, gone = [], set()
    mrx = re.compile(r'^(%s)_(\d{8})(_v\d+)?$' % '|'.join(re.escape(r) for r in sorted(fbs, key=len, reverse=True)))
    for e in sorted(os.scandir(os.path.join(K, 'DONE')), key=lambda e: e.name):
        m = mrx.match(e.name)
        if m and m.group(2) < cut[m.group(1)] and e.is_file(follow_symlinks=False):
            out.append(('marker', m.group(1), m.group(2), e.path)); gone.add(e.name)
    for r in sorted(fbs):
        top = os.path.join(K, folders[r])
        if not os.path.isdir(top) or os.path.islink(top):
            continue
        for sub in sorted(os.scandir(top), key=lambda e: e.name):
            if not sub.is_dir(follow_symlinks=False):
                continue
            for e in sorted(os.scandir(sub.path), key=lambda e: e.name):
                m = DAYRE.match(e.name)
                if m and m.group(1) < cut[r]:
                    out.append(('pack' if not e.is_symlink() else 'link', r, m.group(1), e.path))
    if 'trades_v1' in fbs:
        c = cut['trades_v1']; tf = os.path.join(KF, 'trades_v1')
        if os.path.isdir(tf) and not os.path.islink(tf):
            for sub in sorted(os.scandir(tf), key=lambda e: e.name):
                if sub.is_dir(follow_symlinks=False):
                    for e in sorted(os.scandir(sub.path), key=lambda e: e.name):
                        m = DAYRE.match(e.name)
                        if m and m.group(1) < c:
                            out.append(('fill_pack' if not e.is_symlink() else 'fill_link', 'trades_v1', m.group(1), e.path))
        kd = os.path.join(KF, 'DONE')
        for e in sorted(os.scandir(kd), key=lambda e: e.name) if os.path.isdir(kd) else []:
            m = re.match(r'^trades_v1_(\d{8})_fill$', e.name) or re.match(r'^FILLED_MINUTES_(\d{8})\.tsv$', e.name)
            if m and m.group(1) < c and e.is_file(follow_symlinks=False):
                out.append(('fill_marker', 'trades_v1', m.group(1), e.path))
    kd = os.path.join(KF, 'DONE')
    for e in sorted(os.scandir(kd), key=lambda e: e.name) if os.path.isdir(kd) else []:
        if e.is_symlink():
            t = os.readlink(e.path)
            m = mrx.match(os.path.basename(t))
            if m and os.path.basename(os.path.dirname(t.rstrip('/'))) == 'DONE' and (os.path.basename(t) in gone or m.group(2) < cut[m.group(1)]):
                out.append(('done_link', m.group(1), m.group(2), e.path))      # a link to a marker that leaves now, or to one of a day already gone (a race with the fill's frame)
    return out


def roll(F, K, KF, rmap, pk, receipts, keep_min=0, dry=False):
    fbs = first_backs(rmap); folders = readers(pk)
    items = plan(F, K, KF, fbs, folders, keep_min)
    rk = os.path.realpath(K)
    for kind, r, d, p in items:                                             # every path under K by its real parent (a link is judged by where it sits)
        if not os.path.realpath(os.path.dirname(p)).startswith(rk + os.sep):
            raise Stop('%s is not under %s' % (p, K))
    rd = os.path.join(receipts, F); rows = []; nb = 0
    if not dry:
        os.makedirs(os.path.join(rd, 'markers'), exist_ok=True)
    order = {'marker': 0, 'fill_marker': 1, 'done_link': 2, 'link': 3, 'fill_link': 4, 'pack': 5, 'fill_pack': 6}
    for kind, r, d, p in sorted(items, key=lambda x: (order[x[0]], x[3])):
        st = os.lstat(p); b = 0 if stat.S_ISLNK(st.st_mode) else st.st_size
        if not dry:
            if kind in ('marker', 'fill_marker'):
                q = os.path.join(rd, 'markers', os.path.basename(p))
                if not os.path.lexists(q):
                    shutil.copy2(p, q)
            os.unlink(p)
        rows.append((kind, r, d, p, b)); nb += b
    days = sorted(set((r, d) for kind, r, d, p, b in rows))
    line = 'PACKROLL F %s%s: %d reader-days (%s), %d entries (%s), %.2f GB %s; kept from: %s' % (
        F, ' DRY' if dry else '', len(days), ', '.join('%s %d' % (r, sum(1 for x in days if x[0] == r)) for r in sorted(set(x[0] for x in days))) or 'none',
        len(rows), ', '.join('%s %d' % (k, sum(1 for x in rows if x[0] == k)) for k in sorted(order) if any(x[0] == k for x in rows)) or 'none',
        nb / 1e9, 'listed (nothing removed)' if dry else 'deleted', ', '.join('%s %s' % (r, min(shift(F, fb), shift(F, -int(keep_min or 0)))) for r, fb in sorted(fbs.items())))
    if not dry:
        with open(os.path.join(rd, 'PACKROLL_%s.tsv' % F), 'a') as f:
            f.write('# %s\nkind\treader\tday\tpath\tbytes\n' % line + ''.join('%s\t%s\t%s\t%s\t%d\n' % x for x in rows))
    print(line, flush=True)
    return rows


def selftest():
    import tempfile
    ok = []
    def add(w, v):
        ok.append(v); print('%s %s' % ('PASS' if v else 'FAIL', w), flush=True)
    with tempfile.TemporaryDirectory() as t:
        pk = os.path.join(t, 'pk'); os.makedirs(pk)
        open(os.path.join(pk, 'pk_build_v1.py'), 'w').write("READERS = {'trades_v1': ('m', 'c', 'trades_v1'), 'liquidations_v6': ('m', 'c', 'reader_v6'), "
                                                          "'book_ticker_v2': ('m', 'c', 'book_ticker_v2'), 'hl_derivative_ticker_v1': ('m', 'c', 'hl_derivative_ticker_v1')}\n")
        rm = os.path.join(t, 'MAP.tsv')
        open(rm, 'w').write('# map\nproducer\treader\tfirst_back\tlast_back\tcode_file\tcode_line\tnote\tkind\tstatus\n'
                            'A\tbook_ticker_v2\t-2\t1\tx\t1\t-\tpacks\tIN\nB\tbook_ticker_v2\t-1\t0\tx\t1\t-\tpacks\tIN\n'
                            'C\ttrades_v1\t-16\t0\tx\t1\t-\tpacks\tIN\nD\tliquidations_v6\t-3\t0\tx\t1\t-\tpacks\tIN\n'
                            'E\thl_derivative_ticker_v1\t-23\t0\tx\t1\t-\tpacks\tIN\nZ\tbook_ticker_v2\t-30\t0\tx\t1\t-\tpacks\tPENDING x\n'
                            'Y\tbook_ticker_v2\t-30\t0\tx\t1\t-\tl0b\tIN\n')
        K = os.path.join(t, 'Y', 'packs'); KF = os.path.join(K, 'fill')
        for d in (K + '/DONE', KF + '/DONE', K + '/book_ticker_v2/BTCUSDT', K + '/trades_v1/BTC', K + '/reader_v6/BTC', K + '/hl_derivative_ticker_v1/BTC',
                  K + '/fire_list_v1/engine', KF + '/trades_v1/BTC', KF + '/trades_v1/ETH', K + '/other/BTC'):
            os.makedirs(d)
        os.symlink(K + '/book_ticker_v2', KF + '/book_ticker_v2')
        days = [shift('20250910', i) for i in range(0, 14)]                 # 10 to 23 Sep; F = 24 Sep
        for d in days:
            for r in ('book_ticker_v2', 'trades_v1', 'liquidations_v6', 'hl_derivative_ticker_v1'):
                open(K + '/DONE/%s_%s' % (r, d), 'w').write('# m\ncoin\tsymbol\tstatus\nBTC\tBTCUSDT\tOK\n')
                os.symlink(K + '/DONE/%s_%s' % (r, d), KF + '/DONE/%s_%s' % (r, d))
            open(K + '/DONE/book_ticker_v2_%s_v2' % d, 'w').write('x')
            open(K + '/book_ticker_v2/BTCUSDT/%s.npz' % d, 'wb').write(b'b' * 100)
            open(K + '/trades_v1/BTC/%s.npz' % d, 'wb').write(b't' * 10)
            open(K + '/reader_v6/BTC/%s.npz' % d, 'wb').write(b'l' * 10)
            open(K + '/hl_derivative_ticker_v1/BTC/%s_k1_k2.npz' % d, 'wb').write(b'h' * 10)
            open(K + '/fire_list_v1/engine/%s_key.npz' % d, 'wb').write(b'f')
            open(K + '/other/BTC/%s.npz' % d, 'wb').write(b'o')
            open(KF + '/trades_v1/BTC/%s.npz' % d, 'wb').write(b'F' * 10)
            os.symlink(K + '/trades_v1/BTC/%s.npz' % d, KF + '/trades_v1/ETH/%s.npz' % d)
            open(KF + '/DONE/trades_v1_%s_fill' % d, 'w').write('fill')
            open(KF + '/DONE/FILLED_MINUTES_%s.tsv' % d, 'w').write('day\n')
        fbs = first_backs(rm)
        add('first_back = the least of the IN packs rows only (book_ticker -2 of -2, -1; PENDING and l0b rows -30 not counted)',
            fbs == {'book_ticker_v2': -2, 'trades_v1': -16, 'liquidations_v6': -3, 'hl_derivative_ticker_v1': -23})
        rc = os.path.join(t, 'receipts')
        dry = roll('20250924', K, KF, rm, pk, rc, dry=True)
        add('--dry removes nothing and writes no receipt', os.path.isfile(K + '/book_ticker_v2/BTCUSDT/20250910.npz') and not os.path.exists(rc) and len(dry) > 0)
        rows = roll('20250924', K, KF, rm, pk, rc)
        bt = sorted(set(d for k, r, d, p, b in rows if r == 'book_ticker_v2')); tr = sorted(set(d for k, r, d, p, b in rows if r == 'trades_v1'))
        lq = sorted(set(d for k, r, d, p, b in rows if r == 'liquidations_v6')); hl = sorted(set(d for k, r, d, p, b in rows if r == 'hl_derivative_ticker_v1'))
        add('F 24 Sep: book_ticker (-2) leaves 10 to 21 Sep, keeps 22 and 23 (22 Sep = F-2, ONE DAY INSIDE its look-back, stays) (%s..%s)' % (bt[0], bt[-1]),
            bt == days[:12] and os.path.isfile(K + '/book_ticker_v2/BTCUSDT/20250922.npz') and os.path.isfile(K + '/DONE/book_ticker_v2_20250922')
            and not os.path.exists(K + '/book_ticker_v2/BTCUSDT/20250921.npz') and not os.path.exists(K + '/DONE/book_ticker_v2_20250921_v2'))
        add('trades (-16) leaves nothing (8 Sep and on are read), liquidations_v6 (-3) leaves 10 to 20 Sep and keeps 21 Sep (= F-3), hl (-23) nothing',
            tr == [] and lq == days[:11] and os.path.isfile(K + '/reader_v6/BTC/20250921.npz') and hl == [])
        add('the KF/DONE links to the markers that left go; the others stay; fire lists, other folders and the folder links stay',
            not os.path.lexists(KF + '/DONE/book_ticker_v2_20250910') and os.path.islink(KF + '/DONE/book_ticker_v2_20250922') and os.path.islink(KF + '/DONE/trades_v1_20250910')
            and len(os.listdir(K + '/fire_list_v1/engine')) == 14 and len(os.listdir(K + '/other/BTC')) == 14 and os.path.islink(KF + '/book_ticker_v2'))
        add('the receipt lists every entry and keeps a copy of every marker that left',
            os.path.isfile(os.path.join(rc, '20250924', 'PACKROLL_20250924.tsv')) and os.path.isfile(os.path.join(rc, '20250924', 'markers', 'book_ticker_v2_20250910'))
            and len(open(os.path.join(rc, '20250924', 'PACKROLL_20250924.tsv')).read().splitlines()) == len(rows) + 2)
        r2 = roll('20250924', K, KF, rm, pk, rc)
        add('the same roll again: nothing more (idempotent)', r2 == [])
        os.symlink(K + '/DONE/book_ticker_v2_20250911', KF + '/DONE/book_ticker_v2_20250911')     # the fill's frame re-linked a gone marker (a race)
        r2b = roll('20250924', K, KF, rm, pk, rc)
        add('a dangling KF/DONE link to a marker of a reader-day already gone is removed by the next roll', [x[0] for x in r2b] == ['done_link']
            and not os.path.lexists(KF + '/DONE/book_ticker_v2_20250911'))
        r3 = roll('20251010', K, KF, rm, pk, rc)
        tr3 = sorted(set(d for k, r, d, p, b in r3 if r == 'trades_v1')); kinds3 = set(k for k, r, d, p, b in r3)
        add('F 10 Oct: trades (-16) leaves 10 to 23 Sep with the fill: KF packs, KF links, the _fill markers and FILLED_MINUTES (copied first); hl (-23) leaves 10 to 16 Sep',
            tr3 == days and {'fill_pack', 'fill_link', 'fill_marker'} <= kinds3 and not os.listdir(KF + '/trades_v1/BTC') and not os.listdir(KF + '/trades_v1/ETH')
            and os.path.isfile(os.path.join(rc, '20251010', 'markers', 'trades_v1_20250910_fill')) and os.path.isfile(os.path.join(rc, '20251010', 'markers', 'FILLED_MINUTES_20250923.tsv'))
            and sorted(set(d for k, r, d, p, b in r3 if r == 'hl_derivative_ticker_v1')) == days[:7])
        k4 = os.path.join(t, 'Y2', 'packs'); os.makedirs(k4 + '/DONE'); os.makedirs(k4 + '/book_ticker_v2/X'); open(k4 + '/book_ticker_v2/X/20250901.npz', 'w').write('x')
        os.makedirs(k4 + '/fill/DONE')
        r4 = roll('20250924', k4, k4 + '/fill', rm, pk, rc + '4', keep_min=31)
        add('--keep-min 31 keeps every reader 31 days back (1 Sep stays at F 24 Sep)', r4 == [] and os.path.isfile(k4 + '/book_ticker_v2/X/20250901.npz'))
        stops = []; open(K + '/book_ticker_v2/BTCUSDT/20251009.npz', 'wb').write(b'k')
        for args in (('2025924', K, KF), ('20250924', os.path.join(t, 'nowhere'), KF), ('20250924', K, os.path.join(t, 'elsewhere'))):
            try:
                roll(args[0], args[1], args[2], rm, pk, rc); stops.append(False)
            except Stop:
                stops.append(True)
        open(rm, 'a').write('G\tnew_reader_v9\t-1\t0\tx\t1\t-\tpacks\tIN\n')
        try:
            roll('20250925', K, KF, rm, pk, rc); stops.append(False)
        except Stop:
            stops.append(True)
        add('STOPS before anything: a bad day, no packs root, KF not inside K, a reader pk_year_v1 does not know', all(stops) and len(stops) == 4
            and os.path.isfile(K + '/book_ticker_v2/BTCUSDT/20251009.npz'))
    print('UNITS pack_roll_year_v1: %d PASS / %d FAIL' % (sum(ok), len(ok) - sum(ok)))
    return 0 if all(ok) else 1


def main(a):
    if a[:1] == ['--selftest']:
        return selftest()
    g = lambda k: a[a.index(k) + 1] if k in a else None
    if a[:1] != ['roll'] or not all(g(k) for k in ('--next', '--k', '--kf', '--reader-map', '--pk', '--receipts')):
        print(__doc__); return 1
    try:
        roll(g('--next'), g('--k'), g('--kf'), g('--reader-map'), g('--pk'), g('--receipts'), int(g('--keep-min') or 0), '--dry' in a)
        return 0
    except Stop as e:
        print('STOP: %s' % e, flush=True); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
