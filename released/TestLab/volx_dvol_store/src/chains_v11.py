#!/usr/bin/env python3
# chains_v11.py (TESTLAB lab, builder2, volx_dvol_store V1.0; Baker's ask from the lab owner's DVOL ruling A1) = chains_v10.py
# 39df96a6cb8fb917 with ONE change: --dvol-store PATH (no default). Given, every job of a chain holding VOLX (VOLX, COMBO3,
# COMBO4) passes --stores deribit_dvol=PATH to addon_day_v3 (the A= line, or the addon_day call of a light block), checks the
# store before the first addon_day call ([ -d PATH ] or exit 8), writes the line DVOL STORE PATH into run.log, and carries
# --dvol-store PATH into every trap re-call. PATH must be absolute, of letters, digits and _ . / - only, and an existing folder,
# else exit 2 before anything is filed. Not given: every text is v10's. Its traps call chains_v11 itself (me). v10 follows.
# (ruling volx_dvol_store_2: v10's docstring below stands unchanged.)
"""chains_v10.py (LAYERS, 28 Oct 2026; asked for by the owner, under 30 minutes) = chains_v8.py
29e51d70ab8614a6 with ONE change: NO taskpolicy -b in the jobs it files (background priority made the steps about 9x slower: J20262942
26 Oct: the layer 0 pool 361 s before it, 3391 s and 3247 s on 24, 25 Oct with it); every job keeps its nice. Its traps call chains_v10
itself (me). (chains_v9.py in this folder is NOT this line: another seat's HL candidate.)
v10b (28 Oct): FLOWX's aggTrades roots begin with ${DATA_DRIVE}/feed_union_y26/aggtrades_um (our recorder's aggTrades, FEEDDAY_V2). v8 follows.
chains_v8.py (LAYERS, 23 Oct 2026; LAB1 RULINGS 05:24:22Z and 05:25:08Z: the X1 burst of 22 Oct (COMBO3 8 parts at once) made the live layer late)
= chains_v7.py 9b471562804fb7de with TWO changes: (1) --quota N: at most N parts of a producer in flight (min with QUOTA; 0 = the table, as v7),
carried into every trap and refill this tool writes; (2) every job it files re-runs itself under /usr/sbin/taskpolicy -b (background disk and CPU
priority; its TMPDIR is already on WDBLACK, $CH/tmp). Its traps call chains_v8 itself. v7 follows.
chains_v7.py (LAYERS, 22 Oct 2026; the owner 09:37 Berlin: the daily build) = chains_v6.py b2b7caf7cb8b566e (team/LAYERS/scripts/producers_v5)
with ONE change: every job runs team/LAYERS/scripts/producers_v6/addon_day_v3.py (LAST_OK = the day before today, UTC) in place of
addon_day_v2.py (LAST_OK fixed 20261019); me = this file. v6's header follows.
chains_v6.py (LAYERS, 22 Oct 2026) = chains_v5.py edb2c326f3cf7759 (team/LAYERS/scripts/producers_v4) with, LAB1 22:30:29Z RULE
"POSX1 before FLOWX (PCT path)":
  1. a FLOWX a job's trap runs file_a POSX1 20260721 20261019 FIRST, on POSX1's own Seller root (POSX1_SELLER, the union), then FLOWX's;
  2. FLOWX files nothing while POSX1 has a part waiting (a POSX1 day of 20260721..20261019 with its PLAN.json and base built and a
     part neither done (PART.json) nor claimed): posx1_waits();
  3. trap() appends --seller only to a call that names none (v5 appended the job's root to every call).
  me = this file. v5's header follows.
chains_v5.py (LAYERS, 21 Oct 2026) = chains_v4.py 3df737a5ebb234fb (team/LAYERS/scripts/producers_v3) with ONE change, LAB1 21:02:23Z
"run FLOWX b day by day through the tool": a FLOWX b job LOOPS (at most 60 passes): stage b; when it ends rc 3 and FAILED.json names
FLOWX on a day D, team/LAYERS/scripts/flowx_v1/flowx_accept_v1.py (LAB1 rule (a), R2b) is run on D: ACCEPT moves FAILED.json aside
(FAILED.json.aside_LAYERS_accepted_<D>_<UTC>, nothing deleted) and stage b runs again; REFUSE or any other end stops the loop, named
(held for EDGE1). Every accepted day is one line in the receipt (FLOWX_ACCEPTED). Other chains unchanged. me = this file. v4 follows.
chains_v4.py (LAYERS, 21 Oct 2026) = chains_v3.py a6b86252b39a6e6f (team/LAYERS/scripts/producers_v2) with, the owner 21:52 Berlin
"FLOWX AND POSX also get built tonight, just after the other producers":
  1. POSX1 = POSX alone, a split chain like COMBO3 (root work_P1/X1_POSX1, b lane Q_V16), its plan job seeding the root ONCE from
     COMBO4's 20260719 POSX state (seed3 now takes any chain of SEEDED: COMBO3, POSX1).
  2. FLOWX is no longer HELD (v1..v3 HOLD = {FLOWX}: its parts took no lane while others had work).
  3. a FLOWX or POSX1 a job refills itself alone over its own range, as COMBO3 (SELF).
  me (the trap's re-call) = this file. v3's header follows.
chains_v3.py (LAYERS, 21 Oct 2026) = chains_v2.py 613028e570f4765f (team/LAYERS/scripts/producers_v1) with THREE changes, the owner 21:00
Berlin "leave posx out and build the other three, then PCT and BAND; then build POSX and FLOWX correct":
  1. COMBO3 = BOOKX, COST, VOLX (COMBO4 less POSX; none of the three reads POSX: their NEEDS), state root work_P1/X1_COMBO3, its b lane
     Q_V12; its plan job seeds the root ONCE from COMBO4's 20260719 state of each of the three (MANIFEST, SEAL, the files the MANIFEST
     names, the stats; cp -n), after checking the 3 SEALs are there (rc 3 if not).
  2. file_a takes a split day: the day's base is built when part BASE or any BASE.<G> part has its index.json (v2 asked BASE only, so
     no day from 20 Jul would ever get an a job).
  3. a COMBO3 a job's trap refills COMBO3 alone over its own range (v2 refilled every split chain over 20260310..20260719).
  me (the trap's re-call) = this file. v2's header follows.
chains_v2.py (LAYERS, 21 Oct 2026, PAPER F258) = team/PRODUCERS/code/chains_v1.py a83f413ee3ec313a (LAB2) with ONE change, THE SELLER ROOT:
v1 writes --seller /Volumes/Expansion/volat_archive/pulled_20260910_eramap/seller into every job; the days from 20 Jul 2026 are in the union root
${HOME_DIR}/volat_store/seller_union_y26 (the year build's, ADR-YEAR-04). v2 takes --seller (default: v1's root, so v1's ranges are
unchanged) and carries it into every job it writes; and it runs addon_day_v2.py (the split BASE day, LAYERS 21 Oct) in place of
addon_day_v1.py and into its own re-calls (the trap of a split chain calls v2 with --seller). The
owner 19:30 Berlin: the producers to 19 Oct tonight. v1's header follows.
chains_v1.py (LAB2, kanban N2 THE ONE COMMAND for the producers; EDGE1 reviews; for team/PRODUCERS/code): files the producer chains
of a day range on the runner, one lane a producer (the lane is the chain: its days in date order, each after its own D-1 CARRY,
EDGE1 11:36:05Z), on addon_day_v1 edit 35 (N1: --lab-days and --lab-out = lab_days, X1.<P> written straight, no Parquet).
  launch [--from 20260310] [--to 20260719] [--only P,..] [--split BOOKX,COST,FLOWX] [--block 10] [--parts 4] [--dry] [--runner R]
     a LIGHT chain: blocks of --block days, each one job (addon_day over the block), filed at once in its lane in date order;
     a SPLIT chain (phase A too slow for one lane, EDGE1 12:13:10Z): one plan job in its lane (--stage plan, a PLAN.json a day),
     whose trap files the --stage a jobs (file_a) over the POOL lanes; every a job's trap files more a jobs and one --stage b job
     (file_b) in the chain lane; b runs every ready day in date order (rc 4 'parts not all done yet' is not a failure).
  file_a P D1 D2 / file_b P D1 D2 / plan P D1 D2: the steps above, by hand too.
The first block of a range starting 20260310 seeds the chain's state root (${DATA_DRIVE}/judge_scratch/work_P1/X1_<P>) with RUN6's
20260309 MANIFEST, Parquet tail, the files the MANIFEST names (CARRY, fit, stats, raw check) and 40 days of stats (cp -n).
The producer file of a chain is the one RUN6's 20260309 manifest names, checked by sha16 in every job (rc 9 on a mismatch).
Claims: ${DATA_DRIVE}/judge_scratch/work_P1/claims/<P>_<D>_<K>.a with O_EXCL (an a job never filed twice; a failed one retried by
name). No rm, sleep, timeout, git in any job (refused when filing). Receipts team/PRODUCERS/receipts/q_<J>."""
import argparse, datetime, fcntl, json, os, re, sys, time
SELLER = '/Volumes/Expansion/volat_archive/pulled_20260910_eramap/seller'   # v2: set by --seller in main()
DVOL = ''   # v11: the DVOL store of --dvol-store ('': not given, v10's texts)

