#!/bin/bash
# layer0.sh (Metric_Production / layer0 V1.2, LAYERS 31 Oct 2026; V1.1 without the engine's fires and Y3): LAYER 0 OF THE NIGHTLY BUILD. The 38 layer-0 producers (producers/LIST.txt:
# A1 ... Z3, each with its subfolder) build one day's BASE.<G> and TAIL.<G> parts from the year root's packs and the feed, through the one
# command run_day (year mode) and the day build's pool, then the day is published into LAB_DAYS. Runs only from this home: every script it
# calls is a copy under tree/ (the dev tree's layout); this machine's paths come from one settings file. (one layer0 tool with 39 producer subfolders, one copy of the code).
#   bash layer0.sh check   <settings>                              settings, inputs, fingerprints, machine-path scan
#   bash layer0.sh units   <settings>                              the units the nightly runs before a build, from this home
#   bash layer0.sh run     <settings> <J> <CAP> [NPASS] [SWAP_LOG] [GAPS] the nightly chain pass: the days after the year's last PASS, up to CAP
#                          (at most NPASS days, default 10), every gate of the nightly job (news swap log, news manifest, union
#                          receipt, roster week, disk); J = the runner job number (the year's records name it); GAPS = <file>@<its sha16>,
#                          the coin files of the window neither feed root holds (the supervisor's RAWCHECK repair: built as holes), given
#                          to run_day as --year-raw-gaps; the file must be outside this home and outside FORBID (V1.1)
#   bash layer0.sh remake  <settings> <J> <D> <TAG> test|test-noaside|real [GROUPS]
#                          re-make the published day D under tag r<n>: test = into TEST_ROOT/remake_test_<TAG>, compared with the version
#                          in force, never published (remake_aside first sets aside D's filled raw copies and packs so they are made again);
#                          test-noaside = the same test on D's packs as they are (the pack probe must find them fresh): the exact rebuild;
#                          real = the published parts set aside first, then built and published. GROUPS (default every producer): only
#                          those are built, set aside and allowed to differ; one producer alone: GROUPS=<G> with a test
#   bash layer0.sh compare <settings> <J>                          a remake's REMAKE_COMPARE.tsv: every member EQUAL (exit 0) or not (3)
# Exit: 0 done; 2 refused before any output; 3 a step or a check failed (the run's JOB<J>.log says which); 8 NOT BUILT: the next day has no whole news (V1.2); 9 stopped by a signal (V1.1: the
# runner's stop or watchdog, the guard): run_day and the pool's members are stopped too, the log says 'STOPPED by a signal'.
set -uo pipefail
HOME_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
TREE=$HOME_DIR/tree; VERSION=V1.2; TOOL=layer0
KEYS=" PYTHON YEAR_ROOT TARDIS ROSTERS LAB_DAYS L0_STAGE SCRATCH RUNS TMP NEWS_MANIFEST FOR_ROOT BOARD FORBID QUIET DISK_PATH DISK_MIN_GIB TEST_ROOT CORES "
T=$TREE/team/LAYERS/scripts/onecmd_v1; RR=$TREE/team/LAYERS/scripts/raw_v2; HT=$TREE/team/LAYERS/scripts/home_v1; YV=$TREE/team/LAYERS/scripts/year_v1
H=$TREE/testbed/value_audit/code/L0_y52f11; RMAP=$TREE/testbed/value_audit/registers/L0B_READER_MAP_V4.tsv; READY=$TREE/team/ARCH/tools/year_ready_v2.py
YB=$TREE/team/YEARBUILD/code; LC=$TREE/team/LAB3/code; KT=$TREE/team/BED/seats/TREE/proposals/y2w/KEEP_TEXT_V1.txt
PM=$TREE/team/LAYERS/scripts/daily_v5/premark_aside_v1.py; AS=$TREE/team/LAYERS/scripts/remake_v1/remake_aside_v1.py
die(){ echo "REFUSED: $*" >&2; exit 2; }
stamp(){ date -u +%Y%m%dT%H%M%SZ; }
s16(){ shasum -a 256 "$1" 2>/dev/null | cut -c1-16 || sha256sum "$1" | cut -c1-16; }
load_settings(){   # KEY=VALUE lines only: read as text, no expansion, unknown keys refused
  local f=$1 line k
  [ -f "$f" ] || die "settings file not found: $f"
  SETTINGS=$(cd "$(dirname "$f")" && pwd -P)/$(basename "$f")
  for k in $KEYS; do printf -v "S_$k" '%s' ''; done
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in ''|'#'*) continue ;; esac
    [[ "$line" =~ ^([A-Z_][A-Z0-9_]*)=(.*)$ ]] || die "settings line is not KEY=VALUE: $line"
    k=${BASH_REMATCH[1]}
    case "$KEYS" in *" $k "*) ;; *) die "unknown settings key $k (known:$KEYS)" ;; esac
    printf -v "S_$k" '%s' "${BASH_REMATCH[2]}"
  done < "$f"
  PY=$S_PYTHON; Y=$S_YEAR_ROOT; TARDIS=$S_TARDIS; ROS=$S_ROSTERS; LAB=$S_LAB_DAYS; STG=$S_L0_STAGE
}
need(){ local k v; for k in "$@"; do v=S_$k; [ -n "${!v}" ] || die "settings: $k is empty"; done; }
GROUPS_ALL(){ tr '\n' ',' < "$HOME_DIR/producers/LIST.txt" | sed 's/,$//'; }
env_setup(){   # every step: no byte code, this home's tree as the code root of the patched copies, the scratch root, temp on the settings' disk
  unset PYTHONPATH PYTHONHOME PYTHONSTARTUP
  export PYTHONDONTWRITEBYTECODE=1 L0_FX="$TREE" L0_SCRATCH="$S_SCRATCH" L0_FOR="$S_FOR_ROOT" L0_BOARDS="$S_RUNS/boards" PK_CODE="$TREE/testbed/value_audit/code" L0_SHIM="$HOME_DIR/bin/l0_shim_v1.py" TMPDIR="$S_TMP"
  export DB2_E1R_HB="$S_RUNS/boards/E1R.txt"
  mkdir -p "$S_TMP" "$S_RUNS/boards" || die "TMP or RUNS/boards not writable: $S_TMP, $S_RUNS/boards"
  cd "$S_TMP" || die "cd TMP"                                                     # a neutral working folder: relative opens land in TMP
}
iso_on(){   # the home kit's hook in every Python process this script starts; the pool's members are traced by run_day's own audit (--trace)
  ISOLOG=$1; : > "$ISOLOG"
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$HOME_DIR/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="$ISOLOG"
    export CTXG_ALLOW="$HOME_DIR:$SETTINGS:$S_FOR_ROOT"
  fi
}
iso_result(){   # $1 = the run folder of run_day (audit_l0 of each day), or empty
  local n=0 m=0
  if [ -z "$S_FORBID" ]; then echo "ISOLATION NOT CHECKED (FORBID is empty in the settings)"; return 0; fi
  [ -s "$ISOLOG" ] && n=$(cut -f4 "$ISOLOG" | sort -u | wc -l | tr -d ' ')
  if [ -n "${1:-}" ]; then
    m=$("$PY" -B - "$1" "$S_FORBID" "$HOME_DIR" "$S_FOR_ROOT" <<'PYEOF'
import glob, os, sys
run, forbid, home, forr = sys.argv[1], [os.path.realpath(x) for x in sys.argv[2].split(':') if x], os.path.realpath(sys.argv[3]), sys.argv[4]
allow = [home] + ([os.path.realpath(forr)] if forr else [])
bad = set()
for f in glob.glob(os.path.join(run, '*', 'audit_l0', 'open_*.tsv')):
    for l in open(f, errors='replace'):
        c = l.rstrip('\n').split('\t')
        if len(c) >= 4:
            p = os.path.realpath(c[3])
            if any(p == r or p.startswith(r + os.sep) for r in forbid) and not any(p == r or p.startswith(r + os.sep) for r in allow):
                bad.add(p)
open(os.path.join(run, 'ISOLATION_MEMBERS.txt'), 'w').write(''.join(x + '\n' for x in sorted(bad)))
print(len(bad))
PYEOF
)
  fi
  if [ "${n:-0}" != 0 ] || [ "${m:-0}" != 0 ]; then
    echo "ISOLATION FAILED: $n files opened under $S_FORBID outside this home by its own steps ($ISOLOG), $m by the pool's members (ISOLATION_MEMBERS.txt)"; return 3
  fi
  echo "ISOLATION OK: no step and no member opened a file under $S_FORBID outside this home"; return 0
}
quiet(){   # QUIET=HHMM-HHMM (UTC): no run starts inside it
  [ -n "$S_QUIET" ] || return 1
  local h a b; h=$((10#$(date -u +%H%M))); a=$((10#${S_QUIET%-*})); b=$((10#${S_QUIET#*-}))
  if [ $a -gt $b ]; then [ $h -ge $a ] || [ $h -lt $b ]; else [ $h -ge $a ] && [ $h -lt $b ]; fi
}
board(){ [ -n "$S_BOARD" ] && echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) LAYERS layer0 $*" | cut -c1-570 >> "$S_BOARD"; return 0; }
ledger(){ printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$CMD" "$1" "${O:-}" "$2" >> "$S_RUNS/LAYER0_LEDGER_V1.tsv"; }
fin(){ echo "[$(date -u +%H:%M:%SZ)] JOB $J END rc $1: $2" >> "$L"; board "JOB $J ($CMD $A to $B, tag ${TAG:-r1}): rc $1: $2"; echo "rc $1: $2"; exit $1; }

start(){   # $1 = J: the run folder RUNS/y_<J> (new), its log, the ledger, isolation
  need PYTHON YEAR_ROOT TARDIS ROSTERS LAB_DAYS L0_STAGE SCRATCH RUNS TMP
  [ -x "$PY" ] || die "PYTHON is not executable: $PY"
  case "$S_RUNS/" in "$HOME_DIR"/*) die "RUNS must be outside this home" ;; esac
  quiet && die "inside the quiet window $S_QUIET UTC"
  J=$1; [[ "$J" =~ ^[0-9]{4,12}$ ]] || die "J $J: the runner job number"
  O=$S_RUNS/y_$J; L=$O/JOB$J.log
  [ -e "$O" ] && die "run folder exists: $O"
  test -d "$Y/packs" || die "the year root has no packs: $Y"
  mkdir -p "$O" || die "cannot make $O"
  env_setup; iso_on "$O/ISOLATION.log"
  ledger START "$TOOL $VERSION"
  echo "[$(date -u +%H:%M:%SZ)] JOB $J START: $TOOL $VERSION $CMD from $HOME_DIR | settings $SETTINGS $(s16 "$SETTINGS") | VENDOR.tsv $(s16 "$HOME_DIR/VENDOR.tsv")" >> "$L"
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check >> "$L" 2>&1 || fin 4 "home fingerprints: HOME_CHANGED (see $L)"
}
units_l0(){   # the units the nightly job runs before a build (each from this home)
  "$PY" -B $T/run_day_v48.py --selftest >> "$L" 2>&1 || fin 4 "units of run_day_v48: FAIL"
  "$PY" -B $YV/pack_roll_year_v1.py --selftest >> "$L" 2>&1 || fin 4 "units of pack_roll_year_v1: FAIL"
  "$PY" -B $T/year_isolation_v3.py --selftest >> "$L" 2>&1 || fin 4 "units of year_isolation_v3: FAIL"
  "$PY" -B $HT/test_l0h_trace_v4.py --selftest $HT/l0h_trace_v4 >> "$L" 2>&1 || fin 4 "units of the trace l0h_trace_v4: FAIL"
  "$PY" -B $RR/raw_roll_year_v6.py --selftest >> "$L" 2>&1 || fin 4 "units of raw_roll_year_v6: FAIL"
  "$PY" -B $PM --selftest >> "$L" 2>&1 || fin 4 "units of premark_aside_v1: FAIL"
  "$PY" -B $AS --selftest >> "$L" 2>&1 || fin 4 "units of remake_aside_v1: FAIL"
  "$PY" -B -c "import fcntl,sys; f=open(sys.argv[1],'a'); fcntl.flock(f.fileno(), fcntl.LOCK_EX); fcntl.flock(f.fileno(), fcntl.LOCK_UN); print('LOCK PROBE PASS', sys.argv[1])" $Y/build_raw/RAWROLL.lock >> "$L" 2>&1 || fin 4 "the lock probe on the year raw root: FAIL"
  "$PY" -B $HT/argv_files_v1.py $H >> "$L" 2>&1 || fin 4 "a file the layer-0 home's rows name is missing (argv_files_v1)"
  echo "[$(date -u +%H:%M:%SZ)] UNITS PASS" >> "$L"
}
direct_env(){   # V33 DIRECT: every member writes BASE.<G> and TAIL.<G> into the day's stage; $1 = lab days, $2 = stage, $3 = the day; sets MA (its roster week)
  local KTL
  MA=$("$PY" -c "import datetime as d,sys; x=d.date(int(sys.argv[1][:4]),int(sys.argv[1][4:6]),int(sys.argv[1][6:])); print((x-d.timedelta(x.weekday())).strftime('%Y%m%d'))" $3)
  test -f $ROS/ROSTER_$MA.csv || fin 6 "no ROSTER_$MA.csv in the year rosters $ROS for the direct day $3"
  KTL=$(sed -n 2p $KT),NAUTILUS
  export DB2_DIRECT=1 DB2_DIRECT_PATHS=$YB:$LC DB2_LAB_DAYS=$1 DB2_STAGE=$2 DB2_METRICS=$TREE/team/LAB3/METRICS_V1.tsv DB2_PREV_TEXT=$Y/l0b DB2_COINS=$ROS/ROSTER_$MA.csv DB2_KEEP_TEXT=$KTL YROWS_L0BIN=$YB/l0bin_v1.py
  echo "[$(date -u +%H:%M:%SZ)] V33 DIRECT: stage $2, lab days $1, roster ROSTER_$MA.csv, kept text $(echo $KTL | tr , '\n' | wc -l | tr -d ' ') groups" >> "$L"
}
memory_disk(){   # the nightly's memory rule (budget = free + inactive + speculative + purgeable) and disk floor
  local PG FR IN SP PU a
  PG=$(vm_stat | awk '/page size of/{print $8}'); FR=$(vm_stat | awk '/Pages free/{gsub("\\.","",$3);print $3}'); IN=$(vm_stat | awk '/Pages inactive/{gsub("\\.","",$3);print $3}')
  SP=$(vm_stat | awk '/Pages speculative/{gsub("\\.","",$3);print $3}'); PU=$(vm_stat | awk '/Pages purgeable/{gsub("\\.","",$3);print $3}')
  BUD=$(( (FR + IN + ${SP:-0} + ${PU:-0}) * PG / 1048576 ))
  echo "[$(date -u +%H:%M:%SZ)] MEMORY available $BUD MB = the budget" >> "$L"
  a=$(df -k "${S_DISK_PATH:-$Y}" | tail -1 | awk '{print int($4/1048576)}'); [ "$a" -ge "${S_DISK_MIN_GIB:-70}" ] || fin 3 "${S_DISK_PATH:-$Y} $a GiB free (${S_DISK_MIN_GIB:-70} needed): nothing run"
  echo "[$(date -u +%H:%M:%SZ)] DISK: ${S_DISK_PATH:-$Y} $a GiB free" >> "$L"
  mkdir -p $Y/a1day || fin 6 "$Y/a1day: not made"
}
run_day(){   # $1 = the year tag and remake flags; the one command, year mode, layer 0, every producer of producers/LIST.txt
  local r T0 T1 GS
  GS=${ONLY:-$(GROUPS_ALL)}
  T0=$(date +%s)
  nice -n 10 "$PY" -B $T/run_day_v48.py $A --to $B --year-prep-to $P --year-fill-keys $YV/FILL_KEYS_V2.tsv --job $J --out $O/run --name y$J --layers 0 --year $Y \
    --year-l0b l0b $1 --year-first-skip $YV/FIRST_DAY_SKIP_V1.txt --expect $HOME_DIR/producers/LIST.txt --only 0=$GS --pool-env LV5_A1DAY=$Y/a1day \
    --l0-home $H --l0-pin $(s16 $H/MANIFEST.tsv) --year-env VOLAT_STORE=$Y/build_raw/binance-futures --year-env VOLAT_PACKS=$Y/packs --year-env DB2_PACKS_ROOT=$Y/packs/fill \
    --year-tardis $TARDIS --year-rosters $ROS --first-day 20250910 --year-ready $READY@$(s16 $READY) --year-reader-map $RMAP@$(s16 $RMAP) --mem-table $YV/MEM_Y52_T1_V3.tsv \
    --budget $BUD --year-mem-reread --heavy 1 --cores ${S_CORES:-5} --pool-env DB2_BYCOIN_WORKERS=4 --pool-env DB2_BYCOIN_TMPLEVEL=0 --pool-env DB2_BYCOIN_TMP=$Y/work/bycoin_tmp \
    --pool-env DB2_DC_WORKERS=3 --pool-env DB2_PEAKS_SINCE=2099-01-01T00:00:00Z --year-for $S_FOR_ROOT --trace --year-allow $DB2_STAGE --year-allow $S_RUNS/boards >> "$L" 2>&1 & PID=$!
  # V1.1: a signal (the runner's stop or watchdog, the guard) stops run_day and the pool's members, then says so (the dev l0 job V35's trap)
  trap 'kill -TERM $PID 2>/dev/null; pkill -TERM -f "day_build_v58.py poolrun $J " 2>/dev/null; pkill -TERM -f "$O/run" 2>/dev/null; fin 9 "STOPPED by a signal (the guard, the watchdog or the runner)"' TERM INT HUP
  wait $PID; r=$?
  trap - TERM INT HUP
  T1=$(date +%s)
  echo "[$(date -u +%H:%M:%SZ)] ONE COMMAND YEAR rc $r in $((T1 - T0)) s" >> "$L"
  RD=$r; SECS=$((T1 - T0))
}
publish(){   # V33 PUBLISH: each day THIS job passed, in date order, its BASE.<G> and TAIL.<G> parts into $1 (lab days), after run_day's verdict
  local D PUBD
  PUBD=$(awk -F'\t' -v j=$J '$4=="PASS" && $9==j {print $2}' $Y/YEAR_DAYS.tsv | sort -u)
  for D in $PUBD; do
    PYTHONPATH=$H/value_audit/code "$PY" -B $YB/l0_close_direct_v1.py publish $D $2 $1 $Y/l0b/$D >> "$L" 2>&1 || fin 6 "publish of $D into $1 REFUSED (see $L): the day is in the year l0b, NOT in the lab days"
    echo "[$(date -u +%H:%M:%SZ)] V33 PUBLISHED $D into $1" >> "$L"
  done
}

cmd_run(){   # run <J> <CAP> [NPASS] [SWAP_LOG] [GAPS]
  local CAP=$2 NPASS=${3:-10} SWAPL=${4:-} GAPS=${5:-} X SU r GF fb
  [[ "$CAP" =~ ^20[0-9]{6}$ ]] || die "CAP $CAP: YYYYMMDD"; [[ "$NPASS" =~ ^[0-9]{1,2}$ ]] || die "NPASS $NPASS"
  if [ -n "$GAPS" ]; then                                                     # V1.1: the gaps file, checked before anything starts
    [[ "$GAPS" =~ ^/[^@]+@[0-9a-f]{16}$ ]] || die "GAPS $GAPS: <absolute file>@<its sha16>"
    GF=${GAPS%@*}; [ -f "$GF" ] || die "GAPS file not found: $GF"
    [ "$(s16 "$GF")" = "${GAPS##*@}" ] || die "GAPS file $GF is $(s16 "$GF"), not ${GAPS##*@}"
    case "$GF" in "$HOME_DIR"/*) die "GAPS file must be outside this home: $GF" ;; esac
    for fb in ${S_FORBID//:/ }; do case "$GF" in "$fb"/*) die "GAPS file under FORBID $fb: $GF (the isolation proof would fail)" ;; esac; done
  fi
  need NEWS_MANIFEST FOR_ROOT
  A=-; B=-; P=-; TAG=r1
  start $1
  [ -z "$SWAPL" ] || grep -q '== END rc=0 ' "$SWAPL" 2>/dev/null || fin 7 "the news swap has no '== END rc=0' in $SWAPL: nothing run"
  test -f $S_NEWS_MANIFEST || fin 6 "no news manifest $S_NEWS_MANIFEST: nothing run"
  X=$("$PY" -B $HOME_DIR/bin/chain_plan_v1.py $Y/YEAR_DAYS.tsv $CAP $NPASS $J $S_NEWS_MANIFEST "" $YV/KNOWN_NEWS_GAPS_V1.tsv 2>&1); set -- $X
  case "$1" in
    RUN) A=$2; B=$3; P=$4 ;;
    DONE) fin 0 "the chain is done: the next day $2 is past the cap $CAP: nothing run" ;;
    NEWS) fin 8 "NOT BUILT: NEWS: the next day $2 has no whole news in the year archive (last whole $3): nothing run, the news swap first" ;;
    STOP) fin 7 "the chain stops: $2 FAILED in job $3 of this chain: nothing run" ;;
    *) fin 6 "the chain's plan failed: $X" ;;
  esac
  echo "[$(date -u +%H:%M:%SZ)] CHAIN: the day after the year's last PASS is $A; this pass $A to $B (at most $NPASS days, cap $CAP); prepared ahead to $P" >> "$L"
  "$PY" -B $HOME_DIR/bin/union_cover_v1.py $TARDIS $A $P >> "$L" 2>&1 || fin 6 "no union receipt in $TARDIS covers $A to $P: nothing run"
  mkdir -p $STG || fin 6 "no stage $STG"
  direct_env $LAB $STG $A
  SU=$("$PY" -c "import datetime as d,sys; x=d.datetime.strptime(sys.argv[1],'%Y%m%d'); print((x+d.timedelta(6)).strftime('%Y%m%d'))" $MA)
  [ "$B" \> "$SU" ] && { echo "[$(date -u +%H:%M:%SZ)] V33: this pass stays in the roster week of $MA: $B -> $SU" >> "$L"; B=$SU; }
  units_l0; memory_disk
  "$PY" -B $PM --packs $Y/packs --day $A --union $TARDIS --aside $Y/aside/premark_LAYERS --receipt $O/PREMARK_$A.tsv >> "$L" 2>&1 || fin 6 "premark_aside_v1 of $A: rc $?"
  run_day "--year-tag r1${GAPS:+ --year-raw-gaps $GAPS}"
  publish $LAB $STG
  iso_result "$O/run" >> "$L"; r=$?
  [ $RD = 0 ] && [ $r != 0 ] && RD=3
  fin $RD "one command year rc $RD in $SECS s; $(grep -h 'ONE COMMAND YEAR END' $O/run/RUN.log 2>/dev/null | cut -c1-200); $(tail -1 $L | grep -o 'ISOLATION [A-Z]*')"
}

cmd_remake(){   # remake <J> <D> <TAG> test|real [GROUPS]
  local D=$2 MODE=$4 LAX=${5:-} TROOT LABX STGX r
  TAG=$3
  [[ "$D" =~ ^20[0-9]{6}$ ]] || die "D $D: YYYYMMDD"; [[ "$TAG" =~ ^r[0-9]+$ ]] || die "TAG $TAG: r<n> (run_day stops on any other)"
  [ "$MODE" = test ] || [ "$MODE" = test-noaside ] || [ "$MODE" = real ] || die "MODE $MODE: test, test-noaside or real"
  need TEST_ROOT FOR_ROOT
  A=$D; B=$D; P=$D
  [ -n "$LAX" ] && ONLY=$LAX || LAX=$(GROUPS_ALL)
  [[ "$LAX" =~ ^[A-Z0-9_]+(,[A-Z0-9_]+)*$ ]] || die "GROUPS $LAX: G,G,.."
  start $1
  grep -q "^[^	]*	$D	[^	]*	PASS	" $Y/YEAR_DAYS.tsv || fin 6 "$D has no PASS row in the year: nothing to remake"
  TROOT=$S_TEST_ROOT/remake_test_$TAG
  if [ "$MODE" = real ]; then LABX=$LAB; STGX=$STG; mkdir -p $STG || fin 6 "no stage $STG"; else LABX=$TROOT/lab_days; STGX=$TROOT/stage; test -e $TROOT && fin 6 "$TROOT exists (a test root is never reused: take another tag)"; fi
  if [ "$MODE" = test-noaside ]; then                                       # the test root by hand: D-1's TAIL parts linked, an empty stage
    DM1=$("$PY" -c "import datetime as d,sys; x=d.datetime.strptime(sys.argv[1],'%Y%m%d'); print((x-d.timedelta(1)).strftime('%Y%m%d'))" $D)
    mkdir -p $TROOT/lab_days/day=$DM1 $TROOT/stage || fin 6 "test root $TROOT"
    for p in $LAB/day=$DM1/TAIL.*; do ln -s $p $TROOT/lab_days/day=$DM1/$(basename $p) || fin 6 "link $p"; done
    echo "[$(date -u +%H:%M:%SZ)] NO ASIDE: test root $TROOT, $(ls $TROOT/lab_days/day=$DM1 | wc -l | tr -d ' ') TAIL parts of $DM1 linked; D's packs as they are" >> "$L"
  fi
  direct_env $LABX $STGX $D
  units_l0
  if [ "$MODE" != test-noaside ]; then
    "$PY" -B $AS $D $TAG ${MODE%-noaside} --fu $TARDIS --year $Y --stage $STG --lab $LAB --groups ${ONLY:-$(GROUPS_ALL)} --need book_ticker,trades --troot $TROOT >> "$L" 2>&1 || fin 6 "remake_aside_v1 refused (see $L): nothing run"
    echo "[$(date -u +%H:%M:%SZ)] $(grep -h '^REMAKE ASIDE' $L | tail -1)" >> "$L"
  fi
  memory_disk
  run_day "--year-tag $TAG --year-remake --year-remake-lax $LAX$([ "$MODE" != real ] && echo ' --year-remake-test')"
  [ "$MODE" = real ] && publish $LAB $STG
  iso_result "$O/run" >> "$L"; r=$?
  [ $RD = 0 ] && [ $r != 0 ] && RD=3
  fin $RD "the layer 0 remake of $D, $MODE, tag $TAG: one command year rc $RD in $SECS s; $(grep -h 'ONE COMMAND YEAR END' $O/run/RUN.log 2>/dev/null | cut -c1-160); compare $(cut -f2 $O/run/$D/REMAKE_COMPARE.tsv 2>/dev/null | sort | uniq -c | tr '\n' ' '); $(tail -1 $L | grep -o 'ISOLATION [A-Z]*')"
}

cmd_compare(){   # compare <J>: every member of the remake EQUAL to the version in force?
  local O=$S_RUNS/y_$1 f
  f=$(ls $O/run/*/REMAKE_COMPARE.tsv 2>/dev/null | head -1); [ -f "$f" ] || die "no REMAKE_COMPARE.tsv under $O/run"
  "$PY" -B - "$f" <<'PYEOF'
import collections, sys
rows = [l.rstrip('\n').split('\t') for l in open(sys.argv[1]) if l.strip()][1:]
st = collections.Counter(r[1] for r in rows); bad = [r[0] for r in rows if r[1] != 'EQUAL']
print('COMPARE %s: %d members, %s%s' % (sys.argv[1], len(rows), dict(st), (' | not EQUAL: ' + ' '.join(bad)) if bad else ''))
sys.exit(0 if rows and not bad else 3)
PYEOF
}

cmd_check(){
  local bad=0 k v
  need PYTHON
  [ -x "$PY" ] && echo "PYTHON $("$PY" -c 'import sys, numpy; print(sys.version.split()[0], "numpy", numpy.__version__)' 2>&1)" || { echo "PYTHON NOT USABLE: $PY"; bad=1; }
  for k in YEAR_ROOT TARDIS ROSTERS LAB_DAYS SCRATCH FOR_ROOT; do v=S_$k; [ -d "${!v}" ] && echo "$k ok ${!v}" || { echo "$k MISSING ${!v}"; bad=1; }; done
  [ -f "$S_NEWS_MANIFEST" ] && echo "NEWS_MANIFEST ok" || { echo "NEWS_MANIFEST MISSING $S_NEWS_MANIFEST"; bad=1; }
  for k in RUNS L0_STAGE TMP TEST_ROOT; do v=S_$k; mkdir -p "${!v}" 2>/dev/null && [ -w "${!v}" ] && echo "$k writable ${!v}" || { echo "$k NOT WRITABLE ${!v}"; bad=1; }; done
  [ -z "$S_FORBID" ] && echo "FORBID empty: runs will not prove isolation" || echo "FORBID $S_FORBID"
  env_setup
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check | tail -n 2 || bad=1
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" | tail -n 1 || bad=1
  echo "PRODUCERS $(wc -l < "$HOME_DIR/producers/LIST.txt" | tr -d ' '): $(GROUPS_ALL)"
  [ $bad = 0 ] && echo "CHECK OK" || { echo "CHECK FAILED"; return 3; }
}

cmd_units(){   # the nightly's units and the home kit's, from this home, isolation on
  local u r rc=0
  need PYTHON RUNS TMP YEAR_ROOT
  O=$S_RUNS/layer0_units_$(stamp); L=$O/UNITS.log; J=units; A=-; B=-
  [ -e "$O" ] && die "run folder exists: $O"; mkdir -p "$O" || die "cannot make $O"
  env_setup; iso_on "$O/ISOLATION.log"; ledger START "$TOOL $VERSION units"
  "$PY" -B "$HOME_DIR/bin/home_v1.py" check > "$O/home.log" 2>&1; r=$?; echo "home fingerprints rc $r | $(tail -n 1 "$O/home.log")" | tee -a "$L"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/bin/path_scan_v1.py" > "$O/paths.log" 2>&1; r=$?; echo "machine-path scan rc $r | $(tail -n 1 "$O/paths.log")" | tee -a "$L"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_home_kit_v1.py" "$O/t_kit" > "$O/t_kit.log" 2>&1; r=$?; echo "home kit tests rc $r | $(tail -n 1 "$O/t_kit.log")" | tee -a "$L"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/bin/chain_plan_v1.py" --selftest > "$O/t_chain.log" 2>&1; r=$?; echo "chain plan tests rc $r | $(tail -n 1 "$O/t_chain.log")" | tee -a "$L"; [ $r = 0 ] || rc=3
  "$PY" -B "$HOME_DIR/tests/test_chain_plan_nofires_v1.py" > "$O/t_chain2.log" 2>&1; r=$?; echo "chain plan without fires rc $r | $(tail -n 1 "$O/t_chain2.log")" | tee -a "$L"; [ $r = 0 ] || rc=3
  ( units_l0 ) >> "$O/t_l0.log" 2>&1; r=$?; echo "the nightly's layer-0 units rc $r | $(grep -h 'UNITS PASS\|rc [0-9]*:' "$L" "$O/t_l0.log" | tail -n 1 | cut -c1-160)" | tee -a "$L"; [ $r = 0 ] || rc=3
  iso_result | tee -a "$L"; [ "${PIPESTATUS[0]}" = 0 ] || rc=3
  echo "UNITS $([ $rc = 0 ] && echo PASS || echo FAIL) | $O" | tee -a "$L"
  ledger "$([ $rc = 0 ] && echo RESULT || echo FAILED)" "units rc $rc"
  return $rc
}

CMD=${1:-}; [ $# -ge 2 ] || { sed -n 2,22p "$0"; exit 2; }
load_settings "$2"; shift 2
case "$CMD" in
  check) cmd_check ;;
  units) cmd_units ;;
  run) [ $# -ge 2 ] && [ $# -le 5 ] || die "run <settings> <J> <CAP> [NPASS] [SWAP_LOG] [GAPS]"; cmd_run "$@" ;;
  remake) [ $# -ge 4 ] && [ $# -le 5 ] || die "remake <settings> <J> <D> <TAG> test|test-noaside|real [GROUPS]"; cmd_remake "$@" ;;
  compare) [ $# = 1 ] || die "compare <settings> <J>"; cmd_compare "$1" ;;
  *) sed -n 2,22p "$0"; exit 2 ;;
esac
