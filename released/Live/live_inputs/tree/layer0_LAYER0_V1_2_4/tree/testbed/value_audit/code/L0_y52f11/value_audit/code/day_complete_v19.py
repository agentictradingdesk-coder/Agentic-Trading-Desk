#!/usr/bin/env python3
"""day_complete_v19.py (HCK2 for the JUDGE, 6 Oct 2026, board item 2c2 of PLAN_v58; PAPER F258) = code/day_complete_v18.py
(e68a6b03e133aedb) with the JUDGE's rulings of v18's open points (10:2xZ; registers/CARD_DAY_COMPLETE_V5.md c164b185a5f2b703 part 7):
 O1 A  the look-ahead module is code/lah_lookahead_v2.py (4e9db102c2a5130c; WRD7: --root, --days, THE BOOK CHECK), used as v18 used
       edition 1 (its root and days set on it, nothing edited) and checked by its sha16. Its BOOK check is set on each day of PART W as
       v2's main sets it: cx.bk = book_keeps(D), cx.model = book_model(folder) (the reads of the WORDS edition that wrote the part:
       'path' up to prod_WORDS_v6, 'top' from prod_WORDS_v7, CARD_WORDS_V8 rule 33). PART W runs on any pair whose WORDS keeps exist
       (work_WRD/keeps: FS_<d> of D-8 to D and c1f/C1F_<D> of each day), whatever the WORDS edition; else it is NOT RUN and the day's
       LOOKAHEAD is WAIT. v18's L4 (a WORDS part of prod_WORDS_v6: its BOOK families' known look-ahead, a FAULT by edition) is dropped:
       the BOOK rows are measured, a BOOK row known before its newest input is an L3 FAULT like every other WORDS row, and L4 is the
       BOOK check's NOTE (its reads, its rows and counts).
 O2 A  COVERAGE, STAMPS, STREAMS, LOOKAHEAD, IDENTITY and MIDNIGHT block a seal at any FAULT; DAY TO DAY faults go to the review and
       never block. The registers keep every check's own verdict as v18 writes it; the board lines (--board) read 'XDAY FINAL DAY TO
       DAY REVIEW' in place of FAIL, and an eighth line 'XDAY FINAL SEAL PASS|FAIL|WAIT' gives the verdict of the six blocking checks
       on both days of the pair (FAIL at any FAIL, else WAIT at any WAIT, else PASS). The lines are printed too.
 O3 A  (h) judges a copy and a HEALTH count through their source, as W judges a window sum through its base, when the identity holds:
       S_COPY  a TRUTH_COPIES copy S20 to S55 (CARD_TRUTH_COPIES_V7 line 48, rules 7, 8: COIN_C2 S01 to S14, COIN_C3 S01 to S22; a
               variant only when its day figures equal its base's on both days, else the rules of v18): when IDENTITY I6 checked the
               copy equal to its source on both days, a NOTE when the source holds no DAY TO DAY FAULT on any coin the copy read, a
               FAULT when it does; a FAULT when I6 broke or did not check it on a day.
       S_COUNT a HEALTH count <P>.<S>.<count> or <P>.<S>.empty.<reason> (CARD_HEALTH_V5 rules 2, 5, 6, 7): counted again on its input
               P S of the coin on both days (d2d_rows_v1.scan, the counts D2D measured in HEALTH_INPUTS); when HEALTH's value equals
               that count on both days, a NOTE when the input on the coin holds no DAY TO DAY FAULT, a FAULT when it does; a FAULT
               when they differ or the input is not built for the coin.
 O4 A  nothing changes: the rates no outside check covers keep the history rule (Z).
USE (v18's arguments and options; the proof's are new):
  python3 day_complete_v19.py <F> <F2> --history DIR[,DIR] [--workers N] [--board HB] ...   (a pair: every check; a runner job)
  python3 day_complete_v19.py --plant --work W [--root R] <F> <F2>     (the proof's test root, as v18's, with v19's PLANTS)
  python3 day_complete_v19.py --prove --work W --v18reg DIR --v18full FILE   (the proof: W/real, W/clean, W/broken and W/old compared:
       every plant caught; the clean copy equal to the real days; W/old (v19 on the folders v18 judged) keeps every verdict of v18's
       registers but the BOOK rows (O1 A) and the copies and HEALTH counts judged through their source (O3 A))
Every other line is v18's, whose docstring follows as written.
day_complete_v18.py (HCK for the JUDGE, 6 Oct 2026, board item 2c of PLAN_v51 b9c8e485a66a1316; PAPER F258) = day_complete_v17.py
(a3477c2b73d96237), imported whole and checked by its sha16 (another file stops the run), with three checks added. Every verdict v17
gives stays, except the DAY TO DAY faults the ruled rules of (h) judge again, each row naming its rule and keeping v17's words.
(f) LOOKAHEAD, per day (OWNER_RULINGS_20261006_MORNING_V1.md eba975b8541b1a16 ruling 4: no value known before its newest input;
  registers/LOOKAHEAD_CENSUS_20260720_21_V1.md 50413aefa5dee1ce F2 line 117, O1 A line 121). LAH's census: work_LAH/lah_lookahead_v1.py
  (8b261e787f00ce06), used as a module and checked by its sha16; its PART C runs as one pool task per part and day, its PART W as one
  task on the pair.
  L1 a row known after its own moment (known_at after as_of) is a FAULT, except a TRUTH_PATH path point (S02 to S05) known at exactly
     e + W, the ruled exception (CARD_TRUTH_PATH_V3 rule 14; ruling 16), counted on a NOTE.
  L2 a row without known_at is a FAULT (its inputs cannot be compared with it).
  L3 WORDS joined to its inputs (LAH PART W: each row's numbers, or its rule text, looked up in the sealed rows of D and D+1 and the
     WORDS keeps): a row known before its newest input is a FAULT; a row the census cannot decide is counted on a NOTE (LAH decided
     1,200 and 1,228 such rows by hand on 20 and 21 Jul, census part 3.3); a census error is a FAULT. It runs on a pair whose WORDS
     parts are prod_WORDS_v6.py and whose WORDS keeps exist (lah_lookahead_v1 reads SETTINGS_WORDS_V6 and the keeps of work_WRD);
     else it is NOT RUN and the day's LOOKAHEAD is WAIT, until code/lah_lookahead_v2.py (WRD7: --root, --days, the BOOK check) lands.
  L4 WORDS BOOK: a WORDS part of prod_WORDS_v6.py (8f13667fee772831) holds the known look-ahead of its BOOK families (census part 3.2:
     an open fade valued from its TRUTH_PATH path, known up to 240 min after the fire; fix F1, WORDS edition 7, board item 1a): a
     FAULT, with LAH's measured rows of the day where they exist. Another edition: NOT RUN (the BOOK check is lah_lookahead_v2's).
  L5 fire rows known before their own as_of are counted on the part's NOTE (O1 A: a reader uses a value at T only when both as_of
     and known_at are at or before T).
  Verdict: FAIL with any FAULT; else WAIT with a NOT RUN; else PASS.
(g) IDENTITY, per day: the row identities D2D proved on 20 and 21 Jul (registers/DAY_TO_DAY_REVIEW_20260721_V1.md 0e8ea0ab577e7fd0
  section 1), through work_D2D/d2d_rows_v1.py (5db00e455a9f7de7), used as a module and checked by its sha16, one pool task per part:
  I1 A1 nested sums S01 <= S03 <= S05, S02 <= S04 <= S06, S10 <= S08, S11 <= S09, S05 = S08, S06 = S09 (SETTINGS_A1_V3);
  I2 A6 windows of 1, 2, 3, 5 percent nest (CARD_A6_V3 rule 10); I3 COIN_C1B dials 0.5, 1, 2, 3 nest (CARD_COIN_C1B_V3 rules 1 to 4);
  I4 A5 S01, S02, S08, S10 recomputed from A1 and B1 (SETTINGS_A5_V2; CARD_A5_V3 rules 3, 7); I5 COIN_C2 S01 = A1 S08
  (SETTINGS_COIN_C2_V1); I6 TRUTH_COPIES S20 to S33 = COIN_C2 S01 to S14, S34 to S55 = COIN_C3 S01 to S22 at the fire coin's minute
  end (CARD_TRUTH_COPIES_V7 line 48, rules 7, 8). A series with a value that breaks one is a FAULT with its counts and examples; a
  part not built is a NOTE. Verdict: FAIL with any FAULT, else PASS.
(h) DAY TO DAY by the ruled rules (the owner's YES to the 4 choices of DAY_TO_DAY_REVIEW_20260721_V1.md section 7, and the JUDGE's two
  worked examples with the owner). Each DAY TO DAY FAULT of v17 (rule D) is judged again by what the metric is: its card, and the
  purpose register registers/METRIC_CLOCK_FIFTHS_V2.tsv (f0d591017d6df718; its unit column):
  W  A WINDOW SUM (choice 3): A1 S01 to S07 are judged through their base on the same coin (S08 or S09: the newest
     DAY_COMPLETE_BASES_V<n>.tsv): a NOTE when the base holds no DAY TO DAY FAULT, a FAULT when it does.
  T  A TWO-VALUED OUTCOME (choice 4): a TRUTH_NET plan (its card's settings table: take +X, stop -Y) is judged by its shares of fires
     at +X and at -Y on each day, never its median: a FAULT when a share moves more than 10 times (the checker's line), else a NOTE.
     A plan v17 did not flag whose share moved more than 10 times is a FAULT row too.
  Z  A RATE NEAR 0 (the JUDGE's example E1 S09; unit 'rate' or 'funding rate'): judged by its change in points (the two days' medians
     or ranges less each other), never their ratio: a NOTE when EXTCHECK checked the setting on the coin equal at every settle on both
     days (the newest EXTERNAL_CHECK_<D>_V<n>.tsv), else a FAULT only when the change in points is larger than every earlier one of
     the series (no earlier one: today's rule).
  L  A LADDER AROUND THE PRICE (the JUDGE's example A6; CARD_A6_V3 rule 10 line 134: the windows of 1, 2, 3, 5 percent below and above
     p; rule 1 line 125: p the minute's last trade, C13 S01): a NOTE when the coin's price moved by its window's width or more (the
     change between the two days' medians, or either day's range, over its low), else the history rule H.
  H  THE HISTORY RULE (choice 2): every other move is a FAULT only when it is larger than every earlier move of the same series and the
     series never crossed 0 (a zero switch or a sign change of that quantity). The earlier moves are read from the checker's own
     day-to-day tables of the earlier pairs, named by --history (6 to 21 Jul: the 14 tables behind registers/DAY_TO_DAY_NORMS_20260706_
     20260721_V1.tsv 0e976f6cbf8744a4, work_D2D/P_*/); a series without history keeps today's rule (FAULT).
  The rows v17 explained (NOTE) and its EMPTY ALL DAY and CONSTANT ALL DAY faults (W aside) are kept as v17 wrote them.
USE (v17's arguments and options, plus):
  python3 day_complete_v18.py <F> <F2> --history DIR[,DIR] [--workers N] ...   (a pair: every check; a runner job)
  python3 day_complete_v18.py --plant --work W [--root R] <F> <F2>    (the proof's test root: W/root_c clean copies of the two final
       folders, W/root_b the same with the planted breaks of PLANTS; the by_coin folders are not copied: no check reads them)
  python3 day_complete_v18.py --prove --work W --v17reg DIR --v17full FILE   (the proof: W/real, W/clean and W/broken compared; every
       plant caught; the clean copy equal to the real days; every verdict of v17's registers kept)
"""
import sys, os, re, gzip, glob, hashlib, collections, time, datetime, importlib.util, shutil