FX = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics'
SEATS = FX + '/team/BED/seats'
CHAINS = {  # producer: (lane, file, sha16 from RUN6 MANIFEST_X1_20260309_<P>.tsv 'code')
    'BOOKX': ('Q_V12', SEATS + '/EDGE1/landed/bookx_ed2_20261020/prod_BOOKX_v1_ed2.py', '75d4d62619cdf181'),   # EDGE1 LANDED 17:20:19Z (BED PASS 17:17:04Z): ed2, the same integers; was v1 c9bfaace (COST still imports v1)
    'COST': ('Q_V13', SEATS + '/EDGE1/landed/producers_20261019/prod_COST_v1.py', '38e26314840d49c5'),
    'FLOWX': ('Q_V14', SEATS + '/EDGE1/landed_flowx_ed4_20261019/prod_FLOWX_v1.py', '15dddf989e22e662'),
    'LIQX': ('Q_V15', SEATS + '/PB5/addon/prod_LIQX_v1_ed2.py', 'ab82a7fd819199ca'),
    'POSX': ('Q_V16', SEATS + '/EDGE1/landed_posx_20261019/prod_POSX_v1_ed4.py', 'd46cb7263ae43bee'),
    'RETX': ('Q_V17', SEATS + '/PB3/addon/prod_RETX_v1.py', 'd05729a9bcfc76de'),
    'VOLX': ('Q_V18', SEATS + '/PB3/addon/prod_VOLX_v1.py', 'a72bcf144dc1d06d')}


def shift(D, k):
    return int((datetime.datetime.strptime(str(D), '%Y%m%d') + datetime.timedelta(days=k)).strftime('%Y%m%d'))


def days_of(a, b):
    out, d = [], a
    while d <= b:
        out.append(d); d = shift(d, 1)
    return out


def blocks(a, b, n):
    out, d = [], a
    while d <= b:
        e = min(shift(d, n - 1), b); out.append((d, e)); d = shift(e, 1)
    return out


AGG = 'export VOLAT_AGGTRADES=${DATA_DRIVE}/feed_union_y26/aggtrades_um:/Volumes/Expansion/volat_archive/aggtrades_um:/Volumes/SEAGATE8/volat_archive/aggtrades_um_dl_20261020\n'   # v10b (28 Oct, QUANT 08:30:15Z): OUR recorder's daily aggTrades (FEEDDAY_V2, feedagg_v1) FIRST; the reader takes a DAILY zip in any root before a monthly one; the same daily name in two roots with other bytes is BROKEN (named)   # FLOWX's aggTrades store (EDGE1 12:34:29Z, team/PRODUCERS README P2)
GUARD = FX + '/team/BED/seats/TREE/scripts/meaning/guard_rss_v2.py'   # TREE's RSS guard (polls 0.05 s, kills at the cap, rc 137, PEAK_MB)


