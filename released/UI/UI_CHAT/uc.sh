#!/bin/bash
# uc.sh (UI_CHAT V1_3): bash uc.sh units   -> the tests of this home, seconds. Uses the python3 on PATH (the Mac's runner jobs name the 3.11 explicitly: PY=<python> bash uc.sh units).
HERE="$(cd "$(dirname "$0")" && pwd)"; PY="${PY:-python3}"
case "${1:-}" in
  units) cd "$HERE" && PYTHONDONTWRITEBYTECODE=1 "$PY" -B -W ignore -m unittest discover -s tests ;;
  *) echo "USE: bash uc.sh units"; exit 2 ;;
esac
