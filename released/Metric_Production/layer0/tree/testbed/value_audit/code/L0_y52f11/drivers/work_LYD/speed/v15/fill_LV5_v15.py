#!/usr/bin/env python3
"""fill_LV5_v15.py (LYD, 7 Oct 2026, board spL, PAPER F258): EDITION 15 = fill_LV5_v14.py 525bfe76d8a3d852 with ONLY: plain_at restores every
producer _run that keep_run replaced, once the check's at(e) returns (CLK's job 9262: edition 10's replacement stayed in the module, had
no 'mode' parameter, so in a several-day call the next day's at_many_D4 ran _run in 'day' mode: IndexError in D4's _assemble; one day per
process never met it). Rows, keys and checks as edition 14. EDITION 14 FOLLOWS.
fill_LV5_v14.py (LYD, 7 Oct 2026, board spL, PAPER F258): EDITION 14 = fill_LV5_v13.py 804028019215511f with ONLY Y3's check: day()'s row
carries rule 24's flag 'fid=<fid>' (prod_Y3_v4 lines 238-241) and at()'s row does not, so edition 13's compare g[1:] == r[1:] read False
on every fire (r8 to r10, the window fills); now at()'s row passes through the producer's own fid_row before the compare. Rows, key and
every other family as edition 13. EDITION 13 FOLLOWS.
fill_LV5_v13.py (LYD, 7 Oct 2026, board spL, PAPER F258): EDITION 13 = fill_LV5_v12.py 3fffc7ed593962fb with ONLY: the kept _run takes the producer's further positional arguments (A1.day calls A1._run with d0 as an 8th positional: edition 11 and 12 raised TypeError there when A1's day was not in the cache, job 9072 A2 20 Jul) and answers from the kept states only when there are none (d0 None, the call at a moment), else runs the producer's own _run. EDITION 12 FOLLOWS.
fill_LV5_v12.py (LYD, 7 Oct 2026, board spL, PAPER F258): EDITION 12 = fill_LV5_v11.py bc8214c0eb3e4674 with ONLY: the packs root in the id of A1's cached day is the folder its liquidations packs REALLY live in (the real path of each pack: packs_l0b; edition 11 took the folder the farm's link names, which is packs_l0b for a farm made by mklinks_v1 from the real paths and packs_l0b_fill for one made through packs_l0b_fill's family links: the same packs, two ids; job 9072). A1 reads no trades, so the outage fill (edition 7's reason to follow one link only) never enters A1's id. EDITION 11 FOLLOWS.
fill_LV5_v11.py (LYD, 7 Oct 2026, board spL, PAPER F258; FOR LYD 12:31:06Z (1): each fill at most 60 s; FOR ALL 11:18:54Z: CACHING is the main tool): EDITION 11 = fill_LV5_v10.py 6e55a7d0d75b9ea3 with ONLY, for A2 and A4: (a) A1's day() is kept on disk once per day (the cache work_LV5/a1day, or LV5_A1DAY: <id>/<D>.pkl.gz; id = the sha16 of A1's files, the day, the roster file and its sha16, the packs root of its liquidations packs, the store and expected; written once, never over, read by the next day as its D-1 and by the other family the same day), so A4 computes A1's D only (D-1 from the cache) and A2's checks read A1's days from it; (b) A2's check reads A1's per-coin states from the fill's own A1._run (A1.at runs A1._run for every roster coin at [m_r, e] for each coin it is asked: 37 times per check), when every moment is among the fill's and the roots are the fill's (the edition 9 rule, now with the roots compared). Every other family, the file form, the key and the check rule as edition 10. EDITION 10 FOLLOWS.
fill_LV5_v10.py (LYD, 7 Oct 2026, board spL, PAPER F258; FOR LYD 12:32:37Z (2)): EDITION 10 = fill_LV5_v9.py 959f6ac1a8db7aa4 with ONLY: (a) C5's check gives at(e) the fill's own C1 rows through C5.at()'s own c1 argument (as A4's a1); (b) D4's check reads the fill's own _run states (as D2 and D3 in edition 9, mode 'at' both); (c) the kept states are those of the fill's CURRENT day (edition 9 kept the first day's for the whole process: correct, through its fallback, but no sharing after the first day of a several-day call). Job 8996: C5's checks 93 of 195 s, D4's 115 of 162 s profiled. Every other family, the file form, the key and the check rule as edition 9. EDITION 9 FOLLOWS.
fill_LV5_v9.py (LYD, 7 Oct 2026, board spL, PAPER F258; FOR LYD 12:32:37Z (2): make each check cheap by sharing inside the process what it recomputes): EDITION 9 = fill_LV5_v8.py da125a27792348a1 with ONLY, in D2 and D3: the fill keeps its own _run result (each roster coin's state at every moment it read: the 2,880 minute ends of D-1 and D, the seconds, and for D3 60 s before each), and the check's plain at(e) gets it from there when every moment at(e) asks is among them (a coin's state at a moment depends only on that coin's files and that moment), else runs _run itself; at(), _assemble and every rule stay the producer's own. Every other family, the file form, the key and the check rule as edition 8. EDITION 8 FOLLOWS.
fill_LV5_v8.py (LYD, 7 Oct 2026, board spL, PAPER F258; FOR LYD 12:31:06Z (1) and 12:32:37Z (2)): EDITION 8 = fill_LV5_v7.py 6790b8252bc7fe8b with ONLY, in C6: (a) C4.top is read ONCE per stream over every whole second any fire's 24 h window holds (at most two days of seconds) and each fire's grid is its slice of it, one fire at a time (v7: 24 fires' grids of 86,401 seconds each concatenated per read, 7.6 GB); (b) the check's plain at(e) runs the one job of edition 1's at() that S01 to S06 come from (V1._job('btc') with at()'s own seconds and day) and not the coins' S08 jobs the check never compares (job 8956: 111 coin moments, 172 of 249 s profiled). Every other family, the file form, the key and the check rule as edition 7. EDITION 7 FOLLOWS.
fill_LV5_v7.py (LYD, 7 Oct 2026, PAPER F258; FOR LYD 12:09:17Z (2)): EDITION 7 = fill_LV5_v6.py 6e48e89cd71ef90d with ONLY: the packs root of the KEY line is the folder the farm's link points to (one link followed, not the last real file): packs_l0b_fill/trades_v1 holds links to packs_l0b for the days without an outage, so v5's real paths named packs_l0b+packs_l0b_fill on a 19-day window and packs_l0b_fill on a 5-day one (job 8932: key 38ab005b46b7ecd9); the root is now the same whatever the window. EDITION 6 FOLLOWS.
fill_LV5_v6.py (LYD, 7 Oct 2026, board spL, PAPER F258; FOR LYD 12:32:37Z (1) YES): EDITION 6 = fill_LV5_v5.py e9a2a56f4912a926 with ONLY: A2's checks read each A1 day once per process: A1's day() is kept by its arguments the first time A2's plain at(e) asks for it (A1 is a pure function: the same arguments give the same rows), so the 3 checks compute A1's D (and D-1 when the 6 h cross midnight) once instead of once per check (job 8905: A2's checks 617 of 627 s profiled, A1.day 4 times). Every other family, the file form, the key and the check rule as edition 5. EDITION 5 FOLLOWS.
fill_LV5_v5.py (LYD, 7 Oct 2026, PAPER F258; FOR LYD 12:09:17Z (2), A1E's finding 11:50:05Z: B1's window fill was made on trades packs WITHOUT the outage fill and its key did not say so): EDITION 5 = fill_LV5_v4.py 689b8e93d95ac96b with ONLY: the KEY also names the packs root a producer's trades packs come from, when it is not packs_l0b (a line packs:trades_v1@<root folder name>, e.g. packs_l0b_fill, from the real paths of the farm's trades_v1 packs); a producer that reads no trades (no prod_reader_trades_v1.py in its files), or reads them from packs_l0b, keeps its key; key_of(P, farm) and KEY.txt carry the line. EDITION 4 FOLLOWS.
fill_LV5_v4.py (LYD, 7 Oct 2026, board spL, PAPER F258; FOR LYD 11:05:18Z SPEED): EDITION 4 = fill_LV5_v3.py eafc582b4eef93a4 with ONE change, in A4 only: A1's days D-1 and D (A4.a1_days) are read ONCE per fill and given to A4's day() and to the check's plain at(e) through at()'s own a1 argument (job 8869: A4's fill read A1's day 8 times, 823 of 840 s: D-1 and D for day(), and again D-1 and D in each of the 3 checks); every other family, the file form and the check rule as edition 3. EDITION 3 FOLLOWS.
fill_LV5_v3.py (LYD for the JUDGE, 6 Oct 2026, board wq): EDITION 3 = fill_LV5_v2.py 871c200513f536f0 with ONE change: at_many_D4 passes mode='at' to D4's _run when its _run takes it (prod_D4_v2, the clock edition: its default mode 'day' keeps only the clock steps and dropped the fire seconds, job 8677); edition 1 of D4 has no mode and is called as before. Nothing else. EDITION 2 FOLLOWS.
fill_LV5_v2.py (INV2, board wq, 6 Oct 2026; the JUDGE 21:01:05Z (1) YES). PAPER F258. EDITION 2 = edition 1 (fill_LV5_v1.py
a05ce4b1e6c3fd00) with ONLY: MOD and every producer import through edition_loader_v1 (the newest passed edition in
registers/PRODUCER_EDITIONS.tsv; never a pinned version); A2's A1 is the A1 its A2 edition imports; E1: market_rows and manifest
from the edition, else its edition 1 (V1) inside it [FOR JUDGE 21:5xZ (2)]. EDITION 1'S TEXT FOLLOWS (unchanged; its edition names
are now resolved by the loader).
fill_LV5_v1.py (the JUDGE lane LV5, LEVELS edition 5, 5 Oct 2026 11:5xZ). PAPER F258. THE FILL BY at_many FOR EVERY FIRES-BASE FAMILY
(the owner's ruling of 10:53Z, OWNER_RULINGS_20261005_RULED_V2.md 4e2f678c75f811eb: OPEN P A and OPEN N A): each input producer's value
at every engine CUSUM EXHAUSTION fire second of a day AND at every booked position's identity second ('.positions_off' beside, switched
off), ONE PASS PER PRODUCER PER DAY: the producer's own point function run once over all those seconds (the function its at(e) runs on
one second), never the old record or old code. The file form is fill_LV4_v1.py's (d9dbc710ca6adb96), read by prod_LEVELS_v5.Source:
<out>/<P>_<key>/<D>.pkl.gz, key = the sha16 of the producer's files (name@sha16, KEY.txt beside), holding dict(day, list='engine_exh',
secs (the engine fire seconds and the position seconds, sorted, once each), fires (engine: [(sec, coin, window, t)]), positions
([(sec, coin, known_at)] or None: the positions list does not cover the day), rows={setting: {sec_us: row}} (Y3, a per-fire producer:
{fid: row}), manifest, producer, edition, check); a day whose engine file is missing: secs None.
  the families (the editions built on the l0b days, MANIFEST_20260917_r5):
  A2 S01 S02           prod_A2_v1   fill_LV4_v1.at_many_A2 (A1's own _run over the roster at the seconds, A2's count_row)
  A4 S06               prod_A4_v1   A4's day() on A1's days D-1 and D (a1_days); a minute-end setting: the row of the last full minute
  B1 S12 to S17        prod_B1_v2   fill_LV4_v1's one pass (B1's _run, mkt, markets at the points its at() uses)
  C4 S06 S07 S10 S11   prod_C4_v1   C4's grids(BTC, the 24 h before each second, both streams, one read per batch of 24) and evals
  C5 S01 S02 S04 S07 S08 S09  prod_C5_v2  C1's rows at the points of every second (points_at), C5's compute and row
  C6 S01 to S06        prod_C6_v3   edition 1's BTC grid (C4.top on both streams, one read per batch of 24; G6, btc_rows)
  D2 S04 S05           prod_D2_v1   D2's _run at the 2,880 minute ends of D-1 and D and the seconds; market_at; market_rows (history
                                    = the minute ends after e - 24 h and before e, as its at(e))
  D3 S16 S17           prod_D3_v3   edition 1's _run at the minute ends of D-1 and D, the seconds and 60 s before; _assemble, z_rows
  D4 S12               prod_D4_v1   D4's _run at the seconds; _assemble
  E1 S07               prod_E1_v1   fill_LV4_v1's one pass (E1's _run and market_rows at the seconds)
  E3 S02 S03           prod_E3_v1   E3's _run at the seconds; market_row
  Y3 S05               prod_Y3_v3   Y3's own row of each engine fire (fire_value at the fire's t, keyed by the fid; one row per fire)
check: the producer's own plain at(e) (a new call, nothing shared) on the first and the last engine fire second of the day (n of them),
row for row on the settings filled. The fire lists only through prod_reader_fire_list_v1.py (engine: mode EXHAUSTION, trigger_type CUSUM,
CUSUM_W30, CUSUM_W40, not bad, not repeated, the fire second the whole second of t; positions: both files there, not bad, the identity
second, known at the first card). The packs: VOLAT_PACKS is a folder of links to the packs already built (read only) where a missing pack
is built by its reader (link_packs). No clock in a value; files opened 'x'.
  python3 fill_LV5_v1.py fill <P,P,...> <workers> <D,D,...> <out> <flpacks> <check n>
  python3 fill_LV5_v1.py links <farm> <D,D,...> <root,root,...>
  python3 fill_LV5_v1.py compare <P> <old fill folder> <new fill folder> <D,D,...>   (the engine seconds of the old against the new)
Guarded by __main__ (the Mac spawns its workers)."""
import inspect
import gzip, hashlib, os, pickle, sys, time, datetime
US = 1_000_000
MIN = 60 * US
DAY = 86_400 * US
TT = ('CUSUM', 'CUSUM_W30', 'CUSUM_W40')
STREAM = {'CUSUM': 'base', 'CUSUM_W30': 'w30', 'CUSUM_W40': 'w40'}
OUT = {'A2': ('S01', 'S02'), 'A4': ('S06',), 'B1': ('S12', 'S13', 'S14', 'S15', 'S16', 'S17'), 'C4': ('S06', 'S07', 'S10', 'S11'),
       'C5': ('S01', 'S02', 'S04', 'S07', 'S08', 'S09'), 'C6': ('S01', 'S02', 'S03', 'S04', 'S05', 'S06'), 'D2': ('S04', 'S05'),
       'D3': ('S16', 'S17'), 'D4': ('S12',), 'E1': ('S07',), 'E3': ('S02', 'S03'), 'Y3': ('S05',)}