def body(P, d1, d2, first, code, workers=1, cap_mb=0):
    lane, prod, sha = CHAINS[P]
    seed = ''
    if first:
        seed = ('echo "SEED from RUN6 20260309"; mkdir -p $CH/day=20260309\n'
                'cp -n $R6/day=20260309/MANIFEST_X1_20260309_%(P)s.tsv $R6/day=20260309/%(P)s.parquet $CH/day=20260309/\n'
                'for rel in $(awk -F"\\t" \'/^# files/{f=1;next} f && $1!="kind" && NF==4 {print $2}\' $R6/day=20260309/MANIFEST_X1_20260309_%(P)s.tsv); do mkdir -p $(dirname $CH/$rel); cp -n $R6/$rel $CH/$rel; done\n'
                'if [ -d $R6/stats/%(P)s ]; then mkdir -p $CH/stats/%(P)s; for k in $(seq 1 40); do d=$(date -j -v-${k}d -f %%Y%%m%%d 20260309 +%%Y%%m%%d); [ -f $R6/stats/%(P)s/$d.npz ] && cp -n $R6/stats/%(P)s/$d.npz $CH/stats/%(P)s/; done; fi\n'
                'echo "seeded: $(ls $CH/carry/%(P)s 2>/dev/null | wc -l) carry, $(ls $CH/stats/%(P)s 2>/dev/null | wc -l) stats"\n') % dict(P=P)
    return ('PY=${HOME_DIR}/dev/venvs/analyst/bin/python3\nFX=%(FX)s\nH=%(code)s\nHR=$FX/team/PRODUCERS/code/readers\nL3=$FX/team/LAB3/code\n'
            'CH=${DATA_DRIVE}/judge_scratch/work_P1/X1_%(P)s\n'
            'R6=${DATA_DRIVE}/volat_addon_run6/X1\nROS=${DATA_DRIVE}/judge_scratch/work_ARCH/roots/root_year52/volat-agent/forensics\n'
            'LD=${HOME_DIR}/volat_store/lab_days\nexport PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 TMPDIR=$CH/tmp\nmkdir -p $CH/tmp\n%(agg)s'
            'echo "P1 chain %(P)s block %(d1)d..%(d2)d (lane %(lane)s)"\n'
            'got=$(shasum -a 256 %(prod)s | cut -c1-16); echo "producer %(prod)s $got (want %(sha)s)"\n'
            '[ "$got" = "%(sha)s" ] || { echo "PRODUCER FILE CHANGED: stop"; exit 9; }\n'
            'shasum -a 256 $FX/team/LAYERS/scripts/producers_v6/addon_day_v3.py $H/x1_lab_v2.py $H/x1_part_v4.py | cut -c1-16,65-\n%(seed)s'
            '%(dvl)s(cd $CH && %(guard)s$PY -B $FX/team/LAYERS/scripts/producers_v6/addon_day_v3.py --from %(d1)d --to %(d2)d --producers %(prod)s --x1 $CH --tmp $CH/tmp_$J --raw $CH/raw '
            '--seller %(seller)s --rosters $ROS --workers %(workers)d --arrow-threads 4 --chunk 1 '
            '--lab-days $LD --lab-out $LD --lab3-code $L3%(dva)s > $RC/addon.log 2>&1); rca=$?\n'
            'grep -E "DONE|FAIL|ADDON PASS|RAW|Error|Refused|refused|Trace|PEAK" $RC/addon.log | cut -c1-240; echo "addon rc $rca"\n'
            'for d in %(dl)s; do [ -f $LD/day=$d/X1.%(P)s/index.json ] && echo "PART X1.%(P)s $d built" || echo "PART X1.%(P)s $d NOT BUILT"; done\n'
            'exit $rca\n'
            % dict(dvl=dvol_lines(P), dva=dvol_args(P), seller=SELLER, FX=FX, P=P, d1=d1, d2=d2, lane=lane, prod=prod, sha=sha, seed=seed, code=code, agg=AGG if P == 'FLOWX' else '', workers=workers, guard=('$PY -B %s %d -- ' % (GUARD, cap_mb)) if cap_mb else '', dl=' '.join(str(x) for x in days_of(d1, d2))))



RUNNER = '${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner'
RECEIPTS = os.environ.get('CHAINS_RECEIPTS', '/team/PRODUCERS/receipts')   # until the landing: the launcher's seat (CHAINS_RECEIPTS=/team/LAB3/LAB2/receipts)
POOL = ['Q_V8', 'Q_V9', 'Q_V10', 'Q_V11', 'Q_V13', 'Q_V15', 'Q_V17', 'Q_V19', 'Q_V20', 'Q_V1', 'Q_V2', 'Q_V5', 'Q_V7']   # LAB1 20261020T162634Z: same 13 lanes, the 14-slot runners (V8..V20, started 19 Oct) FIRST: V1, V2 (runners of 5 Oct: 6 heavy slots) and V5, V7 (9 Oct: 8) hold on locks 1..6/1..8 while 7..14 are free; they come last until restarted on the current file;   # 13 lanes: LAB1 15:23:35Z (19 -> 14, the thrash), 15:32:06Z (V4, V6, V21 are EDGE2's PCT; HEAVY, BUILD out), b8449bb1 15:44:02Z (V3 out: the lab door's server)
COMBO = {'BOOKXCOST': ('Q_V12', ['BOOKX', 'COST']), 'COMBO4': ('Q_V16', ['BOOKX', 'COST', 'POSX', 'VOLX']),
         'COMBO3': ('Q_V12', ['BOOKX', 'COST', 'VOLX']),   # v3: COMBO4 less POSX (the owner 21:00 Berlin)
         'POSX1': ('Q_V16', ['POSX'])}   # v4: POSX alone from 20 Jul (the owner 21:52 Berlin)   # COMBO4: LAB1 15:16:54Z (a), one pass reads each stream once
