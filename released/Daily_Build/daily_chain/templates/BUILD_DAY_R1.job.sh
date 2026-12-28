# JOB @J@_judge_LAYERS_build_day_@D@
# QUEUE Q_V2 (declared minutes: 235; LAYERS: BUILD_DAY_R1 (Daily_Build/daily_chain V1.0; the owner 31 Oct 00:13 Berlin: every tool runs only from the release folder) = BUILD_DAY_V4 c12f20c78bb3ddb0 run from the daily_chain install's current, read once at the start: its units, the installs' check, the wait for the 24 seals (at most 420 s) and the supervisor build_day_r1 (build_day_v3's copy with the job maker daily_day_r1: every text runs the installs' copies), all by daily_chain.sh supervise; the data where it was (receipts, notes, the board, the runner))
# WRITES_MB: 50
# MEM_MB: 600
# CORES: 1
set -u
J=@J@; D=@D@; DC=$(cd ${HOME_DIR}/volat_release/Daily_Build/daily_chain/current 2>/dev/null && pwd -P)
[ -n "$DC" ] && [ -f "$DC/daily_chain.sh" ] || { echo "STOP: no daily_chain install (current) for the supervisor of $D"; exit 7; }
exec /bin/bash "$DC/daily_chain.sh" supervise "$DC/settings/SETTINGS_MAC_MINI.env" "$D" "$J"
