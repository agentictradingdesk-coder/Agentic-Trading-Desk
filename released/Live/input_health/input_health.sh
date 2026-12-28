#!/bin/bash
# input_health LIVE_INPUT_HEALTH_V0_3: the one command. check | units | version (TOOL.json)
VERSION=LIVE_INPUT_HEALTH_V0_3
set -o pipefail
H="$(cd "$(dirname "$0")" && pwd)"; PY="${PYTHON:-python3}"
case "$1" in
  check) "$PY" -B -c "import sys; sys.path.insert(0,'$H/code'); import contract as C, glob; c=C.load_contract('$H/contracts/INPUT_CONTRACT_V2.tsv'); [C.load_card(p,c) for p in sorted(glob.glob('$H/strategies/*.json'))]; print('CHECK OK', len(c), 'inputs')" || exit 2
         if grep -rnE '/Users/|/Volumes/|/home/' "$H/code"; then echo "PATH SCAN FAILED"; exit 3; fi; echo "PATH SCAN OK";;
  units) cd "$H" && "$PY" -B tests/test_health_core.py && "$PY" -B tests/test_review_m1_m7.py && "$PY" -B tests/test_register_v1.py && "$PY" -B tests/mutants.py || exit 3; echo "UNITS PASS $VERSION";;
  version) echo "$VERSION";;
  *) echo "usage: input_health.sh check|units|version"; exit 2;;
esac