SWITCH = 20260515                                     # COMBO4 from S: the 3 chains end at S-1 (LAB2 15:23:37Z plan)
ENDS = {q: shift(SWITCH, -1) for q in ('BOOKXCOST', 'POSX', 'VOLX')}   # EDGE1 item 5: the day before S by the calendar
S1 = shift(SWITCH, -1)                               # 20260514
A_MEM = {'COMBO4': {1: 14300, 2: 14300, 3: 10800, 4: 9400, 5: 9200, 6: 8200, 7: 8100, 8: 7900, 9: 7400, 10: 7200, 11: 7800, 12: 7500, 13: 6900}}   # rule 0.7 after S56 (EDGE1 18:24:38Z): max peak of 12 to 14 real parts per number (receipts after 18:24:18Z, LAB2 18:43Z) + 20 pct
A_MEM['COMBO3'] = dict(A_MEM['COMBO4'])   # v3: COMBO4's peaks (POSX out: the same or less)
SEED3_DAY = 20260719                      # v3: COMBO3 starts on 20260720 from COMBO4's state of this day
POSX1_SELLER = '${HOME_DIR}/volat_store/seller_union_y26'   # v6: POSX1's root (20 Jul on), whatever root the caller has
POSX1_RANGE = (20260721, 20261019)
SEEDED = ('COMBO3', 'POSX1')               # v4: the chains seeded from COMBO4's SEED3_DAY state
SELF = ('COMBO3', 'POSX1', 'FLOWX')        # v4: an a job of these refills itself alone over its own range
SRC = {'BOOKX': 'X1_BOOKXCOST', 'COST': 'X1_BOOKXCOST', 'POSX': 'X1_POSX', 'VOLX': 'X1_VOLX'}   # where each group's state is before S   # EDGE1, LAB1 13:00:35Z, 13:03:10Z: one addon_day call reads the book streams once
QUOTA = {'BOOKXCOST': 16, 'POSX': 12, 'VOLX': 12, 'COMBO4': 24, 'FLOWX': 12, 'COMBO3': 24, 'POSX1': 12}   # v3: COMBO3 as COMBO4   # 20 lanes x cap 2 (LAB1 14:45:11Z)
QMAX = 0   # v8: --quota (0 = the QUOTA table, as v7)
HOLD = set()   # v4: FLOWX not held (the owner 21:52 Berlin). WAS {'FLOWX'}   # LAB1 13:12:15Z (the owner 15:12 Berlin): FLOWX runs LAST, its parts take no lane while the others have work (EDGE1 13:33:52Z item)   # a jobs in flight a split chain (pending + running in the pool): FLOWX's phase A is the longest
B_MEM = {'POSX1': 3000, 'COMBO3': 4400, 'FLOWX': 9200, 'COMBO4': 4400, 'BOOKXCOST': 4000, 'POSX': 3000, 'VOLX': 3000}   # LAB1 15:07:30Z: b declares its peak; POSX, VOLX b light (measured by time -l in the job)            # stage b: the measured peak + 20 percent (EDGE1 13:01:37Z: COST B 5,387 MB, FLOWX B 7.6 GB)


def groups(P):
    return COMBO[P][1] if P in COMBO else [P]


def lane_of(P):
    return COMBO[P][0] if P in COMBO else CHAINS[P][0]
LD = '${HOME_DIR}/volat_store/lab_days'
BAD = re.compile(r'\b(dd|rm|rmdir|sudo|git|sleep|timeout|alarm)\b')


def ch(P):
    return '${DATA_DRIVE}/judge_scratch/work_P1/X1_%s' % P


def has_volx(P):
    """v11: chain P holds VOLX (VOLX, COMBO3, COMBO4), so its jobs read the DVOL store. In: a chain name. Out: bool."""
    return 'VOLX' in groups(P)


def dvol_args(P):
    """v11: ' --stores deribit_dvol=PATH' for a VOLX chain when --dvol-store is given; '' otherwise."""
    return ' --stores deribit_dvol=%s' % DVOL if DVOL and has_volx(P) else ''


def dvol_lines(P):
    """v11: the in-job store check (exit 8 when PATH is gone) and the DVOL STORE line for a VOLX chain; '' otherwise."""
    if not (DVOL and has_volx(P)):
        return ''
    return '[ -d %s ] || { echo "DVOL STORE MISSING %s: stop"; exit 8; }\necho "DVOL STORE %s"\n' % (DVOL, DVOL, DVOL)


SAFE_PATH = re.compile(r'^/[A-Za-z0-9_./-]*$')   # v11 (D7): absolute, no shell character, so it is written unquoted


def check_store(path):
    """v11: refuse with exit 2, before any filing, a --dvol-store PATH that is relative, holds an unsafe character or is no folder.
    In: the argument (None: not given, nothing checked). Out: None, or SystemExit(2) with the message naming PATH on stderr."""
    if path is None:
        return
    if not SAFE_PATH.match(path):
        sys.stderr.write('refused: --dvol-store %s must be an absolute path of letters, digits and _ . / -\n' % path)
        sys.exit(2)
    if not os.path.isdir(path):
        sys.stderr.write('refused: --dvol-store %s is not an existing folder\n' % path)
        sys.exit(2)


