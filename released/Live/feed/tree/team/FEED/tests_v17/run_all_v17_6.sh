#!/bin/sh
# FEED V1_7 TEST build: run every test, V1_7_6 = run_all_v17_5.sh plus test_v17_3_1_read.py (side file with a repeated key refused). V1_7_5 was run_all_v17_4.sh plus test_v17_3_avail.py (availability side files, reader twin). V1_7_4 was run_all_v17_3.sh plus test_v17_2_refill.py (live gap fill). V1_7_3 was run_all_v17_2.sh plus test_v17_1_health_kline.py (kline liveness on frames). V1_7_2 was run_all_v17_1.sh with the real exit code kept (no pipe: a failing file sets rc=1 and
# prints FAIL <file>); prints the total of the 'Ran N tests' lines and exits rc. Stdlib tests anywhere; test_v16_read and the router part
# of test_v16_recvhook need pyarrow and numpy (the Mac's feed python). Real-hour checks (reading only):
# FEED_ROOT=${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2
cd "$(dirname "$0")" || exit 2
PY=${PY:-python3}
rc=0
total=0
for t in test_v16_coinlist.py test_v16_final.py test_v16_recvp99.py test_v16_health.py test_v16_nodecheck.py test_v16_ratios.py test_v16_pollers.py \
         test_v16_health_proc.py test_v16_recvhook.py test_v16_phone.py test_v16_nodelane.py test_v16_refill.py test_v16_restrefill.py \
         test_v16_cadence.py test_v16_read.py test_v16_contract_adapter.py test_v17_1_health_kline.py test_v17_2_refill.py test_v17_3_avail.py test_v17_3_1_read.py; do
  echo "== $t"
  out=$($PY -B -I "$t" 2>&1); r=$?
  printf '%s\n' "$out" | tail -3
  n=$(printf '%s\n' "$out" | sed -n 's/^Ran \([0-9][0-9]*\) tests\{0,1\} in .*/\1/p' | tail -1)
  total=$((total + ${n:-0}))
  if [ "$r" -ne 0 ]; then rc=1; echo "FAIL $t (exit $r)"; fi
done
echo "TOTAL tests run: $total; exit $rc"
exit $rc