class _Mod(dict):
    """MOD[P]: the module name of P's newest passed edition, resolved by edition_loader_v1 (sha16 checked) on first use"""
    def __missing__(self, P):
        import edition_loader_v1 as EL
        self[P] = os.path.splitext(os.path.basename(EL.path(P)))[0]
        return self[P]


MOD = _Mod()


def LOAD(P):
    import edition_loader_v1 as EL
    return EL.load(P)
PER_FIRE = ('Y3',)
CODE = os.environ.get('LV5_CODE') or '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code'
if CODE not in sys.path:
    sys.path.insert(0, CODE)


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def d0_of(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def link_packs(farm, days, roots):
    """links in farm/<reader>/<symbol>/ to every pack of the days already built under the roots (the first root that has it wins);
    nothing is copied or written outside the farm; a pack not there is built in the farm by its reader"""
    n = 0
    for root in roots:
        if not os.path.isdir(root):
            continue
        for rd in sorted(os.listdir(root)):
            rp = os.path.join(root, rd)
            if not os.path.isdir(rp) or rd in ('DONE', 'fire_list_v1'):
                continue
            for sym in sorted(os.listdir(rp)):
                sp = os.path.join(rp, sym)
                if not os.path.isdir(sp):
                    continue
                for f in os.listdir(sp):
                    if f.endswith('.npz') and f[:8] in days and '.tmp' not in f:
                        dst = os.path.join(farm, rd, sym, f)
                        if not os.path.lexists(dst):
                            os.makedirs(os.path.dirname(dst), exist_ok=True); os.symlink(os.path.join(sp, f), dst); n += 1
    return n


def engine_fires(d, flpacks, for_root=None):
    """[(sec_us, coin, stream, t_us, fid)] of the engine CUSUM EXHAUSTION rows of day d (not bad, not repeated), or None: no file of d"""
    import prod_reader_fire_list_v1 as FL
    R = FL.FireListReader(for_root=for_root, packs=flpacks); pk = R.pack('engine', d)
    if not pk['meta']['has']:
        return None
    mo, tt, co = pk['meta']['modes'], pk['meta']['trigger_types'], pk['meta']['coins']; out = []
    for i in range(len(pk['t'])):
        if pk['bad'][i] or pk['dup'][i] or mo[int(pk['mode'][i])] != 'EXHAUSTION' or tt[int(pk['trigger_type'][i])] not in TT:
            continue
        t = int(pk['t'][i]); out.append((t - t % US, co[int(pk['coin'][i])], STREAM[tt[int(pk['trigger_type'][i])]], t, str(pk['fid'][i])))
    return out


def positions(d, flpacks, for_root=None):
    """[(identity second us, coin, known_at us)] of the booked positions of day d (both files there, not bad), or None"""
    import prod_reader_fire_list_v1 as FL
    R = FL.FireListReader(for_root=for_root, packs=flpacks); pk = R.pack('positions', d)
    if not pk['meta']['complete']:
        return None
    coins = pk['meta']['coins']; pos = pk['pos']; arr = pk['arr']; first = {}
    for i in range(len(pos)):
        j = int(pos[i])
        if j >= 0 and arr[i] >= 0:
            first[j] = min(first.get(j, int(arr[i])), int(arr[i]))
    return [(int(pk['p_sec'][j]) * US, coins[int(pk['p_coin'][j])], first.get(j, -1)) for j in range(len(pk['p_sec'])) if not pk['p_bad'][j]]


def producer_files(P):
    if P == 'A2':
        A2 = LOAD('A2'); A = A2.A1
        fs = [A2.__file__] + list(A.PRODUCER)
    else:
        m = LOAD(P); fs = list(m.PRODUCER)
        if os.path.abspath(m.__file__) not in [os.path.abspath(x) for x in fs]:
            fs = [m.__file__] + fs
    return [(os.path.basename(f), sha16(f)) for f in fs]


PACK_DIRS = {'prod_reader_trades_v1.py': 'trades_v1'}                                     # v5: the stream with a packs root of its own (the outage fill)


def packs_root(farm, sub):
    """the folder (or folders, joined by +) the farm's <sub> links name, by the target of every .npz link of farm/<sub> (one link followed)"""
    roots = set()
    for root, dirs, files in os.walk(os.path.join(farm, sub)):
        for f in files:
            if f.endswith('.npz'):
                p = os.path.join(root, f)
                q = os.path.join(os.path.dirname(p), os.readlink(p)) if os.path.islink(p) else p   # v7: the folder the farm's link names
                parts = os.path.normpath(q).split(os.sep)
                i = len(parts) - 1 - parts[::-1].index(sub)
                roots.add(os.path.basename(os.sep.join(parts[:i])))
    return '+'.join(sorted(roots)) or None


def packs_lines(P, farm):
    """v5: [('packs:<sub>', <root name>)] for each stream of PACK_DIRS the producer reads whose packs are not packs_l0b's"""
    out = []
    if not farm:
        return out
    for n, h in producer_files(P):
        sub = PACK_DIRS.get(n)
        r = packs_root(farm, sub) if sub else None
        if r and r != 'packs_l0b':
            out.append(('packs:' + sub, r))
    return out


def key_lines(P, farm=None):
    return producer_files(P) + packs_lines(P, farm)


def key_of(P, farm=None):
    return hashlib.sha256(';'.join('%s@%s' % x for x in key_lines(P, farm)).encode()).hexdigest()[:16]


def chunks(xs, n):
    return [xs[i:i + n] for i in range(0, len(xs), n)]


def at_many_A2(d, secs, ctx):
    """fill_LV4_v1.at_many_A2 with the workers named: A1's own _run over the roster at the seconds (and the minute ends an A1 minute-end
    setting reads), A1's coin_row, A2's count() and count_row() per second"""
    A2 = LOAD('A2'); A1 = A2.A1
    d0 = A1.RD.day_start_us(d); mr = {e: e - (e - d0) % MIN for e in secs}
    fs = {s['setting']: s['window_ends_at'] for s in A1.COIN_SET}
    ro = A1.roster(d, A1.PT.FOR); rows = {'S01': {}, 'S02': {}}
    if ro is None:
        for e in secs:
            nr = A2.no_roster(e, mr[e], True)
            rows['S01'][e], rows['S02'][e] = nr['S01'], nr['S02']                              # A2 rule 8: no roster
        return rows, A2.manifest(set(), None)
    points = sorted(set(secs) | set(mr.values())); k = {P: i for i, P in enumerate(points)}
    got, files = A1._run(d, points, ro, None, ctx['rv6'], ctx['workers'], None)
    ctx['kept_run'] = ('A1', d, ro, list(points), got, files, {}, (None, ctx['rv6'], None))     # v11: the check's A1.at reads these states              # ONE PASS: every roster coin at every point
    for e in secs:
        for sid, a in (('S01', 'S03'), ('S02', 'S04')):
            P = e if fs[a] == 'fire second' else mr[e]                                       # as A1's at(e) reads the setting
            per = [A1.coin_row(c, P, o[a][k[P]]) for c, o, f in got]                          # the roster in its order
            rows[sid][e] = A2.count_row(e, A2.count(per))                                     # A2 rules 3 to 9 (its own functions)
    return rows, A2.manifest({'%s@%s' % (os.path.basename(p), h) for p, h in files.items()}, ro)


def at_many_A4(d, secs, ctx):
    """A4's day() on A1's days D-1 and D (a1_days, A1's own day()); S06 is a minute-end setting: at(e) gives the row of the last full
    minute (A4 rule 13: ser.value at the minute index of m_r), the row of day() at that minute end"""
    M = LOAD('A4')
    keep_days(M.A1)                                                                            # v11: A1's D-1 from the disk cache, D written to it
    a1 = M.a1_days(d, None, ctx['rv6'], M.PT.FOR, ctx['workers'], None)
    ctx['a1_A4'] = a1                                                                          # v4: the check's at(e) reads the same A1 days
    out, man = M.day(d, a1=a1); d0 = d0_of(d)
    by = {r[1]: r for r in out['S06']}
    return {'S06': {e: by[e - (e - d0) % MIN] for e in secs}}, man


def at_many_B1(d, secs, ctx):
    """fill_LV4_v1.at_many_B1 with the workers named: B1's own _run, mkt and markets at the points its at() uses"""
    M = LOAD('B1')
    d0 = M.RD.day_start_us(d); mr = {e: e - (e - d0) % MIN for e in secs}
    points = sorted(set(secs) | set(mr.values()))
    hist = sorted({x - j * MIN for e in secs for x in (mr[e], e) for j in range(1, 120)} - set(points))
    ro = M.roster(d, M.PT.FOR); got, files = M._run(d, points, hist, ro, None, ctx['root'], ctx['workers'], None)
    if ro is None:
        return {s: {e: ('MARKET', e, None, e, False, 'NO_ROSTER', '') for e in secs} for s in OUT['B1']}, M.manifest(ro, files)
    rows = {s: {} for s in OUT['B1']}; k = {P: i for i, P in enumerate(points)}
    s12 = {P: M.mkt(P, 'S12', [(c, o['B'][k[P]]['S08']) for c, o, f in got]) for P in points}
    for P in hist:
        s12[P] = M.mkt(P, 'S12', [(c, o['H'][P]) for c, o, f in got])
    for e in secs:
        rm, re_ = M.markets(mr[e], k[mr[e]], got, s12), M.markets(e, k[e], got, s12)
        for s in OUT['B1']:
            rows[s][e] = rm[s] if s in M.MINUTE_END else re_[s]
    return rows, M.manifest(ro, files)


def _btc_sym(M, d):
    ro = M.roster(d, M.PT.FOR); coins = dict(ro[2]) if ro else {}
    return coins.get('BTC', 'BTCUSDT')


def at_many_C4(d, secs, ctx):
    """C4's at(e) for BTC's four settings (each a fire-second setting): the grid of the 86,401 whole seconds ending at e on both streams
    (grids: one top() read for a batch of 24 seconds) and evals at sample DS (C4 rule 14)"""
    import numpy as np
    M = LOAD('C4')
    sym = _btc_sym(M, d); rows = {s: {} for s in OUT['C4']}; files = {}
    for ch in chunks(list(secs), 24):
        tl = [e - M.DAY + M.US * np.arange(M.DS + 1, dtype=np.int64) for e in ch]
        G, src = M.grids('BTC', sym, d, tl, M.PT.STORE, M.PT.PACKS, None, None); files.update(src)
        for k, e in enumerate(ch):
            for sid in OUT['C4']:
                rows[sid][e] = M.evals(G['bt'][k], G['q'][k], M.DS, sid, 'BTC', e)[sid]       # C4 rule 14: the window ending at e
        del G
    return rows, M.manifest(M.roster(d, M.PT.FOR), files)[0]


def at_many_C5(d, secs, ctx):
    """C5's at(e): C1's rows at the points of every second (points_at: m_r, e and 30 min before each), compute and row at e (a
    fire-second setting) or at m_r (a minute-end setting: S09)"""
    M = LOAD('C5')
    d0 = M.C1.day_start(d); pts = set()
    for e in secs:
        pts |= set(M.points_at(e)[1])
    c1rows, man = M.c1_points(sorted(pts), d, None, None, M.PT.FOR, ctx['workers'], None)
    ctx['c1_C5'] = (c1rows, man)                                                               # v10: the check's at(e) reads these C1 rows (its c1 argument)
    X = M.C1Rows(c1rows); ro = M.roster_coins(d, M.PT.FOR); rows = {s: {} for s in OUT['C5']}
    for s in M.SET:
        sid = s['setting']
        if sid not in OUT['C5']:
            continue
        fire = s['window_ends_at'] == 'fire second'
        for e in secs:
            P = e if fire else e - (e - d0) % MIN                                              # C5 rule 17: fire second or last minute
            rows[sid][e] = M.row(P, M.compute(s, ro, X, 'B', P))
    return rows, man


def at_many_C6(d, secs, ctx):
    """C6's S01 to S06 (edition 1's, carried by editions 2 and 3 unchanged): BTC's grid of the 86,401 whole seconds ending at e on both
    streams (C4.top, v8: one read per stream over every second the fires' windows hold; G6 on each fire's slice) and btc_rows at sample DS"""
    import numpy as np
    M3 = LOAD('C6')
    V1 = M3.V1; C4 = V1.C4; d0 = d0_of(d); rows = {s: {} for s in OUT['C6']}; files = {}
    secs = sorted(secs)
    if secs:
        lo = secs[0] - C4.DAY
        allt = lo + C4.US * np.arange((secs[-1] - lo) // C4.US + 1, dtype=np.int64)              # v8: each whole second once
        T = {}
        for key in ('bt', 'q'):
            T[key] = C4.top(key, 'BTC', 'BTCUSDT', d, allt, V1.PT.STORE, V1.PT.PACKS, None, None); files.update(T[key]['sources'])
        for e in secs:
            a = (e - C4.DAY - lo) // C4.US; sl = slice(a, a + C4.DS + 1); tk = allt[sl]; G = {}
            for key in ('bt', 'q'):
                Tk = T[key]
                Tp = dict(Tk, fday=Tk['fday'][sl], t=Tk['t'][sl], arr=Tk['arr'][sl], num=Tk['num'][sl], known=Tk['known'][sl])
                G[key] = V1.G6(Tp, tk, d0, len(tk) - 1)
            br = V1.btc_rows(G['bt'], G['q'], C4.DS, e)
            for sid in OUT['C6']:
                rows[sid][e] = br[sid]
            del G
    return rows, C4.manifest(C4.roster(d, V1.PT.FOR), files)[0]


def c6_btc_at(V1, e_us):
    """v8: edition 1's at(e) for S01 to S06 only: the 'btc' job at() runs, with at()'s own day, seconds and roots (rows at sample DS)"""
    import numpy as np
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    taus = e_us - V1.DAY + V1.US * np.arange(V1.DS + 1, dtype=np.int64)
    name, out, src = V1._job(('btc', D, taus, [V1.DS], V1.PT.STORE, V1.PT.PACKS, None, None))
    return {k: v[0] for k, v in out.items()}


def _no_roster(sids, secs):
    return {s: {e: ('MARKET', e, None, e, False, 'NO_ROSTER', '') for e in secs} for s in sids}


def at_many_D2(d, secs, ctx):
    """D2's at(e) for S04 and S05 (fire-second settings): _run at the 2,880 minute ends of D-1 and D and the seconds (D2's own point
    function, coin_tops), market_at at every moment, market_rows with the MINUTE ENDS as the history (D2 rule 12: the minute ends after
    e - 24 h and before e, as at(e) reads them; another fire second is never history), never through _assemble"""
    M = LOAD('D2')
    d0 = M.BT.d0_us(d); ends = [d0 - M.DAY + k * M.MIN for k in range(2880)]
    ro = M.roster(d, M.PT.FOR)
    if ro is None:
        return _no_roster(('S04', 'S05'), secs), M.manifest(None, {})                           # D2 rule 15: no roster
    moments = sorted(set(ends) | set(secs)); k = {u: i for i, u in enumerate(moments)}
    got, files = M._run(d, moments, ro, None, None, ctx['workers'], None)
    ctx['kept_run'] = ('D2', d, ro, list(moments), got, files, {}, (None, None, None))                                     # v9: the check's at(e) reads these states
    series = {u: M.market_at([(c, o['bt'][k[u]]) for c, o, f in got]) for u in moments}         # D2 rule 11 (the book_ticker stream)
    mr = M.market_rows(ends, list(secs), series)
    return {'S04': dict(zip(secs, mr['S04'])), 'S05': dict(zip(secs, mr['S05']))}, M.manifest(ro, files)


def at_many_D3(d, secs, ctx):
    """D3's at(e) for S16 and S17 (editions 2 and 3 carry edition 1's day(), at() and rules unchanged): edition 1's _run at the 2,880
    minute ends of D-1 and D, the seconds and 60 s before each (the moments at(e) reads), then _assemble(minute ends, seconds)"""
    M = LOAD('D3')
    V1 = M.V1; d0 = V1.BK.d0_us(d); ends = [d0 - V1.DAY + k * V1.MIN for k in range(2880)]
    ro = V1.roster(d, V1.PT.FOR)
    if ro is None:
        return _no_roster(('S16', 'S17'), secs), V1.manifest(None, {})                         # D3 rule 17: no roster
    moments = sorted(set(ends) | set(secs) | {e - 60 * V1.US for e in secs})
    got, files = V1._run(d, moments, ro, None, None, ctx['workers'], None)
    ctx['kept_run'] = ('D3', d, ro, list(moments), got, files, {}, (None, None, None))                                     # v9: the check's at(e) reads these states
    full = V1._assemble(got, ro, ends, list(secs), coin='__none__')
    return {s: dict(zip(secs, full[s])) for s in ('S16', 'S17')}, V1.manifest(ro, files)


def at_many_D4(d, secs, ctx):
    """D4's at(e) for S12 (a fire-second setting): _run at the seconds (Flows.ev, the 30 s window ending at e), _assemble"""
    M = LOAD('D4')
    ro = M.roster(d, M.PT.FOR)
    if ro is None:
        return _no_roster(('S12',), secs), M.manifest(None, {})                                # D4 rule 15: no roster
    kw = {'mode': 'at'} if 'mode' in inspect.signature(M._run).parameters else {}          # v3: D4 v2 (clock edition) reads every fire second as its at() does (rule 14)
    got, files = M._run(d, list(secs), ro, None, None, ctx['workers'], None, **kw)
    ctx['kept_run'] = ('D4', d, ro, list(secs), got, files, dict(kw), (None, None, None))                            # v10: the check's at(e) reads these states
    full = M._assemble(got, ro, list(secs), coin='__none__')
    return {'S12': dict(zip(secs, full['S12']))}, M.manifest(ro, files)


def at_many_E1(d, secs, ctx):
    """fill_LV4_v1.at_many_E1 with the workers named: E1's own _run and market_rows at the fire seconds"""
    M = LOAD('E1'); MR = getattr(M, 'market_rows', None) or M.V1.market_rows; MF = getattr(M, 'manifest', None) or M.V1.manifest
    rd, G, Hs, files = M._run(d, list(secs), None, None, ctx['root'], M.PT.FOR, ctx['workers'], None)
    rows = {'S07': {e: ('MARKET', e, None, e, False, 'NO_ROSTER', '') if rd is None else MR(rd, G, Hs, k, e)['S07']
                    for k, e in enumerate(secs)}}
    return rows, MF(files)[0]


def at_many_E3(d, secs, ctx):
    """E3's at(e) for S02 and S03 (the speeds at the fire second): _run at the seconds, market_row per second"""
    M = LOAD('E3')
    ro, got, files = M._run(d, list(secs), None, ctx['root'], M.PT.FOR, ctx['workers'], None); rows = {}
    for sid in ('S02', 'S03'):
        rows[sid] = {e: (M.market_row(e, [(c, sp[sid][k]) for c, rr, sp, f in got])[0] if ro else
                         ('MARKET', e, None, e, False, 'NO_ROSTER', '')) for k, e in enumerate(secs)}  # E3 rule 13: no roster
    return rows, M.manifest(files)[0]


def at_many_Y3(d, fires, ctx):
    """Y3's own row of each engine fire (the JUDGE's ruling (a), 5 Oct 2026: Y3's day() row of the fire, matched by its fid; one row
    per fire, as_of its t): {'S05': {fid: row}}"""
    M = LOAD('Y3')
    out, man = M.day(d, packs=ctx['flpacks']); by = {r[0]: r for r in out['S05']}
    return {'S05': {f[4]: by[f[4]] for f in fires if f[4] in by}}, man


FN = {'A2': at_many_A2, 'A4': at_many_A4, 'B1': at_many_B1, 'C4': at_many_C4, 'C5': at_many_C5, 'C6': at_many_C6, 'D2': at_many_D2,
      'D3': at_many_D3, 'D4': at_many_D4, 'E1': at_many_E1, 'E3': at_many_E3}


A1DAY = os.environ.get('LV5_A1DAY') or '${DATA_DRIVE}/judge_scratch/work_LV5/a1day'           # v11: A1's days on disk, once per day


def real_root(pk):
    """v12: the folder (or folders, joined by +) the packs under pk really live in, by the real path of every .npz under it"""
    sub = os.path.basename(os.path.normpath(pk)); roots = set()
    for root, dirs, files in os.walk(pk):
        for f in files:
            if f.endswith('.npz'):
                parts = os.path.realpath(os.path.join(root, f)).split(os.sep)
                i = len(parts) - 1 - parts[::-1].index(sub) if sub in parts else len(parts) - 1
                roots.add(os.path.basename(os.sep.join(parts[:i])))
    return '+'.join(sorted(roots)) or None


def a1_day_id(A1, D, k):
    """v11: the id of A1's day() of D with these arguments: A1's files, the day, the roster file and its sha16, the packs root of the
    liquidations packs it reads, the store and expected (the workers change no row); None when the call is not the plain form"""
    ro = A1.roster(D, k.get('forensics', A1.PT.FOR)); pk = k.get('packs')
    root = (real_root(pk) or 'none') if pk else 'default'
    lines = ['%s@%s' % x for x in producer_files('A1')] + ['day@%s' % D, 'roster@%s' % ('%s@%s' % (os.path.basename(ro[0]), ro[1]) if ro else 'none'),
                                                          'packs@%s' % root, 'store@%r' % (k.get('store'),), 'expected@%r' % (k.get('expected'),)]
    return hashlib.sha256(';'.join(lines).encode()).hexdigest()[:16], lines


def keep_days(A1):
    """v6: A1's day() kept in this process by its arguments; v11: and on disk once per day (A1DAY/<id>/<D>.pkl.gz, written once)"""
    if getattr(A1.day, 'kept_by_fill', False):
        return
    first, kept = A1.day, {}

    def day(*a, **k):
        key = repr((a, sorted(k.items())))
        if key in kept:
            return kept[key]
        if len(a) == 1 and set(k) <= {'store', 'packs', 'forensics', 'workers', 'expected'}:
            cid, lines = a1_day_id(A1, a[0], k); p = os.path.join(A1DAY, cid, '%s.pkl.gz' % a[0])
            if os.path.exists(p):
                kept[key] = load(p)
            else:
                kept[key] = first(*a, **k)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                kf = os.path.join(os.path.dirname(p), 'KEY.txt')
                if not os.path.exists(kf):
                    try:
                        with open(kf, 'x') as f:
                            f.write(''.join(l + '\n' for l in lines))
                    except FileExistsError:
                        pass
                part = '%s.part%d' % (p, os.getpid())
                with open(part, 'xb') as fh:
                    with gzip.GzipFile(fileobj=fh, mode='wb', compresslevel=1, mtime=0) as g:
                        pickle.dump(kept[key], g, protocol=4)
                if not os.path.exists(p):
                    os.rename(part, p)                                                         # once per day; a twin made at the same moment holds the same rows
        else:
            kept[key] = first(*a, **k)
        return kept[key]
    day.kept_by_fill = True
    A1.day = day


def keep_run(mod, kept):
    """v9, v10: mod._run answered from the fill's own _run result of its current day when the day, the roster, the roots and the mode
    are the fill's and every moment asked is among the fill's moments (each coin's state restricted to those moments, in the order
    asked); else mod's own _run"""
    first = getattr(mod._run, 'first_run', mod._run)
    P, kd, kro, kmom, kgot, kfiles, kkw, kroots = kept; pos = {u: i for i, u in enumerate(kmom)}

    def _run(D, moments, ro, store, packs, workers, expected, *rest, **kw):
        if not any(x is not None for x in rest) and D == kd and ro == kro and (store, packs, expected) == kroots and kw == kkw and all(u in pos for u in moments):
            if P in ('D2', 'D4', 'A1'):
                got = [(c, {k: [o[k][pos[u]] for u in moments] for k in o}, f) for c, o, f in kgot]
            else:
                got = [(c, {u: book[u] for u in moments}, {u: quote[u] for u in moments}, src) for c, book, quote, src in kgot]
            return got, dict(kfiles)
        return first(D, moments, ro, store, packs, workers, expected, *rest, **kw)
    _run.first_run = first
    mod._run = _run


def plain_at(P, e, ctx):
    """the producer's own plain at(e) (a new call, nothing shared with the fill); C6: edition 1's at(e), whose S01 to S06 editions 2
    and 3 return unchanged (V2.at replaces S07 only, V3.at adds S09 to S12 only)"""
    import importlib
    if P == 'C6':
        M3 = LOAD('C6')
        return c6_btc_at(M3.V1, e)                                                             # v8: the job of at() that S01 to S06 come from
    M = LOAD(P); patched = []                                                                  # v15: every _run keep_run replaces, restored after the check
    if P in ('D2', 'D3', 'D4') and ctx.get('kept_run') and ctx['kept_run'][0] == P:
        tm = M.V1 if P == 'D3' else M; patched.append((tm, getattr(tm._run, 'first_run', tm._run))); keep_run(tm, ctx['kept_run'])
    if P == 'A2' and ctx.get('kept_run') and ctx['kept_run'][0] == 'A1':
        patched.append((M.A1, getattr(M.A1._run, 'first_run', M.A1._run))); keep_run(M.A1, ctx['kept_run'])                                                        # v11: A1.at's states from the fill's own A1._run                                    # v9, v10: the fill's own states, not a new _run
    if P == 'A2':
        keep_days(M.A1)                                                                        # v6: A1's days once for the 3 checks
    kw = {'A2': dict(packs=ctx['rv6']), 'A4': dict(packs=ctx['rv6'], workers=ctx['workers']), 'B1': dict(packs=ctx['root']),
          'C4': {}, 'C5': dict(workers=ctx['workers']), 'D2': dict(workers=ctx['workers']), 'D3': dict(workers=ctx['workers']),
          'D4': dict(workers=ctx['workers']), 'E1': dict(packs=ctx['root']), 'E3': dict(packs=ctx['root'], workers=ctx['workers'])}[P]
    if P == 'C5' and ctx.get('c1_C5') is not None:
        kw = dict(kw, c1=ctx['c1_C5'])                                                         # v10: C5's at(e) on the fill's C1 rows (its own c1 argument)
    if P == 'A4' and ctx.get('a1_A4') is not None:
        kw = dict(kw, a1=ctx['a1_A4'])                                                         # v4: A4's at(e) on the fill's A1 days (its own a1 argument)
    try:
        return M.at(e, **kw)[0]
    finally:
        for tm, first in patched:
            tm._run = first                                                                    # v15: the next day's fill calls the producer's own _run (CLK 9262)


def sample(xs, n):
    if len(xs) <= n:
        return list(xs)
    return [xs[i] for i in sorted({round(j * (len(xs) - 1) / (n - 1)) for j in range(n)})] if n > 1 else [xs[0]]


def check(P, d, fires, rows, ctx, n):
    """[(second or fid, equal)] for n engine fires spread over the day (the first and the last among them)"""
    if n <= 0 or not fires:
        return []
    if P == 'Y3':
        M = LOAD('Y3')
        rd, L = M.lists(d, M.PT.FOR, ctx['flpacks'], None); R = L['E']; ix = {R.fid[i]: i for i in range(len(R.fid))}; out = []
        for f in sample(fires, n):
            i = ix.get(f[4]); r = rows['S05'].get(f[4])
            if i is None or r is None:
                out.append((f[4], False)); continue
            g = M.at(R.ft[i], R.fc[i], 'up' if R.fs[i] > 0 else 'down', packs=ctx['flpacks'])[0]['S05']
            out.append((f[4], M.fid_row(g, f[4])[1:] == r[1:]))                                 # v14: the same row but its key, with day()'s rule 24 flag 'fid=<fid>' (prod_Y3_v4 fid_row) added to at()'s row
        return out
    out = []
    for e in sample(sorted({f[0] for f in fires}), n):
        g = plain_at(P, e, ctx)
        out.append((e, all(g.get(s) == rows[s][e] for s in OUT[P])))
    return out


def one(job):
    P, d, flpacks, farm, outdir, nchk, inner = job
    t0 = time.time(); p = os.path.join(outdir, '%s.pkl.gz' % d)
    if os.path.exists(p):
        return (P, d, 'EXISTS', 0, 0.0, None)
    try:
        ctx = dict(workers=inner, rv6=os.path.join(farm, 'reader_v6'), root=farm, flpacks=flpacks)
        fires = engine_fires(d, flpacks); pos = positions(d, flpacks)
        if fires is None:
            got = dict(day=d, list='engine_exh', secs=None, fires=None, positions=pos, rows={}, manifest='', producer=P, edition=MOD[P],
                       check=None, missing=None)
        else:
            secs = sorted({f[0] for f in fires} | ({x[0] for x in pos} if pos and P not in PER_FIRE else set()))
            if P in PER_FIRE:
                rows, man = at_many_Y3(d, fires, ctx)
                missing = [f[4] for f in fires if f[4] not in rows['S05']]
            else:
                rows, man = FN[P](d, secs, ctx) if secs else ({s: {} for s in OUT[P]}, '')
                missing = [e for e in secs if any(e not in rows[s] for s in OUT[P])]
            chk = check(P, d, fires, rows, ctx, nchk)
            got = dict(day=d, list='engine_exh', secs=secs, fires=fires, positions=pos, rows=rows, manifest=man, producer=P,
                       edition=MOD[P], check=chk, missing=missing)
        with gzip.open(p, 'xb', compresslevel=1) as f:
            pickle.dump(got, f, protocol=4)
        return (P, d, 'OK', len(got['secs']) if got['secs'] is not None else -1, round(time.time() - t0, 1), got['check'],
                None if got['missing'] is None else len(got['missing']))
    except Exception:
        import traceback
        return (P, d, 'ERR ' + traceback.format_exc()[-900:], 0, round(time.time() - t0, 1), None)


def load(p):
    with gzip.open(p, 'rb') as f:
        return pickle.load(f)


def compare(P, old, new, days):
    """the engine fire seconds of the old fill (fill_LV4_v1) against the new, row for row"""
    bad = 0; tot = 0
    for d in days:
        a, b = load(os.path.join(old, '%s.pkl.gz' % d)), load(os.path.join(new, '%s.pkl.gz' % d))
        eng = a['secs']
        if eng is None or b['secs'] is None:
            print('COMPARE %s %s: no engine file (old %s, new %s)' % (P, d, eng is None, b['secs'] is None)); bad += (eng is None) != (b['secs'] is None); continue
        diff = [(s, e, a['rows'][s][e], b['rows'][s].get(e)) for s in OUT[P] for e in eng if a['rows'][s][e] != b['rows'][s].get(e)]
        tot += len(eng) * len(OUT[P]); bad += len(diff)
        print('COMPARE %s %s: %d engine seconds, %d differ%s' % (P, d, len(eng), len(diff), (' first ' + repr(diff[:2])) if diff else ''), flush=True)
    print('COMPARE %s: %d days, %d rows: %s' % (P, len(days), tot, 'EQUAL' if bad == 0 else 'DIFFERENT (%d)' % bad), flush=True)
    return bad


if __name__ == '__main__':
    if sys.argv[1] == 'compare':
        sys.exit(1 if compare(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5].split(',')) else 0)
    if sys.argv[1] == 'links':
        print('LINKS', link_packs(sys.argv[2], set(sys.argv[3].split(',')), sys.argv[4].split(',')), flush=True); sys.exit(0)
    from multiprocessing import Pool
    Ps, nw, days, out, flpacks, farm, nchk = sys.argv[2].split(','), int(sys.argv[3]), sys.argv[4].split(','), sys.argv[5], sys.argv[6], sys.argv[7], int(sys.argv[8])
    inner = int(sys.argv[9]) if len(sys.argv) > 9 else 1
    inner = 1 if nw > 1 else inner                                                              # a pool worker has no children
    jobs = []
    for P in Ps:
        key = key_of(P, farm); outdir = os.path.join(out, '%s_%s' % (P, key)); os.makedirs(outdir, exist_ok=True)
        kf = os.path.join(outdir, 'KEY.txt')
        if not os.path.exists(kf):
            with open(kf, 'x') as f:
                f.write(''.join('%s@%s\n' % x for x in key_lines(P, farm)))
        print('FILL %s at_many key %s out %s' % (P, key, outdir), flush=True)
        jobs += [(P, d, flpacks, farm, outdir, nchk, inner) for d in days]
    print('FILL %d jobs (%d producers, %d days), %d workers, inner %d, check %d' % (len(jobs), len(Ps), len(days), nw, inner, nchk), flush=True)
    t0 = time.time(); bad = []
    if nw > 1:
        with Pool(min(nw, len(jobs))) as pool:
            for r in pool.imap_unordered(one, jobs, chunksize=1):
                print(r, flush=True)
                if r[2].startswith('ERR'):
                    bad.append(r)
    else:
        for j in jobs:
            r = one(j); print(r, flush=True)
            if r[2].startswith('ERR'):
                bad.append(r)
    print('FILL DONE in %.1f s: %d jobs, %d errors' % (time.time() - t0, len(jobs), len(bad)), flush=True)
    sys.exit(3 if bad else 0)