def common(P, extra):
    gs = groups(P)
    prods = ','.join(CHAINS[g][1] for g in gs)
    checks = ''.join('got=$(shasum -a 256 %s | cut -c1-16); [ "$got" = "%s" ] || { echo "PRODUCER FILE CHANGED %s $got: stop"; exit 9; }\n'
                     % (CHAINS[g][1], CHAINS[g][2], g) for g in gs)
    return ('PY=${HOME_DIR}/dev/venvs/analyst/bin/python3\nFX=%s\nH=$FX/team/PRODUCERS/code\nL3=$FX/team/LAB3/code\nCH=%s\n'
            'ROS=${DATA_DRIVE}/judge_scratch/work_ARCH/roots/root_year52/volat-agent/forensics\nLD=%s\n'
            'export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 TMPDIR=$CH/tmp\nmkdir -p $CH/tmp $CH/tmp_split\n%s'
            '%s%s'
            'A="--producers %s --x1 $CH --tmp $CH/tmp_split --raw $CH/raw --seller %s '
            '--rosters $ROS --workers 1 --arrow-threads 4 --chunk 1 --lab-days $LD --lab-out $LD --lab3-code $L3%s"\n%s'
            % (FX, ch(P), LD, AGG if P == 'FLOWX' else '', checks, dvol_lines(P), prods, SELLER, dvol_args(P), extra))


def trap(cmds, P=''):
    me = FX + '/team/LAYERS/scripts/producers_v6/chains_v11.py'   # v11 (v10: chains_v10, v8: chains_v8, v7: chains_v7)   # v2: its own home path (the Mac), also when filed from the VM
    return 'trap \'%s\' EXIT\n' % '; '.join('/Library/Frameworks/Python.framework/Versions/3.11/bin/python3 -B %s %s%s%s >> "$RC/next.log" 2>&1' % (me, c, '' if '--seller' in c else ' --seller %s' % SELLER, (' --dvol-store %s' % DVOL) if DVOL and has_volx(P) and '--dvol-store' not in c else '') for c in [x + (' --quota %d' % QMAX if QMAX and ' --quota ' not in x else '') for x in cmds])   # v8: the quota carried   # v6


def file_job(runner, lane, tag, body, mem=3900, minutes=30, dry=False):
    bad = BAD.search(body.replace(DVOL, '') if DVOL else body)   # v11: a word inside the checked store path is no command
    if bad:
        raise SystemExit('refused: %s in the body' % bad.group(0))
    if dry:
        print('DRY %s %s\n%s' % (lane, tag, body)); return 0
    d = os.path.join(runner, 'job_claims')
    n = max([int(x[1:-6]) for x in os.listdir(d) if x.startswith('J') and x.endswith('.claim') and x[1:-6].isdigit() and len(x[1:-6]) == 5] or [18200]) + 1   # 5 digits only: the 8-digit J2026xxxx sort before them and would jump the lane's date order   # one listing, not one try a number (J27673 launch timed out on the mount)
    while True:
        try:
            fd = os.open(os.path.join(d, 'J%d.claim' % n), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644); break
        except FileExistsError:
            n += 1
    os.write(fd, ('PRODUCERS %s %s\n' % (tag, time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))).encode()); os.close(fd)
    name = '%d_judge_PRODUCERS_%s' % (n, tag)
    RC = FX + RECEIPTS + '/q_%d' % n
    txt = ('# JOB %s\n# QUEUE %s (declared minutes: %d; P1 split)\n# WRITES_MB: 200\n# MEM_MB: %d\n# CORES: 2\nset -u\n'   # v10: no taskpolicy -b (the owner 28 Oct)
           'J=%d; export J; RC=%s; mkdir -p "$RC" || exit 6; exec > "$RC/run.log" 2>&1\n'
           'echo "[$(date -u +%%Y-%%m-%%dT%%H:%%M:%%SZ)] JOB $J START"\n%s' % (name, lane, minutes, mem, n, RC, body))
    part = os.path.join(runner, lane, 'IN', '.%d.part' % n)
    with open(part, 'x') as f:
        f.write(txt)
    fin = os.path.join(runner, lane, 'IN', name + '.job.sh')
    if os.path.exists(fin):
        raise SystemExit('exists: ' + fin)
    os.rename(part, fin)
    print('FILED %d %s %s' % (n, lane, tag)); return n


def state_dir(P):
    d = '${DATA_DRIVE}/judge_scratch/work_P1/claims'; os.makedirs(d, exist_ok=True); return d


def pending(runner, lane, pat=''):
    try:
        return [x for x in os.listdir(os.path.join(runner, lane, 'IN')) if x.endswith('.job.sh') and pat in x]
    except OSError:
        return []


SEED = ('R6=${DATA_DRIVE}/volat_addon_run6/X1\n'
        'echo "SEED from RUN6 20260309 (cp -n: kept when there)"; mkdir -p $CH/day=20260309\n'
        'cp -n $R6/day=20260309/MANIFEST_X1_20260309_%(P)s.tsv $R6/day=20260309/%(P)s.parquet $CH/day=20260309/\n'
        'for rel in $(awk -F"\\t" \'/^# files/{f=1;next} f && $1!="kind" && NF==4 {print $2}\' $R6/day=20260309/MANIFEST_X1_20260309_%(P)s.tsv); do mkdir -p $(dirname $CH/$rel); cp -n $R6/$rel $CH/$rel; done\n'
        'if [ -d $R6/stats/%(P)s ]; then mkdir -p $CH/stats/%(P)s; for k in $(seq 1 40); do d=$(date -j -v-${k}d -f %%Y%%m%%d 20260309 +%%Y%%m%%d); [ -f $R6/stats/%(P)s/$d.npz ] && cp -n $R6/stats/%(P)s/$d.npz $CH/stats/%(P)s/; done; fi\n'
        'echo "seeded: $(ls $CH/carry/%(P)s 2>/dev/null | wc -l) carry, $(ls $CH/stats/%(P)s 2>/dev/null | wc -l) stats"\n')


