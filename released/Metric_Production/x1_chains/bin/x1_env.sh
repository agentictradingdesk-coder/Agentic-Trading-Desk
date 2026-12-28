# x1_env.sh (Metric_Production / x1_chains V1.0, LAYERS 30 Oct 2026): sourced, never run. ". <home>/bin/x1_env.sh <settings file>"
# x1_chains.sh sources it, and so does every runner job the tool's copy of chains_v10 files (its first line, PATCHES_V1.json): it reads
# the settings (KEY=VALUE lines as text, no expansion; an unknown key refused) and exports what the copied code reads: the code root
# (this home's tree/), the stores, the two pythons, the roots the pinned readers and paths_v1 take from their environment, and the
# isolation hook (bin/isolation/sitecustomize.py) when FORBID is set (allowed: this home, the settings file and every root it names,
# the runner's lanes included, since a filed job's trap runs chains_v10 against them). Nothing else.
X1E_HOME=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
X1E_KEYS=" PYTHON PYTHON_MAIN LAB_DAYS WORK RUNNER RECEIPTS TARDIS TARDIS_UNION AGGTRADES R6 ROSTERS METRICS DERIBIT STORE PACKS POOL OUT FORBID READ_ROOTS QUIET PAR MAX_JOB_MIN "
x1e_load(){
  local f=$1 line k
  [ -f "$f" ] || { echo "x1_env: settings file not found: $f" >&2; return 2; }
  X1T_SETTINGS=$(cd "$(dirname "$f")" && pwd -P)/$(basename "$f")
  for k in $X1E_KEYS; do printf -v "S_$k" '%s' ''; done
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in ''|'#'*) continue ;; esac
    [[ "$line" =~ ^([A-Z_][A-Z0-9_]*)=(.*)$ ]] || { echo "x1_env: settings line is not KEY=VALUE: $line" >&2; return 2; }
    k=${BASH_REMATCH[1]}
    case "$X1E_KEYS" in *" $k "*) ;; *) echo "x1_env: unknown settings key $k" >&2; return 2 ;; esac
    printf -v "S_$k" '%s' "${BASH_REMATCH[2]}"
  done < "$f"
  return 0
}
if x1e_load "${1:-}"; then
  export X1T_SETTINGS X1T_ENV="$X1E_HOME/bin/x1_env.sh" X1T_TREE="$X1E_HOME/tree" X1T_HOME="$X1E_HOME"
  export PY="$S_PYTHON" PYM="$S_PYTHON_MAIN"
  export X1T_LAB_DAYS="$S_LAB_DAYS" X1T_WORK="$S_WORK" X1T_RUNNER="$S_RUNNER" X1T_RECEIPTS="$S_RECEIPTS" X1T_TARDIS="$S_TARDIS"
  export X1T_TARDIS_UNION="$S_TARDIS_UNION" X1T_AGGTRADES="$S_AGGTRADES" X1T_R6="$S_R6" X1T_ROSTERS="$S_ROSTERS" X1T_POOL="$S_POOL"
  export VOLAT_METRICS="$S_METRICS" VOLAT_DERIBIT="$S_DERIBIT" VOLAT_STORE="$S_STORE" VOLAT_PACKS="$S_PACKS"
  export VOLAT_FOR="$X1E_HOME/tree" VOLAT_REPO_FOR="$X1E_HOME/tree" X1T_VA_CODE="$X1E_HOME/tree/testbed/value_audit/code"
  export ADDON_RAW_ROLL="$X1E_HOME/tree/team/LAYERS/scripts/raw_v1/raw_roll_year_v5.py"
  unset PYTHONHOME PYTHONSTARTUP
  if [ -n "$S_FORBID" ]; then
    export PYTHONPATH="$X1E_HOME/bin/isolation" CTXG_ISOLATE=1 CTXG_FORBID="$S_FORBID" CTXG_ISOLATION_LOG="${X1T_ISOLOG:-${RC:-$S_OUT}/ISOLATION.log}"
    export CTXG_ALLOW="$X1E_HOME:$X1T_SETTINGS:$S_LAB_DAYS:$S_WORK:$S_RUNNER:$S_RECEIPTS:$S_TARDIS:$S_TARDIS_UNION:${S_AGGTRADES}:$S_R6:$S_ROSTERS:$S_METRICS:$S_DERIBIT:$S_STORE:$S_PACKS:$S_OUT:${S_READ_ROOTS}"
  else
    unset PYTHONPATH CTXG_ISOLATE
  fi
  X1E_OK=1
else
  X1E_OK=0
fi