US = 10 ** 6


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
CODE = HERE if os.path.isfile(os.path.join(HERE, 'day_complete_v17.py')) else _first(
    ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code',
     os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')))
SCR = _first(('${DATA_DRIVE}/judge_scratch', os.path.expanduser('~/mnt/WDBLACK/judge_scratch')))
V17_FILE, V17_SHA16 = os.path.join(CODE, 'day_complete_v17.py'), 'a3477c2b73d96237'
LAH_FILE, LAH_SHA16 = os.path.join(CODE, 'lah_lookahead_v2.py'), '4e9db102c2a5130c'      # v19 (O1 A): edition 2 (WRD7)
D2D_FILE, D2D_SHA16 = os.path.join(os.environ['L0_HOME'], 'drivers', 'work_D2D', 'd2d_rows_v1.py'), '5db00e455a9f7de7'   # L0_v3: the module from the home (L0_HOME; was SCR + work_D2D)


def _load(name, path, want):
    """a module from its file, after its sha16 (another file stops the run)"""
    s = _sha16(path)
    if s != want:
        raise SystemExit('STOP %s: sha16 %s, %s expected' % (path, s, want))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m


V17 = _load('day_complete_v17', V17_FILE, V17_SHA16)
LAH = _load('lah_lookahead_v2', LAH_FILE, LAH_SHA16)
D2D = _load('d2d_rows_v1', D2D_FILE, D2D_SHA16)

BOOK_FAMS = LAH.BOOK_FAMS                                   # v19 (O1 A): the BOOK families of WORDS, measured by v2's BOOK check
SEAL_CHECKS = ('COVERAGE', 'STAMPS', 'STREAMS', 'LOOKAHEAD', 'IDENTITY', 'MIDNIGHT')     # v19 (O2 A): the checks that block a seal
ID_CHK = {}                                                 # v19 (O3 A): {folder: the IDENTITY checks of the day, as d2d_rows_v1 gives them}
COPY_COINS = {}                                             # v19 (O3 A): {folder: {copy name: the coins of its rows}}
TP_BASES = ('S02', 'S03', 'S04', 'S05')                     # TRUTH_PATH's path points (CARD_TRUTH_PATH_V3 rule 14)
PURPOSE, PURPOSE_SHA16 = 'METRIC_CLOCK_FIFTHS_V2.tsv', 'f0d591017d6df718'
RATE_UNITS = ('rate', 'funding rate')                      # (h) Z: the purpose register's unit column
WINDOW_SUM = ('S01', 'S02', 'S03', 'S04', 'S05', 'S06', 'S07')     # (h) W: A1 S01 to S07 (choice 3)
TN_RE = re.compile(r'^\| (S\d\d) \| (fade|ride) \| \+([0-9.]+) \| -([0-9.]+) \| (\d+) \|')   # CARD_TRUTH_NET settings table
A6_RE = re.compile(r'^\| (S\d\d) \| (long|short) \| (\d+) percent \|')                        # CARD_A6 settings table
H_RE = re.compile(r'^DAY_TO_DAY_(\d{8})_(\d{8})_V1(?:_r\d+)?\.tsv\.gz$')
CHECKS_DAY = ('COVERAGE', 'STAMPS', 'STREAMS', 'LOOKAHEAD', 'IDENTITY')
ID_GRID = {'A1': ['S%02d' % i for i in range(1, 12)], 'B1': ['S01', 'S02'], 'A5': ['S01', 'S02', 'S08', 'S10'],
           'A6': ['S%02d' % i for i in range(1, 17)], 'COIN_C1B': ['S%02d' % i for i in range(1, 17)], 'COIN_C2': ['S01'], 'COIN_C3': []}
ID_WHY = {'I1': 'A1 nested sums (SETTINGS_A1_V3: S01 <= S03 <= S05, S02 <= S04 <= S06, S10 <= S08, S11 <= S09, S05 = S08, S06 = S09)',
          'I2': 'A6 windows of 1, 2, 3, 5 percent nest (CARD_A6_V3 rule 10)',
          'I3': 'COIN_C1B dials 0.5, 1, 2, 3 nest (CARD_COIN_C1B_V3 rules 1 to 4)',
          'I4': 'A5 recomputed from A1 and B1 (SETTINGS_A5_V2; CARD_A5_V3 rules 3, 7)',
          'I5': 'COIN_C2 S01 = A1 S08 (SETTINGS_COIN_C2_V1)',
          'I6': 'TRUTH_COPIES equal their source at the fire coin\'s minute end (CARD_TRUTH_COPIES_V7 line 48, rules 7, 8)'}
OPTS = V17.OPTS + ('--history', '--v17reg', '--v17full', '--v18reg', '--v18full')


def opt(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


# ---------------------------------------------------------------- (f) LOOKAHEAD: LAH's census, its module used as it is
def lah_task(job):
    """one part of one day: LAH's PART C counters per name; for TRUTH_PATH its points against e + W, per name"""
    root, D, F, P = job; t0 = time.time(); tp = None
    LAH.L0B = root; LAH.NEXT[D] = V17.next_day(D); S = LAH.Store()
    try:
        cen, _ = LAH.census_day(D, F, S, (P,), {P}, P == 'TRUTH_PATH')
        if P == 'TRUTH_PATH':
            ok, bad, noentry = LAH.tp_check(S)
            noent = collections.Counter(name for (fd, name) in S.tpk if S.entry.get(fd) is None)
            tp = (ok, dict(collections.Counter(b[1] for b in bad)), dict(noent), [tuple(str(x) for x in b) for b in bad[:12]])
    except Exception as z:
        return {'kind': 'L', 'D': D, 'P': P, 'err': repr(z)[:300], 'names': {}, 'tp': None, 'seconds': round(time.time() - t0, 1)}
    return {'kind': 'L', 'D': D, 'P': P, 'err': '', 'names': cen.get(P, {}), 'tp': tp, 'seconds': round(time.time() - t0, 1)}


def words_task(job):
    """LAH's PART W on a pair: every WORDS row of each day joined to the rows its numbers or its rule text name (as its main()); v19:
    v2's BOOK check set on each day as v2's main sets it (cx.bk = book_keeps(D), cx.model = book_model(folder)), its BOOK counts kept"""
    root, days = job; t0 = time.time(); out = {}
    LAH.L0B = root; LAH.DAYS = tuple(days)
    for D, F in days:
        LAH.NEXT[D] = V17.next_day(D)
    try:
        S = LAH.Store(); wr = {}
        for D, F in days:
            wr[D] = LAH.census_day(D, F, S, ('WORDS',) + LAH.WORDS_INPUTS, set(), True)[1]
        fam, texts, vtext = LAH.settings(); last = days[-1][0]; kn = LAH.keep_rows(LAH.NEXT[last])
        for D, F in days:
            fires, side, c1f, y3k = LAH.fire_keeps(D)
            wk = {(n, c, A, LAH.fid_of(fl)): (v, K) for (n, c, A, v, K, rs, fl) in wr[D]}
            cx = LAH.Ctx(D, S, fam, kn if D == last else {}, fires, side, c1f, wk)
            cx.bk = LAH.book_keeps(D); cx.model, ban = LAH.book_model(F)                     # v19 (O1 A): THE BOOK CHECK, as v2's main
            st, la, und = LAH.classify(D, wr[D], cx, fam, texts, vtext); tot = collections.Counter(); bt = collections.Counter(); bn = 0
            for nm in st:
                book = re.split(r'[./]', nm, 1)[0] in BOOK_FAMS; bn += book
                for k in ('rows', 'exact_clean', 'exact_la', 'bound_clean', 'undecided', 'noinput', 'unres_only', 'err', 'partial'):
                    tot[k] += st[nm][k]
                    if book:
                        bt[k] += st[nm][k]
            out[D] = {'tot': dict(tot), 'la': la, 'und': und, 'names': len(st), 'book': dict(bt), 'bnames': bn, 'model': cx.model, 'banner': ban}
    except Exception as z:
        return {'kind': 'W', 'err': repr(z)[:300], 'out': out, 'seconds': round(time.time() - t0, 1)}
    return {'kind': 'W', 'err': '', 'out': out, 'seconds': round(time.time() - t0, 1)}


def words_ready(days, eds):
    """None when PART W can run on the pair, else why not (v19: any WORDS edition, when its keeps exist: FS_<d> of D-8 to D, read by
    v2's book_keeps and fire_keeps, and c1f/C1F_<D>, read by fire_keeps)"""
    if len(days) < 2:
        return 'one day: PART W reads D+1, a pair is needed'
    for (D, F), ed in zip(days, eds):
        if not ed:
            return 'no WORDS part on %s' % D
        need = [os.path.join(LAH.KEEP, 'FS_%s.pkl.gz' % LAH.shift(D, -k)) for k in range(8, -1, -1)] + [os.path.join(LAH.KEEP, 'c1f', 'C1F_%s.pkl.gz' % D)]
        miss = [p for p in need if not os.path.isfile(p)]
        if miss:
            return 'no WORDS keeps for %s: %d missing (%s)' % (D, len(miss), ' '.join(os.path.basename(p) for p in miss[:9]))
    return None


def lah_find(D, parts, words, eds):
    """the LOOKAHEAD rows of day D and its verdict. parts {P: lah_task}; words: PART W of D (a dict), or ('NOT RUN' or 'ERROR', why);
    eds {P: (edition, sha16)}"""
    find = []; notrun = []
    for P in sorted(parts):
        r = parts[P]
        if r['err']:
            find.append(('LOOKAHEAD', 'L0', P, '', '', 'the census could not read the part', r['err'], 'FAULT')); continue
        rows = after = before = fire = fbef = nxt = nok = tpn = 0; fmax = 0.0; tp = r['tp']
        for nm, c in sorted(r['names'].items()):
            rows += c[0]; before += c[3]; fire += c[5]; fbef += c[6]; fmax = max(fmax, c[7] / US); nxt += c[8]
            if c[1]:
                if P == 'TRUTH_PATH' and nm.split('.')[0] in TP_BASES and tp and not tp[1].get(nm) and not tp[2].get(nm):
                    tpn += c[1]
                else:
                    after += c[1]
                    why = ('path points not at e + W: %d; path groups without an ENTRY row: %d; %s' % (tp[1].get(nm, 0), tp[2].get(nm, 0),
                           ' | '.join(' '.join(b) for b in tp[3] if b[1] == nm)[:500])) if (P == 'TRUTH_PATH' and tp) else ''
                    find.append(('LOOKAHEAD', 'L1', P, nm, '', 'known after its own moment on %d rows, the largest %.1f s after' % (c[1], c[2] / US), why, 'FAULT'))
            if c[12]:
                nok += c[12]
                find.append(('LOOKAHEAD', 'L2', P, nm, '', 'no known_at on %d rows' % c[12], '', 'FAULT'))
        if P == 'TRUTH_PATH' and tp:
            find.append(('LOOKAHEAD', 'L1', P, ' '.join(TP_BASES), '', 'the ruled exception: %d path points known after their moment, at exactly '
                         'e + W (%d path groups at e + W)' % (tpn, tp[0]), 'CARD_TRUTH_PATH_V3 rule 14; ruling 16 (OWNER_RULINGS_20261005_RULED_V1)', 'NOTE'))
        find.append(('LOOKAHEAD', 'L0', P, '', '', 'census: rows %d, names %d; known after as_of %d, the ruled TRUTH_PATH points %d, no known_at %d; '
                     'known before as_of %d; fire rows %d, known before their own moment %d (the largest %.1f s: L5, a reader uses a value at T '
                     'only when both as_of and known_at are at or before T); rows on D+1 %d' % (rows, len(r['names']), after, tpn, nok, before,
                     fire, fbef, fmax, nxt), 'lah_lookahead_v2 PART C in %.1f s' % r['seconds'], 'NOTE'))
    ed = eds.get('WORDS')
    if ed:
        if isinstance(words, dict):
            t = words['tot']; byn = collections.defaultdict(list); und = collections.Counter(x[1] for x in words['und'])
            for x in words['la']:
                byn[(x[1], x[2])].append(x)
            for (nm, coin), xs in sorted(byn.items()):
                g = max(xs, key=lambda x: x[7])
                find.append(('LOOKAHEAD', 'L3', 'WORDS', nm, coin, 'known before its newest input on %d rows, the largest gap %.1f s (%s)' % (len(xs), g[7], g[6]),
                             ' | '.join('as_of %s known_at %s newest input %s' % (x[3], x[4], x[5]) for x in xs[:4]), 'FAULT'))
            if t.get('err'):
                find.append(('LOOKAHEAD', 'L3', 'WORDS', '', '', 'the census erred on %d rows: not checked' % t['err'], '', 'FAULT'))
            if und:
                find.append(('LOOKAHEAD', 'L3', 'WORDS', '', '', 'not decided by the census: %d rows on %d names (LAH decided 1,200 and 1,228 such rows '
                             'by hand on 20 and 21 Jul, census part 3.3)' % (sum(und.values()), len(und)), ' '.join('%s %d' % kv for kv in und.most_common(12)), 'NOTE'))
            find.append(('LOOKAHEAD', 'L3', 'WORDS', '', '', 'PART W: %d rows on %d names: exact clean %d, clean by bound %d, look-ahead %d, undecided %d, '
                         'no input %d, inputs unresolved %d, errors %d' % (t.get('rows', 0), words['names'], t.get('exact_clean', 0), t.get('bound_clean', 0),
                         t.get('exact_la', 0), t.get('undecided', 0), t.get('noinput', 0), t.get('unres_only', 0), t.get('err', 0)), 'lah_lookahead_v2 PART W', 'NOTE'))
            b = words.get('book') or {}
            find.append(('LOOKAHEAD', 'L4', 'WORDS', 'BOOK', '', 'THE BOOK CHECK: %d rows on %d names of the BOOK families: exact clean %d, clean by bound %d, '
                         'look-ahead %d, undecided %d, no input %d, inputs unresolved %d, errors %d (its look-ahead rows are L3 FAULT rows, its undecided '
                         'rows on the L3 NOTE)' % (b.get('rows', 0), words.get('bnames', 0), b.get('exact_clean', 0), b.get('bound_clean', 0), b.get('exact_la', 0),
                         b.get('undecided', 0), b.get('noinput', 0), b.get('unres_only', 0), b.get('err', 0)),
                         'lah_lookahead_v2 BOOK CHECK: the reads of %s (%s); the FIRES, SIDE and TRUTH_PATH keeps of %s to %s' % (
                         words.get('banner', ''), words.get('model', ''), LAH.shift(D, -8), D), 'NOTE'))
        else:
            if words[0] == 'ERROR':
                find.append(('LOOKAHEAD', 'L3', 'WORDS', '', '', 'PART W failed: not checked', words[1], 'FAULT'))
            else:
                notrun.append('L3'); find.append(('LOOKAHEAD', 'L3', 'WORDS', '', '', 'NOT RUN: ' + words[1], 'PART W and the BOOK check (lah_lookahead_v2) '
                                                  'need the pair and the WORDS keeps', 'NOTE'))
    nf = sum(1 for x in find if x[7] == 'FAULT')
    return find, ('FAIL' if nf else ('WAIT' if notrun else 'PASS'), nf)


# ---------------------------------------------------------------- (g) IDENTITY: the row identities D2D proved, its module used as it is
def copies_of(root, F):
    """the TRUTH_COPIES rows of the copy names S20 to S55, and the source minutes they need (d2d_rows_v1.copies_needed, for one day)"""
    d0 = V17.d0_us(F[:8]); p = os.path.join(root, F, 'TRUTH_COPIES.tsv.gz'); rows = {}; need = {}
    if os.path.exists(p):
        got = D2D.rows_of(p, want_names=set(D2D.COPY_SRC))[1]
        for (name, coin), byas in got.items():
            src = D2D.COPY_SRC[name]
            for a, (v, st, rs, fl) in byas.items():
                mr = a - ((a - d0) % D2D.MIN_US); rows.setdefault((F, name), []).append((coin, a, mr, v, rs))
                if rs != 'OFF_ROSTER':
                    need.setdefault(src, {}).setdefault(coin, set()).add(mr)
    return rows, need


def id_jobs(root, F, need):
    jobs = []
    for P, names in sorted(ID_GRID.items()):
        sp = {'grid': set(names)}
        if P in ('COIN_C2', 'COIN_C3'):
            sp['keep'] = {(S, c): set(ms) for (PP, S), byc in need.items() if PP == P for c, ms in byc.items()}
        jobs.append(('I', (F, P, os.path.join(root, F, P + '.tsv.gz'), sp)))
    return jobs


def id_find(F, by, crows):
    """the IDENTITY rows of one day folder F and its verdict; by {P: d2d_rows_v1.scan result}"""
    g = lambda P: (by.get(P) or {}).get('G') or {}
    K = {F: {}}
    for P in ('COIN_C2', 'COIN_C3'):
        for (S, c), d in ((by.get(P) or {}).get('K') or {}).items():
            K[F][(P, S, c)] = d
    chk = [('I1',) + c for c in D2D.a1_check(g('A1'), F)] + [('I2',) + c for c in D2D.nest_check(g('A6'), 'A6', F)]
    chk += [('I3',) + c for c in D2D.nest_check(g('COIN_C1B'), 'COIN_C1B', F)] + [('I4',) + c for c in D2D.a5_check(g('A5'), g('A1'), g('B1'), F)]
    chk += [('I5',) + c for c in D2D.c2_check(g('COIN_C2'), g('A1'), F)] + [('I6',) + c for c in D2D.copy_check(crows, K)]
    ID_CHK[F] = chk                                                                         # v19 (O3 A): read by rejudge's S_COPY
    find = []; tot = collections.OrderedDict()
    for rid in sorted(ID_WHY):
        tot[rid] = [0, 0, 0, 0, set()]
    for rid, check, P, name, coin, day, n, bad, ex in chk:
        t = tot[rid]; t[0] += 1; t[1] += n; t[2] += bad; t[3] += bool(bad); t[4].add(P)
        if bad:
            find.append(('IDENTITY', rid, P, name, coin, '%d of %d values break it' % (bad, n), str(ex)[:600], 'FAULT'))
    for P in sorted(ID_GRID):
        if (by.get(P) or {}).get('missing'):
            find.append(('IDENTITY', 'I0', P, '', '', 'not built on the day: the identities that read it are not checked', '', 'NOTE'))
    for rid, t in tot.items():
        find.append(('IDENTITY', rid, ' '.join(sorted(t[4])) or '-', '', '', 'series %d, values checked %d, values breaking it %d on %d series' % tuple(t[:4]),
                     ID_WHY[rid] + '; d2d_rows_v1', 'NOTE'))
    nf = sum(1 for x in find if x[7] == 'FAULT')
    return find, ('PASS' if not nf else 'FAIL', nf)


# ---------------------------------------------------------------- (h) DAY TO DAY by the ruled rules: what each metric is
def purpose_kinds(reg):
    """{(producer, name): unit} of the rates (Z) in the purpose register, checked by its sha16"""
    p = os.path.join(reg, PURPOSE); s = _sha16(p)
    if s != PURPOSE_SHA16:
        raise SystemExit('STOP %s: sha16 %s, %s expected' % (p, s, PURPOSE_SHA16))
    out = {}; hdr = None
    with open(p, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            if line.startswith('#'):
                continue
            x = line.rstrip('\n').split('\t')
            if hdr is None:
                hdr = x; iP, iN, iU = hdr.index('producer'), hdr.index('name'), hdr.index('unit'); continue
            if len(x) > iU and x[iU] in RATE_UNITS:
                out[(x[iP], x[iN])] = x[iU]
    return out, p, s


def card_table(cards, P, rx):
    """{setting: (the groups of rx, line)} of the settings table of P's newest card, and the card's file name"""
    c = cards.get(P) or {}; out = {}
    if c.get('path') and os.path.isfile(c['path']):
        for i, l in enumerate(open(c['path'], encoding='utf-8', errors='replace'), 1):
            m = rx.match(l)
            if m:
                out[m.group(1)] = (m.groups(), i)
    return out, os.path.basename(c.get('path') or '')


def ext_coin(reg, D, prods):
    """EXTCHECK per coin (the newest EXTERNAL_CHECK_<D>_V<n>.tsv: every row not EQUAL written, the EQUAL counted per coin):
    {(producer, setting, coin): (rows, every one EQUAL)}"""
    ps = [p for p in glob.glob(os.path.join(reg, 'EXTERNAL_CHECK_%s_V*.tsv' % D)) if re.search(r'_V\d+\.tsv$', p)]
    if not ps or not prods:
        return '', {}
    p = max(ps, key=lambda q: int(re.search(r'_V(\d+)\.tsv$', q).group(1))); out = {}
    with open(p, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            x = line.rstrip('\n').split('\t')
            if len(x) < 8 or x[0] not in prods:
                continue
            k = (x[0], x[1], x[2]); n, ok = out.get(k, (0, True)); out[k] = (n + 1, ok and x[7].startswith('EQUAL'))
    return p, out


def history_files(dirs, D1):
    """one day-to-day table per earlier pair (A, B), B at or before D1: {(A, B): path} (the last by path when a pair has several)"""
    got = collections.defaultdict(list)
    for d in dirs:
        for p in glob.glob(os.path.join(d, 'DAY_TO_DAY_*.tsv.gz')) + glob.glob(os.path.join(d, '*', 'DAY_TO_DAY_*.tsv.gz')):
            m = H_RE.match(os.path.basename(p))
            if m and m.group(1) < m.group(2) <= D1:
                got[(m.group(1), m.group(2))].append(p)
    return {k: sorted(v)[-1] for k, v in got.items()}


def _fv(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v and abs(v) != float('inf') else None


def read_history(files, keys):
    """{(P, name, coin): [((A, B), (min, median, max) of A, (min, median, max) of B)]} of the series asked, built on both days"""
    out = collections.defaultdict(list); shas = {}
    for pair, p in sorted(files.items()):
        shas[pair] = (p, _sha16(p))
        with gzip.open(p, 'rt') as fh:
            fh.readline()
            for line in fh:
                x = line.rstrip('\n').split('\t')
                if len(x) < 18 or (x[0], x[1], x[2]) not in keys or x[10] == 'NOT_BUILT' or x[17] == 'NOT_BUILT':
                    continue
                out[(x[0], x[1], x[2])].append((pair, tuple(_fv(v) for v in x[6:9]), tuple(_fv(v) for v in x[13:16])))
    return out, shas


def _qv(t, rng):
    lo, md, hi = t
    return (None if lo is None or hi is None else hi - lo) if rng else md


def hist_rule(earlier, rng, cur, points=False):
    """(verdict, rule, why): H on the ratio of the moves (crossed 0 before: NOTE), or Z on the change in points"""
    moves = []; cross = []
    for pair, a, b in earlier:
        qa, qb = _qv(a, rng), _qv(b, rng); pr = '%s_%s' % (pair[0][4:], pair[1][4:])
        if qa is None or qb is None:
            continue
        if points:
            moves.append((abs(qb - qa), pr)); continue
        r = V17._ratio(qa, qb)
        if r is not None:
            moves.append((r, pr))
        elif (qa == 0) != (qb == 0) or qa * qb < 0:
            cross.append(pr)
    what = 'change in points' if points else 'move'; z = 'Z' if points else 'H'
    if cross:
        return 'NOTE', 'H_ZERO', 'the series crossed 0 before (%s): a move without bound is inside its history' % ', '.join(cross[:4])
    if not moves:
        return 'FAULT', z + '_NONE', 'no earlier %s of this series on the tables given: today\'s rule' % what
    m, pr = max(moves)
    if cur > m:
        return 'FAULT', z + '_MAX', 'larger than every earlier %s of this series: %.6g, the largest before %.6g (%s) of %d' % (what, cur, m, pr, len(moves))
    return 'NOTE', z + '_NORM', 'inside its history: %.6g, the largest before %.6g (%s) of %d' % (cur, m, pr, len(moves))


def price_move(s1, s2, coin):
    """(the price's move as a share, the words): the change between the two days' medians of C13 S01, or either day's range, over its low"""
    a, b = s1.get(('C13', 'S01', coin)), s2.get(('C13', 'S01', coin))
    if not (a and b and a['nn'] and b['nn'] and a['lo'] and b['lo'] and a['md'] and b['md']):
        return None, 'not measured (C13 S01 of the coin not on both days)'
    m = abs(b['md'] - a['md']) / min(abs(a['md']), abs(b['md'])); r1 = (a['hi'] - a['lo']) / a['lo']; r2 = (b['hi'] - b['lo']) / b['lo']
    T = max(m, r1, r2)
    return T, '%.2f percent (C13 S01: the medians %r and %r, %.2f percent apart; the ranges %.2f and %.2f percent)' % (T * 100, a['md'], b['md'], m * 100, r1 * 100, r2 * 100)


def two_valued(res1, res2, plans):
    """{('TRUTH_NET', name): (shares of day 1, of day 2, flags, words), or None when its values were not all kept}: each plan's
    shares of fires at +X and at -Y (its card's settings table)"""
    out = {}; names = set()
    for res in (res1, res2):
        for (nm, coin) in res.get('TRUTH_NET', {}).get('stats', {}):
            if nm.split('.')[0] in plans:
                names.add(nm)
    for nm in sorted(names):
        g, line = plans[nm.split('.')[0]]; X = float(g[2]); Y = -float(g[3]); sh = []
        for res in (res1, res2):
            vs = []; nn = 0; ok = True
            for (n2, coin), st in res.get('TRUTH_NET', {}).get('stats', {}).items():
                if n2 == nm:
                    nn += st['nn']
                    if st.get('v') is None:
                        ok = ok and not st['nn']
                    else:
                        vs += list(st['v'])
            sh.append(None if (not ok or len(vs) != nn) else ((sum(1 for v in vs if v == X) / len(vs), sum(1 for v in vs if v == Y) / len(vs), len(vs)) if vs else (0.0, 0.0, 0)))
        if None in sh:
            out[('TRUTH_NET', nm)] = None; continue
        fl = []
        for i, o in ((0, 'TAKE'), (1, 'STOP')):
            r = V17._ratio(sh[0][i], sh[1][i])
            if r and r > 10:
                fl.append('SHARE_%s_%s' % (o, 'UP' if sh[1][i] > sh[0][i] else 'DOWN'))
        out[('TRUTH_NET', nm)] = (sh[0], sh[1], fl, 'take +%g on %.4f of %d fires, then %.4f of %d; stop %g on %.4f, then %.4f (card line %d)' % (
            X, sh[0][0], sh[0][2], sh[1][0], sh[1][2], Y, sh[0][1], sh[1][1], line))
    return out


def hsplit(name):
    """v19 (O3 A): a HEALTH count's input and count, as d2d_classify_v5's split_health: (P, S, count, reason), or None for a name that
    is not a count (CARD_HEALTH_V5 rules 2, 5, 6, 7: coverage, zero, zero_share, stale, stale_or_empty, longest_gap, empty.<reason>)"""
    p = name.split('.')
    if len(p) >= 4 and p[-2] == 'empty':
        return p[0], '.'.join(p[1:-2]), 'empty', p[-1]
    if len(p) >= 3 and p[-1] in D2D.HMETRICS:
        return p[0], '.'.join(p[1:-1]), p[-1], ''
    return None


def hcount(h, m, R):
    """v19 (O3 A): the count measured on the input (d2d_rows_v1.scan, as D2D's HEALTH_INPUTS and d2d_classify_v5's health_value);
    None when the input is not built for the coin that day (its 1,440 minute ends absent)"""
    if h is None or h['absent'] >= 1440:
        return None
    return float(h['empty'].get(R, 0)) if m == 'empty' else _fv(h[m])


def same_day(a, b):
    """v19 (O3 A): a variant's day figures equal its base's (values, low, median, high)"""
    return bool(a and b) and all(a.get(k) == b.get(k) for k in ('nn', 'lo', 'md', 'hi'))


def rejudge(df, s1, s2, res1, res2, cards, D1, D2, hdirs, reg, root=None, Fa=None, Fb=None, workers=1):
    """(h): v17's DAY TO DAY rows with every rule-D FAULT judged again; the share rows of the two-valued plans; and the words of what was read.
    v19 (O3 A): a copy (S_COPY) and a HEALTH count (S_COUNT) judged through their source; root, Fa, Fb, workers: the folders and the pool"""
    rates, rp, rsha = purpose_kinds(reg)
    plans, tnc = card_table(cards, 'TRUTH_NET', TN_RE); wins, a6c = card_table(cards, 'A6', A6_RE); bases = {}
    for r in V17.read_rules(V17.BASES):
        if r.get('producer') == 'A1':
            for s in (r.get('settings') or '').split(';'):
                bases[s] = r.get('base_settings', '')
    hf = history_files(hdirs, D1)
    keys = set((x[2], x[3], x[4]) for x in df if x[0] == 'DAY_TO_DAY' and x[1] == 'D' and x[7] == 'FAULT' and x[5].startswith('MOVE'))
    hist, hshas = read_history(hf, keys); rprods = set(P for P, n in rates)
    e1, e2 = ext_coin(reg, D1, rprods), ext_coin(reg, D2, rprods); tv = two_valued(res1, res2, plans); out = []; done = set()
    for x in df:
        if not (x[0] == 'DAY_TO_DAY' and x[1] == 'D' and x[7] == 'FAULT'):
            out.append(x); continue
        P, name, coin, what, w0 = x[2], x[3], x[4], x[5], x[6]; f = what.split(' on ')[0]; S = name.split('.')[0]
        if P == 'A1' and S in WINDOW_SUM and bases.get(S) and f != 'EMPTY_ALL_DAY':
            out.append(['W', x, bases[S]]); continue
        if not f.startswith('MOVE'):
            out.append(x); continue
        if P == 'TRUTH_COPIES' and S in D2D.COPY_SRC and (name == S or all(same_day(s.get((P, name, coin)), s.get((P, S, coin))) for s in (s1, s2))):
            out.append(['C', x, S]); continue                                              # v19 (O3 A): S_COPY
        if P == 'HEALTH' and hsplit(name):
            out.append(['H', x, hsplit(name)]); continue                                   # v19 (O3 A): S_COUNT
        rng = f.startswith('MOVE_RANGE'); a, b = s1.get((P, name, coin)), s2.get((P, name, coin)); pre = ''
        qa, qb = _qv((a['lo'], a['md'], a['hi']), rng), _qv((b['lo'], b['md'], b['hi']), rng)
        if (P, name) in tv:
            t = tv[(P, name)]; done.add((P, name))
            if t is None:
                v, rule, why = 'FAULT', 'T2', 'a two-valued plan whose values were not all kept: its shares not measured, today\'s rule'
            else:
                v, rule, why = ('FAULT' if t[2] else 'NOTE'), 'T2', 'judged by its shares, not its median (choice 4; %s): %s%s' % (tnc, t[3], ('; ' + ', '.join(t[2])) if t[2] else '')
        elif (P, name) in rates:
            cur = abs(qb - qa); pts = 'the change in points %.6g (%.6g percentage points)' % (cur, cur * 100)
            k1, k2 = e1[1].get((P, name, coin)), e2[1].get((P, name, coin))
            if k1 and k2 and k1[1] and k2[1]:
                v, rule, why = 'NOTE', 'Z_OUT', '%s; EXTCHECK equal at every settle on both days (%s %d rows, %s %d rows)' % (
                    pts, os.path.basename(e1[0]), k1[0], os.path.basename(e2[0]), k2[0])
            else:
                v, rule, why = hist_rule(hist.get((P, name, coin), []), rng, cur, points=True)
                why = '%s; not checked outside on both days; %s' % (pts, why)
        else:
            cur = V17._ratio(qa, qb)
            if P == 'A6' and S in wins:
                T, tw = price_move(s1, s2, coin); wd = float(wins[S][0][2])
                if T is not None and T * 100 >= wd:
                    out.append(('DAY_TO_DAY', 'L_PRICE', P, name, coin, what, 'a ladder around the price (%s line %d, rule 10): the price moved %s, at least its '
                                'window of %g percent || v17: %s' % (a6c, wins[S][1], tw, wd, w0), 'NOTE'))
                    continue
                pre = 'a ladder around the price: the price moved %s, under its window of %g percent; ' % (tw, wd)
            v, rule, why = hist_rule(hist.get((P, name, coin), []), rng, cur)
            why = pre + why
        out.append(('DAY_TO_DAY', rule, P, name, coin, what, why + ' || v17: ' + w0, v))
    bad = set((y[2], y[3], y[4]) for y in out if not isinstance(y, list) and y[0] == 'DAY_TO_DAY' and y[7] == 'FAULT')
    rows = [None if isinstance(y, list) else y for y in out]
    for i, y in enumerate(out):
        if isinstance(y, list) and y[0] == 'W':
            x, b = y[1], y[2]; flt = ('A1', b, x[4]) in bad
            rows[i] = ('DAY_TO_DAY', 'W_BASE', x[2], x[3], x[4], x[5], 'a window sum judged through its base A1 %s on the coin (choice 3): %s || v17: %s' % (
                b, 'its base is at fault there' if flt else 'no fault there', x[6]), 'FAULT' if flt else 'NOTE')
    bad |= set((r[2], r[3], r[4]) for r in rows if r is not None and r[0] == 'DAY_TO_DAY' and r[7] == 'FAULT')
    chk = dict(((F, c[3]), (c[6], c[7])) for F in (Fa, Fb) for c in ID_CHK.get(F, []) if c[0] == 'I6'); nc = nh = 0
    for i, y in enumerate(out):                                                              # v19 (O3 A): S_COPY
        if isinstance(y, list) and y[0] == 'C':
            x, base = y[1], y[2]; sp, ss = D2D.COPY_SRC[base]; ids = [chk.get((F, base)) for F in (Fa, Fb)]; nc += 1
            idw = 'IDENTITY I6 of %s: %s' % (base, ', '.join('%s %s' % (F[:8], ('%d of %d values break it' % (t[1], t[0])) if t else 'not checked') for F, t in zip((Fa, Fb), ids)))
            coins = sorted(set(COPY_COINS.get(Fa, {}).get(base, ())) | set(COPY_COINS.get(Fb, {}).get(base, ())))
            sbad = [c for c in coins if (sp, ss, c) in bad]
            if not all(t and t[0] and not t[1] for t in ids):
                v, why = 'FAULT', 'not checked equal to its source on both days (%s)' % idw
            else:
                v = 'FAULT' if sbad else 'NOTE'
                why = '%s; its source on the %d coins it read: %s' % (idw, len(coins), ('a DAY TO DAY FAULT on ' + ' '.join(sbad[:12])) if sbad else 'no DAY TO DAY FAULT')
            rows[i] = ('DAY_TO_DAY', 'S_COPY', x[2], x[3], x[4], x[5], 'a copy judged through its source %s %s (O3 A; CARD_TRUTH_COPIES_V7 line 48, rules 7, 8%s): %s || v17: %s' % (
                sp, ss, '' if x[3] == base else '; the variant\'s day figures equal its base %s on both days' % base, why, x[6]), v)
    bad |= set((r[2], r[3], r[4]) for r in rows if r is not None and r[0] == 'DAY_TO_DAY' and r[7] == 'FAULT')
    hl = [(i, y) for i, y in enumerate(out) if isinstance(y, list) and y[0] == 'H']; meas = {}; hjobs = []
    if hl:                                                                                   # v19 (O3 A): S_COUNT, the inputs counted
        need = collections.defaultdict(set)
        for i, y in hl:
            need[y[2][0]].add((y[2][1], y[1][4]))
        hjobs = [('H', (F, P2, os.path.join(root, F, P2 + '.tsv.gz'), {'hkeys': ks})) for F in (Fa, Fb) for P2, ks in sorted(need.items())]
        for r in pool_run(hjobs, workers):
            for k, h in (r.get('H') or {}).items():
                meas[(r['folder'], r['P'], k[0], k[1])] = h
    for i, y in hl:
        x = y[1]; P2, S2, m, R = y[2]; coin = x[4]; nh += 1
        own = [(s.get(('HEALTH', x[3], coin)) or {}).get('md') for s in (s1, s2)]
        got = [hcount(meas.get((F, P2, S2, coin)), m, R) for F in (Fa, Fb)]
        cw = 'HEALTH wrote %r and %r, its input counts %r and %r' % (own[0], own[1], got[0], got[1])
        if not all(a is not None and b is not None and abs(a - b) < 1e-9 for a, b in zip(own, got)):
            v, why = 'FAULT', cw + ': not its input\'s count on both days'
        else:
            sb = (P2, S2, coin) in bad; v = 'FAULT' if sb else 'NOTE'
            why = cw + ': equal; its input on the coin: ' + ('a DAY TO DAY FAULT' if sb else 'no DAY TO DAY FAULT')
        rows[i] = ('DAY_TO_DAY', 'S_COUNT', x[2], x[3], x[4], x[5], 'a HEALTH count judged through its input %s %s on the coin (O3 A; CARD_HEALTH_V5 rules '
                   '2, 5, 6, 7; counted by d2d_rows_v1.scan): %s || v17: %s' % (P2, S2, why, x[6]), v)
    for (P, name), t in sorted(tv.items()):
        if t is not None and (P, name) not in done and t[2]:
            rows.append(('DAY_TO_DAY', 'T2', P, name, '*', ', '.join(t[2]), 'judged by its shares (choice 4; %s): %s' % (tnc, t[3]), 'FAULT'))
    info = 'history: %d tables (%s); purpose %s %s, %d rate names; TRUTH_NET plans %d (%s); A6 windows %d (%s); window sums %s; EXTCHECK %s, %s' % (
        len(hf), ' '.join('%s_%s:%s' % (k[0][4:], k[1][4:], hshas[k][1]) for k in sorted(hshas)), os.path.basename(rp), rsha, len(rates), len(plans), tnc,
        len(wins), a6c, ','.join('%s>%s' % kv for kv in sorted(bases.items()) if kv[0] in WINDOW_SUM), os.path.basename(e1[0]) or '-', os.path.basename(e2[0]) or '-')
    info += '; O3 A: %d copies judged through their source, %d HEALTH counts through their input (%d input parts counted)' % (nc, nh, len(hjobs))
    return rows, info


# ---------------------------------------------------------------- the pool of the new checks: one task per part and day, PART W one task
def task(j):
    kind, job = j
    if kind == 'L':
        return lah_task(job)
    if kind == 'W':
        return words_task(job)
    r = D2D.scan(job); r['kind'] = 'H' if kind == 'H' else 'I'                               # v19: 'H' the HEALTH counts of S_COUNT
    return r


def pool_run(jobs, workers):
    if workers > 1 and len(jobs) > 1:
        import multiprocessing as mp
        out = []
        with mp.get_context('spawn').Pool(min(workers, len(jobs))) as pool:
            for r in pool.imap_unordered(task, jobs):
                out.append(r)
        return out
    return [task(j) for j in jobs]


def new_checks(root, days, workers):
    """(f) and (g) on each day of days [(F, ctx, sh, res, find, v)]: their rows appended to find, their verdicts into v"""
    t0 = time.time(); jobs = []; crows = {}; dl = [(d[0][:8], d[0]) for d in days]
    why = words_ready(dl, [(d[3].get('WORDS') or {}).get('edition') for d in days])
    if why is None:
        jobs.append(('W', (root, dl)))
    for F, ctx, sh, res, find, v in days:
        for P in sorted(ctx['man']):
            if os.path.exists(os.path.join(root, F, P + '.tsv.gz')):
                jobs.append(('L', (root, F[:8], F, P)))
        crows[F], need = copies_of(root, F); jobs += id_jobs(root, F, need)
        COPY_COINS[F] = dict((nm, set(c for c, a, mr, v, rs in xs if rs != 'OFF_ROSTER')) for (FF, nm), xs in crows[F].items())
    out = pool_run(jobs, workers); wr = [r for r in out if r.get('kind') == 'W']
    for F, ctx, sh, res, find, v in days:
        D = F[:8]
        if why is not None:
            w = ('NOT RUN', why)
        elif wr[0]['err']:
            w = ('ERROR', wr[0]['err'])
        else:
            w = wr[0]['out'].get(D) or ('ERROR', 'PART W gave no result for %s' % D)
        parts = dict((r['P'], r) for r in out if r.get('kind') == 'L' and r['D'] == D)
        by = dict((r['P'], r) for r in out if r.get('kind') == 'I' and r.get('folder') == F)
        lf, lv = lah_find(D, parts, w, dict((P, r.get('edition')) for P, r in res.items()))
        idf, iv = id_find(F, by, crows[F])
        find += lf + idf; v['LOOKAHEAD'] = lv; v['IDENTITY'] = iv
        print('DAY %s: LOOKAHEAD %s (%d) IDENTITY %s (%d)' % (F, lv[0], lv[1], iv[0], iv[1])); sys.stdout.flush()
    print('NEW CHECKS: %d tasks in %.1f s%s' % (len(jobs), time.time() - t0, '' if why is None else '; PART W not run: ' + why)); sys.stdout.flush()


def run(F1, F2, root, fr, cache, reg, mdd, full, workers, catp, label, only, code_dir, named, hdirs):
    t0 = time.time()
    if V17.MIDNIGHT_RULES is None:
        V17.MIDNIGHT_RULES = V17.newest('DAY_COMPLETE_MIDNIGHT_CARDS_V*.tsv')
    if V17.REASONS is None:
        V17.REASONS = V17.newest('DAY_COMPLETE_REASONS_V*.tsv')
    if named is None:
        named = [e for F in [F1] + ([F2] if F2 else []) for e in V17.named_holes(F[:8])]
    if V17.BASES is None:
        V17.BASES = V17.newest('DAY_COMPLETE_BASES_V*.tsv')
    cat = V17.read_catalogue(catp); csha = V17.sha16(catp); me = V17.sha16(os.path.abspath(__file__))
    if F2 and V17.next_day(F1[:8]) != F2[:8]:
        raise SystemExit('the second folder %s is not the day after %s' % (F2, F1))
    days = []
    for F in [F1] + ([F2] if F2 else []):
        ctx, sh, res = V17.run_day(F, root, cache, workers, code_dir, fr, cat, named) if not only else V17.run_day_only(F, root, cache, workers, code_dir, fr, cat, only, named)
        find, v = V17.day_verdicts(ctx, sh, res, cat, only)
        days.append((F, ctx, sh, res, find, v))
        print('DAY %s: parts %d, rows %d, scanned %d, cached %d; COVERAGE %s (%d) STAMPS %s (%d) STREAMS %s (%d)' % (
            F, len(res), sum(r['rows'] for r in res.values()), sum(r['scan'] == 'scanned' for r in res.values()),
            sum(r['scan'] == 'cache' for r in res.values()), v['COVERAGE'][0], v['COVERAGE'][1], v['STAMPS'][0], v['STAMPS'][1], v['STREAMS'][0], v['STREAMS'][1]))
        sys.stdout.flush()
    new_checks(root, days, workers)
    pv = {}; pfind = []; table = []; hinfo = ''
    if F2:
        (Fa, ca, sa, ra, fa, va), (Fb, cb, sb, rb, fb, vb) = days
        cards = dict(ca['cards']); cards.update(cb['cards'])
        mf, mcls = V17.midnight(ra, rb, cards, V17.read_rules(V17.MIDNIGHT_RULES))
        df, table = V17.daytoday(ra, rb, cat, cards, Fa[:8], Fb[:8], V17.read_rules(V17.REASONS), (V17.read_ext(Fa[:8]), V17.read_ext(Fb[:8])), V17.read_rules(V17.BASES))
        df, hinfo = rejudge(df, V17.series(ra), V17.series(rb), ra, rb, cards, Fa[:8], Fb[:8], hdirs, V17.REG, root, Fa, Fb, workers)
        pfind = mf + df
        for c in ('MIDNIGHT', 'DAY_TO_DAY'):
            nf = sum(1 for x in pfind if x[0] == c and x[7] == 'FAULT'); pv[c] = ('PASS' if not nf else 'FAIL', nf)
        for P in sorted(set(ra) & set(rb)):
            ea, eb = ra[P].get('edition', ('', '')), rb[P].get('edition', ('', ''))
            if ea != eb:
                pfind.append(('MIDNIGHT', 'M0', P, '', '', 'the editions differ between the days: %s %s on %s, %s %s on %s' % (ea[0], ea[1], Fa, eb[0], eb[1], Fb), '', 'NOTE'))
        print('PAIR %s %s: MIDNIGHT %s (%d FAULT; classes %s) DAY TO DAY %s (%d FAULT; %d series)' % (Fa, Fb, pv['MIDNIGHT'][0], pv['MIDNIGHT'][1], dict(mcls), pv['DAY_TO_DAY'][0], pv['DAY_TO_DAY'][1], len(table)))
        print('PAIR (h): ' + hinfo); sys.stdout.flush()
    return write_all(F1, F2, root, reg, mdd, full, label, only, days, pv, pfind, table, hinfo, catp, csha, me, t0)


def write_all(F1, F2, root, reg, mdd, full, label, only, days, pv, pfind, table, hinfo, catp, csha, me, t0):
    """the registers, the table, the report and the board lines, as v17 writes them, with (f), (g), (h) beside"""
    S16 = V17.sha16; MR, RS, FP = V17.MIDNIGHT_RULES, V17.REASONS, V17.fill_path()
    utc = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'); written = []; tool = os.path.basename(os.path.abspath(__file__))
    extra = 'v19: (f) %s %s, (g) %s %s, (h) %s' % (os.path.basename(LAH_FILE), LAH_SHA16, os.path.basename(D2D_FILE), D2D_SHA16, hinfo or 'a pair only')
    for F, ctx, sh, res, find, v in days:
        head = ['DAY_COMPLETE_%s_V1 (HCK2 for the JUDGE, PAPER F258) written %s by %s %s; day folder %s/%s%s' % (F[:8], utc, tool, me, root, F, ' PARTS ONLY ' + ','.join(only) if only else ''),
                'catalogue %s %s; roster %s %s (%d coins); fires %d engine CUSUM EXHAUSTION, %d positions (%s)' % (catp, csha, ctx['roster_file'][0], ctx['roster_file'][1], len(ctx['roster']), len(ctx['fires']), len(ctx['positions']), ctx['fires_info']),
                'verdicts: ' + ' '.join('%s %s (%d FAULT)' % (c, v[c][0], v[c][1]) for c in v) + ('; pair with %s: ' % (F2 if F == F1 else F1) + ' '.join('%s %s (%d FAULT)' % (c, pv[c][0], pv[c][1]) for c in pv) if pv else ''),
                'label: %s; midnight card rules %s %s; reasons %s %s; trades fill %s %s' % (label, MR, S16(MR) if MR and os.path.isfile(MR) else '-', RS, S16(RS) if RS and os.path.isfile(RS) else '-', FP, S16(FP) if os.path.isfile(FP) else '-'),
                extra]
        rows = [('SUMMARY', c, '-', '', '', v[c][0], '%d FAULT' % v[c][1], v[c][0]) for c in v]
        for P, r in sorted(res.items()):
            rows.append(('PART', '-', P, '', '', 'edition %s %s; rows %d; names %d; forms %s' % (r.get('edition', ('', ''))[0], r.get('edition', ('', ''))[1], r['rows'], len(r['names']), dict(r['forms'])),
                         'gaps %d; stamp faults %d; fire rows %d with the fire id %d; %s in %.1f s' % (r['gaps'], r['stamp_faults'], r['event_rows'], r['fid_rows'], r['scan'], r['seconds']), 'PART'))
        rows += find
        written.append(V17.write_tsv(os.path.join(reg, 'DAY_COMPLETE_%s_V1.tsv' % F[:8]), head, rows))
    if F2:
        D1, D2 = F1[:8], F2[:8]
        written.append(V17.write_tsv(os.path.join(reg, 'DAY_COMPLETE_%s_%s_V1.tsv' % (D1, D2)),
                                     ['DAY_COMPLETE_%s_%s_V1 (HCK2 for the JUDGE, PAPER F258) written %s by %s %s; folders %s %s; MIDNIGHT and DAY TO DAY' % (D1, D2, utc, tool, me, F1, F2), extra],
                                     [('SUMMARY', c, '-', '', '', pv[c][0], '%d FAULT' % pv[c][1], pv[c][0]) for c in pv] + pfind))
        written.append(V17.write_table(os.path.join(full, 'DAY_TO_DAY_%s_%s_V1.tsv.gz' % (D1, D2)), D1, D2, table))
        (Fa, ca, sa, ra, fa, va), (Fb, cb, sb, rb, fb, vb) = days
        L = ['# Are %s and %s complete? (day_complete_v19, HCK2 for the JUDGE, PAPER F258; board item 2c2)' % (D1, D2), '',
             'Written %s by code/%s %s on %s/%s and %s/%s%s. %s' % (utc, tool, me, root, F1, root, F2, ' PARTS ONLY' if only else '', label), '', extra, '',
             '## Verdict', '', '| Check | %s | %s | Faults by producer |' % (D1, D2), '|---|---|---|---|']
        for c in CHECKS_DAY:
            L.append('| %s | %s %d | %s %d | %s / %s |' % (c, va[c][0], va[c][1], vb[c][0], vb[c][1], V17.why_of(fa, c), V17.why_of(fb, c)))
        for c in ('MIDNIGHT', 'DAY_TO_DAY'):
            L.append('| %s (the pair) | %s %d | | %s |' % (c.replace('_', ' '), pv[c][0], pv[c][1], V17.why_of(pfind, c)))
        L += ['', 'Parts: %s %d (rows %d), %s %d (rows %d). A NOTE is listed, never a fault; a FAULT is a row of the registers below.' % (
            Fa, len(ra), sum(r['rows'] for r in ra.values()), Fb, len(rb), sum(r['rows'] for r in rb.values())), '', '## Every check, every fault (grouped; every row in the registers)']
        for F, ctx, sh, res, find, v in days:
            for c in CHECKS_DAY:
                L += V17.md_lines('%s %s' % (F, c), [x for x in find if x[0] == c])
        for c in ('MIDNIGHT', 'DAY_TO_DAY'):
            L += V17.md_lines('the pair %s' % c, [x for x in pfind if x[0] == c])
        L += ['', '## Files'] + ['- %s %s' % (p, S16(p)) for p in written]
        p, fh = V17.xopen(os.path.join(mdd, 'DAY_COMPLETE_%s_%s_V1.md' % (D1, D2)))
        with fh:
            fh.write('\n'.join(L) + '\n')
        written.append(p)
    for p in written:
        print('WROTE %s %s' % (p, S16(p)))
    hb = opt('--board')
    if F2 and not only:                                                                      # v19 (O2 A): printed always, appended with --board
        (Fa, ca, sa, ra, fa, va), (Fb, cb, sb, rb, fb, vb) = days
        lines = []; absent = {F: sorted(x[2] for x in fx if x[0] == 'COVERAGE' and x[1] == 'A1' and x[7] == 'FAULT') for F, fx in ((Fa, fa), (Fb, fb))}
        wait = '; '.join('%s lacks %d producers (%s)' % (F, len(v), ' '.join(v[:12])) for F, v in absent.items() if v); seal = []
        now = lambda: datetime.datetime.utcnow().strftime('%a %b %d %H:%M:%S UTC %Y')
        for c, name in (('COVERAGE', 'COVERAGE'), ('STAMPS', 'STAMPS'), ('MIDNIGHT', 'MIDNIGHT'), ('DAY_TO_DAY', 'DAY TO DAY'), ('STREAMS', 'STREAMS'),
                        ('LOOKAHEAD', 'LOOKAHEAD'), ('IDENTITY', 'IDENTITY')):
            wt = ''
            if c in pv:
                ok, why = pv[c][0] == 'PASS', '%d FAULT on the pair (%s)' % (pv[c][1], V17.why_of(pfind, c)); st = [pv[c][0]]
            else:
                ok = va[c][0] == 'PASS' and vb[c][0] == 'PASS'; st = [va[c][0], vb[c][0]]
                why = '%s %d FAULT (%s), %s %d FAULT (%s)' % (Fa, va[c][1], V17.why_of(fa, c), Fb, vb[c][1], V17.why_of(fb, c))
                if not ok and 'FAIL' not in (va[c][0], vb[c][0]):
                    wt = 'WAIT: %s %s, %s %s (not run in full: the NOT RUN rows of the registers)' % (Fa, va[c][0], Fb, vb[c][0])
            if c in SEAL_CHECKS:
                seal.append((name, 'FAIL' if 'FAIL' in st else ('PASS' if all(s == 'PASS' for s in st) else 'WAIT')))
            bw = ('REVIEW: ' + why + ' (to the review, never blocks a seal: O2 A)') if c == 'DAY_TO_DAY' else ('FAIL: ' + why)
            word = ('WAIT: ' + wait) if wait else (wt or ('PASS' if ok else bw + '; rows in ' + ', '.join(os.path.basename(p) for p in written[:3])))
            lines.append('%s XDAY FINAL %s %s' % (now(), name, word))
        sf = [n for n, s in seal if s == 'FAIL']; sw = [n for n, s in seal if s == 'WAIT']
        sword = ('WAIT: ' + wait) if wait else (('FAIL: ' + ' '.join(sf)) if sf else (('WAIT: ' + ' '.join(sw)) if sw else 'PASS'))
        lines.append('%s XDAY FINAL SEAL %s (the six blocking checks on %s and %s: %s; DAY TO DAY %d FAULT to the review, never blocking: O2 A)' % (
            now(), sword, Fa, Fb, ', '.join('%s %s' % ns for ns in seal), pv.get('DAY_TO_DAY', ('', 0))[1]))
        for l in lines:
            print(l)
        if hb:
            with open(hb, 'a') as fh:
                fh.write(''.join(l + '\n' for l in lines))
            print('BOARD %d lines appended to %s' % (len(lines), hb))
    print('DONE in %.1f s' % (time.time() - t0))
    return days, pfind, pv, written


def main():
    if '--plant' in sys.argv:
        return plant_main()
    if '--prove' in sys.argv:
        return prove_main()
    args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and sys.argv[i - 1] not in OPTS]
    F1 = args[0]; F2 = args[1] if len(args) > 1 else None
    root = opt('--root') or V17.first_dir(V17.ROOTS); fr = opt('--for') or V17.first_dir(V17.FORS); ssd = os.path.dirname(root)
    code_dir = os.path.abspath(opt('--code') or CODE)
    if opt('--code'):
        V17.REG = os.path.abspath(os.path.join(code_dir, '..', 'registers')); V17.CATALOGUE = os.path.join(V17.REG, 'L0B_METRIC_CATALOGUE_V2.tsv')
        V17.MIDNIGHT_RULES = None; V17.REASONS = None
    V17.MIDNIGHT_RULES = opt('--midnight-cards') or V17.MIDNIGHT_RULES; V17.REASONS = opt('--reasons') or V17.REASONS
    run(F1, F2, root, fr, opt('--cache') or os.path.join(ssd, 'judge_scratch', 'work_XDAY', 'cache'), opt('--reg') or V17.REG,
        opt('--md') or os.path.join(fr, 'judge1_20260906', 'work', '_judge_scratch'), opt('--full') or os.path.join(ssd, 'judge_scratch', 'work_XDAY'),
        int(opt('--workers', '8')), opt('--cat') or V17.CATALOGUE, opt('--label', ''), [p for p in (opt('--parts') or '').split(',') if p], code_dir, None,
        [d for d in (opt('--history') or '').split(',') if d])


# ---------------------------------------------------------------- the proof: planted copies of the two final days, one break per new check
# (plant, day 0 or 1, part, names, coin or '*', the rows: k600 = the 10:00 minute end, nz600 = the first non-zero value from 10:00 on,
#  firstfid = the first fire row, firstv = the first value, all; the change; its argument; the FAULT rows that must catch it)
PLANTS = [
    ('LA1', 0, 'Z1', ('S01',), 'MARKET', 'k600', 'kadd', 60 * US, [('D1', 'LOOKAHEAD', 'L1', 'Z1', 'S01', '')]),
    ('LA2', 0, 'Z1', ('S02',), 'MARKET', 'k600', 'kblank', None, [('D1', 'LOOKAHEAD', 'L2', 'Z1', 'S02', '')]),
    ('LA3', 0, 'TRUTH_PATH', ('S04',), '*', 'firstfid', 'kadd', US, [('D1', 'LOOKAHEAD', 'L1', 'TRUTH_PATH', 'S04', '')]),
    ('LA4', 0, 'WORDS', ('FUEL',), 'MARKET', 'k600', 'kadd', -3600 * US, [('D1', 'LOOKAHEAD', 'L3', 'WORDS', 'FUEL', 'MARKET')]),
    ('ID1', 0, 'A1', ('S05',), 'BTC', 'k600', 'add', 1, [('D1', 'IDENTITY', 'I1', 'A1', 'A1_S05_EQ_S08', 'BTC')]),
    ('ID2', 0, 'A6', ('S01',), 'ETH', 'nz600', 'mul', 1000, [('D1', 'IDENTITY', 'I2', 'A6', 'S01<=S03<=S05<=S07', 'ETH')]),
    ('ID3', 0, 'COIN_C1B', ('S01',), 'SOL', 'nz600', 'mul', 1000, [('D1', 'IDENTITY', 'I3', 'COIN_C1B', 'S01<=S02<=S03<=S04', 'SOL')]),
    ('ID4', 0, 'A5', ('S01',), 'XRP', 'nz600', 'mul', 2, [('D1', 'IDENTITY', 'I4', 'A5', 'S01', 'XRP')]),
    ('ID5', 0, 'COIN_C2', ('S01',), 'DOGE', 'k600', 'add', 1, [('D1', 'IDENTITY', 'I5', 'COIN_C2', 'S01', 'DOGE')]),
    ('ID6', 0, 'TRUTH_COPIES', ('S20',), '*', 'firstv', 'add', 1, [('D1', 'IDENTITY', 'I6', 'TRUTH_COPIES', 'S20', '*')]),
    ('DW1', 1, 'A1', ('S09',), 'SOL', 'all', 'empty', 'PLANTED_EMPTY', [('PAIR', 'DAY_TO_DAY', 'D', 'A1', 'S09', 'SOL')]),
    ('DW2', 1, 'A1', ('S04',), 'SOL', 'all', 'mul', 1000, [('PAIR', 'DAY_TO_DAY', 'W_BASE', 'A1', 'S04', 'SOL')]),
    ('DT', 1, 'TRUTH_NET', ('S34',), '*', 'all', 'vmap', (1.0, '-0.75', 1), [('PAIR', 'DAY_TO_DAY', 'T2', 'TRUTH_NET', 'S34', '*')]),
    ('DZ', 1, 'E1', ('S09.in_force_at_settle_off',), 'ETH', 'all', 'mul', 100, [('PAIR', 'DAY_TO_DAY', 'Z_MAX', 'E1', 'S09.in_force_at_settle_off', 'ETH')]),
    ('DL', 1, 'A6', ('S07',), 'BTC', 'all', 'mul', 100, [('PAIR', 'DAY_TO_DAY', 'H_MAX', 'A6', 'S07', 'BTC')]),
    ('DH', 1, 'C4', ('S08',), 'BTC', 'all', 'mul', 1000, [('PAIR', 'DAY_TO_DAY', 'H_MAX', 'C4', 'S08', 'BTC')]),
    ('BK1', 0, 'WORDS', ('LONGBOOK',), 'AAVE', 'firstfid', 'kadd', -3600 * US, [('D1', 'LOOKAHEAD', 'L3', 'WORDS', 'LONGBOOK', 'AAVE')]),
    ('BK2', 1, 'WORDS', ('STREAK',), 'AAVE', 'firstfid', 'kadd', -8 * 86400 * US, [('D2', 'LOOKAHEAD', 'L3', 'WORDS', 'STREAK', 'AAVE')]),
    ('CP1', 1, 'TRUTH_COPIES', ('S46',), '*', 'all', 'mul', 1000, [('PAIR', 'DAY_TO_DAY', 'S_COPY', 'TRUTH_COPIES', 'S46', '*')]),
    ('HC1', 1, 'HEALTH', ('C3.S01.zero',), 'BTC', 'all', 'add', 500, [('PAIR', 'DAY_TO_DAY', 'S_COUNT', 'HEALTH', 'C3.S01.zero', 'BTC')]),
]   # v19: BK1 and BK2 the BOOK check (a count's newest input at the fire; STREAK's walk), CP1 a copy (S_COPY), HC1 a HEALTH count (S_COUNT)


def _sel(pl, f, k600, st):
    if f[0] not in pl[3] or (pl[4] != '*' and f[1] != pl[4]):
        return False
    sel = pl[5]; a = int(f[2])
    if sel == 'k600':
        return a == k600
    if sel == 'all':
        return True
    if st.get(pl[0]):
        return False
    if sel == 'nz600':
        return a >= k600 and not f[6] and _fv(f[3]) not in (None, 0.0)
    if sel == 'firstfid':
        return 'fid=' in f[7]
    if sel == 'firstv':
        return f[3] != '' and _fv(f[3]) is not None
    return False


def _apply(pl, f, st):
    """the change of plant pl on the row f (a list): the row's (value, known_at, reason) before it, or False"""
    op, arg = pl[6], pl[7]; before = (f[3], f[4], f[6])
    if op == 'kadd':
        f[4] = str(int(f[4]) + arg)
    elif op == 'kblank':
        f[4] = ''
    elif op == 'empty':
        f[3] = ''; f[6] = arg
    elif op in ('add', 'mul', 'vmap'):
        x = _fv(f[3])
        if x is None:
            return False
        if op == 'vmap':
            if x != arg[0]:
                return False
            st[pl[0] + ':seen'] = st.get(pl[0] + ':seen', 0) + 1
            if st[pl[0] + ':seen'] <= arg[2]:
                return False
            f[3] = arg[1]
        else:
            f[3] = '%.12g' % (x + arg if op == 'add' else x * arg)
    return before


def plant_part(src, dst, F, P, plants, log):
    """the part P of folder F with its plants: every other row byte for byte; its manifest's last row with the new file and text sha16"""
    k600 = V17.d0_us(F[:8]) + 600 * 60 * US; st = {}; th = hashlib.sha256(); out = os.path.join(dst, P + '.tsv.gz'); n = 0
    names = set(nm for pl in plants for nm in pl[3])
    with gzip.open(os.path.join(src, P + '.tsv.gz'), 'rt', encoding='utf-8', newline='') as fi, open(out, 'xb') as fo:
        with gzip.GzipFile(filename='', mode='wb', fileobj=fo, mtime=0) as go:
            for line in fi:
                n += 1
                if n > 2 and line[:line.find('\t')] in names:
                    f = line[:-1].split('\t') if line.endswith('\n') else line.split('\t')
                    if len(f) >= 8:
                        for pl in plants:
                            if _sel(pl, f, k600, st):
                                b = _apply(pl, f, st)
                                if b is not False:
                                    st[pl[0]] = st.get(pl[0], 0) + 1
                                    if st[pl[0]] <= 3:
                                        log.append((pl[0], F, P, f[0], f[1], f[2], '|'.join(b), '|'.join((f[3], f[4], f[6]))))
                        line = '\t'.join(f) + ('\n' if line.endswith('\n') else '')
                b = line.encode('utf-8'); th.update(b); go.write(b)
    for pl in plants:
        log.append((pl[0], F, P, ' '.join(pl[3]), pl[4], '', 'rows changed', str(st.get(pl[0], 0))))
    with open(os.path.join(src, 'parts', P + '.manifest.tsv'), encoding='utf-8') as fh:
        lines = [l.rstrip('\n') for l in fh if l.strip()]
    hdr = lines[0].split('\t'); last = lines[-1].split('\t')
    last[hdr.index('file_sha16')] = _sha16(out); last[hdr.index('text_sha16')] = th.hexdigest()[:16]
    with open(os.path.join(dst, 'parts', P + '.manifest.tsv'), 'x', encoding='utf-8') as fh:
        fh.write('\n'.join(lines[:-1] + ['\t'.join(last)]) + '\n')


def _copy(a, b):
    with open(a, 'rb') as fi, open(b, 'xb') as fo:
        shutil.copyfileobj(fi, fo, 1 << 22)


def plant_main():
    """W/root_c: copies of the two final folders (every part and parts/ file); W/root_b: the same with the PLANTS; W/PLANTS_V1.tsv"""
    W = opt('--work'); root = opt('--root') or V17.first_dir(V17.ROOTS); t0 = time.time(); log = []
    args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and sys.argv[i - 1] not in OPTS]
    Fs = (args[0], args[1]); os.makedirs(W)
    for sub in ('root_c', 'root_b'):
        for i, F in enumerate(Fs):
            src = os.path.realpath(os.path.join(root, F)); dst = os.path.join(W, sub, F); os.makedirs(os.path.join(dst, 'parts'))
            mine = [pl for pl in PLANTS if sub == 'root_b' and pl[1] == i]; pp = sorted(set(pl[2] for pl in mine))
            for fn in sorted(os.listdir(src)):
                if os.path.isfile(os.path.join(src, fn)) and not (fn.endswith('.tsv.gz') and fn[:-7] in pp):
                    _copy(os.path.join(src, fn), os.path.join(dst, fn))
            for fn in sorted(os.listdir(os.path.join(src, 'parts'))):
                if not (fn.endswith('.manifest.tsv') and fn[:-13] in pp):
                    _copy(os.path.join(src, 'parts', fn), os.path.join(dst, 'parts', fn))
            for P in pp:
                plant_part(src, dst, F, P, [pl for pl in mine if pl[2] == P], log)
            print('PLANTED %s/%s from %s: %d plants in %s (%.1f s)' % (sub, F, src, len(mine), ' '.join(pp) or 'none', time.time() - t0)); sys.stdout.flush()
    with open(os.path.join(W, 'PLANTS_V1.tsv'), 'x') as fh:
        fh.write('# PLANTS_V1 (day_complete_v19 --plant, %s, %s %s): %s/root_c the clean copies of %s, root_b the same with the planted breaks\n' % (
            datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'), os.path.basename(os.path.abspath(__file__)), V17.sha16(os.path.abspath(__file__)), W, ' '.join(Fs)))
        fh.write('plant\tfolder\tpart\tname\tcoin\tas_of_us\tbefore (value|known_at|reason)\tafter\n')
        for r in log:
            fh.write('\t'.join(str(x) for x in r) + '\n')
    print('PLANT DONE in %.1f s; %d log rows in %s' % (time.time() - t0, len(log), os.path.join(W, 'PLANTS_V1.tsv')))


CARD_ED = re.compile(r'\b(CARD_[A-Z0-9_]+_V)\d+\.md\b')                # v19: a card's edition, read as V* by the proof's comparisons


def _rows(p, cards=True):
    """a register's rows, headers aside, as tuples; the seconds of a run and the _r<n> of a folder name taken out; v19: with cards, a
    card's edition read as V* (v17's rows name the newest card of a producer, which moves when a lane installs a card between runs)"""
    out = []
    with open(p, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            if line.startswith('#') or line.startswith('check\t'):
                continue
            x = [re.sub(r'\b(\d{8})_r\d+\b', r'\1', y) for y in line.rstrip('\n').split('\t')]
            if cards:
                x = [CARD_ED.sub(r'\1*.md', y) for y in x]
            if len(x) > 6 and x[0] == 'PART':
                x[6] = re.sub(r'; (scanned|cache) in [0-9.]+ s$', '', x[6])
            if len(x) > 6 and x[0] == 'LOOKAHEAD':
                x[6] = re.sub(r' in [0-9.]+ s$', '', x[6]).replace('lah_lookahead_v1', 'lah_lookahead_v*').replace('lah_lookahead_v2', 'lah_lookahead_v*')
            out.append(tuple(x))
    return out


def prove_main():
    """v19: W/real (the final folders), W/clean (root_c), W/broken (root_b), each a run of this file on the same pair, and W/old (this
    file on the copies of the folders v18 judged): every plant caught; the clean copy equal to the real days; W/old against v18's
    registers (--v18reg) and table (--v18full): every v18 row kept but the BOOK rows (O1 A: the WORDS rows L3 and L4, the LOOKAHEAD
    SUMMARY; every new L3 FAULT row on a BOOK family) and the copies and HEALTH counts judged through their source (O3 A: S_COPY and
    S_COUNT, each keeping v17's words, and the DAY TO DAY SUMMARY). Every comparison reads a card's edition as V* (CARDS lines count the rows
    that differ only so). The result into W/PROOF_V1.txt, its last line HCK2 PROOF PASS or FAIL"""
    W = opt('--work'); v18r = opt('--v18reg'); v18t = opt('--v18full'); L = []; ok = True
    ds = sorted(m.group(1) for m in (re.match(r'DAY_COMPLETE_(\d{8})_V1\.tsv$', os.path.basename(p)) for p in glob.glob(os.path.join(W, 'real', 'reg', '*.tsv'))) if m)
    nm = {'D1': 'DAY_COMPLETE_%s_V1.tsv' % ds[0], 'D2': 'DAY_COMPLETE_%s_V1.tsv' % ds[1], 'PAIR': 'DAY_COMPLETE_%s_%s_V1.tsv' % (ds[0], ds[1])}
    R = dict((run, dict((k, _rows(os.path.join(W, run, 'reg', n))) for k, n in nm.items())) for run in ('real', 'clean', 'broken', 'old'))
    L.append('PROOF of %s %s (%s): runs real, clean, broken and old under %s; v18 %s, %s' % (os.path.basename(os.path.abspath(__file__)), V17.sha16(os.path.abspath(__file__)),
             ' '.join(ds), W, v18r, v18t))
    for k in nm:
        a, b = collections.Counter(R['real'][k]), collections.Counter(R['clean'][k]); d = (a - b) + (b - a); ok = ok and not d
        L.append('CLEAN %s: real %d rows, clean copy %d rows, %d differ' % (k, sum(a.values()), sum(b.values()), sum(d.values())))
        L += ['  differs: ' + '\t'.join(x)[:300] for x in list(d)[:5]]
    for pl in PLANTS:
        for sc, check, rule, P, name, coin in pl[8]:
            f = lambda rows: [x for x in rows if x[:5] == (check, rule, P, name, coin) and x[7] == 'FAULT']
            hit, was = f(R['broken'][sc]), f(R['real'][sc]); c = bool(hit) and not was; ok = ok and c
            L.append('PLANT %s (%s %s %s %s): %s %s %s %s %s: %s, broken %d rows, real %d%s' % (pl[0], pl[2], ' '.join(pl[3]), pl[4], pl[6], sc, check, rule, P, name + (' ' + coin if coin else ''),
                     'CAUGHT' if c else 'NOT CAUGHT', len(hit), len(was), (': ' + hit[0][5] + ' | ' + hit[0][6][:240]) if hit else ''))
    for k in nm:
        rk = set(x[:6] for x in R['real'][k] if x[7] == 'FAULT'); new = [x for x in R['broken'][k] if x[7] == 'FAULT' and x[:6] not in rk]
        L.append('BROKEN %s: %d FAULT rows the real days do not hold (the plants and their effects)' % (k, len(new)))
        L += ['  ' + '\t'.join(x[:6]) + '\t' + x[6][:200] for x in new[:60]]
    book = lambda x: (x[0] == 'LOOKAHEAD' and x[2] == 'WORDS' and x[1] in ('L3', 'L4')) or (x[0] == 'SUMMARY' and x[1] == 'LOOKAHEAD')
    for k in nm:
        v18 = _rows(os.path.join(v18r, nm[k])); a, b = collections.Counter(v18), collections.Counter(R['old'][k]); miss, extra = a - b, b - a
        ra_, rb_ = collections.Counter(_rows(os.path.join(v18r, nm[k]), False)), collections.Counter(_rows(os.path.join(W, 'old', 'reg', nm[k]), False))
        norm = lambda x: tuple(CARD_ED.sub(r'\1*.md', y) for y in x); c18 = [x for x in (ra_ - rb_).elements() if norm(x) not in miss]
        c19 = [x for x in (rb_ - ra_).elements() if norm(x) not in extra]
        L.append('CARDS %s: %d v18 rows equal v19 rows but for the card edition v17 names (v18 %s; v19 %s)' % (k, len(c18), ' '.join(sorted(set(
                 m.group(0) for x in c18 for y in x for m in CARD_ED.finditer(y)))) or '-', ' '.join(sorted(set(m.group(0) for x in c19 for y in x for m in CARD_ED.finditer(y)))) or '-'))
        if k != 'PAIR':
            other = [x for x in list(miss.elements()) + list(extra.elements()) if not book(x)]
            newf = [x for x in extra.elements() if x[0] == 'LOOKAHEAD' and x[1] == 'L3' and x[7] == 'FAULT']
            nonbook = [x for x in newf if re.split(r'[./]', x[3], 1)[0] not in BOOK_FAMS]
            lost = [x for x in miss.elements() if x[0] == 'LOOKAHEAD' and x[1] == 'L3' and x[7] == 'FAULT']
            good = not other and not nonbook and not lost; ok = ok and good
            fams = collections.Counter(re.split(r'[./]', x[3], 1)[0] for x in newf)
            L.append('V18 %s: v18 %d rows, %d of them in v19 as written; the BOOK rows differ: v18 %d, v19 %d; new L3 FAULT rows %d (BOOK families %s), '
                     'not BOOK %d; v18 L3 FAULT rows lost %d; other differences %d: %s' % (k, sum(a.values()), sum(a.values()) - sum(miss.values()), sum(miss.values()),
                     sum(extra.values()), len(newf), dict(fams), len(nonbook), len(lost), len(other), 'OK' if good else 'NOT AS v18'))
            L += ['  v18 only: ' + '\t'.join(x)[:300] for x in list(miss.elements()) if x[1] != 'L3' or x[7] != 'NOTE'][:6]
            L += ['  v19 only: ' + '\t'.join(x)[:300] for x in list(extra.elements()) if x[1] != 'L3' or x[7] != 'FAULT'][:8]
            L += ['  not as v18: ' + '\t'.join(x)[:300] for x in (other + nonbook + lost)[:8]]
            continue
        idx = collections.defaultdict(list)
        for y in extra.elements():
            idx[(y[0], y[2], y[3], y[4], y[5])].append(y)
        moved = collections.Counter(); bad = []
        for x in miss.elements():
            w0 = x[6].split(' || v17: ', 1)[1] if ' || v17: ' in x[6] else None
            cand = [y for y in idx.get((x[0], x[2], x[3], x[4], x[5]), []) if y[1] in ('S_COPY', 'S_COUNT') and w0 is not None and y[6].endswith(' || v17: ' + w0)]
            if x[0] == 'DAY_TO_DAY' and x[2] in ('TRUTH_COPIES', 'HEALTH') and cand:
                moved[(x[1], x[7], cand[0][1], cand[0][7])] += 1; idx[(x[0], x[2], x[3], x[4], x[5])].remove(cand[0])
            elif x[0] != 'SUMMARY' or x[1] != 'DAY_TO_DAY':
                bad.append(x)
        left = [y for v in idx.values() for y in v if not (y[0] == 'SUMMARY' and y[1] == 'DAY_TO_DAY')]; ok = ok and not bad and not left
        L.append('V18 PAIR: v18 %d rows, %d in v19 as written; judged through their source (O3 A): %d rows (%s); v18 rows not found %d; v19 rows not matched %d' % (
            sum(a.values()), sum(a.values()) - sum(miss.values()), sum(moved.values()), ', '.join('%s %s to %s %s %d' % (k4 + (n,)) for k4, n in sorted(moved.items())), len(bad), len(left)))
        L += ['  not found: ' + '\t'.join(x)[:300] for x in bad[:5]] + ['  not matched: ' + '\t'.join(x)[:300] for x in left[:5]]
        sa = [x for x in v18 if x[0] == 'SUMMARY']; sb = [x for x in R['old'][k] if x[0] == 'SUMMARY']
        L.append('  SUMMARY v18: %s; v19: %s' % (' '.join('%s %s %s' % (x[1], x[5], x[6]) for x in sa), ' '.join('%s %s %s' % (x[1], x[5], x[6]) for x in sb)))
    if v18t:
        tb = os.path.join(W, 'old', 'full', 'DAY_TO_DAY_%s_%s_V1.tsv.gz' % (ds[0], ds[1])); s1, s2 = _sha16(v18t), _sha16(tb); ok = ok and s1 == s2
        L.append('TABLE: v18 %s %s, v19 on the same folders %s %s: %s' % (v18t, s1, tb, s2, 'EQUAL' if s1 == s2 else 'DIFFERENT'))
    for k in nm:
        L.append('REAL %s: %s' % (k, ' '.join('%s %s (%s)' % (x[1], x[5], x[6]) for x in R['real'][k] if x[0] == 'SUMMARY')))
    L.append('HCK2 PROOF PASS' if ok else 'HCK2 PROOF FAIL')
    with open(os.path.join(W, 'PROOF_V1.txt'), 'x') as fh:
        fh.write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