def seed3(P='COMBO3'):
    """v3: COMBO3's root (v4: any chain of SEEDED) from COMBO4's SEED3_DAY state, each of its groups (cp -n: kept when there)"""
    s = 'S0=%d; R=%s; mkdir -p $CH/day=$S0\n' % (SEED3_DAY, ch('COMBO4'))
    s += ''.join('[ -f $R/day=$S0/SEAL_X1_${S0}_%s.tsv ] || { echo "%s seed: %s $S0 not sealed in COMBO4: stop"; exit 3; }\n' % (g, P, g) for g in groups(P))
    s += ''.join('cp -n $R/day=$S0/MANIFEST_X1_${S0}_%s.tsv $R/day=$S0/SEAL_X1_${S0}_%s.tsv $CH/day=$S0/; '
                 'for rel in $(awk -F"\\t" \'/^# files/{f=1;next} f && $1!="kind" && NF==4 {print $2}\' $R/day=$S0/MANIFEST_X1_${S0}_%s.tsv); do mkdir -p $(dirname $CH/$rel); cp -n $R/$rel $CH/$rel; done; '
                 '[ -d $R/stats/%s ] && { mkdir -p $CH/stats/%s; cp -n $R/stats/%s/*.npz $CH/stats/%s/; }\n' % ((g,) * 7) for g in groups(P))
    s += ''.join('echo "seeded %s: $(ls $CH/day=$S0 | grep -c _%s.tsv) day files, $(ls $CH/carry/%s 2>/dev/null | wc -l) carry, $(ls $CH/stats/%s 2>/dev/null | wc -l) stats"\n' % ((g,) * 4) for g in groups(P))
    return s


def base_built(D):
    """v3: D's base is built: part BASE, or any BASE.<G> part (a split day), with its index.json"""
    d = os.path.join(LD, 'day=%d' % D)
    if os.path.isfile(os.path.join(d, 'BASE', 'index.json')):
        return True
    return os.path.isdir(d) and any(n.startswith('BASE.') and '.tmp_' not in n and '.aside_' not in n and os.path.isfile(os.path.join(d, n, 'index.json')) for n in os.listdir(d))


def plan(a):
    rng = '%d %d' % (a.D1, a.D2)
    body = common(a.P, trap(['file_a %s %s --parts %d --cap %d' % (a.P, rng, a.parts, a.cap)], a.P) + (''.join(SEED % dict(P=g) for g in groups(a.P)) if a.D1 == 20260310 else '') +
                  (seed3(a.P) if a.P in SEEDED else '') +   # v4
                  '$PY -B $FX/team/LAYERS/scripts/producers_v6/addon_day_v3.py --stage plan --parts %d --from %d --to %d $A; rcp=$?; echo "plan rc $rcp"; exit $rcp\n'
                  % (a.parts, a.D1, a.D2))
    return file_job(a.runner, lane_of(a.P), 'p1plan_%s_%d' % (a.P, a.D1), body, minutes=10, dry=a.dry)


MEM_BUDGET = 90000   # LAB1 20261020T162634Z: 40,000 -> 90,000 (about 8 COMBO4 a jobs at LAB2's A_MEM of 16:21:54Z, max peak + 20 pct): under 40,000 that A_MEM left 1 a job running (16:25:44Z: 81 pct free, level 1, 18 GB unused, CPU 20 pct idle); the runner's level door (no heavy start above level 2) is the backstop. WAS: LAB1 15:46:14Z RULING HEAVY CAP: the producer a jobs in flight (IN or RUN, any lane) declare at most 40,000 MB in all (replaces the count cap of 3)


def mem_now(runner):
    n = 0
    for ln in os.listdir(runner) if os.path.isdir(runner) else []:
        for sub in ('IN', 'RUN'):
            d = os.path.join(runner, ln, sub)
            if not ln.startswith('Q_') or not os.path.isdir(d):
                continue
            for x in os.listdir(d):
                if '_judge_PRODUCERS_p1a_' in x and x.endswith('.job.sh'):
                    try:
                        head = open(os.path.join(d, x)).read(400)
                    except OSError:
                        continue
                    m = re.search(r'^# MEM_MB: (\d+)', head, re.M)
                    n += int(m.group(1)) if m else 12500
    return n


def sealed():
    return all(os.path.isfile('${DATA_DRIVE}/judge_scratch/work_P1/%s/day=%d/SEAL_X1_%d_%s.tsv' % (SRC[g], S1, S1, g)) for g in groups('COMBO4'))


def posx1_waits(runner):
    """v6: a POSX1 day of POSX1_RANGE with its PLAN.json and base built holds a part neither done nor claimed"""
    tmp = os.path.join(ch('POSX1'), 'tmp_split'); sd = state_dir('POSX1')
    for D in days_of(*POSX1_RANGE):
        pl = os.path.join(tmp, 'day=%d' % D, 'PLAN.json')
        if not os.path.isfile(pl) or not base_built(D):
            continue
        for K in json.load(open(pl))['parts']:
            if not os.path.isfile(os.path.join(tmp, 'day=%d' % D, 'parts', K, 'PART.json')) and not os.path.exists(os.path.join(sd, 'POSX1_%d_%s.a' % (D, K))):
                return True
    return False


def file_a(a):
    with open(os.path.join(state_dir(a.P), 'file_a.lock'), 'a') as lk:   # EDGE1 16:01:29Z item 2: one filer at a time over the budget (all chains share it)
        fcntl.flock(lk, fcntl.LOCK_EX)
        return _file_a(a)


def _file_a(a):
    tmp = os.path.join(ch(a.P), 'tmp_split'); sd = state_dir(a.P); out = 0
    room = {ln: (max(0, a.cap - len(pending(a.runner, ln))) if os.path.isdir(os.path.join(a.runner, ln, 'IN')) else 0) for ln in POOL}   # a lane with no IN is no lane
    mine = sum(len([x for x in os.listdir(os.path.join(a.runner, ln, sub)) if 'p1a_%s_' % a.P in x and x.endswith('.job.sh')])
               for ln in POOL for sub in ('IN', 'RUN') if os.path.isdir(os.path.join(a.runner, ln, sub)))
    if a.P in HOLD:
        print('file_a %s: HELD (FLOWX last)' % a.P); return 0
    if a.P == 'FLOWX' and posx1_waits(a.runner):   # v6: POSX1 before FLOWX (LAB1 22:30:29Z)
        print('file_a FLOWX: POSX1 has a part waiting: FLOWX files nothing'); return 0
    if a.P in ENDS:
        a.D2 = min(a.D2, ENDS[a.P])                       # the chain ends at S-1; COMBO4 does S on
    q = QUOTA.get(a.P, 4)
    if QMAX:
        q = min(q, QMAX)                                  # v8 (LAB1 05:24:22Z): at most --quota parts in flight
    if a.P == 'COMBO4' and not sealed():
        q = 6                                             # EDGE1 item 2: POSX first, few COMBO4 parts until the 4 S-1 SEALs exist
    left = q - mine
    if left <= 0:
        print('file_a %s: its quota %d is in flight' % (a.P, q)); return 0
    used = mem_now(a.runner); blocked = None
    for D in days_of(a.D1, a.D2):
        if blocked is not None and D > blocked:
            break                                         # EDGE1 16:01:29Z item 1: no later day takes the room the oldest waiting part needs
        pl = os.path.join(tmp, 'day=%d' % D, 'PLAN.json')
        if not os.path.isfile(pl) or not base_built(D):   # v3: a split day too
            continue
        for K in sorted(json.load(open(pl))['parts'], key=int):
            if os.path.isfile(os.path.join(tmp, 'day=%d' % D, 'parts', K, 'PART.json')):
                continue
            free = [ln for ln in POOL if room[ln] > 0]
            if not free or out >= left:
                print('file_a %s: pool full (cap %d a lane), %d filed' % (a.P, a.cap, out)); return out
            cl = os.path.join(sd, '%s_%d_%s.a' % (a.P, D, K))
            if os.path.exists(cl):
                continue
            mem = A_MEM[a.P].get(int(K), 8000) if a.P in A_MEM else (12500 if K in ('1', '2') else 4000)
            if used + mem > MEM_BUDGET:
                blocked = D; continue                     # waits for room; only parts of this same day may still fit
            ln = max(free, key=lambda x: room[x])
            refill = ((['file_a POSX1 %d %d --parts %d --cap %d --seller %s' % (POSX1_RANGE + (a.parts, a.cap, POSX1_SELLER))] if a.P == 'FLOWX' else []) +   # v6: POSX1 first
                      ['file_a %s %d %d --parts %d --cap %d' % (a.P, a.D1, a.D2, a.parts, a.cap)] if a.P in SELF else   # v4: SELF refill themselves alone
                      ['file_a %s 20260310 20260719 --parts %d --cap %d' % (q, a.parts, a.cap) for q in QUOTA if q not in HOLD and q not in SELF])
            body = common(a.P, trap(refill +   # any a job refills every split chain but the held
                                    ['file_b %s %d %d' % (a.P, a.D1, a.D2)] + (['file_b COMBO4 %d %d' % (SWITCH, SEED3_DAY)] if a.P in ENDS else []), a.P) +
                          '$PY -B $FX/team/LAYERS/scripts/producers_v6/addon_day_v3.py --stage a --day %d --part %s --from %d --to %d $A; rca=$?; echo "a rc $rca"; exit $rca\n'
                          % (D, K, D, D))
            if a.dry:
                file_job(a.runner, ln, 'p1a_%s_%d_%s' % (a.P, D, K), body, dry=True); room[ln] -= 1; out += 1; used += mem; continue
            fd = os.open(cl, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
            J = file_job(a.runner, ln, 'p1a_%s_%d_%s' % (a.P, D, K), body, mem=mem, minutes=15)   # the runner's HEAVY-LOCK: MEM_MB over 4,096 takes one of 6 heavy slots (Q_V1 runner.log 16:54 local): only parts 1, 2 heavy   # EDGE1 13:52:46Z: parts 1, 2 (BTC, ETH) peak to 10,376 MB; others p90 5,009
            os.write(fd, ('J%d %s\n' % (J, ln)).encode()); os.close(fd); room[ln] -= 1; out += 1; used += mem
    print('file_a %s: %d filed' % (a.P, out)); return out


# one b per chain at a time, whatever lane runs it (a b moved by hand or by pool_mover): the b waits on the chain's lock (a blocking flock, no sleep),
# held by the exec'd b process and its child until both end (LAB2 15:5xZ, for LAB1 15:31:41Z pool_mover)
BLOCK = '$PY -c \'import fcntl, os, sys; f = os.open(sys.argv[1], os.O_WRONLY | os.O_CREAT, 0o644); fcntl.flock(f, fcntl.LOCK_EX); os.set_inheritable(f, True); print("b lock taken", flush=True); os.execv(sys.argv[2], sys.argv[2:])\' %s '


def file_b(a):
    lane = lane_of(a.P)
    if a.P in ENDS:
        a.D2 = min(a.D2, ENDS[a.P])
    with open(os.path.join(state_dir(a.P), '%s.lock' % a.P), 'a') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        if pending(a.runner, lane, 'p1b_%s_' % a.P):
            print('file_b %s: a b job already waits in %s' % (a.P, lane)); return 0
        D1 = a.D1                                         # from the chain's first day not built (every group's part there)
        while D1 <= a.D2 and all(os.path.isfile(os.path.join(LD, 'day=%d' % D1, 'X1.%s' % g, 'index.json')) for g in groups(a.P)):
            D1 = shift(D1, 1)
        if D1 > a.D2:
            print('file_b %s: every day built' % a.P); return 0
        a.D1 = D1
        pre = ''
        if a.P == 'COMBO4':                               # wait for every group's S-1 SEAL in its chain root, then copy the 4 states in (cp -n)
            pre = ''.join('[ -f ${DATA_DRIVE}/judge_scratch/work_P1/%s/day=%d/SEAL_X1_%d_%s.tsv ] || { echo "COMBO4 waits: %s %d not sealed"; exit 0; }\n'
                          % (SRC[g], S1, S1, g, g, S1) for g in groups(a.P))
            pre += 'S1=%d; mkdir -p $CH/day=$S1\n' % S1
            pre += ''.join('R=${DATA_DRIVE}/judge_scratch/work_P1/%s; cp -n $R/day=$S1/MANIFEST_X1_${S1}_%s.tsv $R/day=$S1/SEAL_X1_${S1}_%s.tsv $CH/day=$S1/; '
                           'for rel in $(awk -F"\\t" \'/^# files/{f=1;next} f && $1!="kind" && NF==4 {print $2}\' $R/day=$S1/MANIFEST_X1_${S1}_%s.tsv); do mkdir -p $(dirname $CH/$rel); cp -n $R/$rel $CH/$rel; done; '
                           '[ -d $R/stats/%s ] && { mkdir -p $CH/stats/%s; cp -n $R/stats/%s/*.npz $CH/stats/%s/; }\n'
                           % (SRC[g], g, g, g, g, g, g, g) for g in groups(a.P))
        if a.P in ENDS:
            pre = trap(['file_b COMBO4 %d %d' % (SWITCH, SEED3_DAY)], a.P)   # the S-1 SEAL comes from this b: its end refiles COMBO4's b
        bcmd = BLOCK % os.path.join(state_dir(a.P), '%s.b.lock' % a.P) + '/usr/bin/time -l $PY -B $FX/team/LAYERS/scripts/producers_v6/addon_day_v3.py --stage b --b-max-days 0 --from %d --to %d $A; rcb=$?; echo "b rc $rcb"\n' % (a.D1, a.D2)
        if a.P == 'FLOWX':                                # v5: the loop through LAB1's tool
            bcmd = ('FA=$FX/team/LAYERS/scripts/flowx_v1/flowx_accept_v1.py; shasum -a 256 $FA | cut -c1-16\n'
                    'for pass in $(seq 1 60); do\n  ' + bcmd.replace('\n', '\n  ').rstrip(' ') +
                    '  [ $rcb -eq 3 ] || break\n'
                    '  D=$($PY -c "import json,sys; print(json.load(open(sys.argv[1])).get(\'FLOWX\', \'\'))" $CH/tmp_split/FAILED.json 2>/dev/null)\n'
                    '  [ -n "$D" ] || { echo "b rc 3, FAILED.json names no FLOWX day: stop"; break; }\n'
                    '  $PY -B $FA accept --x1 $CH --tmp $CH/tmp_split --day $D; ra=$?\n'
                    '  [ $ra -eq 0 ] || { echo "FLOWX_HELD $D (accept rc $ra): held for EDGE1"; break; }\n'
                    '  mv -n $CH/tmp_split/FAILED.json $CH/tmp_split/FAILED.json.aside_LAYERS_accepted_${D}_$(date -u +%Y%m%dT%H%M%SZ) || { echo "FAILED.json not moved: stop"; break; }\n'
                    '  echo "FLOWX_ACCEPTED $D pass $pass"\n'
                    'done\n')
        body = common(a.P, pre + bcmd +   # v5: the lock (BLOCK) wraps each stage b run
                           'for g in %s; do for d in %s; do [ -f $LD/day=$d/X1.$g/index.json ] && echo "PART X1.$g $d built"; done; done\n'
                           '[ $rcb -eq 4 ] && { echo "b: parts not all done yet (rc 4), the next a job files b again"; exit 0; }\nexit $rcb\n'
                      % (' '.join(groups(a.P)), ' '.join(str(x) for x in days_of(a.D1, a.D2))))
        return file_job(a.runner, lane, 'p1b_%s_%d' % (a.P, a.D1), body, mem=B_MEM.get(a.P, 6500), minutes=40, dry=a.dry)


def launch(a):
    ps = [p for p in list(CHAINS) + list(COMBO) if (not a.only and p in CHAINS) or p in a.only.split(',')]
    sp = set(x for x in a.split.split(',') if x)
    for P in ps:
        if P in sp:
            a.P, a.D1, a.D2 = P, a.frm, a.to; plan(a); continue
        for d1, d2 in blocks(a.frm, a.to, a.block):
            file_job(a.runner, CHAINS[P][0], 'chain_%s_%d' % (P, d1), body(P, d1, d2, d1 == 20260310, a.code, a.workers, a.cap_mb),
                     mem=a.cap_mb or 3800, minutes=40, dry=a.dry)


def main():
    global SELLER   # v2: --seller sets it
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=('launch', 'plan', 'file_a', 'file_b'))
    ap.add_argument('P', nargs='?'); ap.add_argument('D1', nargs='?', type=int); ap.add_argument('D2', nargs='?', type=int)
    ap.add_argument('--from', dest='frm', type=int, default=20260310); ap.add_argument('--to', type=int, default=20260719)
    ap.add_argument('--only', default=''); ap.add_argument('--split', default='BOOKX,COST,FLOWX'); ap.add_argument('--block', type=int, default=10)
    ap.add_argument('--workers', type=int, default=1); ap.add_argument('--cap-mb', type=int, default=0)   # LAB1 12:40:15Z: workers 4, MEM_MB = 4 x peak + 20%, guard at that cap
    ap.add_argument('--parts', type=int, default=13)   # EDGE1 12:46:51Z: about 4 coins a part (COST, BOOKX phase A 6.8 GB in one)
    ap.add_argument('--cap', type=int, default=2); ap.add_argument('--dry', action='store_true')
    ap.add_argument('--quota', type=int, default=0)   # v8
    ap.add_argument('--seller', default=SELLER)   # v2
    ap.add_argument('--dvol-store', dest='dvol_store', default=None)   # v11: no default
    ap.add_argument('--runner', default=RUNNER); ap.add_argument('--code', default=FX + '/team/PRODUCERS/code')
    a = ap.parse_args()
    SELLER = a.seller   # v2
    global QMAX; QMAX = a.quota   # v8
    global DVOL; check_store(a.dvol_store); DVOL = a.dvol_store or ''   # v11: refused (exit 2) before any filing
    if a.cmd == 'launch':
        return launch(a)
    if a.P not in CHAINS and a.P not in COMBO:
        raise SystemExit('unknown producer %s' % a.P)
    {'plan': plan, 'file_a': file_a, 'file_b': file_b}[a.cmd](a)


if __name__ == '__main__':
    main()
